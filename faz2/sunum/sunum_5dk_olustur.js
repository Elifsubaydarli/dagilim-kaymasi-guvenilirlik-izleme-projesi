// Faz 2 – 5 dakikalık sunum üreticisi (pptxgenjs)
// Kullanım: SKILL=/mnt/skills/public/pptx node sunum_5dk_olustur.js sunum_5dk.pptx
// Tüm sayılar outputs/FAZ2_SONUCLAR.md, outputs/tables ve outputs/results dosyalarından alınmıştır.
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
let applyTheme = async () => {};
try { if (process.env.SKILL) ({ applyTheme } = require(process.env.SKILL + "/scripts/apply_theme.js")); } catch (e) { /* tema betiği yoksa varsayılan */ }

const OUT = process.argv[2] || "sunum_5dk.pptx";

const THEME = {
  name: "Kayma Alarm",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "16202E", lt1: "FFFFFF", dk2: "0E1726", lt2: "EEF2F7",
    accent1: "0E1726", accent2: "F2A541", accent3: "E0543C", accent4: "3BAA6E",
    accent5: "5C6F87", accent6: "AEBBCC", hlink: "2F6FB0", folHlink: "5C6F87",
  },
};
const H = THEME.colors;
const INK = H.dk2, AMBER = H.accent2, RED = H.accent3, GREEN = H.accent4, SLATE = H.accent5, FOG = H.accent6, MIST = H.lt2;

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Alarm çaldı: model gerçekten bozuldu mu?";
  pres.author = "Elif Su Baydarlı, Zehra Akgül";
  const C = pres.SchemeColor;

  // ---------- Düzenler ----------
  pres.defineSlideMaster({
    title: "KOYU",
    background: { color: INK },
    objects: [],
    slideNumber: { x: 12.4, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: FOG, align: "right" },
  });
  pres.defineSlideMaster({
    title: "ACIK",
    background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 11.4, h: 0.9,
        fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.4, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: SLATE, align: "right" },
  });

  // Ortak motif: sağ üstte trafik ışığı (yanan renk vurgulu)
  function lights(slide, on, dark = false) {
    const cols = [GREEN, AMBER, RED];
    cols.forEach((c, i) => {
      slide.addShape(pres.shapes.OVAL, {
        x: 11.95 + i * 0.36, y: 0.62, w: 0.24, h: 0.24,
        fill: { color: c, transparency: i === on ? 0 : 78 },
        line: { color: c, width: 0.75, transparency: i === on ? 0 : 60 },
        objectName: "trafik-isigi-" + i,
      });
    });
  }
  const T = (slide, text, opts) => slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: THEME.bodyFontFace }, opts));
  const card = (slide, x, y, w, h, fill, name) => slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name,
  });

  // ========== 1. Kapak / kanca ==========
  pres.addSection({ title: "Kanca ve problem" });
  {
    const s = pres.addSlide({ masterName: "KOYU", sectionTitle: "Kanca ve problem" });
    // büyük trafik ışığı (kırmızı yanıyor)
    const cols = [RED, AMBER, GREEN];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.55, y: 1.25, w: 1.5, h: 4.3, rectRadius: 0.3, fill: { color: "1C2A3F" }, line: { color: "2A3B55", width: 1 }, objectName: "isik-govde" });
    cols.forEach((c, i) => s.addShape(pres.shapes.OVAL, {
      x: 10.8, y: 1.5 + i * 1.33, w: 1.0, h: 1.0,
      fill: { color: c, transparency: i === 0 ? 0 : 82 }, line: { color: c, width: 1, transparency: i === 0 ? 0 : 55 },
      shadow: i === 0 ? { type: "outer", color: RED, blur: 18, offset: 0, angle: 90, opacity: 0.7 } : undefined,
      objectName: "isik-" + i,
    }));
    T(s, "IZLEME PANELİ · 06:42 · KIRMIZI ALARM", { x: 0.8, y: 1.2, w: 8.5, h: 0.4, fontSize: 14, bold: true, color: RED, charSpacing: 3 });
    T(s, "Alarm çaldı.\nModel gerçekten bozuldu mu?", { x: 0.8, y: 1.75, w: 9.4, h: 2.3, fontFace: THEME.headFontFace, fontSize: 48, bold: true, color: "FFFFFF", valign: "top", paraSpaceAfter: 4 });
    T(s, "Tablosal veride dağılım kaymasına duyarlı güvenilirlik izleme: etiketsiz sinyallerin erken uyarı performansı", { x: 0.8, y: 4.2, w: 9.2, h: 0.8, fontSize: 18, color: FOG });
    T(s, [
      { text: "Elif Su Baydarlı (241230017) · Zehra Akgül (241230036)", options: { breakLine: true, bold: true, color: "FFFFFF" } },
      { text: "Uygulamalı Yapay Zeka · Faz 2 · Konya Teknik Üniversitesi · Dr. Öğr. Üyesi Hayri İncekara", options: { color: FOG } },
    ], { x: 0.8, y: 5.7, w: 9.5, h: 0.8, fontSize: 14 });
    s.addNotes(`[0:00–0:25 · Elif Su]
Bir hastane, diyabet hastalarının 30 gün içinde yeniden yatıp yatmayacağını tahmin eden bir model kullanıyor. Bir sabah izleme paneli kırmızıya dönüyor: gelen veri değişmiş. Soru şu: model gerçekten bozuldu mu, yoksa bu boş bir alarm mı?
Biz Elif Su Baydarlı ve Zehra Akgül. Bu soruyu üç tablosal görevde, 16.200 izleme penceresinde test ettik. Cevabı sunumun sonuna saklıyoruz.`);
  }

  // ========== 2. Problem ==========
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Kanca ve problem" });
    s.addText("Etiket gelene kadar model sessizce bozulabilir", { placeholder: "title" });
    lights(s, 1);
    const stats = [
      ["30 gün", "Yeniden yatışın gerçekleşip gerçekleşmediği ancak bu kadar sonra belli olur"],
      ["%7,9 → %11,7", "Eğitim verisinden acil servis hastalarına geçince pozitif oran değişiyor (UCI)"],
      ["0,723 → 0,663", "Aynı doğal kaymada XGBoost ROC-AUC düşüşü (UCI, 3 tohum ort.)"],
    ];
    stats.forEach(([big, small], i) => {
      const x = 0.6 + i * 4.1;
      card(s, x, 1.6, 3.8, 2.7, MIST, "istatistik-kart-" + i);
      T(s, big, { x: x + 0.3, y: 1.85, w: 3.3, h: 1.1, fontFace: THEME.headFontFace, fontSize: 34, bold: true, color: i === 2 ? RED : INK });
      T(s, small, { x: x + 0.3, y: 3.0, w: 3.3, h: 1.1, fontSize: 15, color: SLATE, valign: "top" });
    });
    card(s, 0.6, 4.75, 12.1, 1.75, INK, "arastirma-sorusu");
    T(s, "ARAŞTIRMA SORUSU", { x: 0.95, y: 4.95, w: 6, h: 0.35, fontSize: 12, bold: true, color: AMBER, charSpacing: 2 });
    T(s, "Etiket beklemeden hesaplanan hangi sinyal (güven, girdi kayması, açıklama değişimi) performans bozulmasını en erken ve en az yanlış alarmla yakalar?", { x: 0.95, y: 5.35, w: 11.4, h: 0.95, fontSize: 19, color: "FFFFFF", valign: "top" });
    s.addNotes(`[0:25–0:55 · Elif Su]
Sorun şu: bir modelin doğruluğunu ölçmek için gerçek etiket gerekir, ama yeniden yatış ancak 30 gün sonra belli olur. Bu sürede veri değişebilir: eğitim verisinde pozitif oran yüzde 7,9 iken acil servisten gelen hastalarda yüzde 11,7. Bu kaymada XGBoost'un ROC-AUC'si 0,723'ten 0,663'e düşüyor.
Bu yüzden etiket beklemeden çalışan sinyallere bakıyoruz. Araştırma sorumuz: hangi sinyal bozulmayı en erken ve en az yanlış alarmla yakalar?`);
  }

  // ========== 3. Veri ve iş akışı ==========
  pres.addSection({ title: "Yöntem" });
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Yöntem" });
    s.addText("Ham veriden alarma: iş akışı ve sızıntı önlemi", { placeholder: "title" });
    lights(s, 0);
    const steps = [
      ["Ham veri", "ACS PUMS 2014/2018 CA–MI\nUCI Diabetes 130-US"],
      ["Görev tanımı", "Faz 1 ile aynı\n3 ikili sınıflandırma"],
      ["Bölme", "%80 eğitim / %20 iç doğr.\nUCI: hasta bazlı"],
      ["Ön işleme", "Medyan + ölçekleme\none-hot · yalnız eğitimde fit"],
      ["Model eğitimi", "4 model × 3 tohum\nseçim: tune ROC-AUC"],
      ["İzleme", "Kayma + 11 sinyal\neşik: calib (%5 alarm)"],
    ];
    const w = 1.85, gap = 0.2, y = 1.65;
    steps.forEach(([h, b], i) => {
      const x = 0.6 + i * (w + gap);
      const hl = i === 3;
      card(s, x, y, w, 1.95, hl ? AMBER : MIST, "akis-" + i);
      T(s, String(i + 1), { x: x + 0.15, y: y + 0.12, w: 0.5, h: 0.4, fontFace: THEME.headFontFace, fontSize: 20, bold: true, color: hl ? INK : SLATE });
      T(s, h, { x: x + 0.15, y: y + 0.55, w: w - 0.3, h: 0.4, fontSize: 16, bold: true, color: INK });
      T(s, b, { x: x + 0.15, y: y + 0.98, w: w - 0.25, h: 0.9, fontSize: 12, color: INK, valign: "top" });
      if (i < steps.length - 1) s.addShape(pres.shapes.ISOSCELES_TRIANGLE, {
        x: x + w + 0.02, y: y + 0.9, w: 0.16, h: 0.14, rotate: 90, fill: { color: SLATE }, line: { color: SLATE }, objectName: "ok-" + i,
      });
    });
    // görev tablosu
    s.addTable([
      [{ text: "Görev", options: { bold: true, color: "FFFFFF", fill: { color: INK } } },
       { text: "Hedef", options: { bold: true, color: "FFFFFF", fill: { color: INK } } },
       { text: "Eğitim", options: { bold: true, color: "FFFFFF", fill: { color: INK }, align: "right" } },
       { text: "Pozitif", options: { bold: true, color: "FFFFFF", fill: { color: INK }, align: "right" } },
       { text: "Doğal kayma", options: { bold: true, color: "FFFFFF", fill: { color: INK } } }],
      ["ACSIncome", "Gelir > 50.000 $", { text: "147.152", options: { align: "right" } }, { text: "%35,5", options: { align: "right" } }, "2018 CA · MI"],
      ["ACSEmployment", "Çalışıyor mu?", { text: "298.042", options: { align: "right" } }, { text: "%43,1", options: { align: "right" } }, "2018 CA · MI"],
      ["UCI Readmission", "30 günde yeniden yatış", { text: "27.281", options: { align: "right" } }, { text: "%7,9", options: { align: "right" } }, "Acil servis"],
    ], { x: 0.6, y: 3.95, w: 7.6, colW: [1.8, 2.2, 1.0, 0.9, 1.7], fontSize: 13, color: INK, fontFace: THEME.bodyFontFace,
      border: { type: "solid", pt: 0.5, color: "D5DCE6" }, rowH: 0.5, valign: "middle", margin: [0.03, 0.08, 0.03, 0.08] });
    card(s, 8.6, 3.95, 4.1, 2.55, MIST, "sizinti-kart");
    T(s, "Sızıntı nasıl önlendi?", { x: 8.85, y: 4.1, w: 3.7, h: 0.4, fontSize: 16, bold: true, color: INK });
    T(s, [
      { text: "Aynı hasta iki bölmede yok (hasta kimliği)", options: { bullet: true, breakLine: true } },
      { text: "Dönüştürücüler yalnız eğitimde öğrenildi", options: { bullet: true, breakLine: true } },
      { text: "tune: ayar · calib: eşik · test: yalnız değerlendirme", options: { bullet: true } },
    ], { x: 8.85, y: 4.55, w: 3.7, h: 1.85, fontSize: 14, color: INK, paraSpaceAfter: 6, valign: "top" });
    s.addNotes(`[0:55–1:30 · Elif Su]
İki gerçek veri kaynağımız var: ACS nüfus verisinden ACSIncome ve ACSEmployment görevleri, UCI'den diyabet hastalarının yeniden yatışı. Görev tanımları ve bölmeler Faz 1 ile birebir aynı: yüzde 80 eğitim, yüzde 20 iç doğrulama. UCI'de bölme hasta kimliğine göre yapıldı, aynı hasta iki tarafta yok.
İç doğrulamayı üçe ayırdık: tune hiperparametre seçimi için, calib alarm eşiği için, test yalnızca son değerlendirme için. Medyan doldurma, ölçekleme ve one-hot kodlama yalnızca eğitim verisinde öğrenildi. Böylece veri sızıntısını önledik.`);
  }

  // ========== 4. Modeller ve eğitim ==========
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Yöntem" });
    s.addText("Dört model: üçü uygun, biri bilerek uygun değil", { placeholder: "title" });
    lights(s, 0);
    const ic = await Promise.all([fa.FaChartLine, fa.FaTree, fa.FaLayerGroup, fa.FaWaveSquare].map(c => icon(c, "FFFFFF")));
    const models = [
      ["Lojistik Regresyon", "Doğrusal taban çizgisi", "x → wᵀx + b → sigmoid → P(y=1)", "L2 log-loss · lbfgs\nC ∈ {0,01; 0,1; 1; 10}", INK],
      ["Random Forest", "Torbalanmış ağaçlar", "200 ağaç (Gini, √d özellik) → oy ortalaması", "derinlik {12, 24}\nyaprak {5, 20}", INK],
      ["XGBoost", "Artırmalı ağaçlar", "ardışık ağaçlar → Σ skor → sigmoid", "log-loss · hist · erken durdurma 50\nderinlik {4, 6, 8}", INK],
      ["1B CNN", "Uygun olmayan kontrol", "Conv1d 1→16→32 (k=5, ReLU) → FC 64 → 1", "BCEWithLogits · Adam · batch 512\n≤ 20 epoch · sabır 3", RED],
    ];
    const w = 2.85, gap = 0.233;
    models.forEach(([name, role, arch, train, col], i) => {
      const x = 0.6 + i * (w + gap), y = 1.55;
      card(s, x, y, w, 3.95, MIST, "model-kart-" + i);
      s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.25, w: 0.62, h: 0.62, fill: { color: col }, line: { color: col }, objectName: "model-ikon-zemin-" + i });
      s.addImage({ data: ic[i], x: x + 0.38, y: y + 0.38, w: 0.36, h: 0.36, altText: name });
      T(s, name, { x: x + 0.25, y: y + 1.0, w: w - 0.4, h: 0.45, fontSize: 18, bold: true, color: INK });
      T(s, role, { x: x + 0.25, y: y + 1.42, w: w - 0.4, h: 0.35, fontSize: 13, italic: true, color: col === RED ? RED : SLATE });
      T(s, "MİMARİ", { x: x + 0.25, y: y + 1.9, w: 2, h: 0.25, fontSize: 10, bold: true, color: SLATE, charSpacing: 2 });
      T(s, arch, { x: x + 0.25, y: y + 2.15, w: w - 0.45, h: 0.7, fontSize: 13, color: INK, valign: "top" });
      T(s, "KAYIP · AYAR", { x: x + 0.25, y: y + 2.85, w: 2, h: 0.25, fontSize: 10, bold: true, color: SLATE, charSpacing: 2 });
      T(s, train, { x: x + 0.25, y: y + 3.1, w: w - 0.45, h: 0.75, fontSize: 12, color: INK, valign: "top" });
    });
    T(s, [
      { text: "Ortak: ", options: { bold: true } },
      { text: "çıkış tek değer P(y = 1) · seçim tune ROC-AUC (ızgara araması) · tohum 0, 1, 2 · eşik tune'da F1'e göre · Python 3.12, scikit-learn, XGBoost, PyTorch · i5-12450H CPU" },
    ], { x: 0.6, y: 5.75, w: 12.1, h: 0.7, fontSize: 13, color: SLATE, valign: "top" });
    s.addNotes(`[1:30–2:05 · Elif Su]
Dört model eğittik. Lojistik regresyon doğrusal taban çizgimiz. Random Forest ve XGBoost tablosal veride literatürde en güçlü bulunan ağaç toplulukları. 1B CNN'i ise bilerek "uygun olmayan" model olarak seçtik: evrişim komşu sütunlar arasında ilişki varsayar, oysa tablodaki sütun sırasının bir anlamı yok.
Kayıp fonksiyonu olarak ikili log-loss kullandık, Random Forest'ta bölünme ölçütü Gini. İzleme olasılık çıktısına dayandığı için olasılığı doğrudan optimize eden kayıp seçtik. Hiperparametreleri tune kümesinde ROC-AUC'ye göre ızgara aramasıyla seçtik ve her modeli 3 farklı tohumla tekrarladık.`);
  }

  // ========== 5. Model sonuçları ==========
  pres.addSection({ title: "Bulgular" });
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Bulgular" });
    s.addText("ACS'de XGBoost önde; UCI'de RF ve XGBoost başa baş", { placeholder: "title" });
    lights(s, 0);
    s.addChart(pres.charts.BAR, [
      { name: "LR", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.900, 0.863, 0.713] },
      { name: "RF", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.889, 0.891, 0.732] },
      { name: "XGB", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.911, 0.894, 0.723] },
      { name: "1B CNN", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.900, 0.892, 0.671] },
    ], {
      x: 0.6, y: 1.45, w: 7.6, h: 5.0, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
      chartColors: [FOG, SLATE, INK, RED],
      showTitle: true, title: "Test ROC-AUC (3 tohum ortalaması)", titleFontSize: 14, titleColor: INK, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
      valAxisMinVal: 0.6, valAxisMaxVal: 0.95, valAxisLabelFormatCode: "0.00", valAxisLabelFontSize: 11, valAxisLabelColor: SLATE, valAxisLabelFontFace: "+mn-lt",
      catAxisLabelFontSize: 12, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E8EF", size: 0.5 }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: INK, legendFontFace: "+mn-lt",
    });
    const pts = [
      ["En iyi", "ACS: XGBoost (0,911 / 0,894). UCI: testte RF 0,732 ≈ XGB 0,723; 5 katlı CV'de XGB 0,699 ≈ RF 0,692: kesin üstünlük yok", GREEN],
      ["En zayıf", "UCI'de 1B CNN 0,671: küçük, yüksek boyutlu veri", RED],
      ["Tuzak", "UCI Accuracy %92, ama hep \"hayır\" diyen model de %91,6 alır. Ana metrik ROC-AUC; F1, PR-AUC destek", AMBER],
      ["Sağlamlık", "3 tohumda std ≤ 0,006; ölüm/bakımevi kayıtları çıkarılınca AUC ≤ 0,005 değişti", SLATE],
    ];
    const hs = [1.3, 0.95, 1.3, 1.1];
    let y = 1.55;
    pts.forEach(([h, b, col], i) => {
      const hh = hs[i];
      card(s, 8.6, y, 4.1, hh, MIST, "sonuc-kart-" + i);
      s.addShape(pres.shapes.OVAL, { x: 8.8, y: y + 0.2, w: 0.22, h: 0.22, fill: { color: col }, line: { color: col }, objectName: "sonuc-nokta-" + i });
      T(s, h, { x: 9.15, y: y + 0.14, w: 3.4, h: 0.35, fontSize: 15, bold: true, color: INK });
      T(s, b, { x: 9.15, y: y + 0.5, w: 3.4, h: hh - 0.6, fontSize: 13, color: INK, valign: "top" });
      y += hh + 0.15;
    });
    s.addNotes(`[2:05–2:35 · Elif Su]
Sonuçlar: ACS görevlerinde XGBoost açık ara en iyi. UCI'de testte Random Forest 0,732, XGBoost 0,723; 5 katlı çapraz doğrulamada ise sıra tersine dönüyor, XGBoost 0,699, RF 0,692. Fark katlar arası sapmanın içinde, yani UCI'de ikisi başa baş. En zayıf model beklediğimiz gibi UCI'deki 1B CNN: 0,671.
Burada bir tuzağa dikkat: UCI'de doğruluk yüzde 92, ama test kümesinde pozitif oran yalnızca yüzde 8,4. Her hastaya "yatmaz" diyen bir model de yüzde 91,6 alır. Bu yüzden ana metriğimiz ROC-AUC; F1 ve PR-AUC'yi destekleyici olarak raporladık. Üç tohum arasındaki sapma 0,006'nın altında; ölen veya bakımevine taburcu edilen hastaları çıkarıp yeniden eğittiğimizde de UCI AUC en fazla 0,005 değişti.
Şimdi sözü Zehra'ya bırakıyorum.`);
  }

  // ========== 6. Literatür ==========
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Bulgular" });
    s.addText("Literatürle karşılaştırma: aynı eğilim, benzer düzey", { placeholder: "title" });
    lights(s, 0);
    const hd = (t, al) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: INK }, align: al || "left" } });
    const ok = (t) => ({ text: t, options: { bold: true, color: GREEN } });
    const part = (t) => ({ text: t, options: { bold: true, color: "B7791F" } });
    s.addTable([
      [hd("Çalışma"), hd("Veri · metrik"), hd("Bildirilen"), hd("Bu çalışma"), hd("Durum")],
      ["Ding ve ark., 2021", "ACSIncome · Accuracy", "LR %77,1 · GBM %79,7 (ABD geneli)", "LR %82,8 · XGB %83,8 (CA 2014)", ok("Aynı sıralama")],
      ["Ding ve ark., 2021", "ACSEmployment · Accuracy", "LR %74,3 · GBM %78,5", "LR %77,9 · XGB %81,1", ok("Aynı sıralama")],
      ["Emi-Johnson ve Nkrumah, 2025", "UCI · ROC-AUC", "XGB 0,667 · LR 0,642 · RF 0,630 · DNN 0,579", "RF 0,732 · XGB 0,723 · LR 0,713 · CNN 0,671", part("Kısmen: RF/XGB sırası farklı")],
      ["Gardner ve ark., 2023 (TableShift)", "UCI · yatış kaynağı kayması", "≈ −5,9 puan Accuracy", "XGB −3,4 puan Accuracy", part("Kısmen: resmi bölme değil")],
    ], { x: 0.6, y: 1.55, w: 12.1, colW: [2.6, 2.3, 2.85, 2.6, 1.75], fontSize: 13, color: INK, fontFace: THEME.bodyFontFace,
      border: { type: "solid", pt: 0.5, color: "D5DCE6" }, rowH: 0.62, valign: "middle", margin: [0.05, 0.1, 0.05, 0.1] });
    card(s, 0.6, 5.15, 12.1, 1.3, MIST, "literatur-not");
    T(s, [
      { text: "Okuma kuralı: ", options: { bold: true } },
      { text: "eyalet, yıl, filtre ve bölme protokolleri farklı. Bu yüzden kesin üstünlük değil, eğilim uyumu iddia ediyoruz: ağaç toplulukları önde, sinir ağı en geride. ACS'deki yüksek doğruluk tek eyalette (CA) eğitimden kaynaklanıyor; Ding ve ark. da eyalet bazlı modellerde daha yüksek doğruluk bildiriyor." },
    ], { x: 0.9, y: 5.3, w: 11.5, h: 1.0, fontSize: 14, color: INK, valign: "middle" });
    s.addNotes(`[2:35–3:00 · Zehra]
Literatürle karşılaştırdığımızda ACS'de Ding ve arkadaşlarıyla aynı sıralamayı bulduk: gradyan artırma lojistik regresyondan iyi. Bizim değerlerimiz biraz yüksek, çünkü tek eyalette çalıştık; Ding ve arkadaşları da eyalet bazlı modellerde daha yüksek doğruluk bildiriyor.
UCI'de Emi-Johnson ve Nkrumah'tan yaklaşık 0,06 daha yüksek AUC elde ettik; onlarda olduğu gibi ağaç modelleri önde, sinir ağı en geride. Protokoller farklı olduğu için bunu kesin üstünlük değil, eğilim uyumu olarak okuyoruz.`);
  }

  // ========== 7. İzleme deneyi ==========
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Bulgular" });
    s.addText("Modelleri kasıtlı olarak bozduk: hangi sinyal fark etti?", { placeholder: "title" });
    lights(s, 1);
    // sol: deney özeti
    const facts = [
      ["8", "kayma senaryosu: kovaryat, eksik veri, gürültü, kavram, kısayol + doğal (zaman, coğrafya, kurum)"],
      ["6", "şiddet düzeyi her senaryoda"],
      ["11", "etiketsiz sinyal + 4 birleşim"],
      ["16.200", "izleme penceresi (54 kurulum)"],
    ];
    let y = 1.5;
    facts.forEach(([n, t], i) => {
      T(s, n, { x: 0.6, y, w: 1.75, h: 0.6, fontFace: THEME.headFontFace, fontSize: 30, bold: true, color: i === 3 ? AMBER : INK });
      T(s, t, { x: 2.4, y: y + 0.05, w: 3.0, h: 0.85, fontSize: 13, color: INK, valign: "top" });
      y += i === 0 ? 1.15 : 0.95;
    });
    T(s, "Bozulma = pencerede ROC-AUC, dağıtım içi değerin %5'inden fazla düşer. Eşikler %5 yanlış alarma göre ayarlandı.", { x: 0.6, y: 5.55, w: 4.8, h: 0.9, fontSize: 12, italic: true, color: SLATE, valign: "top" });
    const labels = ["Sabit birleşim (ort. z)", "BBSD (çıktı KS)", "KS (sayısal)", "Güven düşüşü", "PSI", "SHAP kayması", "Alan sınıflandırıcı", "Açıklama–bağımlılık", "Öğrenilmiş LR birleşim"];
    const vals = [0.819, 0.813, 0.744, 0.733, 0.731, 0.716, 0.696, 0.563, 0.510];
    s.addChart(pres.charts.BAR, [{ name: "Bozulma AUROC", labels: labels.slice().reverse(), values: vals.slice().reverse() }], {
      x: 5.7, y: 1.4, w: 7.0, h: 5.1, barDir: "bar", barGapWidthPct: 45,
      chartColors: [SLATE, SLATE, FOG, FOG, FOG, FOG, FOG, AMBER, AMBER],
      showTitle: true, title: "Bozulma AUROC (görülmemiş kayma türü, LOSO)", titleFontSize: 14, titleColor: INK, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 11, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
      valAxisMinVal: 0.4, valAxisMaxVal: 0.9, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 10, valAxisLabelColor: SLATE, valAxisLabelFontFace: "+mn-lt",
      catAxisLabelFontSize: 12, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E8EF", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
    });
    s.addNotes(`[3:00–3:35 · Zehra]
Asıl deneyimiz bu: modelleri kasıtlı olarak bozduk. Beş yapay kayma (kovaryat, eksik veri, gürültü, kavram, kısayol) ve üç doğal kayma, her biri altı şiddet düzeyinde. Her pencerede 11 etiketsiz sinyal hesapladık ve eşikleri yüzde 5 yanlış alarma göre ayarladık. Bir pencerede AUC yüzde 5'ten fazla düşerse buna bozulma dedik.
Grafikte en iyi sonuç sinyallerin z-skorlarının basit ortalaması: 0,819. Ama tek başına BBSD 0,813 ile neredeyse aynı, aradaki fark istatistiksel olarak anlamlı değil. Öğrenilmiş birleşim ise şans düzeyinin altında kaldı. Yani karmaşık birleşim kazanmadı.`);
  }

  // ========== 8. Sırrın çözülmesi ==========
  {
    const s = pres.addSlide({ masterName: "KOYU", sectionTitle: "Bulgular" });
    T(s, "CEVAP", { x: 0.8, y: 0.55, w: 4, h: 0.35, fontSize: 14, bold: true, color: AMBER, charSpacing: 3 });
    T(s, "Kayma tespiti, zarar tespiti değildir", { x: 0.8, y: 0.95, w: 11.5, h: 0.95, fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: "FFFFFF" });
    const big = [
      ["%58", "Performansın bozulmadığı pencerelerde\nen iyi birleşim yine KIRMIZI yaktı", RED],
      ["%3,9", "ACS'de yıl ve eyalet değişince en büyük\nAUC düşüşü; sinyaller yine alarm verdi", AMBER],
    ];
    big.forEach(([n, t, col], i) => {
      const x = 0.8 + i * 3.75;
      T(s, n, { x, y: 2.25, w: 3.5, h: 1.3, fontFace: THEME.headFontFace, fontSize: 66, bold: true, color: col });
      T(s, t, { x, y: 3.6, w: 3.5, h: 0.9, fontSize: 14, color: FOG, valign: "top" });
    });
    // hipotezler
    const hyp = [
      ["H1", "Gürültü/eksik veride önce güven sinyalleri uyarır", "Desteklenmedi", RED],
      ["H2", "Kavram/kısayolda açıklama sinyali daha bilgili", "Kısmen", AMBER],
      ["H3", "Kayma türüne duyarlı birleşim en iyi tekli sinyali geçer", "Desteklenmedi", RED],
    ];
    hyp.forEach(([h, t, v, col], i) => {
      const y = 2.05 + i * 1.02;
      card(s, 8.45, y, 4.25, 0.9, "1C2A3F", "hipotez-" + i);
      T(s, h, { x: 8.65, y: y + 0.12, w: 0.6, h: 0.35, fontSize: 16, bold: true, color: "FFFFFF" });
      T(s, v, { x: 10.9, y: y + 0.12, w: 1.65, h: 0.35, fontSize: 13, bold: true, color: col, align: "right" });
      T(s, t, { x: 8.65, y: y + 0.48, w: 3.9, h: 0.42, fontSize: 12, color: FOG, valign: "top" });
    });
    card(s, 0.8, 5.25, 11.9, 1.25, "1C2A3F", "mesaj");
    T(s, [
      { text: "Pratik sonuç: ", options: { bold: true, color: AMBER } },
      { text: "izleme sistemi \"veri değişti mi?\" diye değil, \"model zarar gördü mü?\" diye kalibre edilmeli. Kavram kaymasında ise girdi değişmediği için hiçbir etiketsiz sinyal işe yaramadı (AUROC 0,43–0,53).", options: { color: "FFFFFF" } },
    ], { x: 1.1, y: 5.38, w: 11.3, h: 1.0, fontSize: 15, valign: "middle" });
    s.addNotes(`[3:35–4:15 · Zehra]
Baştaki soruya dönelim: alarm çaldığında model gerçekten bozuldu mu? Çoğu zaman hayır. Performansın hiç bozulmadığı pencerelerin yüzde 58'inde en iyi birleşim yine kırmızı yaktı. ACS'de yıl ve eyalet değiştiğinde veri kayması sinyalleri güçlü alarm verdi, ama hiçbir pencerede AUC yüzde 5'ten fazla düşmedi; en büyük düşüş yüzde 3,9.
Yani kayma tespiti, zarar tespiti değildir. Hipotezlerimizden H1 ve H3 desteklenmedi, H2 kısmen desteklendi. Kavram kaymasında ise girdi dağılımı değişmediği için hiçbir etiketsiz sinyal şanstan iyi değildi.`);
  }

  // ========== 9. Tartışma ve sınırlılıklar ==========
  pres.addSection({ title: "Kapanış" });
  {
    const s = pres.addSlide({ masterName: "ACIK", sectionTitle: "Kapanış" });
    s.addText("Amaca ulaştık mı? Evet, ama sınırlarıyla", { placeholder: "title" });
    lights(s, 0);
    const ic = await Promise.all([fa.FaCheck, fa.FaExclamationTriangle, fa.FaArrowRight].map(c => icon(c, "FFFFFF")));
    const cols = [
      ["Başardıklarımız", GREEN, ["4 model, 3 görev, 3 tohum; literatürle uyumlu sıralama", "11 sinyali zarar odaklı, tek protokolde karşılaştırdık", "İki negatif sonuç: öğrenilmiş birleşim ve açıklama–bağımlılık genellenmedi"]],
      ["Sınırlılıklar", AMBER, ["TableShift resmi bölmeleri indirilemedi: 2. dış doğrulama yok", "UCI'de küçük havuz: %5 hedefe karşı %20,1 yanlış alarm", "Kavram kayması sentetik; eksik veri yalnız rastgele (MCAR)"]],
      ["Geliştirme", SLATE, ["Eşikleri ayrı bir dağıtım içi havuzda doğrulamak", "Resmi TableShift bölmeleriyle dış doğrulama", "Gerçek etiket geldikçe zarar odaklı eşik güncelleme"]],
    ];
    const w = 3.9, gap = 0.2;
    cols.forEach(([h, col, items], i) => {
      const x = 0.6 + i * (w + gap), y = 1.55;
      card(s, x, y, w, 3.55, MIST, "tartisma-kart-" + i);
      s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.6, h: 0.6, fill: { color: col }, line: { color: col }, objectName: "tartisma-ikon-zemin-" + i });
      s.addImage({ data: ic[i], x: x + 0.45, y: y + 0.45, w: 0.3, h: 0.3, altText: h });
      T(s, h, { x: x + 1.05, y: y + 0.38, w: w - 1.3, h: 0.45, fontSize: 19, bold: true, color: INK });
      T(s, items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })),
        { x: x + 0.3, y: y + 1.1, w: w - 0.55, h: 2.35, fontSize: 15, color: INK, paraSpaceAfter: 12, valign: "top" });
    });
    card(s, 0.6, 5.3, 12.1, 1.2, INK, "genel-degerlendirme");
    T(s, [
      { text: "En başarılı: ", options: { bold: true, color: AMBER } }, { text: "XGBoost (ACS); UCI'de RF ≈ XGB   ", options: { color: "FFFFFF" } },
      { text: "En başarısız: ", options: { bold: true, color: AMBER } }, { text: "1B CNN (UCI)   ", options: { color: "FFFFFF" } },
      { text: "İzlemede en iyi: ", options: { bold: true, color: AMBER } }, { text: "sabit birleşim ≈ BBSD (p_Holm = 1,00)", options: { color: "FFFFFF" } },
    ], { x: 0.9, y: 5.4, w: 11.5, h: 1.0, fontSize: 15, valign: "middle" });
    s.addNotes(`[4:15–4:45 · Zehra]
Amacımıza ulaştık: dört modeli üç görevde eğittik, sonuçlarımız literatürle aynı eğilimi gösteriyor ve 11 sinyali tek protokolde, kaymaya göre değil zarara göre karşılaştırdık.
Sınırlılıklarımız da var: TableShift'in resmi bölmelerini indiremediğimiz için ikinci dış doğrulamayı yapamadık. UCI'de havuz küçük olduğu için eşikler yüzde 5 yerine yüzde 20,1 yanlış alarm verdi. Kavram kayması sentetik, eksik veri yalnızca rastgele.
Geliştirme olarak eşiklerin ayrı bir havuzda doğrulanmasını ve resmi bölmelerle dış doğrulamayı öneriyoruz.`);
  }

  // ========== 10. Kaynaklar + teşekkür ==========
  {
    const s = pres.addSlide({ masterName: "KOYU", sectionTitle: "Kapanış" });
    T(s, "Teşekkürler · Sorular?", { x: 0.8, y: 0.6, w: 11, h: 0.9, fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: "FFFFFF" });
    T(s, "Kod: GitHub proje deposu (README'de çalıştırma adımları) · Makale: IEEE bildiri formatı", { x: 0.8, y: 1.5, w: 11.5, h: 0.4, fontSize: 14, color: AMBER });
    T(s, "KAYNAKLAR", { x: 0.8, y: 2.25, w: 4, h: 0.3, fontSize: 12, bold: true, color: FOG, charSpacing: 2 });
    const refs = [
      "F. Ding, M. Hardt, J. Miller, L. Schmidt, \"Retiring Adult: New datasets for fair machine learning,\" NeurIPS 34, 2021. doi:10.48550/arXiv.2108.04884",
      "J. Gardner, Z. Popovic, L. Schmidt, \"Benchmarking distribution shift in tabular data with TableShift,\" NeurIPS 36, 2023. doi:10.48550/arXiv.2312.07577",
      "O. G. Emi-Johnson, K. J. Nkrumah, \"Predicting 30-day hospital readmission in patients with diabetes using machine learning,\" Cureus 17(4), 2025. doi:10.7759/cureus.82437",
      "S. Rabanser, S. Günnemann, Z. C. Lipton, \"Failing loudly: An empirical study of methods for detecting dataset shift,\" NeurIPS 32, 2019. doi:10.48550/arXiv.1810.11953",
      "C. Mougan vd., \"Explanation shift: Detecting distribution shifts on tabular data via the explanation space,\" NeurIPS 2022 DistShift Workshop. doi:10.48550/arXiv.2210.12369",
      "S. Garg vd., \"Leveraging unlabeled data to predict out-of-distribution performance,\" ICLR 2022. doi:10.48550/arXiv.2201.04234",
      "J. Clore, K. Cios, J. DeShazo, B. Strack, \"Diabetes 130-US Hospitals for Years 1999–2008\" [Veri seti], UCI ML Repository, 2014. doi:10.24432/C5230J",
      "B. Strack vd., \"Impact of HbA1c measurement on hospital readmission rates,\" BioMed Research International, 2014. doi:10.1155/2014/781670",
    ];
    T(s, refs.map((r, i) => ({ text: `[${i + 1}] ` + r, options: { breakLine: i < refs.length - 1 } })),
      { x: 0.8, y: 2.6, w: 11.8, h: 4.0, fontSize: 12, color: "D7DEE8", paraSpaceAfter: 5, valign: "top" });
    s.addNotes(`[4:45–5:00 · Zehra]
Kullandığımız kaynaklar ekranda; tüm sayılar GitHub'daki kodla yeniden üretilebilir. Dinlediğiniz için teşekkür ederiz, sorularınızı bekliyoruz.`);
  }

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("yazıldı:", OUT);
})();
