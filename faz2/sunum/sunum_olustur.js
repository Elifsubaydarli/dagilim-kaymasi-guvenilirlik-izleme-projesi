const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const path = require("path");
let applyTheme = async () => {};
try { if (process.env.SKILL) ({ applyTheme } = require(process.env.SKILL + "/scripts/apply_theme.js")); } catch (e) { /* tema betiği yoksa pptxgenjs teması kullanılır */ }

const FIG = path.join(__dirname, "..", "outputs", "figures") + path.sep;
const OUT = process.argv[2] || "sunum.pptx";

const THEME = {
  name: "Guvenilirlik Izleme",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A2F", lt1: "FFFFFF", dk2: "0F3D3E", lt2: "EAF2F1",
    accent1: "0F3D3E", accent2: "F2A541", accent3: "C8553D", accent4: "3A8D5B",
    accent5: "5B7F8A", accent6: "9DB8B5", hlink: "1C6E8C", folHlink: "5B7F8A",
  },
};
const H = THEME.colors; // hex for hex-only options
const TEAL = H.dk2, AMBER = H.accent2, RED = H.accent3, GREEN = H.accent4, SLATE = H.accent5, MIST = H.lt2;

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Kayma Tespiti Zarar Tespiti Değildir";
  pres.author = "Elif Su Baydarlı, Zehra Akgül";
  const C = pres.SchemeColor;

  // ---------- layouts
  pres.defineSlideMaster({
    title: "KAPAK", background: { color: TEAL },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.7, w: 11.7, h: 1.9, fontSize: 40, bold: true, color: C.background1, valign: "bottom" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.8, w: 11.7, h: 2.6, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "ICERIK", background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text2, valign: "middle" }, text: "" } },
    ],
    slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 11, color: C.accent5 },
  });
  pres.defineSlideMaster({
    title: "KOYU", background: { color: TEAL },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.background1, valign: "middle" }, text: "" } },
    ],
    slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 11, color: C.background2 },
  });

  const content = (title, section) => {
    const s = pres.addSlide({ masterName: "ICERIK", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    return s;
  };
  const card = (s, x, y, w, h, fill = MIST) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12 });
  const txt = (s, t, o) => s.addText(t, { isTextBox: true, fontSize: 16, color: C.text1, valign: "top", margin: 0.05, ...o });
  const circleIcon = async (s, Comp, x, y, d = 0.75, bg = TEAL, fg = "FFFFFF") => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: bg }, line: { color: bg } });
    s.addImage({ data: await icon(Comp, fg), x: x + d * 0.22, y: y + d * 0.22, w: d * 0.56, h: d * 0.56 });
  };

  // ---------- 1. kapak
  pres.addSection({ title: "Giriş" });
  let s = pres.addSlide({ masterName: "KAPAK", sectionTitle: "Giriş" });
  s.addText("Kayma Tespiti Zarar Tespiti Değildir", { placeholder: "title" });
  s.addText([
    { text: "Tablosal veride güven, veri kayması ve açıklama sinyallerinin erken uyarı performansının karşılaştırmalı analizi", options: { breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 10 } },
    { text: "Elif Su Baydarlı (241230017) · Zehra Akgül (241230036)", options: { bold: true, breakLine: true } },
    { text: "Uygulamalı Yapay Zeka · Konya Teknik Üniversitesi · Dr. Öğr. Üyesi Hayri İncekara", options: { fontSize: 15 } },
  ], { placeholder: "body" });
  s.addImage({ data: await icon(fa.FaHeartbeat, AMBER), x: 0.8, y: 0.8, w: 0.8, h: 0.8 });
  s.addNotes("Konuşmacı: Elif Su. Projemizin adı 'Kayma Tespiti Zarar Tespiti Değildir'. Tablosal makine öğrenmesi modellerinde, veri dağılımı değiştiğinde performans düşüşünü etiket beklemeden ne kadar erken ve az yanlış alarmla yakalayabileceğimizi inceledik.");

  // ---------- 2. problem
  s = content("Sorun: modeller sessizce bozulur, etiketler geç gelir", "Giriş");
  const stats = [
    ["30 gün", "Yeniden yatışın gerçekleştiği ancak bu kadar sonra belli olur", FaRegClock()],
    ["%11,7", "Acil servis hastalarında pozitif oranı (kaynakta %7,9): dağılım değişti", null],
    ["−0,06", "Doğal kurum kaymasında XGBoost ROC-AUC düşüşü (UCI)", null],
  ];
  function FaRegClock() { return null; }
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.8, 2.6);
    txt(s, stats[i][0], { x: x + 0.3, y: 1.8, w: 3.2, h: 1.1, fontSize: 48, bold: true, color: C.accent3, fontFace: "Cambria" });
    txt(s, stats[i][1], { x: x + 0.3, y: 2.95, w: 3.2, h: 1.1, fontSize: 15 });
  }
  await circleIcon(s, fa.FaQuestion, 0.6, 4.75, 0.8, AMBER);
  txt(s, [
    { text: "Araştırma sorusu: ", options: { bold: true } },
    { text: "Farklı kayma mekanizmalarında hangi etiketsiz sinyal performans bozulmasını en erken ve en az yanlış alarmla yakalar; sinyaller kayma türüne göre nasıl birleştirilmelidir?" },
  ], { x: 1.65, y: 4.65, w: 11, h: 1.1, fontSize: 18, valign: "middle" });
  txt(s, "Boşluk: çalışmaların çoğu görüntü/metin verisinde ve kaymanın varlığını soruyor; uygulayıcı için asıl soru kaymanın modeli bozup bozmadığı.", { x: 1.65, y: 5.85, w: 11, h: 0.8, fontSize: 15, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Elif Su. Dağıtımdaki bir modelin doğruluğunu ölçmek için gerçek etiketler gerekir; ama sağlıkta yeniden yatış 30 gün sonra, kredide yıllar sonra belli olur. Bu yüzden etiketsiz sinyallerle izleme yapılır. Literatürde bunlar ayrı ayrı çalışılmış ama tablosal veride, birden çok kayma türü altında ve 'zarar' odaklı karşılaştırılmamış.");

  // ---------- 3. hipotezler
  s = content("Önceden belirlenen üç hipotez", "Giriş");
  const hyps = [
    ["H1", "Gürültü ve eksik veride güven/kalibrasyon sinyalleri, veri kayması sinyallerinden önce uyarır.", fa.FaTachometerAlt],
    ["H2", "Kavram ve kısayol kaymasında veri kayması sinyalleri başarısız olur; açıklama–bağımlılık uyuşmazlığı daha bilgilidir.", fa.FaSearch],
    ["H3", "Kayma türüne duyarlı birleşim, en iyi tek sinyali anlamlı biçimde geçer.", fa.FaLayerGroup],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.55 + i * 1.7;
    card(s, 0.6, y, 12.1, 1.45);
    await circleIcon(s, hyps[i][2], 0.9, y + 0.33, 0.8);
    txt(s, hyps[i][0], { x: 2.0, y: y + 0.3, w: 1.0, h: 0.85, fontSize: 30, bold: true, color: C.text2, fontFace: "Cambria", valign: "middle" });
    txt(s, hyps[i][1], { x: 3.0, y: y + 0.25, w: 9.4, h: 0.95, fontSize: 18, valign: "middle" });
  }
  s.addNotes("Konuşmacı: Zehra. Hipotezleri deneyleri yapmadan önce, proje önerisinde yazdık. Sonuçları bunlara göre dürüstçe değerlendirdik; ikisi desteklenmedi, biri kısmen desteklendi. Bu negatif sonuçlar da çalışmanın katkısı.");

  // ---------- 4. veri
  pres.addSection({ title: "Veri ve yöntem" });
  s = content("İki kaynak, üç tablosal görev", "Veri ve yöntem");
  const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: TEAL } } });
  s.addTable([
    [hdr("Görev"), hdr("Kaynak"), hdr("Hedef"), hdr("Eğitim"), hdr("Pozitif"), hdr("Doğal kayma bağlamı")],
    ["ACSIncome", "ACS PUMS (Folktables)", "Gelir > 50.000 $", "147.152", "%35,5", "2018 CA (zamansal), 2014/2018 MI (coğrafi)"],
    ["ACSEmployment", "ACS PUMS (Folktables)", "Çalışıyor mu?", "298.042", "%43,1", "2018 CA (zamansal), 2014/2018 MI (coğrafi)"],
    ["UCI Readmission", "Diabetes 130-US Hospitals", "30 günde yeniden yatış", "27.281", "%7,9", "Acil servis yatışları (56.632 kayıt, %11,7)"],
  ], { x: 0.6, y: 1.5, w: 12.1, colW: [1.9, 2.3, 2.1, 1.2, 1.1, 3.5], fontSize: 14, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, rowH: 0.55, valign: "middle" });
  const pre = [
    [fa.FaUserShield, "Faz 1 bölmesi", "%80 eğitim / %20 iç doğrulama (UCI hasta bazlı); aynı hasta iki bölmede yok"],
    [fa.FaFilter, "Ön işleme", "Medyan + ölçekleme, kategorik 'Eksik' + one-hot; yalnızca eğitimde fit"],
    [fa.FaCut, "Dört havuz", "Faz 1 doğrulaması üçe: tune / calib / test; ayar, eşik ve test ayrı veride"],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    await circleIcon(s, pre[i][0], x, 4.35, 0.7);
    txt(s, pre[i][1], { x: x + 0.85, y: 4.3, w: 3.0, h: 0.45, bold: true, fontSize: 17, color: C.text2 });
    txt(s, pre[i][2], { x: x + 0.85, y: 4.75, w: 3.0, h: 1.2, fontSize: 14 });
  }
  txt(s, "Veriler gerçek ve halka açık: ACS PUMS (ABD Nüfus Bürosu, 2014/2018 CA–MI), UCI ML Repository doi:10.24432/C5230J", { x: 0.6, y: 6.3, w: 11.5, h: 0.45, fontSize: 12, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Zehra. İki gerçek veri kaynağından üç görev kullandık. ACS görevlerinde 2014 Kaliforniya ile eğitip 2018 ve Michigan'da test ederek doğal zamansal ve coğrafi kaymayı gözledik. UCI'de TableShift'in tanımına uygun olarak acil servisten gelen hastaları alan dışı bağlam yaptık. Bölme hasta kimliğine göre; ön işleme yalnızca eğitimde öğrenildi.");

  // ---------- 5. akış
  s = content("Deney akışı", "Veri ve yöntem");
  const steps = [
    [fa.FaDatabase, "Veri ve bölme", "3 görev, 4 havuz"],
    [fa.FaCogs, "Model eğitimi", "LR, RF, XGB, 1B CNN · 3 tohum"],
    [fa.FaRandom, "Kontrollü kayma", "6 tür × 6 şiddet + doğal"],
    [fa.FaWaveSquare, "11 etiketsiz sinyal", "1.500 satırlık pencere (UCI 750)"],
    [fa.FaBell, "Eşik ve alarm", "%5 yanlış alarm (ID)"],
    [fa.FaBalanceScale, "Değerlendirme", "Bozulma AUROC, öncelik, LOSO/LODO, Wilcoxon"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + i * 2.05;
    card(s, x, 1.7, 1.85, 3.0);
    await circleIcon(s, steps[i][0], x + 0.52, 1.95, 0.8, i === 4 ? AMBER : TEAL);
    txt(s, `${i + 1}. ${steps[i][1]}`, { x: x + 0.1, y: 2.95, w: 1.65, h: 0.75, fontSize: 15, bold: true, color: C.text2, align: "center" });
    txt(s, steps[i][2], { x: x + 0.1, y: 3.7, w: 1.65, h: 0.9, fontSize: 13, align: "center" });
    if (i < 5) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 1.86, y: 3.05, w: 0.18, h: 0.3, fill: { color: SLATE }, line: { color: SLATE } });
  }
  const nums = [["54", "izleme kurulumu"], ["16.200", "izleme penceresi"], ["11 + 4", "sinyal + birleşim"], ["2.000", "bootstrap örneği (GA)"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08;
    txt(s, nums[i][0], { x, y: 5.1, w: 2.9, h: 0.8, fontSize: 36, bold: true, color: C.accent3, fontFace: "Cambria" });
    txt(s, nums[i][1], { x, y: 5.9, w: 2.9, h: 0.5, fontSize: 14, color: C.accent5 });
  }
  s.addNotes("Konuşmacı: Zehra. Her (görev, model, tohum) kurulumu için referans pencere seçtik, dağıtım içi pencerelerle eşikleri belirledik, sonra her kayma türü ve şiddeti için 10'ar pencere ürettik. Bir pencerede AUC, dağıtım içi AUC'nin %95'inin altına düşerse 'bozulma' saydık. Sinyalin iyi olması = bozulan pencereleri bozulmayanlardan ayırması.");

  // ---------- 5a. iş akışı (kılavuz: pipeline, sızıntı önlemi)
  s = content("Genel iş akışı ve veri sızıntısının önlenmesi", "Veri ve yöntem");
  s.addImage({ path: FIG + "sekil_is_akisi.png", x: 0.6, y: 1.3, w: 12.1, h: 5.38 });
  s.addNotes("Konuşmacı: Zehra. Ham veriden değerlendirmeye kadar tüm adımlar. Bölmeler Faz 1 ile aynı: ACS'de 2014 CA %80/%20, UCI'de hasta bazlı %80/%20. Ön işleme (medyan, ölçekleme, one-hot) yalnızca eğitim kümesinde öğrenildi, diğer kümelere yalnızca uygulandı. Hiperparametreler tune, izleme eşikleri calib kümesinde belirlendi; test ve kayma kümeleri hiçbir ayarda kullanılmadı.");

  // ---------- 5b. mimariler (kılavuz: kendi blok diyagramlarımız)
  s = content("Model mimarileri: giriş, bileşenler ve çıkış", "Veri ve yöntem");
  s.addImage({ path: FIG + "sekil_mimariler.png", x: 0.6, y: 1.3, w: 6.55, h: 5.4 });
  card(s, 7.5, 1.4, 5.2, 5.2);
  txt(s, [
    { text: "Ortak giriş / çıkış", options: { bold: true, fontSize: 17, color: TEAL, breakLine: true } },
    { text: "Giriş: one-hot + ölçekli özellik vektörü; d = 754 (ACSIncome), 98 (ACSEmployment), 2.011 (UCI)", options: { bullet: true, breakLine: true } },
    { text: "Çıkış: tek değer, P(y = 1); sigmoid (LR, XGB, CNN) veya ağaç oy ortalaması (RF)", options: { bullet: true, breakLine: true } },
    { text: "1B CNN parametreleri", options: { bold: true, fontSize: 17, color: TEAL, breakLine: true } },
    { text: "Giriş 1 × d; 2 evrişim katmanı (16 ve 32 filtre, çekirdek 5, ReLU)", options: { bullet: true, breakLine: true } },
    { text: "MaxPool(4) ve AdaptiveMaxPool(16) → 512 boyut", options: { bullet: true, breakLine: true } },
    { text: "FC 64 (ReLU, Dropout 0,2) → FC 1 (sigmoid)", options: { bullet: true, breakLine: true } },
    { text: "Neden uygun değil: evrişim komşu sütunlar arasında ilişki varsayar; tablosal sütun sırasının anlamı yok", options: { bullet: true } },
  ], { x: 7.7, y: 1.55, w: 4.85, h: 5.0, fontSize: 13, paraSpaceAfter: 5 });
  s.addNotes("Konuşmacı: Elif Su. Dört modelin blok diyagramlarını kendimiz hazırladık. LR doğrusal bileşimin sigmoidini, RF 200 ağacın yaprak oranlarının ortalamasını, XGBoost ardışık ağaçların toplam skorunun sigmoidini verir. 1B CNN özellik vektörünü tek kanallı bir dizi gibi işler; tablosal veride sütun komşuluğu anlamsız olduğu için bilerek uygun olmayan kontrol modeli olarak seçildi.");

  // ---------- 5c. deney düzeneği (kılavuz: ortam, donanım, parametre tablosu)
  s = content("Deney düzeneği: ortam, donanım ve eğitim parametreleri", "Veri ve yöntem");
  s.addTable([
    [hdr("Bileşen"), hdr("Değer")],
    ["İşletim sistemi / Python", "Windows 11 · Python 3.12.7"],
    ["Kütüphaneler", "scikit-learn 1.9.1 · XGBoost 3.4.1 · PyTorch 2.15.0 · pandas 2.3.3 · NumPy 2.5.3 · SHAP 0.54.1 · Folktables 0.0.12"],
    ["CPU / RAM", "Intel Core i5-12450H (8 çekirdek / 12 iş parçacığı) · 15,7 GB"],
    ["GPU", "NVIDIA RTX 3050 Laptop (kullanılmadı; tüm eğitim CPU'da)"],
    ["Tohum / tekrar", "0, 1, 2 (3 tekrar); eğitim en çok 100.000 satır"],
  ], { x: 0.6, y: 1.4, w: 5.9, colW: [1.9, 4.0], fontSize: 12, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, valign: "middle" });
  s.addTable([
    [hdr("Model"), hdr("Kayıp / optimizasyon"), hdr("Ayar")],
    ["LR", "L2 cezalı log-loss · lbfgs", "C ∈ {0,01; 0,1; 1; 10}"],
    ["RF", "Gini · 200 ağaç, √d özellik", "derinlik {12, 24} × yaprak {5, 20}"],
    ["XGB", "binary:logistic log-loss · hist", "derinlik {4, 6, 8}; lr {0,05; 0,1} (ACS 0,1); erken durdurma 50 tur"],
    ["1B CNN", "BCEWithLogits · Adam", "lr {10⁻³, 3·10⁻⁴}; batch 512; ≤ 20 epoch; erken durdurma sabır 3"],
  ], { x: 6.8, y: 1.4, w: 5.9, colW: [0.9, 2.2, 2.8], fontSize: 12, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, valign: "middle" });
  txt(s, [
    { text: "Seçim ölçütü: ", options: { bold: true } }, { text: "tune kümesinde ROC-AUC (tohum 0'da ızgara araması, diğer tohumlar aynı ayarla). ", options: {} },
    { text: "Kayıp gerekçesi: ", options: { bold: true } }, { text: "ikili sınıflandırmada log-loss olasılık çıktısını doğrudan optimize eder; izleme sinyalleri ve ECE olasılıklara dayanır. ", options: {} },
    { text: "Eşik: ", options: { bold: true } }, { text: "tune kümesinde F1'i en büyükleyen değer." },
  ], { x: 0.6, y: 5.3, w: 12.1, h: 1.3, fontSize: 13 });
  s.addNotes("Konuşmacı: Zehra. Tüm deneyler bu dizüstü bilgisayarda CPU ile yapıldı. Her model üç farklı tohumla eğitildi; hiperparametreler tune kümesinde ROC-AUC'ye göre seçildi. Kayıp fonksiyonu olarak tüm modellerde ikili log-loss ailesini kullandık, çünkü izleme ve kalibrasyon olasılık çıktısına dayanıyor.");

  // ---------- 5d. metrikler (kılavuz: Faz 1'de belirlenen metrikler)
  s = content("Değerlendirme metrikleri (Faz 1'de belirlendi)", "Veri ve yöntem");
  s.addTable([
    [hdr("Metrik"), hdr("Neyi ölçer"), hdr("İyi yön"), hdr("Neden seçildi")],
    ["Accuracy", "Doğru tahmin oranı (eşik 0,5)", "Yüksek", "Genel başarı; UCI'de dengesizlik nedeniyle tek başına yorumlanmadı"],
    ["Precision", "Pozitif dediklerimizin ne kadarı gerçekten pozitif", "Yüksek", "Yanlış alarm maliyeti"],
    ["Recall", "Gerçek pozitiflerin ne kadarını yakaladık", "Yüksek", "Kaçırılan yeniden yatış maliyeti"],
    ["F1", "Precision ve Recall'un harmonik ortalaması", "Yüksek", "Dengesiz sınıfta tek özet"],
    ["ROC-AUC", "Eşikten bağımsız sıralama başarısı", "Yüksek", "Ana metrik; bozulma tanımı da buna dayanır"],
    ["PR-AUC", "Pozitif sınıfa odaklı ortalama kesinlik", "Yüksek", "UCI'de pozitif oranı %7,9"],
    ["Brier", "Olasılıkların karesel hatası", "Düşük", "Olasılık kalitesi"],
    ["ECE", "Tahmin edilen ve gerçek olasılık farkı", "Düşük", "Kalibrasyon; kayma altında güvenilirlik"],
  ], { x: 0.6, y: 1.4, w: 12.1, colW: [1.5, 4.3, 1.2, 5.1], fontSize: 13, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, valign: "middle" });
  txt(s, "Tüm metrikler dağıtım içi test kümesinde ve doğal kayma kümelerinde ölçüldü; eşik ve hiperparametreler test kümesi görülmeden belirlendi. İzleme için ayrıca bozulma AUROC'si, uyarı önceliği ve yanlış alarm oranı kullanıldı.", { x: 0.6, y: 6.15, w: 12.1, h: 0.7, fontSize: 13, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Elif Su. Faz 1 raporunda belirlediğimiz metriklerin hepsini raporladık. UCI'de pozitif oran düşük olduğu için doğruluk yanıltıcı; bu yüzden ROC-AUC ana metrik, F1 ve PR-AUC destekleyici. Brier ve ECE olasılıkların güvenilirliğini ölçüyor.");

  // ---------- 6. modeller
  pres.addSection({ title: "Bulgular" });
  s = content("Dört model: kayıp fonksiyonları ve parametreler", "Veri ve yöntem");
  const mods = [
    ["Lojistik Regresyon", "L2 cezalı log-loss (lbfgs)", "C ∈ {0,01; 0,1; 1; 10}", "Doğrusal taban çizgisi", fa.FaChartLine],
    ["Random Forest", "Gini safsızlığı", "200 ağaç; derinlik {12, 24} × yaprak {5, 20}", "Uygun: ağaç topluluğu", fa.FaTree],
    ["XGBoost", "binary:logistic log-loss, erken durdurma 50", "derinlik {4, 6, 8} × öğrenme oranı {0,05; 0,1}", "Uygun: gradyan artırma", fa.FaRocket],
    ["1B CNN", "BCEWithLogits, Adam, batch 512", "Conv1d 16→32, lr {10⁻³, 3·10⁻⁴}, sabır 3", "Uygun olmayan kontrol: sütun sırasının anlamı yok", fa.FaProjectDiagram],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.5 + Math.floor(i / 2) * 2.65;
    card(s, x, y, 5.95, 2.4, i === 3 ? "FBEFE0" : MIST);
    await circleIcon(s, mods[i][4], x + 0.3, y + 0.3, 0.75, i === 3 ? AMBER : TEAL);
    txt(s, mods[i][0], { x: x + 1.25, y: y + 0.3, w: 4.5, h: 0.5, fontSize: 20, bold: true, color: C.text2 });
    txt(s, [
      { text: "Kayıp: ", options: { bold: true } }, { text: mods[i][1], options: { breakLine: true } },
      { text: "Izgara: ", options: { bold: true } }, { text: mods[i][2], options: { breakLine: true } },
      { text: mods[i][3], options: { italic: true, color: SLATE } },
    ], { x: x + 1.25, y: y + 0.85, w: 4.5, h: 1.45, fontSize: 14, paraSpaceAfter: 3 });
  }
  txt(s, "Seçim ölçütü: tune ROC-AUC (tohum 0); diğer tohumlar aynı ayarla. Eğitim en fazla 100.000 satır.", { x: 0.6, y: 6.85, w: 11, h: 0.4, fontSize: 12, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Elif Su. Tebligattaki 'uygun olan ve olmayan en az 3 model' şartı için üç uygun model ve bilerek uygun olmayan bir 1B CNN seçtik. Hiperparametreler tune kümesinde ızgara aramasıyla seçildi; kayıp fonksiyonları kartlarda.");

  // ---------- 7. model sonuçları
  s = content("ACS'de XGBoost, UCI'de RF en iyi; CNN UCI'de geride", "Bulgular");
  s.addChart(pres.charts.BAR, [
    { name: "LR", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.900, 0.863, 0.713] },
    { name: "RF", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.889, 0.891, 0.732] },
    { name: "XGB", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.911, 0.894, 0.723] },
    { name: "CNN", labels: ["ACSIncome", "ACSEmployment", "UCI Readmission"], values: [0.900, 0.892, 0.671] },
  ], {
    x: 0.6, y: 1.4, w: 7.6, h: 5.3, barDir: "col", barGrouping: "clustered",
    chartColors: [H.accent6, H.accent5, H.dk2, H.accent2],
    valAxisMinVal: 0.5, valAxisMaxVal: 1.0, valAxisLabelFormatCode: "0.00",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelColor: H.dk1,
    showLegend: true, legendPos: "b", legendFontFace: "+mn-lt", legendFontSize: 12,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
    catAxisLabelColor: H.dk1, valAxisLabelColor: H.accent5, valGridLine: { color: "DDE5E4", size: 0.5 }, catGridLine: { style: "none" },
    showTitle: true, title: "Dağıtım içi test ROC-AUC (3 tohum ortalaması)", titleFontFace: "+mn-lt", titleFontSize: 14, titleColor: H.dk1,
  });
  card(s, 8.5, 1.5, 4.2, 5.1);
  txt(s, [
    { text: "Öne çıkanlar", options: { bold: true, fontSize: 18, color: TEAL, breakLine: true } },
    { text: "Tohumlar arası standart sapma ≤ 0,006 AUC", options: { bullet: true, breakLine: true } },
    { text: "1B CNN, UCI'de 0,671 (RF 0,732): küçük, yüksek boyutlu veride ağaçlar üstün", options: { bullet: true, breakLine: true } },
    { text: "RF en kötü kalibre model (ACSIncome ECE 0,094; XGB 0,006)", options: { bullet: true, breakLine: true } },
    { text: "Doğal kaymada UCI XGB AUC 0,723 → 0,663; ACS'de düşüş ≤ 0,03", options: { bullet: true } },
  ], { x: 8.75, y: 1.7, w: 3.75, h: 4.7, fontSize: 15, paraSpaceAfter: 8 });
  s.addNotes("Konuşmacı: Elif Su. Ana metrik ROC-AUC; Accuracy, F1, PR-AUC, Brier ve ECE de makaledeki Tablo 4'te. ACS görevlerinde XGBoost, Faz 1 bölmesiyle eğitilen UCI'de Random Forest birinci; farklar küçük. Uygun olmayan CNN, ACS'de yakın kaldı ama küçük ve yüksek boyutlu UCI'de belirgin biçimde geride.");

  // ---------- 7a. ort ± std tablosu (kılavuz: tüm modeller ortak metrikler)
  s = content("Test sonuçları: tüm modeller, ortak metrikler (3 tohum ort. ± std)", "Bulgular");
  {
    const rowsMS = [
      ["ACSIncome", "LR", "0,828 ± 0,001", "0,761 ± 0,001", "0,900 ± 0,000", "0,820 ± 0,001", "0,122", "0,009"],
      ["", "RF", "0,812 ± 0,001", "0,748 ± 0,002", "0,889 ± 0,001", "0,811 ± 0,001", "0,140", "0,094"],
      ["", "XGB", "0,838 ± 0,002", "0,773 ± 0,002", "0,911 ± 0,000", "0,845 ± 0,001", "0,115", "0,006"],
      ["", "CNN", "0,825 ± 0,000", "0,759 ± 0,003", "0,900 ± 0,001", "0,829 ± 0,001", "0,122", "0,009"],
      ["ACSEmployment", "LR", "0,779 ± 0,000", "0,776 ± 0,001", "0,863 ± 0,000", "0,784 ± 0,000", "0,146", "0,010"],
      ["", "RF", "0,808 ± 0,001", "0,796 ± 0,001", "0,891 ± 0,000", "0,831 ± 0,000", "0,132", "0,026"],
      ["", "XGB", "0,811 ± 0,001", "0,798 ± 0,000", "0,894 ± 0,000", "0,837 ± 0,000", "0,129", "0,007"],
      ["", "CNN", "0,808 ± 0,001", "0,796 ± 0,001", "0,892 ± 0,000", "0,834 ± 0,000", "0,131", "0,008"],
      ["UCI Readmission", "LR", "0,918 ± 0,000", "0,272 ± 0,000", "0,713 ± 0,000", "0,239 ± 0,000", "0,071", "0,006"],
      ["", "RF", "0,916 ± 0,000", "0,305 ± 0,008", "0,732 ± 0,001", "0,238 ± 0,002", "0,074", "0,032"],
      ["", "XGB", "0,917 ± 0,000", "0,309 ± 0,008", "0,723 ± 0,002", "0,269 ± 0,011", "0,070", "0,012"],
      ["", "CNN", "0,916 ± 0,000", "0,226 ± 0,007", "0,671 ± 0,006", "0,216 ± 0,004", "0,072", "0,007"],
    ];
    s.addTable([[hdr("Görev"), hdr("Model"), hdr("Accuracy"), hdr("F1"), hdr("ROC-AUC"), hdr("PR-AUC"), hdr("Brier"), hdr("ECE")], ...rowsMS],
      { x: 0.6, y: 1.35, w: 12.1, colW: [1.9, 0.9, 1.75, 1.75, 1.75, 1.75, 1.15, 1.15], fontSize: 11.5, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, rowH: 0.36, valign: "middle" });
  }
  txt(s, "Precision ve Recall dahil tam tablo: outputs/tables/tablo_model_test_ort_std.md. Brier ve ECE sütunlarında std ≤ 0,005.", { x: 0.6, y: 6.55, w: 12.1, h: 0.4, fontSize: 12, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Elif Su. Tüm modellerin test sonuçları aynı metriklerle. UCI'de doğruluk %92 civarında ama bu, her şeye 'hayır' diyen modelin de alacağı değere yakın; F1 ve PR-AUC asıl farkı gösteriyor. RF ACS'de en kötü kalibre model.");

  // ---------- 7b. öğrenme eğrileri ve karmaşıklık matrisleri
  s = content("CNN öğrenme eğrileri ve karmaşıklık matrisleri", "Bulgular");
  s.addImage({ path: FIG + "sekil_cnn_ogrenme_egrileri.png", x: 0.6, y: 1.3, w: 6.2, h: 1.74 });
  txt(s, "Eğitim (düz) ve doğrulama (kesikli) BCE kaybı; erken durdurma doğrulama kaybına göre.", { x: 0.6, y: 3.1, w: 6.2, h: 0.5, fontSize: 12, color: C.accent5, italic: true });
  s.addImage({ path: FIG + "sekil_karmasiklik_matrisleri.png", x: 7.0, y: 1.3, w: 5.7, h: 4.03 });
  txt(s, "Test kümesi, tohum 0; eşik tune kümesinde F1'e göre.", { x: 7.0, y: 5.4, w: 5.7, h: 0.4, fontSize: 12, color: C.accent5, italic: true });
  card(s, 0.6, 3.8, 6.2, 2.8);
  txt(s, [
    { text: "Ne görüyoruz?", options: { bold: true, fontSize: 17, color: TEAL, breakLine: true } },
    { text: "UCI'de CNN doğrulama kaybı 13–17. epoch'ta düşmeyi bırakıyor ve erken durdurma devreye giriyor; kayıp düşük olsa da ayrım gücü zayıf (AUC 0,671)", options: { bullet: true, breakLine: true } },
    { text: "UCI test kümesinde 191 pozitif: XGB 93'ünü yakaladı, 332 yanlış alarm verdi", options: { bullet: true, breakLine: true } },
    { text: "ACS'de hataların çoğu yanlış pozitif; düşük eşik (0,36–0,43) bilinçli olarak Recall'u artırıyor", options: { bullet: true } },
  ], { x: 0.8, y: 3.95, w: 5.8, h: 2.6, fontSize: 13, paraSpaceAfter: 5 });
  s.addNotes("Konuşmacı: Zehra. Sol üstte CNN'in eğitim ve doğrulama kayıpları. Sağda dört modelin test kümesindeki karmaşıklık matrisleri. Eşiği F1'e göre seçtiğimiz için modeller pozitif sınıfı daha çok yakalamak üzere ayarlı; bunun bedeli yanlış pozitifler.");

  // ---------- 7c. başarılı / başarısız örnekler
  s = content("Başarılı ve başarısız tahmin örnekleri (XGBoost, test)", "Bulgular");
  s.addTable([
    [hdr("UCI Readmission"), hdr("Gerçek"), hdr("p"), hdr("Yaş"), hdr("Önceki yatış"), hdr("Taburcu şekli"), hdr("İlaç sayısı")],
    ["Doğru pozitif", "1", "0,589", "60–70", "4", "1 (eve)", "11"],
    ["Doğru negatif", "0", "0,008", "80–90", "0", "11 (vefat)", "17"],
    ["Yanlış pozitif", "0", "0,541", "50–60", "1", "2 (başka hastane)", "12"],
    ["Yanlış negatif", "1", "0,034", "70–80", "0", "1 (eve)", "14"],
  ], { x: 0.6, y: 1.4, w: 12.1, colW: [2.2, 1.1, 1.1, 1.4, 1.9, 2.6, 1.8], fontSize: 13, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, valign: "middle" });
  s.addTable([
    [hdr("ACSIncome"), hdr("Gerçek"), hdr("p"), hdr("Yaş"), hdr("Haftalık saat"), hdr("Eğitim (SCHL)"), hdr("Meslek (OCCP)")],
    ["Doğru pozitif", "1", "0,992", "57", "50", "22 (yüksek lisans)", "300"],
    ["Doğru negatif", "0", "0,000", "18", "20", "14", "4220"],
    ["Yanlış pozitif", "0", "0,976", "52", "80", "22 (yüksek lisans)", "3850"],
    ["Yanlış negatif", "1", "0,001", "18", "32", "16 (lise)", "4020"],
  ], { x: 0.6, y: 3.85, w: 12.1, colW: [2.2, 1.1, 1.1, 1.4, 1.9, 2.6, 1.8], fontSize: 13, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, valign: "middle" });
  txt(s, "Her satır, modelin en emin olduğu örnek (p = pozitif sınıf olasılığı). Başarısız örnekler, modelin önceki yatış ve eğitim/çalışma saati gibi güçlü sinyallere dayandığını, bu sinyaller yanıltıcı olduğunda emin biçimde yanıldığını gösteriyor.", { x: 0.6, y: 6.25, w: 12.1, h: 0.7, fontSize: 12.5, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Elif Su. Doğru negatif örnekte taburcu şekli 'vefat'; model bu hastanın yeniden yatmayacağını doğru biçimde neredeyse kesin buluyor. Yanlış negatifte önceki yatışı olmayan bir hasta 30 gün içinde yeniden yatmış; model bunu göremiyor. ACSIncome'da 18 yaşında bir kişinin 50.000 $ üzeri gelir elde etmesi modele göre neredeyse imkânsız görünüyor.");

  // ---------- 8. literatür
  s = content("Literatürle karşılaştırma: ağaç modelleri önde, uyumlu değerler", "Bulgular");
  s.addTable([
    [hdr("Çalışma"), hdr("Bildirilen"), hdr("Bu çalışma"), hdr("Durum")],
    ["Ding ve ark. 2021 · ACSIncome", "LR %77,1 · GBM %79,7 (ABD geneli); eyalet bazlı GBM ≈ %82,8", "CA 2014: LR %82,8 · XGB %83,8", "Başarılı"],
    ["Ding ve ark. 2021 · ACSEmployment", "LR %74,3 · GBM %78,5", "LR %77,9 · XGB %81,1", "Başarılı"],
    ["Emi-Johnson ve Nkrumah 2025 · UCI", "AUC: XGB 0,667 > LR 0,642 > RF 0,630 > DNN 0,579", "RF 0,732 > XGB 0,723 > LR 0,713 > CNN 0,671", "Kısmen"],
    ["Alloghani ve ark. 2019 · UCI", "NB 0,640 · RF 0,602 (AUC)", "RF 0,732 · XGB 0,723", "Farklı hedef"],
    ["Shang 2021 · Liu 2024 · UCI", "RF ve XGBoost en iyi", "RF > XGB > LR > CNN", "Başarılı"],
    ["Gardner ve ark. 2023 · TableShift", "Yatış kaynağı kayması ≈ −5,9 puan doğruluk", "−3,4 puan doğruluk (XGB)", "Kısmen"],
  ], { x: 0.6, y: 1.45, w: 12.1, colW: [3.3, 3.9, 3.4, 1.5], fontSize: 13, color: C.text1, border: { type: "solid", color: "C9D6D4", pt: 0.75 }, rowH: 0.62, valign: "middle" });
  txt(s, "Protokoller (eyalet, yıl, filtre, bölme) farklı olduğu için karşılaştırma sıralama ve eğilim düzeyindedir.", { x: 0.6, y: 6.2, w: 11.5, h: 0.5, fontSize: 13, color: C.accent5, italic: true });
  s.addNotes("Konuşmacı: Zehra. Literatürdeki gibi ağaç tabanlı modeller (RF, XGBoost) önde, sinir ağı geride. UCI'de Emi-Johnson XGBoost'u birinci bulmuş; bizde RF ile XGBoost arasındaki fark 0,009 AUC. ACS'de değerlerimiz ABD genelinden yüksek, çünkü tek eyalette eğittik; Ding ve ark. da eyalet bazlı modellerin daha yüksek doğruluk verdiğini raporluyor. UCI'de Emi-Johnson'dan yaklaşık 0,06 yüksek AUC elde ettik.");

  // ---------- 8b. literatür yöntemleri
  s = content("Literatürdeki model tercihlerini de sınadık", "Bulgular");
  const lit = [
    [fa.FaBalanceScale, "SMOTE ve sınıf ağırlıklandırma", "Cui 2018, Liu 2024", "AUC artmadı (XGB 0,721 → 0,713 / 0,686); sınıf ağırlıklandırmada ECE 0,01 → 0,26–0,35. Eşik ayarı yeterli.", RED],
    [fa.FaSlidersH, "Platt ve izotonik kalibrasyon", "Guo 2017", "RF ECE 0,094 → 0,009 (ACSIncome); ama doğal kaymada ECE düşmedi (XGB 0,063).", AMBER],
    [fa.FaLightbulb, "SHAP özellik önemi", "Emi-Johnson 2025, Alloghani 2019", "En önemli: taburcu şekli (%23) ve önceki yatış sayısı (%22); literatürle örtüşüyor.", GREEN],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.45 + i * 1.75;
    card(s, 0.6, y, 7.3, 1.55);
    await circleIcon(s, lit[i][0], 0.85, y + 0.38, 0.8, lit[i][4]);
    txt(s, lit[i][1], { x: 1.9, y: y + 0.12, w: 5.8, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
    txt(s, lit[i][2], { x: 1.9, y: y + 0.52, w: 5.8, h: 0.35, fontSize: 12, italic: true, color: C.accent5 });
    txt(s, lit[i][3], { x: 1.9, y: y + 0.85, w: 5.8, h: 0.65, fontSize: 14 });
  }
  s.addImage({ path: FIG + "sekil_literatur_shap.png", x: 8.2, y: 1.6, w: 4.6, h: 2.76 });
  txt(s, "UCI XGBoost: ortalama mutlak SHAP payı", { x: 8.2, y: 4.45, w: 4.6, h: 0.4, fontSize: 12, color: C.accent5, italic: true });
  card(s, 8.2, 5.0, 4.6, 1.5, "FBEFE0");
  txt(s, "Sonuç: ana deneydeki tercihler (dengesizlik önlemi yok, eşik tune kümesinde) korundu; kalibrasyon izleme sinyali olarak kullanılamaz.", { x: 8.4, y: 5.1, w: 4.2, h: 1.3, fontSize: 14, valign: "middle" });
  s.addNotes("Konuşmacı: Zehra. Faz 1'de incelediğimiz çalışmaların yöntem tercihlerini kendi modellerimizde denedik. SMOTE ve sınıf ağırlıklandırma ayrım gücünü artırmadı, olasılıkları bozdu. Kalibrasyon dağıtım içinde işe yaradı ama kayma altında yaramadı; bu, kalibrasyonu neden izleme sinyali olarak değil referans olarak kullandığımızı da açıklıyor. SHAP ile modelin en çok taburcu şekline ve önceki yatış sayısına dayandığını gördük; bu literatürle örtüşüyor ve veri sızıntısı olmadığını destekliyor.");

  // ---------- 9. kaymalar
  s = content("Kontrollü kaymalar: hangileri modeli gerçekten bozuyor?", "Bulgular");
  s.addImage({ path: FIG + "sekil_bozulma_egrileri.png", x: 0.6, y: 1.35, w: 8.3, h: 4.0 });
  const kinds = [["Kovaryat", "w ∝ exp(λ·z̄) yeniden örnekleme"], ["Eksik veri", "MCAR, %5–40 hücre"], ["Gürültü", "σ = 0,1–1 × std"], ["Kavram", "Alt uzayda etiket çevirme"], ["Kısayol", "P(S=Y): 0,9 → 0,5"], ["Doğal", "Yıl, eyalet, kurum"]];
  for (let i = 0; i < 6; i++) {
    const y = 1.4 + i * 0.68;
    txt(s, kinds[i][0], { x: 9.2, y, w: 1.4, h: 0.55, fontSize: 15, bold: true, color: C.text2, valign: "middle" });
    txt(s, kinds[i][1], { x: 10.6, y, w: 2.2, h: 0.55, fontSize: 13, valign: "middle" });
  }
  card(s, 0.6, 5.6, 12.1, 1.1, "FBEFE0");
  txt(s, [{ text: "Gözlem: ", options: { bold: true } }, { text: "ACS'deki doğal zamansal ve coğrafi kaymalarda AUC hiçbir pencerede %5'ten fazla düşmedi (en fazla %3,9). Yani bu kaymalarda verilen her alarm yanlış alarm." }],
    { x: 0.85, y: 5.7, w: 11.6, h: 0.9, fontSize: 16, valign: "middle" });
  s.addNotes("Konuşmacı: Elif Su. Kesikli çizgi %5 bozulma eşiği. Eksik veri, gürültü, kavram ve kısayol modeli bozuyor; ACS doğal kaymaları ise neredeyse hiç bozmuyor. Bu, sonraki 'kayma tespiti zarar tespiti değildir' bulgusunun temeli.");

  // ---------- 10. sinyaller
  s = content("11 etiketsiz sinyal, üç aile", "Veri ve yöntem");
  const fams = [
    [fa.FaBrain, "Güven / belirsizlik", ["Güven düşüşü", "Entropi", "BBSD (çıktı KS)", "ATC"], "Modelin kendi çıktısına bakar"],
    [fa.FaChartBar, "Veri kayması", ["PSI", "KS (sayısal)", "Wasserstein", "Alan sınıflandırıcı"], "Girdileri referansla karşılaştırır"],
    [fa.FaLightbulb, "Açıklama", ["SHAP önem kayması", "Açıklama kayması (ESD)", "Açıklama–bağımlılık uyuşmazlığı"], "Modelin gerekçesindeki değişimi izler"],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.5, 3.8, 3.7);
    await circleIcon(s, fams[i][0], x + 0.3, 1.75, 0.8);
    txt(s, fams[i][1], { x: x + 1.25, y: 1.8, w: 2.4, h: 0.7, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
    txt(s, fams[i][3], { x: x + 0.3, y: 2.75, w: 3.3, h: 0.5, fontSize: 13, italic: true, color: C.accent5 });
    txt(s, fams[i][2].map((t, j, a) => ({ text: t, options: { bullet: true, breakLine: j < a.length - 1 } })), { x: x + 0.3, y: 3.3, w: 3.3, h: 2.4, fontSize: 15, paraSpaceAfter: 6 });
  }
  txt(s, "Kalibrasyon (ECE, Brier) etiket gerektirdiği için gecikmeli referans olarak ayrı raporlandı. Birleşimler: sabit ağırlıklı ortalama, öğrenilmiş LR, kayma türüne duyarlı (2 sürüm).",
    { x: 0.6, y: 5.5, w: 12, h: 0.7, fontSize: 14, color: C.accent5 });
  s.addNotes("Konuşmacı: Zehra. Sinyallerin hiçbiri etiket kullanmıyor. Açıklama–bağımlılık uyuşmazlığı bizim önerimiz: SHAP'ın 'önemli' dediği özelliklerle permütasyonla ölçülen gerçek bağımlılık sıralaması arasındaki uyumun düşüşü.");

  // ---------- 11. ana sonuç
  s = content("En iyi iki yöntem: basit ortalama ve BBSD", "Bulgular");
  const meth = [["Sabit ağırlıklı birleşim", 0.819], ["BBSD (çıktı KS)", 0.813], ["Türe duyarlı (en iyi-3)", 0.796], ["KS (sayısal)", 0.744], ["Entropi", 0.736], ["Wasserstein", 0.735], ["Güven düşüşü", 0.733], ["PSI", 0.731], ["SHAP kayması", 0.716], ["ESD", 0.701], ["Alan sınıflandırıcı", 0.696], ["ATC", 0.693], ["Açıkl.–bağımlılık", 0.563], ["Öğrenilmiş LR birleşim", 0.510], ["Türe duyarlı (LR uzman)", 0.432]];
  meth.sort((a, b) => b[1] - a[1]);
  s.addChart(pres.charts.BAR, [{ name: "Bozulma AUROC", labels: meth.map(m => m[0]), values: meth.map(m => m[1]) }], {
    x: 0.6, y: 1.35, w: 7.8, h: 5.5, barDir: "bar", catAxisOrientation: "maxMin",
    chartColors: meth.map(m => (m[1] >= 0.81 ? H.dk2 : m[1] < 0.6 ? H.accent3 : H.accent6)), invertedColors: meth.map(m => (m[1] >= 0.81 ? H.dk2 : m[1] < 0.6 ? H.accent3 : H.accent6)),
    valAxisMinVal: 0.3, valAxisMaxVal: 0.9, valAxisLabelFormatCode: "0.00",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelColor: H.dk1,
    showLegend: false, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
    catAxisLabelColor: H.dk1, valAxisLabelColor: H.accent5, valGridLine: { color: "DDE5E4", size: 0.5 }, catGridLine: { style: "none" },
    showTitle: true, title: "Bozulma AUROC (LOSO, δ = %5)", titleFontFace: "+mn-lt", titleFontSize: 14, titleColor: H.dk1,
  });
  txt(s, "0,819", { x: 8.8, y: 1.5, w: 3.9, h: 1.0, fontSize: 54, bold: true, color: C.text2, fontFace: "Cambria" });
  txt(s, "Sabit ağırlıklı birleşim (%95 GA 0,783–0,855)", { x: 8.8, y: 2.5, w: 3.9, h: 0.6, fontSize: 14, color: C.accent5 });
  txt(s, "p = 1,00", { x: 8.8, y: 3.3, w: 3.9, h: 0.9, fontSize: 44, bold: true, color: C.accent2, fontFace: "Cambria" });
  txt(s, "BBSD ile fark anlamlı değil (Wilcoxon, Holm düzeltmeli)", { x: 8.8, y: 4.2, w: 3.9, h: 0.6, fontSize: 14, color: C.accent5 });
  txt(s, "10/14", { x: 8.8, y: 5.0, w: 3.9, h: 0.9, fontSize: 44, bold: true, color: C.accent3, fontFace: "Cambria" });
  txt(s, "karşılaştırmada sabit birleşim anlamlı olarak daha iyi", { x: 8.8, y: 5.9, w: 3.9, h: 0.6, fontSize: 14, color: C.accent5 });
  s.addNotes("Konuşmacı: Elif Su. Bozulma AUROC'si bir sinyalin bozulan pencereleri bozulmayanlardan ne kadar iyi ayırdığını ölçer. Öğrenme gerektirmeyen basit ortalama ve BBSD en iyi; aralarındaki fark istatistiksel olarak anlamlı değil. Kayma türünü öğrenmeye çalışan birleşimler görülmemiş kaymalarda şansın altına düştü.");

  // ---------- 12. senaryo ısı haritası
  s = content("Hiçbir sinyal kavram kaymasını göremiyor", "Bulgular");
  s.addImage({ path: FIG + "sekil_bozulma_auroc_isi.png", x: 0.6, y: 1.3, w: 7.9, h: 5.45 });
  const pts = [
    [GREEN, "Kısayol: güven sinyalleri 0,99; PSI 0,50", "Marjinal dağılım değişmiyor, girdi izleme kör"],
    [RED, "Kavram: tüm sinyaller 0,43–0,53", "P(Y|X) değişirken girdi ve çıktı aynı kalıyor; etiket şart"],
    [AMBER, "Gürültü/eksik veri: PSI 0,92–0,93", "Veri kayması sinyalleri güven sinyallerinden iyi"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.5 + i * 1.75;
    s.addShape(pres.shapes.OVAL, { x: 8.85, y: y + 0.08, w: 0.35, h: 0.35, fill: { color: pts[i][0] }, line: { color: pts[i][0] } });
    txt(s, pts[i][1], { x: 9.35, y, w: 3.5, h: 0.75, fontSize: 16, bold: true, color: C.text2 });
    txt(s, pts[i][2], { x: 9.35, y: y + 0.75, w: 3.5, h: 0.8, fontSize: 14 });
  }
  s.addNotes("Konuşmacı: Zehra. Kayma türüne göre bakınca tablo değişiyor. Kavram kaymasında girdiler aynı kalıp yalnızca etiket ilişkisi değiştiği için hiçbir etiketsiz yöntem bilgi edinemiyor; bu kuramsal beklentiyle uyumlu. Kısayolda ise PSI tamamen kör, ama güven sinyalleri neredeyse mükemmel.");

  // ---------- 13. hipotezler sonuç
  s = content("Hipotezlerin sonucu", "Bulgular");
  const res = [
    ["H1", "Desteklenmedi", RED, "Gürültüde güven düşüşü 0,62, PSI 0,92. Veri kayması sinyalleri daha erken uyardı (1,79 adıma karşı 1,08). İstisna: BBSD (0,90)."],
    ["H2", "Kısmen", AMBER, "Kısayolda PSI başarısız (0,50), ama açıklama–bağımlılık uyuşmazlığı da bilgisiz (0,48). Kavram kaymasında tüm sinyaller şans düzeyinde (0,43–0,53)."],
    ["H3", "Desteklenmedi", RED, "Görülmemiş kayma türünde (LOSO) türe duyarlı birleşim 0,796; basit ortalama 0,819. Tür sınıflandırıcısı gürültüyü %1,0 doğrulukla tanıyor."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.5, 3.8, 3.9);
    txt(s, res[i][0], { x: x + 0.3, y: 1.7, w: 1.3, h: 0.9, fontSize: 40, bold: true, color: C.text2, fontFace: "Cambria" });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 1.6, y: 1.9, w: 1.95, h: 0.5, fill: { color: res[i][2] }, line: { color: res[i][2] }, rectRadius: 0.1 });
    txt(s, res[i][1], { x: x + 1.6, y: 1.9, w: 1.95, h: 0.5, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
    txt(s, res[i][3], { x: x + 0.3, y: 2.8, w: 3.3, h: 3.4, fontSize: 15 });
  }
  txt(s, "Negatif sonuçları da raporladık: bu yönde yöntem geliştirecek çalışmalar için önemli bir uyarı.", { x: 0.6, y: 5.7, w: 12, h: 0.45, fontSize: 15, italic: true, color: C.accent5 });
  s.addNotes("Konuşmacı: Elif Su. Hipotezlerimizin ikisi desteklenmedi, biri kısmen. Bunları gizlemek yerine nedenleriyle raporladık: kayma türü sınıflandırıcısı eğitimde görmediği türleri tanıyamıyor ve negatif ağırlıklar alarm yönünü ters çeviriyor.");

  // ---------- 14. ana mesaj (koyu)
  s = pres.addSlide({ masterName: "KOYU", sectionTitle: "Bulgular" });
  s.addText("Kayma tespiti zarar tespiti değildir", { placeholder: "title" });
  txt(s, "%34–56", { x: 0.6, y: 1.6, w: 5.5, h: 1.5, fontSize: 80, bold: true, color: C.accent2, fontFace: "Cambria" });
  txt(s, "Veri kayması sinyallerinin, performansın hiç bozulmadığı pencerelerde alarm verme oranı", { x: 0.6, y: 3.1, w: 5.3, h: 1.0, fontSize: 18, color: C.background1 });
  txt(s, "%58", { x: 0.6, y: 4.3, w: 5.5, h: 1.2, fontSize: 60, bold: true, color: C.accent3, fontFace: "Cambria" });
  txt(s, "Trafik ışığında bozulma olmayan pencerelerin kırmızıya düşme oranı", { x: 0.6, y: 5.5, w: 5.3, h: 0.9, fontSize: 18, color: C.background1 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.5, y: 1.6, w: 6.2, h: 4.9, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" }, rectRadius: 0.12 });
  s.addImage({ path: FIG + "sekil_trafik_isigi.png", x: 6.65, y: 1.8, w: 5.9, h: 1.8 });
  txt(s, [
    { text: "Pratik öneri", options: { bold: true, fontSize: 18, color: TEAL, breakLine: true } },
    { text: "Alarm için model çıktısına dayalı sinyaller (BBSD) veya basit birleşim", options: { bullet: true, breakLine: true } },
    { text: "Teşhis için veri kayması sinyalleri (hangi özellik değişti?)", options: { bullet: true, breakLine: true } },
    { text: "Kavram kayması için kısmi etiket toplama sürdürülmeli", options: { bullet: true } },
  ], { x: 6.8, y: 3.75, w: 5.7, h: 2.6, fontSize: 15, paraSpaceAfter: 6 });
  s.addNotes("Konuşmacı: Zehra. Çalışmanın başlığındaki ana mesaj bu. Doğal zamansal ve coğrafi kaymalarda veri kayması sinyalleri çok güçlü alarm veriyor, ama model performansı düşmüyor. Uygulamada bu, alarm yorgunluğu demek. Asıl zorluk kaymayı bulmak değil, zararlı kaymayı zararsızdan ayırmak.");

  pres.addSection({ title: "Sonuç" });
  // ---------- 14a. tartışma (kılavuz: en başarılı/başarısız model, veri setleri arası farklar)
  s = content("Tartışma: modeller ve veri setleri", "Sonuç");
  const disc = [
    [fa.FaTrophy, "En başarılı", "ACS'de XGBoost (0,911 / 0,894), UCI'de RF ve XGB başa baş (test 0,732 / 0,723; 5 katlı CV 0,692 / 0,699). Ağaç modelleri doğrusal olmayan etkileşimleri ve one-hot seyrek girdiyi iyi işliyor."],
    [fa.FaTimesCircle, "En başarısız", "UCI'de 1B CNN (0,671). Evrişim komşu sütunlar arasında ilişki varsayıyor; 2.011 boyutlu seyrek girdide ve 27.281 satırlık küçük eğitimde bu varsayım çöküyor. ACS'de (98–754 boyut, 100.000 satır) CNN ağaçlara yakın."],
    [fa.FaDatabase, "Veri setleri arası fark", "ACS'de AUC 0,86–0,91, UCI'de 0,67–0,73. UCI'de pozitif oranı %7,9, eksiklik yüksek ve hedef (30 gün içinde yatış) gözlenmeyen klinik etkenlere bağlı."],
    [fa.FaRandom, "Kayma altında", "UCI acil servis kaymasında tüm modeller 0,04–0,07 AUC kaybediyor; ACS'de zamansal/coğrafi kayma en fazla 0,03 düşürüyor, ACSEmployment'ta MI'de AUC artıyor."],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.45 + Math.floor(i / 2) * 2.65;
    card(s, x, y, 5.95, 2.45);
    await circleIcon(s, disc[i][0], x + 0.3, y + 0.3, 0.7);
    txt(s, disc[i][1], { x: x + 1.2, y: y + 0.3, w: 4.5, h: 0.5, fontSize: 18, bold: true, color: C.text2 });
    txt(s, disc[i][2], { x: x + 0.3, y: y + 1.05, w: 5.4, h: 1.35, fontSize: 13.5 });
  }
  s.addNotes("Konuşmacı: Elif Su. Ağaç modelleri her iki veri kaynağında önde. CNN'in başarısızlığı UCI'de belirgin: yüksek boyutlu, seyrek ve küçük veri. UCI görevinin kendisi de zor: aynı modeller ACS'de 0,9 civarında AUC alırken UCI'de 0,7 civarında kalıyor.");

  // ---------- 15. sınırlılıklar
  s = content("Sınırlılıklar ve gelecek çalışmalar", "Sonuç");
  const lim = [
    "İkinci TableShift görevi ve resmi bölmeler: veri sunucularına erişim olmadığı için yapılamadı",
    "Eğitim ≤ 100.000 satır; ACS'de XGBoost ızgarası daraltıldı; izlemede CNN yok",
    "RF için yaklaşık (Saabas) SHAP; açıklamalar 400 satırlık alt örnekte",
    "Eksik veri yalnızca MCAR; kavram ve kısayol tek bir sentetik mekanizma",
    "Nominal %5 eşik bağımsız havuzda ACS'de %6,2–6,5, UCI'de ort. %20,1 yanlış alarm verdi",
    "UCI'de Faz 1 bölmesi: test 2.279 kayıt (191 pozitif); izleme penceresi 750 satır",
  ];
  const fut = [
    "Resmi TableShift bölmeleriyle dış doğrulama",
    "MAR/MNAR eksik veri, gerçekçi kavram kayması",
    "Sinyallerden doğrudan performans tahmini (regresyon)",
    "Konformal yöntemlerle eşik kalibrasyonu",
  ];
  await circleIcon(s, fa.FaExclamationTriangle, 0.6, 1.5, 0.7, AMBER);
  txt(s, "Sınırlılıklar", { x: 1.45, y: 1.55, w: 5, h: 0.6, fontSize: 20, bold: true, color: C.text2 });
  txt(s, lim.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < lim.length - 1 } })), { x: 0.6, y: 2.35, w: 6.4, h: 4.3, fontSize: 13.5, paraSpaceAfter: 6 });
  card(s, 7.4, 1.5, 5.3, 5.1);
  await circleIcon(s, fa.FaArrowRight, 7.7, 1.75, 0.7);
  txt(s, "Gelecek çalışmalar", { x: 8.55, y: 1.8, w: 4, h: 0.6, fontSize: 20, bold: true, color: C.text2 });
  txt(s, fut.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < fut.length - 1 } })), { x: 7.7, y: 2.65, w: 4.8, h: 3.7, fontSize: 15, paraSpaceAfter: 8 });
  s.addNotes("Konuşmacı: Elif Su. Sınırlılıkları makalede de açıkça yazdık. En önemlisi, öneride planlanan ikinci TableShift göreviyle dış doğrulama yapılamadı.");

  // ---------- 16. sonuç (koyu)
  s = pres.addSlide({ masterName: "KOYU", sectionTitle: "Sonuç" });
  s.addText("Sonuç", { placeholder: "title" });
  const conc = [
    [fa.FaTrophy, "Ağaç modelleri en iyi: ACS'de XGBoost, UCI'de RF ≈ XGBoost; literatürle uyumlu"],
    [fa.FaCheckCircle, "İzlemede basit ortalama (0,819) ve BBSD (0,813) en iyi; öğrenme gerektirmiyor"],
    [fa.FaTimesCircle, "Türe duyarlı birleşim ve açıklama–bağımlılık uyuşmazlığı genellenemedi"],
    [fa.FaBell, "Veri kayması alarmlarının çoğu zararsız: zararı ayırt etmek asıl problem"],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.55 + i * 1.05;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y, w: 0.75, h: 0.75, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
    s.addImage({ data: await icon(conc[i][0], TEAL), x: 0.76, y: y + 0.16, w: 0.43, h: 0.43 });
    txt(s, conc[i][1], { x: 1.6, y: y - 0.02, w: 10.9, h: 0.8, fontSize: 19, color: C.background1, valign: "middle" });
  }
  txt(s, [
    { text: "Kod, veri bölmeleri, sonuçlar ve makale: ", options: { bold: true } },
    { text: "github.com/Elifsubaydarli/dagilim-kaymasi-guvenilirlik-izleme-projesi", options: { breakLine: true } },
    { text: "Canlı demo: faz2/outputs/notebooks/proje_demo.ipynb · Teşekkürler, sorularınızı bekliyoruz." },
  ], { x: 0.6, y: 5.95, w: 12.1, h: 0.9, fontSize: 14, color: C.background2 });
  s.addNotes("Konuşmacı: Zehra. Özetle... Ardından istenirse not defterinden canlı demo gösterilir: veri yükleme, dört modelin eğitimi, kayma üretimi ve trafik ışığı çıktısı yaklaşık 7-10 dakikada baştan çalışır.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("yazıldı", OUT);
})();
