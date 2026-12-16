#!/usr/bin/env python3
"""makale.md -> makale.docx + makale.pdf (ders tarafından verilen IEEE bildiri şablonuyla)

Kullanım (makale/ klasöründen):  python3 tools/derle.py
Gerekenler: python-docx ve LibreOffice (soffice). Biçim tools/bildiri_sablonu.docx'ten
alınır: başlık, yazar, Özetçe/Abstract, iki sütunlu gövde, numaralı başlıklar
(I., A.), "Şekil. n." ve "TABLO n." başlıkları, IEEE kaynakça.

makale.md söz dizimi (bu betiğe özgü):
  %baslik_tr: / %baslik_en: / %yazar: Ad | Bölüm | Üniversite | Şehir | e-posta
  %ozet: / %anahtar: / %abstract: / %keywords:
  # Başlık 1      ## Başlık 2      #5 Numarasız başlık (Bilgilendirme, Kaynaklar)
  * madde
  !fig[full] yol | alt yazı           (full: iki sütuna yayılır)
  !tab[full] başlık  + ardından boru tablosu, isteğe bağlı  !not dipnot
  @n kaynak metni
  satır içi: **kalın**, *eğik*, `kod`, ~alt~, ^üst^
Atıflar [n] ilk geçiş sırasına göre yeniden numaralanır, kaynakça buna göre sıralanır.
"""
import copy
import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "makale.md"
SABLON = HERE / "tools" / "bildiri_sablonu.docx"
OUT = HERE / "makale.docx"
COL_W, FULL_W = Cm(8.6), Cm(17.6)


# ------------------------------------------------------------------ ayrıştırma
def parse(text):
    meta = {"yazar": []}
    blocks, refs = [], {}
    lines = text.splitlines()
    i = 0
    para = []

    def flush():
        if para:
            blocks.append(("p", " ".join(para)))
            para.clear()

    while i < len(lines):
        ln = lines[i].rstrip()
        if ln.startswith("%"):
            k, v = ln[1:].split(":", 1)
            if k == "yazar":
                meta["yazar"].append([s.strip() for s in v.split("|")])
            else:
                meta[k] = v.strip()
        elif not ln.strip():
            flush()
        elif ln.startswith("@"):
            flush()
            n, t = ln[1:].split(" ", 1)
            refs[int(n)] = t
        elif ln.startswith("#5 "):
            flush(); blocks.append(("h5", ln[3:]))
        elif ln.startswith("## "):
            flush(); blocks.append(("h2", ln[3:]))
        elif ln.startswith("# "):
            flush(); blocks.append(("h1", ln[2:]))
        elif ln.startswith("* "):
            flush(); blocks.append(("li", ln[2:]))
        elif ln.startswith("!fig"):
            flush()
            yeni = ";sayfa" in ln
            ln = ln.replace(";sayfa", "")
            m = re.match(r"!fig(?:\[full(?:=([\d.]+))?\])?(.*)", ln)
            full = ln.startswith("!fig[full")
            if full:
                full = float(m.group(1)) if m.group(1) else 17.6
            path, cap = m.group(2).split("|", 1)
            blocks.append(("fig", path.strip(), cap.strip(), full, yeni))
        elif ln.startswith("!tab"):
            flush()
            full = ln.startswith("!tab[full]")
            cap = ln.split("]", 1)[1].strip() if full else ln[4:].strip()
            rows = []
            i += 1
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            note = None
            if i < len(lines) and lines[i].startswith("!not"):
                note = lines[i][4:].strip()
                i += 1
            blocks.append(("tab", cap, rows, full, note))
            continue
        else:
            para.append(ln.strip())
        i += 1
    flush()
    return meta, blocks, refs


def renumber(blocks, refs):
    order = []

    def scan(s):
        for m in re.finditer(r"\[(\d+)\]", s):
            n = int(m.group(1))
            if n in refs and n not in order:
                order.append(n)

    for b in blocks:
        if b[0] in ("p", "li", "h1", "h2"):
            scan(b[1])
        elif b[0] == "fig":
            scan(b[2])
        elif b[0] == "tab":
            scan(b[1])
            for r in b[2]:
                for c in r:
                    scan(c)
    eksik = sorted(set(refs) - set(order))
    if eksik:
        print("Uyarı: metinde atıf yapılmayan kaynaklar (kaynakçaya alınmadı):", eksik)
    new = {old: k + 1 for k, old in enumerate(order)}

    def sub(s):
        return re.sub(r"\[(\d+)\]", lambda m: f"[{new[int(m.group(1))]}]"
                      if int(m.group(1)) in new else m.group(0), s)

    out = []
    for b in blocks:
        if b[0] in ("p", "li", "h1", "h2", "h5"):
            out.append((b[0], sub(b[1])))
        elif b[0] == "fig":
            out.append((b[0], b[1], sub(b[2]), b[3], b[4]))
        elif b[0] == "tab":
            out.append((b[0], sub(b[1]), [[sub(c) for c in r] for r in b[2]], b[3], b[4]))
    return out, [refs[o] for o in order], new


# ------------------------------------------------------------------ satır içi
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*?\*|~[^~]+~|\^[^^]+\^)")


def add_inline(par, text, bold=None, italic=None, size=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        b, it, sub_, sup, mono = bold, italic, False, False, False
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, it = part[1:-1], True
        elif part.startswith("~"):
            part, sub_ = part[1:-1], True
        elif part.startswith("^"):
            part, sup = part[1:-1], True
        r = par.add_run(part)
        if b is not None:
            r.bold = b
        if it is not None:
            r.italic = it
        if sub_:
            r.font.subscript = True
        if sup:
            r.font.superscript = True
        if mono:
            r.font.name = "Courier New"
            r.font.size = Pt((size or 10) - 1)
        elif size:
            r.font.size = Pt(size)
    return par


# ------------------------------------------------------------------ belge yardımcıları
def set_numpr(p, num_id, ilvl=0):
    pPr = p._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    a = OxmlElement("w:ilvl"); a.set(qn("w:val"), str(ilvl))
    b = OxmlElement("w:numId"); b.set(qn("w:val"), str(num_id))
    numPr.append(a); numPr.append(b)
    pStyle = pPr.find(qn("w:pStyle"))
    if pStyle is not None:
        pStyle.addnext(numPr)
    else:
        pPr.insert(0, numPr)


def section_break(body_sectpr, cols):
    """Önceki içeriği `cols` sütunlu sürekli bir bölüm olarak bitiren boş paragraf."""
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "0"); sp.set(qn("w:after"), "0")
    sp.set(qn("w:line"), "20"); sp.set(qn("w:lineRule"), "exact")
    pPr.append(sp)
    s = copy.deepcopy(body_sectpr)
    for c in s.findall(qn("w:cols")):
        s.remove(c)
    c = OxmlElement("w:cols")
    if cols == 2:
        c.set(qn("w:num"), "2"); c.set(qn("w:space"), "360")
    else:
        c.set(qn("w:space"), "720")
    s.find(qn("w:pgMar")).addnext(c)
    pPr.append(s)
    p.append(pPr)
    return p


def build():
    md = SRC.read_text(encoding="utf-8")
    meta, blocks, refs = parse(md)
    blocks, reflist, _ = renumber(blocks, refs)

    doc = Document(str(SABLON))
    body = doc.element.body
    body_sectpr = list(body)[-1]
    paras = doc.paragraphs

    def put(el):
        body.insert(len(body) - 1, el)

    def set_text(p, text):
        for r in list(p._p):
            if r.tag != qn("w:pPr"):
                p._p.remove(r)
        if text:
            p.add_run(text)

    set_text(paras[0], meta["baslik_tr"])
    set_text(paras[1], meta["baslik_en"])
    # İngilizce başlık şablonda daha küçük; aynı kalsın
    author_ps = [paras[3], paras[4], paras[5]]
    for p, a in zip(author_ps, meta["yazar"]):
        set_text(p, "")
        for k, line in enumerate(a):
            r = p.add_run(line)
            r.font.size = Pt(11 if k == 0 else 10)
            if k < len(a) - 1:
                r.add_break()
    for p in author_ps[len(meta["yazar"]):]:
        p._p.getparent().remove(p._p)
    paras[7].style = doc.styles["Normal"]  # boş bölüm sonu paragrafı başlık numarası tüketmesin
    sect_auth = paras[7]._p.find(qn("w:pPr")).find(qn("w:sectPr"))
    cols = sect_auth.find(qn("w:cols"))
    for k in list(cols.attrib):
        del cols.attrib[k]
    for ch in list(cols):
        cols.remove(ch)
    cols.set(qn("w:num"), str(len(meta["yazar"])))
    cols.set(qn("w:space"), "720")

    # örnek gövde içeriğini sil (Özetçe'den son bölüm sonuna kadar)
    start = list(body).index(paras[8]._p)
    for el in list(body)[start:-1]:
        body.remove(el)

    def new_par(style):
        return doc.add_paragraph(style=style)

    for key, lab, kkey, klab in (("ozet", "Özetçe", "anahtar", "Anahtar Kelimeler"),
                                 ("abstract", "Abstract", "keywords", "Keywords")):
        p = new_par("Abstract")
        r = p.add_run(lab + "—"); r.italic = True
        p.add_run(meta[key])
        p = new_par("key words")
        r = p.add_run(klab + " — "); r.italic = True
        p.add_run(meta[kkey])

    nfig = ntab = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            new_par("Heading 1").add_run(b[1])
        elif kind == "h2":
            new_par("Heading 2").add_run(b[1])
        elif kind == "h5":
            new_par("Heading 5").add_run(b[1])
        elif kind == "p":
            add_inline(new_par("Body Text"), b[1])
        elif kind == "li":
            p = new_par("bullet list")
            set_numpr(p, 2)
            add_inline(p, b[1])
        elif kind == "fig":
            _, path, cap, full, yeni = b
            if full:
                put(section_break(body_sectpr, 2))
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.page_break_before = yeni
            p.add_run().add_picture(str((HERE / path).resolve()), width=Cm(full) if full else COL_W)
            c = new_par("figure caption")
            set_numpr(c, 3)
            add_inline(c, " " + cap)
            if full:
                put(section_break(body_sectpr, 1))
            nfig += 1
        elif kind == "tab":
            _, cap, rows, full, note = b
            if full:
                put(section_break(body_sectpr, 2))
            h = new_par("table head")
            set_numpr(h, 5)
            h.paragraph_format.keep_with_next = True
            add_inline(h, " " + cap)
            ncol = len(rows[0])
            t = doc.add_table(rows=len(rows), cols=ncol)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            tblPr = t._tbl.tblPr
            tw = tblPr.find(qn("w:tblW"))
            if tw is None:
                tw = OxmlElement("w:tblW"); tblPr.append(tw)
            tw.set(qn("w:w"), "5000"); tw.set(qn("w:type"), "pct")
            lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "autofit"); tblPr.append(lay)
            for col in t.columns:
                for cell in col.cells:
                    tcW = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
                    if tcW is not None:
                        tcW.set(qn("w:type"), "auto"); tcW.set(qn("w:w"), "0")
            grid = t._tbl.find(qn("w:tblGrid"))
            borders = OxmlElement("w:tblBorders")
            for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
                x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "2")
                x.set(qn("w:space"), "0"); x.set(qn("w:color"), "000000")
                borders.append(x)
            tblPr.append(borders)
            cm = OxmlElement("w:tblCellMar")
            for side in ("left", "right"):
                x = OxmlElement(f"w:{side}"); x.set(qn("w:w"), "45"); x.set(qn("w:type"), "dxa")
                cm.append(x)
            tblPr.append(cm)
            size = 7.5 if (full or ncol > 5) else 8
            trPr = t.rows[0]._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:tblHeader"))
            for ri, row in enumerate(rows):
                for ci in range(ncol):
                    par = t.cell(ri, ci).paragraphs[0]
                    par.style = doc.styles["table col head" if ri == 0 else "table copy"]
                    pf = par.paragraph_format
                    pf.space_after = pf.space_before = Pt(0)
                    par.alignment = (WD_ALIGN_PARAGRAPH.LEFT if (ci == 0 and ri > 0)
                                     else WD_ALIGN_PARAGRAPH.CENTER)
                    txt = row[ci] if ci < len(row) else ""
                    add_inline(par, txt, bold=True if ri == 0 else None, size=size)
            if note:
                add_inline(new_par("table footnote"), note)
            else:
                p = new_par("Body Text")
                p.paragraph_format.space_after = Pt(0)
            if full:
                put(section_break(body_sectpr, 1))
            ntab += 1
        if kind == "h5" and b[1] == "Kaynaklar":
            for ref in reflist:
                p = new_par("Reference")
                set_numpr(p, 7)
                add_inline(p, ref)
    doc.save(str(OUT))
    print(f"{nfig} şekil, {ntab} tablo, {len(reflist)} kaynak")


def main():
    build()
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(OUT)],
                   check=True, capture_output=True)
    print("Tamam:", OUT, HERE / "makale.pdf")


if __name__ == "__main__":
    main()
