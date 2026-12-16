# Dağılım Kaymasına Duyarlı Güvenilirlik İzleme

Bu proje, tablosal makine öğrenmesi modellerinde dağılım kayması sırasında performans düşüşünü etiketsiz izleme sinyallerinin ne kadar erken ve ne kadar az yanlış alarmla yakalayabildiğini inceler. Proje önerisi: [`docs/proje-onerisi.pdf`](docs/proje-onerisi.pdf).

## Proje bilgileri

- **Proje başlığı:** Tablosal Veride Dağılım Kaymasına Duyarlı Güvenilirlik İzleme: Güven, Kalibrasyon, Veri Kayması ve Açıklama Sinyallerinin Erken Uyarı Performansının Karşılaştırmalı Analizi
- **Proje türü:** İki kişilik grup çalışması
- **Grup üyeleri:** Elif Su Baydarlı (241230017) ve Zehra Akgül (241230036)
- **Faz 1 kapsamı:** İki kaynak veri setinden üç sınıflandırma görevi incelenmiştir. ABD ACS PUMS verisinden, proje önerisindekiyle aynı Folktables ACSIncome ve ACSEmployment görevleri; UCI Diabetes 130-US Hospitals verisinden yeniden yatış görevi kullanılır.
- **Durum (Faz 2 tamamlandı):** Dört model (LR, RF, XGBoost, 1B CNN) üç görevde 3 tohumla eğitildi; 54 izleme kurulumu ve 16.200 pencerede 11 etiketsiz sinyal ile 4 birleşim yöntemi değerlendirildi. Final makale `faz2/makale/` altındadır. İkinci TableShift görevi çalışma ortamının veri sunucularına erişimi olmadığı için yapılamamış, makalede sınırlılık olarak raporlanmıştır.
- **TableShift kapsamı:** UCI Hospital Readmission görevi TableShift’in veri, hedef ve alan tanımıyla örtüşür; ancak kullanılan hasta bazlı bölmeler resmi TableShift bölmeleri değildir. ACSIncome ve ACSEmployment görevlerinin hedefleri de TableShift Income ve Unemployment görevleriyle aynı değildir. Bu nedenle önerideki en az iki TableShift göreviyle dış doğrulama tamamlanamamış ve final makalede sınırlılık olarak belirtilmiştir.

## Araştırma sorusu

Farklı kayma mekanizmalarında hangi etiketsiz sinyal performans bozulmasını en erken ve en az yanlış alarmla yakalar; sinyaller kayma türüne göre nasıl birleştirilmelidir?

## Çalışma planı

1. **Veri ve kapsam:** Faz 1’de Folktables ACSIncome ve ACSEmployment ile UCI Hospital Readmission görevlerinin sürüm, özellik ve örnek sayılarını `reports/faz1_raporu.md` içinde belirt. Proje önerisindeki en az iki TableShift göreviyle dış doğrulama, çalışma ortamının veri sunucularına erişimi olmadığı için yapılamamış ve makalede sınırlılık olarak raporlanmıştır.
2. **Başlangıç modelleri:** Lojistik Regresyon, Random Forest, XGBoost ve uygun olmayan mimari kontrolü olarak 1B CNN'i kur; Faz 1'de belirlenen Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC, Brier ve ECE ölçütlerini kaydet.
3. **Kontrollü kaymalar:** Özellik/kovaryat, eksik veri, gürültü, zamansal/coğrafi, kavram ve kısayol kaymalarını artan şiddet seviyelerinde üret.
4. **İzleme sinyalleri:** Güven/belirsizlik; kalibrasyon; PSI, KS/Wasserstein ve alan sınıflandırıcısı; SHAP açıklama kayması; permütasyon önemi ve açıklama-bağımlılık uyuşmazlığını hesapla.
5. **Erken uyarı değerlendirmesi:** Eşikleri dağıtım içi bootstrap örneklerinde %5 yanlış alarm oranına göre belirle. Bozulma AUROC'si, uyarı önceliği ve yanlış alarm oranını ölç.
6. **Birleşim ve karşılaştırma:** Tek sinyal, sabit ağırlıklı ve kayma türüne duyarlı birleşimleri seçilen taban çizgileriyle karşılaştır; çoklu tohum, bootstrap aralıkları, eşleşmiş testler ve dışarıda bırakma doğrulaması kullan.
7. **Raporlama:** Bulguları ve sınırlılıkları yaz; yenilik iddiasını 15-20 çalışmalık literatür matrisiyle doğrula. Negatif sonuçları da raporla.


## Depo yapısı

```
├── README.md
├── SUNUM_VE_CALISTIRMA_REHBERI.md   sunum ve çalıştırma rehberi
├── requirements.txt                 paket sürümleri
├── docs/                            proje önerisi
├── data/                            ham veriler (yerel; yalnızca README sürümlenir)
├── src/                             Faz 1 ve Faz 2 kodu, 5 aşama
│   ├── config.py                    ortak yollar ve görev tanımları
│   ├── data/                        1) veri yükleme, bölme, ön işleme, Faz 1 keşif
│   ├── models/                      2) LR, RF, XGBoost, 1B CNN eğitimi
│   ├── shifts/                      3) kontrollü ve doğal kaymalar
│   ├── signals/                     4) 11 etiketsiz sinyal ve izleme
│   └── evaluation/                  5) analiz, testler, şekil ve tablolar
├── reports/                         Faz 1 raporu (md, docx, pdf) ve şekilleri
├── results/phase1/                  Faz 1 UCI özet tabloları
└── faz2/
    ├── outputs/                     Faz 2 sonuçları, tablolar, şekiller, betikler, demo not defteri
    ├── makale/                      final makale (md, docx, pdf) ve derleme aracı
    └── sunum/                       final ve 5 dakikalık sunum (pptx, pdf)
```

## Faz 1: veri keşfi

Veri sayıları, eksik değer incelemesi, grafikler, literatür özeti ve yöntem seçimi [`reports/faz1_raporu.md`](reports/faz1_raporu.md) dosyasındadır. Düzenlenebilir rapor `reports/faz1_raporu.docx`, PDF raporu `reports/faz1_raporu.pdf` olarak tutulur. Keşif kodları `src/data/phase1_eda.py` ve `src/data/phase1_readmission_eda.py` dosyalarındadır.

Ham veriler `data/` ve ön işleme matrisleri `results/phase1/preprocessed/` altında yerel tutulur. UCI analizinin küçük özet tabloları `results/phase1/`; raporda kullanılan grafikler ve özet tablolar `reports/figures/` altında sürümlenir.


## Faz 2: model eğitimi, izleme deneyleri ve final makale

| Klasör / dosya | İçerik |
|---|---|
| `src/` | Faz 1 ve Faz 2 kodu, 5 aşamada (aşağıdaki tablo); ortak yollar ve görev tanımları `src/config.py` |
| `faz2/outputs/results/` | Ham sonuçlar (CSV/JSON) ve izleme pencereleri (`pencereler/*.parquet`) |
| `faz2/outputs/tables/`, `faz2/outputs/figures/` | Makalede kullanılan tablolar ve şekiller |
| `faz2/outputs/FAZ2_SONUCLAR.md` | Deney özeti ve tebligat/öneri gereksinim kontrol listesi |
| `faz2/makale/makale.pdf` | Final makale (PDF); `makale.docx` düzenlenebilir sürüm, `makale.md` kaynak |
| `faz2/makale/tools/derle.py` | `makale.md` → `makale.docx` + `makale.pdf` derleme betiği (python-docx + LibreOffice; ders IEEE bildiri şablonu `tools/bildiri_sablonu.docx`) |

### Kod yapısı: 5 aşama

Kod Faz 1 depo yapısına göre `src/` altında 5 aşamaya ayrılmıştır. Komutlar depo kökünden çalıştırılır; çıktılar `faz2/outputs/results`, `tables` ve `figures` klasörlerine yazılır.

| Aşama | Klasör ve dosyalar | Komut |
|---|---|---|
| 1. Veri yükleme, bölme ve ön işleme | `src/data/`: `data_tasks.py` (Faz 2 bölmeleri), `preprocessing.py` (Faz 1 ve 2 ortak ön işleme), `phase1_*.py` (Faz 1 keşif ve ön işleme) | `python src/data/data_tasks.py` |
| 2. Model eğitimi ve ızgara araması | `src/models/`: `train_models.py` (LR, RF, XGBoost, 1B CNN), `model_architectures.py` (Faz 1 model planı) | `python src/models/train_models.py`<br>`python src/models/train_models.py --shortcut --models LR RF XGB` |
| 3. Kontrollü ve doğal kaymalar | `src/shifts/controlled_shifts.py` (7 kayma türü, 6 şiddet düzeyi) | 4. aşama içinde çağrılır |
| 4. Etiketsiz sinyaller ve izleme | `src/signals/drift_signals.py` (11 sinyal, eşik kalibrasyonu) | `python src/signals/drift_signals.py --tasks ACSIncome --out izleme_ACSIncome.parquet` (her görev için; kısayol: `--shortcut --out izleme_shortcut.parquet`) |
| 5. Analiz, testler, şekil ve tablolar | `src/evaluation/`: `analysis.py` (birleşimler, LOSO/LODO, Wilcoxon–Holm), `extra_figures.py`, `ek_ciktilar.py`, `literatur_deneyleri.py`, `ek_dogrulama.py` (5 katlı çapraz doğrulama; UCI ölüm/bakımevi duyarlılık analizi) | `python src/evaluation/analysis.py`<br>`python src/evaluation/literatur_deneyleri.py`<br>`python src/evaluation/ek_dogrulama.py --cv --olum` |

### Yeniden üretme

Adım adım anlatım: [`SUNUM_VE_CALISTIRMA_REHBERI.md`](SUNUM_VE_CALISTIRMA_REHBERI.md).

Windows:

1. `faz2\outputs\kurulum.bat`: `.venv` ortamını kurar ve paketleri yükler.
2. `faz2\outputs\demo_ac.bat`: adım adım canlı demoyu (`faz2/outputs/notebooks/proje_demo.ipynb`, ~7-10 dk) açar.
3. `faz2\outputs\run_all.bat`: tam deneyi baştan üretir (4 çekirdekte birkaç saat).

Linux/macOS:

```bash
pip install -r requirements.txt
bash faz2/outputs/run_all.sh          # ham veriler depo kökündeki data/ altında (ya da DKGI_WORK ile başka klasör)
cd faz2/makale && python tools/derle.py
```

Final sunum: `faz2/sunum/final_sunum.pdf` (düzenlenebilir `final_sunum.pptx`, konuşmacı notları içinde).

### Ana bulgular

- ACS görevlerinde XGBoost (ACSIncome 0,911; ACSEmployment 0,894), Faz 1 bölmesiyle eğitilen UCI görevinde Random Forest (0,732; XGBoost 0,723) en yüksek ROC-AUC değerini verdi. Uygun olmayan mimari olarak seçilen 1B CNN UCI görevinde belirgin biçimde geride kaldı (0,671).
- İzlemede en iyi iki yöntem sinyallerin sabit ağırlıklı ortalaması (bozulma AUROC 0,819) ve BBSD (0,813); fark anlamlı değil.
- Kayma türünü öğrenen birleşimler görülmemiş kayma türlerine genellenemedi; açıklama–bağımlılık uyuşmazlığı kavram ve kısayol kaymasında bilgi taşımadı.
- Veri kayması sinyalleri bozulma olmayan pencerelerin %34–56'sında alarm verdi: kayma tespiti zarar tespiti değildir.
- Literatürdeki model çalışmalarının tercihleri de sınandı (`literatur_deneyleri.py`): SMOTE ve sınıf ağırlıklandırma AUC'yi artırmadı, kalibrasyonu bozdu; Platt/izotonik kalibrasyon dağıtım içi ECE'yi düzeltti ama kayma altında düzeltmedi; SHAP'a göre en önemli özellikler önceki yatış sayısı ve taburcu şekli.
