# Sunum ve Çalıştırma Rehberi

Bu rehber projeyi kendi bilgisayarınızda (Windows) baştan çalıştırmayı, hocaya canlı gösterimi ve sunum akışını adım adım anlatır. Tüm yollar depo kök klasörüne göredir (`Dagilim_Kaymasi_Guvenilirlik_Izleme/`).

## 1. Teslim edilecekler (tebligat Faz 2)

| Teslim | Dosya | Nerede |
|---|---|---|
| Final rapor (PDF, makale formatı) | `faz2/makale/makale.pdf` | LMS |
| Sunum (PDF, 5 dakika) | `faz2/sunum/sunum_5dk.pdf` (düzenlemek için `sunum_5dk.pptx`; ayrıntılı 25 slaytlık sürüm `final_sunum.pptx` yedek olarak duruyor) | LMS |
| Kod (son commit rapordan önce) | Tüm depo | GitHub (public) |

## 2. Kurulum (bir kez, ~10 dakika)

1. Python 3.12 kurulu olmalı (`py -3.12 --version`).
2. Ham veriler depo kökündeki `data/` klasöründe olmalı (sizde zaten var):
   * `data/folktables/2014/1-Year/ss14pca.csv`, `ss14pmi.csv`
   * `data/folktables/2018/1-Year/psam_p06.csv`, `psam_p26.csv`
   * `data/tableshift_diabetes/diabetic_data.csv`
3. `faz2\outputs\kurulum.bat` dosyasına çift tıklayın. `.venv` ortamını oluşturur ve paketleri yükler.

## 3. Canlı demo (sunum 5 dakika olduğu için yalnızca hoca isterse, ~7-10 dakika)

1. `faz2\outputs\demo_ac.bat` dosyasına çift tıklayın. Jupyter tarayıcıda `proje_demo.ipynb` ile açılır.
2. Not defteri sonuçları kayıtlı olarak gelir, yani çalıştırmadan da gösterebilirsiniz. Canlı çalıştırmak için **Run → Run All Cells**.
3. Not defterinin adımları:
   1. Veri yükleme ve keşif (101.766 kayıt, eksik değerler, sınıf dengesizliği)
   2. Hasta bazlı bölme ve ön işleme (45 ham özellik → 2.011 sütun)
   3. LR, RF, XGBoost ve 1B CNN eğitimi (CNN CPU'da ~5 dk sürer)
   4. Metrik tablosu, ROC eğrileri, CNN öğrenme eğrisi
   5. Beş kayma türünde şiddete göre AUC düşüşü
   6. 11 etiketsiz sinyal, %5 yanlış alarm eşiği ve trafik ışığı tablosu
   7. Tam deneyin sonuç tablosu ve şekilleri

Demoda beklenen değerler (doğrulandı, tohum 0): RF ROC-AUC 0,732, XGBoost 0,725, LR 0,713, CNN 0,677 (tam deneyde 3 tohum ortalaması RF 0,732, XGB 0,723, LR 0,713, CNN 0,671).

## 4. Tam deneyi baştan üretmek (isteğe bağlı, 4 çekirdekte ~4-6 saat)

`faz2\outputs\run_all.bat` dosyasına çift tıklayın. Sırasıyla şunları yapar:

1. `data_tasks.py`: bölmeleri oluşturur → `cache/`
2. `models.py`: 4 model × 3 görev × 3 tohum, ızgara araması → `results/model_performans_*.csv`
3. `models.py --shortcut`: kısayol senaryosu modelleri
4. `monitor.py`: 16.200 izleme penceresi → `cache/runs/*.parquet`
5. `analysis.py`: tablolar, şekiller, Wilcoxon/Holm testleri → `tables/`, `figures/`
6. `literatur_deneyleri.py`: literatürdeki yöntem tercihlerinin sınanması (SMOTE, sınıf ağırlıklandırma, Platt/izotonik kalibrasyon, SHAP) → `results/literatur_*.csv`, Tablo 11-12, Şekil 10-12 (~15 dk)

Sonuçlar zaten depoda olduğu için sunumdan önce bunu çalıştırmanız gerekmez.

## 5. Sunum akışı (10 slayt, ~5 dakika)

Sunum `faz2/sunum/sunum_5dk.pptx` dosyasıdır (üretici: `sunum_5dk_olustur.js`). Tebligata göre iş yükü eşit olmalı: ilk 5 slaytı Elif Su (~2:35), son 5 slaytı Zehra (~2:25) anlatır. Her slaytın süreli konuşma metni PowerPoint'te "Notlar" bölümündedir. Hoca kılavuzunun istediği başlıklar kısaca karşılanır: iş akışı ve sızıntı önlemi (3), mimari ve eğitim parametreleri (4), metrikler ve sonuçlar (5), literatür karşılaştırması (6), tartışma ve sınırlılıklar (9), kaynakça (10). Ayrıntılı tablolar ve şekiller 25 slaytlık `final_sunum.pptx` ile makalededir.

| Slayt | Süre | Konu | Konuşmacı |
|---|---|---|---|
| 1 | 0:00–0:25 | Kanca: "Alarm çaldı. Model gerçekten bozuldu mu?" | Elif Su |
| 2 | 0:25–0:55 | Sorun ve araştırma sorusu | Elif Su |
| 3 | 0:55–1:30 | Veri, genel iş akışı ve sızıntı önlemi | Elif Su |
| 4 | 1:30–2:05 | Dört model, mimari, kayıp ve parametreler | Elif Su |
| 5 | 2:05–2:35 | Model sonuçları (ROC-AUC), en iyi/en zayıf model | Elif Su |
| 6 | 2:35–3:00 | Literatürle karşılaştırma | Zehra |
| 7 | 3:00–3:35 | Kontrollü kayma deneyi ve sinyal sıralaması | Zehra |
| 8 | 3:35–4:15 | Cevap: kayma tespiti ≠ zarar tespiti, hipotezler | Zehra |
| 9 | 4:15–4:45 | Tartışma, sınırlılıklar, geliştirme | Zehra |
| 10 | 4:45–5:00 | Kaynaklar, teşekkür ve sorular | Zehra |

## 6. Olası sorular ve kısa cevaplar

Daha kapsamlı soru-cevap listesi ve süreli konuşma metni ayrı çalışma taslağındadır ("Faz 2 sunumu: konuşma metni ve soru-cevap").

* **Neden CNN?** Tebligat uygun olmayan bir mimari de istiyor. Tablosal veride sütun sırasının anlamı yok; evrişim bu varsayımı yapıyor. Sonuç: UCI'de CNN 0,671; RF 0,732, XGB 0,723.
* **Bozulmayı nasıl tanımladınız?** Pencere ROC-AUC'si, dağıtım içi AUC'nin %95'inin altına düşerse bozulma. δ = %2 ve %10 ile de denendi (makale Bölüm 5.7).
* **Neden doğruluk değil AUC?** UCI'de pozitif oran %7,9; her şeye "hayır" diyen model %92 doğruluk alır.
* **Veri sızıntısı?** Faz 1'deki hasta kimliğine göre %80/%20 bölme aynen kullanıldı; ön işleme yalnızca eğitimde öğrenildi; eşikler test havuzundan ayrı `calib` havuzunda belirlendi.
* **Hipotezleriniz neden tutmadı?** Kayma türü sınıflandırıcısı eğitimde görmediği türleri tanıyamadı (gürültüde %1,0 doğru). Kavram kaymasında girdi değişmediği için hiçbir etiketsiz sinyal bilgi taşıyamaz.
* **Neden SMOTE kullanmadınız? Literatürde kullanılıyor.** Denedik (makale Bölüm 6.2, Tablo 11): SMOTE ve sınıf ağırlıklandırma AUC'yi artırmadı; sınıf ağırlıklandırma ECE'yi 0,01'den 0,26–0,35'e çıkardı. Dengesiz veride eşiği doğrulama kümesinde ayarlamak yeterli.
* **Neden kalibrasyonu izleme sinyali olarak kullanmadınız?** Etiket gerektiriyor. Ayrıca sonradan kalibrasyon dağıtım içinde ECE'yi düzeltse de kayma altında düzeltmiyor (Tablo 12).
* **Model neye dayanıyor?** SHAP: taburcu şekli (%23) ve önceki yatış sayısı (%22). Alloghani ve ark. 2019 da benzer değişkenleri bildirmiş.
* **Özgünlük nedir?** Üç sinyal ailesinin aynı protokolde, kayma varlığına göre değil performans bozulmasına göre karşılaştırılması ve iki negatif sonuç (makale Bölüm 2.5, 22 çalışmalık literatür matrisi).
* **TableShift?** İkinci TableShift görevi, veri sunucularına erişim olmadığı için yapılamadı; makalede sınırlılık olarak yazıldı.

## 7. GitHub commit'leri

Proje GitHub'a aşağıdaki anlamlı commit'lerle yüklendi. Commit'ler Elif Su Baydarlı hesabından atıldı ve her birinde Zehra Akgül `Co-authored-by` satırıyla ortak yazar olarak yer alır.

| Commit mesajı | Dosyalar |
|---|---|
| `Faz 1: UCI Diabetes ön işleme ve rapor metni güncellendi` | `reports/faz1_raporu.md`, `src/data/preprocessing.py` |
| `Faz 2: görev bölmeleri ve ortak yapılandırma eklendi` | `src/config.py`, `src/data/data_tasks.py` |
| `Model eğitimi: LR, RF, XGBoost ve 1B CNN eklendi` | `src/models/` |
| `Kontrollü kayma üreteçleri eklendi` | `src/shifts/` |
| `İzleme: 11 etiketsiz sinyal ve eşik kalibrasyonu eklendi` | `src/signals/` |
| `Analiz: birleşimler, LOSO/LODO ve Wilcoxon testleri eklendi` | `src/evaluation/analysis.py`, `extra_figures.py`, `ek_ciktilar.py`, `ek_dogrulama.py` |
| `Literatür deneyleri: SMOTE, kalibrasyon ve SHAP karşılaştırması eklendi` | `src/evaluation/literatur_deneyleri.py` ve `literatur_*` sonuçları |
| `Deney sonuçları, tablolar ve şekiller eklendi` | `faz2/outputs/results/`, `tables/`, `figures/`, `FAZ2_SONUCLAR.md` |
| `Windows kurulum ve çalıştırma betikleri eklendi` | `faz2/outputs/*.bat`, `run_all.sh` |
| `Adım adım demo not defteri eklendi` | `faz2/outputs/notebooks/` |
| `Final makale eklendi` | `faz2/makale/` |
| `README'ye Faz 2 ve çalıştırma adımları eklendi` | `README.md`, `.gitignore` |
| `Final sunum ve çalıştırma rehberi eklendi` | `faz2/sunum/`, `SUNUM_VE_CALISTIRMA_REHBERI.md` |
| `Depo yapısı düzenlendi` | `requirements.txt` tek dosyada, boş klasörler kaldırıldı |

Yeni bir değişiklik için (depo klasöründe, Git Bash veya PowerShell):

```bash
git add <dosyalar>
git commit -m "Kısa ve anlamlı açıklama"
git push
```

Not: `data/` ve `cache/` klasörleri `.gitignore` ile dışarıda tutulur; ham veriler GitHub'a yüklenmez.
