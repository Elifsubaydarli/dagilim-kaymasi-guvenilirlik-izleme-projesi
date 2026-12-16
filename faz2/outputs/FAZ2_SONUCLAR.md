# Faz 2 Deney Sonuçları ve Gereksinim Kontrolü

**Proje:** Tablosal Veride Dağılım Kaymasına Duyarlı Güvenilirlik İzleme
**Kapsam:** ACSIncome, ACSEmployment (Folktables 0.0.12, ACS PUMS 2014/2018 CA–MI) ve UCI Diabetes 130-US Hospitals yeniden yatış görevi
**Ölçek:** 3 görev × 4 model × 3 tohum performans deneyi; 54 izleme kurulumu, **16.200 izleme penceresi**, 11 etiketsiz sinyal ve 4 birleşim yöntemi

Tüm sayılar depo kökündeki `src/` kodu (5 aşama) ile üretilmiştir (`run_all.bat` / `run_all.sh`). Ayrıntılı tablolar `tables/`, ham sonuçlar `results/`, şekiller `figures/` altındadır.

---

## 1. Tebligat ve proje önerisi gereksinimleri

| Gereksinim | Kaynak | Durum | Nerede |
|---|---|---|---|
| 2–3 gerçek veri seti, problem tanımı | Tebligat §1 | ✅ 2 kaynak, 3 görev (Faz 1) | `results/bolme_ozeti.csv` |
| 3–5 model, uygun ve uygun olmayan | Tebligat §1 | ✅ LR, RF, XGBoost (uygun) + 1B CNN (uygun olmayan kontrol) | `src/models/train_models.py` |
| Eğitim parametreleri, kayıp fonksiyonu, mimari | Tebligat Faz 2 | ✅ Izgara araması, kayıp ve mimari aşağıda (§2) | `tables/tablo_hiperparametreler.md` |
| Farklı performans metrikleri | Tebligat §1 | ✅ Accuracy, F1, Precision, Recall, ROC-AUC, PR-AUC, Brier, ECE | `tables/tablo_model_performans.md` |
| Sonuçların görselleştirilmesi | Tebligat Faz 2 | ✅ 12 şekil | `figures/` |
| Literatürle karşılaştırma | Tebligat Faz 2 | ✅ §3.2 (protokol farkları belirtilerek) | bu belge |
| 6 kontrollü kayma türü, artan şiddet | Öneri Tablo 1 | ✅ Kovaryat, eksik veri, gürültü, zamansal/coğrafi/alan, kavram, kısayol; 6 düzey | `src/shifts/controlled_shifts.py` |
| Sinyaller: güven, kalibrasyon, PSI, KS/Wasserstein, alan sınıflandırıcı, SHAP, ESD, permütasyon uyuşmazlığı | Öneri §4 | ✅ 11 sinyal; ECE/Brier gecikmeli-etiket referansı olarak ayrı | `src/signals/drift_signals.py` |
| %5 yanlış alarm eşiği (ID bootstrap) | Öneri §4 | ✅ (tekrarsız alt örnekleme; §4'teki sapma notuna bakın) | `tables/tablo_esik_fpr.md` |
| Bozulma AUROC, uyarı önceliği, yanlış alarm | Öneri §4 | ✅ | `tables/tablo_yontem_ozeti.md` |
| Tek sinyal / sabit ağırlık / kayma türüne duyarlı birleşim; BBSD, ATC, ESD taban çizgileri | Öneri §4 | ✅ | `results/yontem_ozeti_LOSO.csv` |
| Çoklu tohum, bootstrap GA, eşleşmiş Wilcoxon + çoklu karşılaştırma düzeltmesi | Öneri §4 | ✅ 3 tohum, 2.000 bootstrap, Holm | `tables/tablo_wilcoxon.md` |
| Leave-one-shift-out ve leave-one-dataset-out | Öneri §4 | ✅ | `tables/tablo_delta_lodo.md` |
| δ ve eşik duyarlılık analizi | Öneri §4 | ✅ δ = %2/%5/%10; hedef FPR %10/%5/%1 | `tables/tablo_delta_lodo.md`, `tablo_esik_fpr.md` |
| Yeşil/sarı/kırmızı çıktı | Öneri §4 | ✅ | `tables/tablo_trafik_isigi.md` |
| **En az iki TableShift göreviyle resmi bölmelerle dış doğrulama** | Öneri §2 | ❌ **Yapılamadı** (§4) | — |
| 15–20 çalışmalık yenilik matrisi | Öneri §3 | ✅ 22 çalışmalık literatür matrisi (Makale Tablo 1) | `../makale/makale.md` |
| Düzenli git commit'leri (her üye kendi hesabından) | Tebligat §5 | ⏳ Sizin yapmanız gerekiyor | — |
| Makale/bildiri formatında final rapor | Tebligat Faz 2, §4 | ✅ Öz/Abstract, Giriş, Yöntem, Bulgular, Tartışma, Sonuç; IEEE atıf | `../makale/makale.pdf` |

## 2. Model eğitimi (Faz 2 raporu için)

* **Bölmeler:** Faz 1 bölmeleri korunmuştur (ACS: 2014 CA %80 eğitim / %20 iç doğrulama, `random_state=42`). İç doğrulama üçe ayrılmıştır: `tune` (hiperparametre + erken durdurma), `calib` (izleme referansı + eşik), `test` (dağıtım içi test + kayma havuzu). UCI'de de Faz 1 bölmesi aynen kullanılmıştır: kaynak hastalar %80 eğitim / %20 iç doğrulama (`random_state=42`, katmanlı); iç doğrulama hastaları `tune` / `calib` / `test` olarak üçe ayrılmıştır (2.243 / 2.312 / 2.279 kayıt). Hasta kimlikleri hiçbir bölmede örtüşmez. Eğitim kümeleri Faz 1 ile aynıdır: ACSIncome 147.152, ACSEmployment 298.042, UCI 27.281 kayıt.
* **İzleme penceresi:** ACS'de 1.500 satır. UCI'de `calib`/`test` havuzları ~2.300 satır olduğundan 1.500 satırlık pencereler neredeyse aynı satırlardan oluşur ve eşikleri yapay olarak daraltır; bu nedenle UCI'de pencere 750 satırdır (`src/signals/drift_signals.py`, `N_WIN_TASK`).
* **Eğitim kümesi:** CPU bütçesi için tohuma bağlı katmanlı alt örneklemeyle en fazla 100.000 satır.
* **Ön işleme:** Faz 1 hattı aynen (medyan + StandardScaler, kategorik doldurma + one-hot; yalnızca eğitimde fit).
* **Kayıp fonksiyonları ve mimariler:**
  * Lojistik Regresyon: L2 cezalı log-loss (lbfgs). Izgara: C ∈ {0,01; 0,1; 1; 10}.
  * Random Forest: Gini; 200 ağaç, `max_features=sqrt`. Izgara: max_depth ∈ {12, 24} × min_samples_leaf ∈ {5, 20}.
  * XGBoost: `binary:logistic` log-loss, hist, subsample = colsample = 0,8, erken durdurma 50 tur. UCI ızgarası: derinlik {4, 6, 8} × öğrenme oranı {0,05; 0,1}, en çok 2.000 ağaç. ACS'de CPU süresi nedeniyle daraltılmış ızgara: derinlik {4, 6, 8}, oran 0,1, en çok 1.000 ağaç.
  * 1B CNN: girdi vektörü tek kanallı dizi gibi işlenir. Conv1d(1→16, k=5) → ReLU → MaxPool(4) → Conv1d(16→32, k=5) → ReLU → AdaptiveMaxPool(16) → FC 512→64 → Dropout 0,2 → FC 64→1. Kayıp BCEWithLogits, Adam, batch 512, en çok 20 epok, sabır 3. Izgara: lr ∈ {1e-3, 3e-4}.
* Seçim ölçütü `tune` ROC-AUC'sidir (tohum 0); diğer tohumlar aynı ayarla eğitilir. F1/Precision/Recall eşiği `tune` kümesinde F1'i en büyükleyen eşiktir; Accuracy 0,5 eşiğiyle hesaplanır.

## 3. Temel bulgular

Tüm sayılar 9 Aralık 2026 çalıştırmasından (Faz 1 bölmesi, UCI izleme penceresi 750) alınmıştır.

### 3.1 Model performansı (3 tohum ortalaması, dağıtım içi test → doğal kayma)

| Görev | LR AUC | RF AUC | XGB AUC | CNN AUC | XGB Acc | Doğal kayma (XGB AUC / Acc) |
|---|---|---|---|---|---|---|
| ACSIncome | 0,900 | 0,889 | **0,911** | 0,900 | 0,838 | 2018 CA: 0,896 / 0,811 · 2014 MI: 0,893 / 0,810 · 2018 MI: 0,882 / 0,801 |
| ACSEmployment | 0,863 | 0,891 | **0,894** | 0,892 | 0,811 | 2018 CA: 0,901 / 0,820 · 2014 MI: 0,901 / 0,823 · 2018 MI: 0,906 / 0,827 |
| UCI Readmission | 0,713 | **0,732** | 0,723 | 0,671 | 0,917 | Yatış kaynağı 7: 0,663 / 0,883 |

* ACS görevlerinde XGBoost, UCI'de Random Forest en iyi modeldir; UCI'de RF ile XGBoost arasındaki fark 0,009 AUC'dir. Tohumlar arası standart sapma ≤ 0,006 AUC'dir. Ayrıntılı tablo (tüm metrikler, ort ± std): `tables/tablo_model_test_ort_std.md`.
* "Uygun olmayan" 1B CNN, ACS görevlerinde ağaç modellerine yakın kalmış, küçük ve yüksek boyutlu UCI görevinde belirgin biçimde geride kalmıştır (0,671'e karşı RF 0,732).
* RF en kötü kalibre edilmiş modeldir (ACSIncome ECE 0,094; XGB 0,006). Kalibrasyon doğal kaymada bozulmaktadır (ACSIncome 2014 MI'de XGB ECE 0,089).
* ACS'deki doğal kaymalarda XGB AUC en fazla 0,029 (2018 MI) düşmektedir; ACSEmployment'ta MI ve 2018 bağlamlarında performans ID'den bile yüksektir.

### 3.2 Literatürle karşılaştırma

| Çalışma | Veri / protokol | Bildirilen | Bizim sonuç | Yorum |
|---|---|---|---|---|
| Ding ve ark. 2021 (Folktables) | ACSIncome, ABD geneli 2018 | LR %77,1; GBM %79,7; eyalet bazlı GBM %82,8 | CA 2014 ID: LR %82,8; XGB %83,8 | Tek eyalet ve farklı yıl. Bizim değerler eyalet bazlı GBM ile uyumlu. |
| Ding ve ark. 2021 | ACSEmployment, ABD geneli 2018 | LR %74,3; GBM %78,5 | LR %77,9; XGB %81,1 | Aynı sıralama (GBM > LR). |
| Ding ve ark. 2021 | Zamansal kayma | "doğruluk zamanla hafifçe düşer" | ACSIncome 2014→2018 CA (XGB): −2,7 puan Acc, −0,015 AUC | Nitel olarak uyumlu. |
| Emi-Johnson ve Nkrumah 2025 | UCI, 80/20 | XGB AUC 0,667; LR 0,642; RF 0,630; DNN 0,579 | ID: RF 0,732; XGB 0,723; LR 0,713; CNN 0,671 | Ağaç modelleri önde, sinir ağı en kötü; RF ile XGB'nin sırası farklı (fark 0,009). |
| Gardner ve ark. 2023 (TableShift) | Readmission, yatış kaynağı kayması | Kayma farkı ≈ −5,9 puan Acc | XGB −3,4 puan Acc (0,917→0,883), −0,06 AUC | Resmi bölme değil. Pozitif oran 0,084→0,117 olduğundan Acc farkı etiket kaymasını da içerir. |
| Rabanser ve ark. 2019 | Görüntü verisi | BBSD ve alan sınıflandırıcı en iyi | BBSD en iyi tek sinyal (0,813); alan sınıflandırıcı 0,696 | BBSD kısmen doğrulandı. |
| Mougan ve ark. 2022 | Tablosal, açıklama kayması | Açıklama kayması girdi kaymasından daha iyi | SHAP 0,716, ESD 0,701; girdi tabanlı sinyallerle benzer | **Doğrulanmadı.** Kısayolda açıklama sinyalleri daha zayıf (0,70/0,75). |

### 3.3 İzleme sinyalleri: genel sıralama (LOSO, δ = %5)

| Yöntem | Bozulma AUROC [%95 GA] | Bozulmayan pencerede alarm | ID yanlış alarm (düzey 0) | Erken/zamanında |
|---|---|---|---|---|
| **Sabit ağırlıklı birleşim (ort. z)** | **0,819** [0,783–0,855] | 0,57 | 0,17 | %56 |
| BBSD (çıktı KS) | 0,813 [0,773–0,850] | 0,37 | 0,04 | %50 |
| Kayma türüne duyarlı (en iyi-3) | 0,796 [0,757–0,834] | 0,49 | 0,15 | %48 |
| KS (sayısal) | 0,744 | 0,34 | 0,05 | %34 |
| Entropi / Güven düşüşü | 0,736 / 0,733 | 0,45 / 0,46 | 0,11 / 0,14 | %43 / %46 |
| Wasserstein / PSI | 0,735 / 0,731 | 0,40 / 0,56 | 0,14 / 0,21 | %39 / %45 |
| SHAP kayması / ESD | 0,716 / 0,701 | 0,38 / 0,35 | 0,12 / 0,06 | %42 / %39 |
| Alan sınıflandırıcı | 0,696 | 0,46 | 0,09 | %36 |
| ATC | 0,693 | 0,35 | 0,14 | %39 |
| Açıklama–bağımlılık uyuşmazlığı | 0,563 | 0,18 | 0,05 | %19 |
| Öğrenilmiş genel birleşim (LR) | 0,510 | 0,19 | 0,09 | %6 |
| Kayma türüne duyarlı (LR uzmanlar) | 0,432 | 0,19 | 0,08 | %10 |

Sabit ağırlıklı birleşim, 14 karşılaştırmanın 10'unda Holm düzeltmesi sonrasında anlamlı olarak daha iyidir (p_Holm < 0,01). BBSD, güven düşüşü, entropi ve PSI'den farkı anlamlı değildir (BBSD ile p_Holm = 1,00; birleşim BBSD'yi eşleşmelerin yalnız %39'unda geçer; `tables/tablo_wilcoxon.md`). Doğruluk tabanlı bozulma tanımıyla sabit birleşim 0,838, en iyi-3 birleşim 0,841, BBSD 0,820'dir (`results/dogruluk_tabanli_auroc.csv`).

### 3.4 Senaryoya göre bozulma AUROC'si (seçilmiş)

| Sinyal | Kovaryat | Eksik | Gürültü | Alan (UCI) | Kavram | Kısayol |
|---|---|---|---|---|---|---|
| Güven düşüşü | 0,95 | 0,76 | 0,62 | 0,73 | 0,53 | **0,99** |
| BBSD | 0,97 | 0,90 | 0,90 | 0,75 | 0,46 | 0,98 |
| PSI | 0,96 | **0,93** | 0,92 | **0,76** | 0,52 | **0,50** |
| Alan sınıflandırıcı | 0,95 | 0,64 | 0,78 | 0,74 | 0,52 | 0,78 |
| SHAP kayması | 0,94 | 0,77 | 0,91 | 0,73 | 0,43 | 0,70 |
| Açıkl.–bağımlılık | 0,57 | 0,69 | 0,55 | 0,69 | 0,49 | 0,48 |
| Sabit birleşim | 0,96 | 0,88 | **0,93** | 0,75 | 0,49 | 0,97 |

ACS zamansal ve coğrafi kaymalarında hiçbir pencerede AUC %5'ten fazla düşmediği (en fazla %3,9) için δ = %5'te AUROC tanımsızdır. Bu senaryolarda verilen her alarm yanlış alarmdır (§3.5).

### 3.5 Hipotezlere yanıt

* **H1 (gürültü ve eksik veride güven ve kalibrasyon sinyalleri, veri kayması sinyallerinden önce uyarır): desteklenmedi.** Gürültüde güven düşüşünün AUROC'si 0,62, PSI'nin 0,92'dir. Eksik veride 0,76'ya karşı 0,93'tür. Gürültüde ortalama uyarı önceliği de veri kayması ailesinde daha yüksektir (1,85 adıma karşı 1,19). İstisna, çıktı dağılımına dayanan BBSD'dir (0,90).
* **H2 (kavram ve kısayol kaymasında veri kayması sinyalleri başarısız olur, açıklama–bağımlılık uyuşmazlığı daha bilgilidir): kısmen desteklendi.**
  * Kavram kaymasında tüm etiketsiz sinyaller şans düzeyindedir (0,43–0,53). Girdi dağılımı değişmediği için bu beklenen bir negatif sonuçtur.
  * Kısayol kaymasında PSI başarısızdır (0,50), ancak güven ve ATC sinyalleri neredeyse mükemmeldir (0,99).
  * Açıklama–bağımlılık uyuşmazlığı her iki senaryoda da bilgi taşımamaktadır (0,49 ve 0,48). **RQ2'ye yanıt olumsuzdur.**
* **H3 (kayma türüne duyarlı birleşim en iyi tek sinyali anlamlı biçimde geçer): desteklenmedi.**
  * Görülmemiş kayma türünde (LOSO) en iyi sonucu basit sabit ağırlıklı ortalama vermiştir (0,819). Bu sonuç BBSD'den (0,813) anlamlı olarak farklı değildir (p_Holm = 1,00).
  * Kayma türü sınıflandırıcısı görülmemiş türleri yanlış eşlediği için (ör. gürültü %1,5, kavram ve alan %0 doğru) öğrenilmiş LR birleşimleri şansın altına düşmüştür. Monoton "en iyi-3 sinyal" varyantı 0,789'a ulaşmış ancak sabit birleşimin gerisinde kalmıştır.
  * LODO'da (veri seti dışarıda) PSI (0,797) ve sabit birleşim (0,775) öndedir.
* **Ana pratik bulgu: kayma tespiti zarar tespiti değildir.**
  * Veri kayması sinyalleri, performansın bozulmadığı pencerelerin %34–56'sında alarm vermiştir. Bu pencerelerin çoğu ACS doğal kaymaları ve kovaryat kaymasıdır.
  * Trafik ışığı çıktısında bozulma olmayan pencerelerin %60'ı kırmızıdır.
* **Eşik kalibrasyonu:** Eşik pencereleri, referansa girmeyen `calib` satırları ile ayrı hasta/kişi grubundan gelen `tune` satırlarının birleşiminden tekrarsız çekilir (16 Ara düzeltmesi; etiket kullanılmaz). Nominal %5 hedefte, bağımsız ID havuzunda (`test`, düzey 0) gözlenen yanlış alarm ACS'de ortalama %6,2 ve %6,5'tir. UCI'de ortalama %20,1'dir (PSI %53, Wasserstein %40; BBSD %3,0); eşikler yalnız `calib`'den alındığında bu oran %28,7 idi. Tek sinyal bozulma AUROC değerleri bu değişiklikten etkilenmez. UCI'deki kalan fark küçük hasta havuzları (~2.300 satır) arasındaki farktan kaynaklanır; pratikte eşiklerin ayrı bir ID havuzunda doğrulanması gerekir.

### 3.6 Literatürdeki model tercihlerinin sınanması (`src/evaluation/literatur_deneyleri.py`)

* **Dengesizlik (UCI, 3 tohum):** SMOTE ve sınıf ağırlıklandırma hiçbir modelde ROC-AUC'yi artırmadı (XGB 0,721 → SMOTE 0,713, ağırlık 0,686; RF 0,735 → 0,693 / 0,729). ECE temel modellerde 0,006–0,028 iken sınıf ağırlıklandırmada 0,26–0,35'e, LR/RF SMOTE'ta 0,21–0,33'e çıktı (XGB SMOTE 0,011). Ana deneydeki tercih (önlem yok, F1 eşiği `tune`'da) korundu. `tables/tablo_literatur_dengesizlik.md`
* **Kalibrasyon (UCI + ACSIncome):** Platt/izotonik, RF'nin dağıtım içi ECE'sini düzeltti (ACSIncome 0,094 → 0,009). Doğal kaymada ECE yüksek kaldı (ACSIncome XGB 0,063). `tables/tablo_literatur_kalibrasyon.md`
* **SHAP (UCI XGB):** `discharge_disposition_id` %23,1, `number_inpatient` %22,2, `payer_code` %7,8. Alloghani ve ark. 2019 ile uyumlu. `tables/tablo_literatur_shap.md`

### 3.7 Hoca kılavuzu için ek çıktılar (`src/evaluation/ek_ciktilar.py`)

* `figures/sekil_is_akisi.png`: genel iş akışı, bölmeler ve sızıntı önlemi.
* `figures/sekil_mimariler.png`: dört modelin blok diyagramı (giriş boyutu d: ACSIncome 754, ACSEmployment 98, UCI 2.011).
* `figures/sekil_karmasiklik_matrisleri.png`, `tables/tablo_karmasiklik.md`: test kümesi, tohum 0, `tune` eşiği.
* `tables/tablo_tahmin_ornekleri.md`: XGBoost'un en emin doğru/yanlış tahmin örnekleri.
* `tables/tablo_deney_duzenegi.md`: yazılım, kütüphane sürümleri, donanım ve eğitim parametreleri.
* `tables/tablo_model_test_ort_std.md`: tüm modeller, tüm metrikler, 3 tohum ort ± std.

## 4. Sapmalar ve sınırlılıklar (raporda dürüstçe belirtilmeli)

1. **İkinci TableShift görevi ve resmi bölmeler yapılamadı.** Çalışma ortamı census.gov, UCI ve TableShift sunucularına erişemedi. Veriler sizin bilgisayarınızdaki Faz 1 klasöründen alındı. UCI bölmesi TableShift'in resmi bölmesi değildir. Bunu tamamlamak için TableShift verisinin (ör. resmi `tableshift` paketiyle) sizin bilgisayarınızda indirilmesi gerekir.
2. Eğitim en çok 100.000 satırla sınırlandı. ACS'de XGBoost ızgarası daraltıldı.
3. RF için SHAP değerleri yaklaşık Saabas yöntemiyle hesaplandı (`approximate=True`). XGB'de kesin TreeSHAP, LR'de doğrusal SHAP kullanıldı. Açıklama sinyalleri her pencerede 400 satırlık alt örnek üzerinde hesaplandı.
4. Eksik veri kayması yalnızca MCAR'dır, MAR denenmemiştir. Kavram kayması sentetiktir (alt uzayda etiket çevirme).
5. Eşik pencereleri ilk denemede tekrarlı bootstrap ile çekildi. Tekrarlı satırlar PSI ve alan sınıflandırıcıyı yapay olarak şişirdiği için, eşik pencereleri tekrarsız alt örneklemeyle (m-out-of-n) yeniden üretildi.
6. Kayma türüne duyarlı birleşimin LR-uzman sürümü LOSO'da şansın altında kaldı. Sinyallerin hepsi "yüksek = alarm" yönlü olduğu için negatif ağırlık içermeyen "en iyi-3 sinyal" varyantı eklendi. İki sürüm de raporlandı.
7. Bozulma ölçütü pencere ROC-AUC'sidir. UCI'de 750 satırlık pencerede (~60 pozitif) AUC gürültülüdür. Doğruluk tabanlı tanımla sonuçlar `results/dogruluk_tabanli_auroc.csv` dosyasındadır (sabit birleşim 0,836, BBSD 0,820).
8. **UCI'de Faz 1 bölmesi kullanıldı:** eğitim 27.281 kayıt; `tune` / `calib` / `test` 2.243 / 2.312 / 2.279 kayıt (test kümesinde 191 pozitif). Bu nedenle UCI izleme penceresi 1.500 yerine 750 satırdır (yöntem değişikliği) ve UCI'de bağımsız ID havuzundaki yanlış alarm oranı nominal %5'in üstündedir (eşik havuzu düzeltmesinden sonra ortalama %20,1, önce %28,7; §3.5).
9. **Eşik havuzu (16 Ara):** UCI'deki yüksek yanlış alarm nedeniyle eşik pencereleri `calib` kalanı ∪ `tune` havuzundan yeniden üretildi (`src/signals/drift_signals.py`, `--id-only`). Kayma pencereleri değişmedi.
10. Ön işleme 100.000 satırlık alt örneklemde öğrenildiği için ACSIncome one-hot boyutu 754'tür (Faz 1'de tüm eğitim kümesinde 757).

## 5. Klasör yapısı

```
src/                                   (depo kökü; Faz 1 yapısına göre 5 aşama)
  config.py                            yollar, görev tanımları, bölme yükleme
  data/preprocessing.py                1) Faz 1 ön işleme hattı (Faz 1 ve 2 ortak)
  data/data_tasks.py                   1) görev bölmeleri
  models/train_models.py               2) LR / RF / XGB / 1B CNN eğitimi, ızgara araması, metrikler
  models/model_architectures.py        2) Faz 1 model planı → gerçek tanımlar
  shifts/controlled_shifts.py          3) 7 kayma üreteci (kontrollü + doğal)
  signals/drift_signals.py             4) 11 sinyal + izleme benchmark'ı
  evaluation/analysis.py               5) erken uyarı, birleşimler, Wilcoxon/Holm, LOSO/LODO, şekiller
  evaluation/extra_figures.py          5) CNN öğrenme eğrileri, güvenilirlik diyagramları
  evaluation/ek_ciktilar.py            5) karmaşıklık matrisi, örnek tahminler, iş akışı/mimari şekilleri
  evaluation/literatur_deneyleri.py    5) SMOTE, kalibrasyon, SHAP (literatür)
  evaluation/ek_dogrulama.py           5) 5 katlı çapraz doğrulama, UCI ölüm/bakımevi duyarlılığı
requirements.txt                       paket sürümleri (depo kökü)
faz2/outputs/
  FAZ2_SONUCLAR.md        bu belge
  run_all.bat / run_all.sh  tüm deneyleri sırayla çalıştırır
  kurulum.bat / demo_ac.bat  Windows kurulumu ve canlı demo
  notebooks/              adım adım demo not defteri (proje_demo.ipynb)
  results/                CSV/JSON sonuçlar, pencereler/*.parquet (16.200 pencere)
  tables/                 Markdown tablolar (makaleye aktarılabilir)
  figures/                PNG şekiller (200 dpi)
```
