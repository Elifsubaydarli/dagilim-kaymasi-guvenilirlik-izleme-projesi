%baslik_tr: Kayma Tespiti Zarar Tespiti Değildir: Tablosal Veride Güven, Veri Kayması ve Açıklama Sinyallerinin Erken Uyarı Performansının Karşılaştırmalı Analizi
%baslik_en: Shift Detection Is Not Harm Detection: A Comparative Analysis of Confidence, Data-Drift and Explanation Signals for Early Warning on Tabular Data
%yazar: Elif Su Baydarlı | Yapay Zeka ve Makine Öğrenmesi Bölümü | Konya Teknik Üniversitesi | Konya, Türkiye | f241230017@ktun.edu.tr
%yazar: Zehra Akgül | Yapay Zeka ve Makine Öğrenmesi Bölümü | Konya Teknik Üniversitesi | Konya, Türkiye | f241230036@ktun.edu.tr
%ozet: Dağıtıma alınmış makine öğrenmesi modellerinin performansı, girdi dağılımı eğitim dağılımından uzaklaştığında çoğu zaman sessizce düşer ve gerçek etiketler bu düşüşü ancak gecikmeyle gösterir. Bu çalışmada tablosal sınıflandırma modellerinde performans bozulmasını etiket beklemeden yakalamak için önerilen üç sinyal ailesi (güven/belirsizlik, veri kayması ve açıklama kayması) ortak bir erken uyarı protokolünde karşılaştırılmıştır. Folktables ACSIncome ve ACSEmployment görevleri ile UCI Diabetes 130-US Hospitals yeniden yatış görevinde Lojistik Regresyon, Random Forest, XGBoost ve uygun olmayan mimari kontrolü olarak bir 1B CNN eğitilmiştir. Kovaryat, eksik veri, gürültü, kavram ve kısayol kaymaları altı şiddet düzeyinde üretilmiş, zamansal, coğrafi ve kurumsal doğal kaymalar da eklenmiştir. 54 izleme kurulumunda 16.200 pencere üzerinde 11 etiketsiz sinyal ve 4 birleşim yöntemi %5 yanlış alarm oranına kalibre edilmiş eşiklerle değerlendirilmiştir. ACS görevlerinde XGBoost (0,911; 0,894), UCI görevinde test kümesinde Random Forest (0,732), hasta bazlı 5 katlı çapraz doğrulamada XGBoost (0,699) en yüksek ROC-AUC değerine ulaşmış, iki model arasındaki fark katlar arası değişkenliğin içinde kalmıştır. İzlemede en iyi sonucu sinyallerin sabit ağırlıklı ortalaması (bozulma AUROC 0,819) ve model çıktısı üzerinde KS testi olan BBSD (0,813) vermiş, aralarındaki fark anlamlı bulunmamıştır. Kayma türünü öğrenen birleşimler görülmemiş kayma türlerine genellenememiş, veri kayması sinyalleri ise bozulma olmayan pencerelerin %34–56'sında alarm üretmiştir. Bulgular, tablosal izlemede asıl zorluğun kaymayı bulmak değil, zararlı kaymayı zararsız olandan ayırmak olduğunu göstermektedir.
%anahtar: dağılım kayması; model izleme; erken uyarı; tablosal veri; açıklanabilirlik; kalibrasyon
%abstract: Deployed machine learning models often degrade silently when the input distribution moves away from the training distribution, and ground-truth labels reveal the degradation only after a delay. We compare three families of label-free monitoring signals (confidence/uncertainty, data drift and explanation shift) under a common early-warning protocol for tabular classifiers. Logistic Regression, Random Forest, XGBoost and a deliberately ill-suited 1D CNN were trained on the Folktables ACSIncome and ACSEmployment tasks and on the UCI Diabetes 130-US Hospitals readmission task. Covariate, missing-value, noise, concept and shortcut shifts were generated at six severity levels, and natural temporal, geographic and institutional shifts were added. Across 54 monitoring setups and 16,200 windows, 11 label-free signals and 4 fusion methods were evaluated with thresholds calibrated to a 5% in-distribution false-alarm rate. XGBoost achieved the highest ROC-AUC on the ACS tasks (0.911, 0.894) and, on the UCI task, Random Forest on the test set (0.732) and XGBoost in patient-grouped 5-fold cross-validation (0.699), the difference lying within the fold-to-fold variation. For monitoring, a fixed-weight average of all signals (degradation AUROC 0.819) and black-box shift detection on model outputs (BBSD, 0.813) performed best, with no significant difference between them. Fusion schemes that learn the shift type failed to generalise to unseen shift types, and data-drift signals raised alarms in 34–56% of windows without any degradation. The results indicate that the central difficulty in tabular monitoring is not detecting shift but separating harmful shift from benign shift.
%keywords: distribution shift; model monitoring; early warning; tabular data; explainability; calibration

# Giriş

Makine öğrenmesi modelleri, eğitim verisi ile dağıtım ortamındaki verinin aynı dağılımdan geldiği varsayımıyla geliştirilir. Uygulamada bu varsayım sık sık bozulur: nüfus yapısı yıllar içinde değişir, bir model başka bir bölgede ya da başka bir hastanede kullanılır, veri hattında bir alan boş gelmeye başlar veya eğitimde etiketle tesadüfen ilişkili olan bir özellik bu ilişkisini yitirir [1], [2]. Bu değişimlerin ortak adı dağılım kaymasıdır. Kaymanın en sinsi yanı, modelin hata yaptığını gösteren gerçek etiketlerin çoğu zaman haftalar veya aylar sonra gelmesidir. Bu nedenle uygulayıcılar, performans bozulmasını etiket beklemeden haber verecek sinyallere ihtiyaç duyar.

Literatürde bu amaçla üç sinyal ailesi öne çıkmaktadır. Birinci aile modelin kendi çıktısına bakar: ortalama güvenin düşmesi, tahmin entropisinin artması [3], model çıktılarının dağılımının referanstan uzaklaşması (BBSD) [4], [5] ve güven eşiğiyle doğruluğu tahmin eden ATC [6]. İkinci aile girdileri karşılaştırır: PSI, Kolmogorov–Smirnov ve Wasserstein mesafeleri ile referans ve yeni veriyi ayırt etmeye çalışan alan sınıflandırıcısı [4]. Üçüncü aile modelin açıklamalarındaki değişimi izler [7]. Kalibrasyon ölçütleri [8] ise etiket gerektirdiği için gecikmeli bir referans işlevi görür.

Bu ailelerin her biri ayrı ayrı çalışılmış olsa da üç boşluk dikkat çekmektedir. Birincisi, çalışmaların çoğu görüntü veya metin verisinde yapılmıştır [4], [6], [9], [10]; ağaç tabanlı modellerin baskın olduğu tablosal veride bu sinyallerin nasıl davrandığı daha az bilinmektedir [11], [12]. İkincisi, çoğu çalışma kaymanın var olup olmadığını sorar; oysa uygulayıcı için asıl soru kaymanın modeli bozup bozmadığıdır [13]. Üçüncüsü, sinyallerin kayma türüne göre birleştirilmesi sistematik olarak sınanmamıştır.

Bu çalışma şu araştırma sorularını ele almaktadır. **AS1:** Farklı kayma mekanizmalarında hangi etiketsiz sinyal performans bozulmasını en erken ve en az yanlış alarmla yakalar? **AS2:** Kavram ve kısayol kaymasında açıklama tabanlı sinyaller veri kayması sinyallerinden daha bilgilendirici midir? **AS3:** Kayma türüne duyarlı bir sinyal birleşimi en iyi tek sinyali anlamlı biçimde geçer mi? Proje önerisinde bunlara karşılık üç hipotez belirlenmiştir. **H1:** Gürültü ve eksik veri kaymalarında güven sinyalleri veri kayması sinyallerinden önce uyarır. **H2:** Kavram ve kısayol kaymasında veri kayması sinyalleri başarısız olur, açıklama–bağımlılık uyuşmazlığı daha bilgilidir. **H3:** Kayma türüne duyarlı birleşim en iyi tek sinyali anlamlı biçimde geçer.

Çalışmanın katkıları şunlardır: (i) iki kaynaktan üç tablosal görev, dört model, sekiz kayma senaryosu (beş kontrollü, üç doğal) ve 11 etiketsiz sinyali tek bir protokolde birleştiren, tamamen yeniden üretilebilir bir karşılaştırma düzeneği; (ii) sinyallerin kayma varlığına göre değil performans bozulmasına göre, %5 nominal yanlış alarm oranına kalibre edilmiş eşiklerle değerlendirilmesi; (iii) kayma türüne duyarlı birleşimin ve açıklama–bağımlılık uyuşmazlığı sinyalinin görülmemiş kaymalara genellenemediğini gösteren iki negatif sonuç; (iv) doğal kaymalarda veri kayması sinyallerinin güçlü alarm verdiği ancak performansın neredeyse hiç düşmediği gözlemine dayanan "kayma tespiti zarar tespiti değildir" bulgusu.

# Literatür Taraması

## Dağılım kayması türleri ve tablosal karşılaştırmalar

Moreno-Torres ve ark. [2] dağılım kaymasını kovaryat kayması (P(X) değişir, P(Y∣X) sabit), etiket kayması (P(Y) değişir) ve kavram kayması (P(Y∣X) değişir) olarak sınıflandırmıştır. Akış verisi literatürü kavram kaymasını ayrıntılı olarak incelemiştir [14], [15]. Kısayol öğrenmesi, modelin eğitimde etiketle tesadüfen ilişkili bir özelliğe dayanması ve bu ilişki bozulduğunda başarısız olmasıdır [16]. Liu ve ark. [17], tablosal veride performans düşüşlerinin büyük kısmının P(Y∣X) değişiminden kaynaklandığını göstermiştir. Ding ve ark. [11] ACS PUMS verisinden Folktables paketini ve ACSIncome, ACSEmployment görevlerini tanımlamış, Gardner ve ark. [12] ise TableShift ile 15 tablosal görevde alan kaymasını karşılaştırmıştır; bu görevlerden biri bu çalışmada kullanılan UCI Diabetes yeniden yatış verisidir [18]. Grinsztajn ve ark. [19], tablosal veride ağaç tabanlı modellerin derin öğrenmeyi hâlâ geçtiğini göstermiştir. Bu çalışmalar model sağlamlığını ölçmekte, ancak etiketsiz izleme sinyallerini değerlendirmemektedir.

## Etiketsiz kayma tespiti ve açıklama tabanlı izleme

Rabanser ve ark. [4] görüntü verisinde model çıktısı üzerinde tek değişkenli testler yapan BBSD yaklaşımının [5] en iyi yöntemler arasında olduğunu bulmuştur. Garg ve ark. [6] ATC yöntemini, Guillory ve ark. [20] güven farkı ile doğruluk değişimi ilişkisini, Ovadia ve ark. [9] ise kayma altında belirsizlik ve kalibrasyonun bozulmasını incelemiştir. Ginsberg ve ark. [13] yalnızca "zararlı" kovaryat kaymasını hedefleyen bir test, Amoukou ve ark. [37] hata tahmincisi ile ardışık zararlı kayma tespiti, Białek ve ark. [38] ise ACS verisinde etiketsiz performans tahmini önermiştir. Açıklama tarafında SHAP [21] ve TreeSHAP [22] yaygındır; Mougan ve ark. [7] açıklama dağılımındaki değişimi ölçen Açıklama Kayması Dedektörü'nü (ESD) önermiştir. Permütasyon tabanlı önem [23] ve üretim sistemleri için kural tabanlı veri denetimleri [24] de kullanılmaktadır.

Tablo I incelenen çalışmaların bir bölümünü özetlemektedir. Tablosal veride üç sinyal ailesini birden, birden çok kayma mekanizması altında ve performans bozulmasına göre kalibre edilmiş eşiklerle karşılaştıran bir çalışma bulunmamaktadır.

!tab[full] Literatür matrisi (G: güven, K: kalibrasyon, V: veri kayması, A: açıklama; "Zarar odaklı": performans bozulmasına göre değerlendirme)
| Çalışma | Veri tipi | Kayma türleri | Sinyal aileleri | Zarar odaklı | Eşik / erken uyarı | Birleşim |
|---|---|---|---|---|---|---|
| Rabanser ve ark. 2019 [4] | Görüntü | Sentetik, çoklu | G (BBSD), V | Kısmen | Hayır | Hayır |
| Garg ve ark. 2022 [6] | Görüntü, metin | Doğal, sentetik | G (ATC) | Evet | Hayır | Hayır |
| Ovadia ve ark. 2019 [9] | Görüntü, metin | Bozulma, OOD | G, K | Evet | Hayır | Hayır |
| Ginsberg ve ark. 2023 [13] | Görüntü, tablosal | Kovaryat | G | Evet | Test | Hayır |
| Mougan ve ark. 2022 [7] | Tablosal | Kovaryat, kavram | V, A | Kısmen | Hayır | Hayır |
| Ding ve ark. 2021 [11] | Tablosal (ACS) | Zamansal, coğrafi | Yok | Evet | Hayır | Hayır |
| Gardner ve ark. 2023 [12] | Tablosal (15 görev) | Doğal alan | Yok | Evet | Hayır | Hayır |
| Liu ve ark. 2023 [17] | Tablosal | X ve Y∣X kayması | Yok | Evet | Hayır | Hayır |
| Gama ve ark. 2014 [14] | Akış | Kavram | Etiketli hata | Evet | Evet | Topluluk |
| Amoukou ve ark. 2024 [37] | Tablosal, görüntü | Kovaryat, etiket, doğal | G (hata tahmincisi) | Evet | Ardışık test | Hayır |
| Białek ve ark. 2025 [38] | Tablosal (ACS) | Kovaryat | G (performans tahmini) | Evet | Hayır | Hayır |
| **Bu çalışma** | **Tablosal (3 görev)** | **5 kontrollü + 3 doğal** | **G, V, A (+K)** | **Evet** | **Evet (%5 FPR)** | **Evet** |

## Aynı veri setleriyle yapılan model çalışmaları

Ding ve ark. [11], ABD geneli 2018 ACSIncome verisinde Lojistik Regresyon için %77,1, gradyan artırmalı ağaçlar (GBM) için %79,7, eyalet bazında eğitilmiş GBM için yaklaşık %82,8 doğruluk raporlamıştır; ACSEmployment'ta değerler LR'de %74,3, GBM'de %78,5'tir. UCI Diabetes verisinde [32] Alloghani ve ark. [33] altı sınıflandırıcı arasında Naive Bayes (AUC 0,640) ve Random Forest'ı (0,602) öne çıkarmış, Cui ve ark. [34] SMOTE ve genetik algoritmayla ayarlanmış SVM ile dengelenmiş bir alt kümede %81,0 doğruluk bildirmiştir. Shang ve ark. [35] Random Forest'ın, Cuong ve Wang [42] LR, ANN, NB, SVM ve XGBoost arasında XGBoost'un, Liu ve ark. [36] ise Random Forest ve XGBoost'un öne çıktığını raporlamıştır. Emi-Johnson ve Nkrumah [25], katmanlı %80/%20 bölmeyle XGBoost için 0,667, LR için 0,642, RF için 0,630 ve derin sinir ağı için 0,579 ROC-AUC bildirmiş ve modeli SHAP ile yorumlamıştır. Strack ve ark. [18] HbA1c ölçümünün yeniden yatışla ilişkisini incelemiş, Gardner ve ark. [12] yatış kaynağına göre tanımlanan alan kaymasında yaklaşık 5,9 puanlık doğruluk düşüşü bildirmiştir. Bu değerler Bölüm VI'da sonuçlarımızla karşılaştırılmaktadır.

# Veri Setleri ve Keşifsel Analiz

## Veri setleri ve problem tanımı

Problem, tablosal veride ikili sınıflandırma ve bu sınıflandırıcıların dağılım kayması altında etiketsiz izlenmesidir. Kullanılan iki veri kaynağı da yapay olarak üretilmemiş, literatürde yaygın kullanılan kamuya açık verilerdir.

**ACS PUMS (Folktables).** ABD Nüfus Bürosu'nun Toplum Araştırması 1 yıllık kişi düzeyi PUMS verisi [40], Folktables 0.0.12 paketiyle [11], [39] standart görev tanımlarına göre işlenmiştir. ACSIncome'da hedef yıllık gelirin 50.000 doları geçmesi (2 sayısal + 8 kategorik özellik), ACSEmployment'ta kişinin çalışıyor olmasıdır (1 sayısal + 15 kategorik özellik). Faz 1'de olduğu gibi Folktables'ın standart ACSEmployment tanımı (CA 2014'te 372.553 kayıt) kullanılmıştır. Kaynak dağılım 2014 Kaliforniya (CA) verisidir. Doğal kaymalar için 2018 CA (zamansal), 2014 Michigan (MI, coğrafi) ve 2018 MI (zamansal ve coğrafi) kullanılmıştır.

**UCI Diabetes 130-US Hospitals.** 1999–2008 yılları arasında 130 ABD hastanesindeki 101.766 diyabetik hasta yatışını (71.518 benzersiz hasta, 50 sütun) içeren veri [18], [32] UCI Machine Learning Repository sürümüyle kullanılmıştır. Hedef 30 gün içinde yeniden yatıştır (`readmitted == "<30"`; ham veride 11.357 pozitif, 35.545 ">30", 54.864 "NO"). `race` alanı eksik 2.273 kayıt çıkarıldıktan sonra 99.493 kayıt (69.668 hasta) kalmış, bunların 11.169'u (%11,23) pozitiftir. 29.825 kayıt daha önce görülen bir hastanın tekrar yatışı olduğu için satır bazlı rastgele bölme sızıntıya yol açar; bu nedenle bölme hasta bazlı yapılmıştır. TableShift'teki alan tanımına [12], [41] uygun olarak yatış kaynağı acil servis olan (`admission_source_id = 7`) kayıtlar alan dışı (OOD) bağlam olarak ayrılmıştır. Modelde 8 sayısal ve 37 kategorik özellik kullanılmış, one-hot kodlama sonrası girdi boyutu 2.011'e çıkmıştır.

## Keşifsel veri analizi

Tüm görevler etiketlidir. ACS görevleri görece dengelidir (pozitif oranı ACSIncome'da 0,355, ACSEmployment'ta 0,431). UCI görevi ise belirgin biçimde dengesizdir (0,079); bu nedenle doğruluk yanıltıcıdır ve ana ölçüt olarak ROC-AUC, yardımcı olarak PR-AUC ve F1 kullanılmıştır. Doğal kayma bağlamlarında pozitif oran da değişmektedir (ör. ACSIncome 2018 CA'da 0,411, 2014 MI'de 0,284; UCI acil servis bağlamında 0,117). Bu, doğal kaymaların kısmen etiket kayması da içerdiğini göstermektedir.

UCI verisinde eksik değerler belirgindir: `weight` alanının %96,93'ü, `max_glu_serum` alanının %94,7'si eksiktir; `A1Cresult`, `medical_specialty` ve `payer_code` alanlarında da yüksek oranda eksiklik vardır (Şekil 1). `weight` özellik setine alınmamış, `race` alanı eksik 2.273 kayıt çıkarılmış, diğer eksik değerler ayrı bir "Eksik" kategorisi olarak ele alınmıştır. ACS'de Folktables −1 kodunu eksik değer anlamında kullanır. Bu değerler ayrı bir "Eksik" kategorisi olarak ele alınmıştır. ACS'de pozitif sınıf oranı 2014'ten 2018'e dört bağlamın hepsinde artmış ve CA her yılda MI'dan yüksek kalmıştır.

!fig[full] ../outputs/figures/sekil_faz1_uci_eksik_sinif.png | UCI Diabetes ham verisinde en yüksek eksik değer oranları ve sınıf dağılımı.

# Yöntem

## Genel iş akışı ve veri sızıntısının önlenmesi

Şekil 2 çalışmanın uygulama sırasındaki iş akışını göstermektedir. Ham veriden keşifsel analize, veri bölmeye, ön işlemeye, model eğitimi ve seçimine, teste ve etiketsiz izlemeye kadar her adım tek bir betikle (`run_all.sh`) yeniden üretilebilir. Sızıntıyı önlemek için (i) bölme her şeyden önce yapılmış, (ii) ön işleme parametreleri (medyan, ölçek, kategori sözlüğü) yalnızca eğitim kümesinde öğrenilmiş, (iii) hiperparametre seçimi, erken durdurma ve F1 eşiği yalnızca `tune` kümesinde, izleme eşikleri yalnızca `calib` kümesinde belirlenmiş, (iv) `test` kümesi yalnızca raporlama ve kontrollü kayma pencereleri için kullanılmıştır. UCI'de aynı hastanın kayıtları farklı bölmelere düşmez.

!fig[full] ../outputs/figures/sekil_is_akisi.png | Genel iş akışı (pipeline) ve veri sızıntısını önleme adımları.

## Ön işleme ve veri bölme

Folktables'taki −1 ve UCI'deki "?" değerleri önce NaN'a çevrilmiştir. Sayısal özellikler medyanla doldurulup standartlaştırılmış (StandardScaler), kategorik özellikler doldurulup one-hot kodlanmıştır. Kategorik doldurmada ACSIncome için en sık değer, ACSEmployment ve UCI için ayrı bir "Eksik" kategorisi kullanılmıştır; eğitimde görülmeyen kategoriler sıfır vektörüne eşlenir. Veri artırma veya özellik seçimi uygulanmamıştır.

ACS görevlerinde kaynak veri Faz 1'deki gibi katmanlı olarak %80 eğitim ve %20 iç doğrulama olarak bölünmüş (tohum 42), iç doğrulama kısmı eşit üç parçaya ayrılmıştır: hiperparametre seçimi ve erken durdurma için `tune`, izleme referansı ve eşik kalibrasyonu için `calib`, dağıtım içi test ve kontrollü kaymaların kaynağı için `test`. UCI'de de Faz 1'deki bölme kullanılmıştır: kaynak hastalar hasta kimliğine (`patient_nbr`) göre katmanlı olarak %80 eğitim ve %20 iç doğrulama olarak bölünmüş (tohum 42), iç doğrulama hastaları ACS'deki gibi `tune`, `calib` ve `test` olarak üçe ayrılmıştır. Acil servis bağlamındaki hastalar kaynak bölmelerden tamamen çıkarılmıştır. CPU bütçesi nedeniyle model eğitiminde eğitim kümesi her tohum için katmanlı alt örneklemeyle en fazla 100.000 satırla sınırlandırılmıştır; ACS görevlerinde modeller bu nedenle Tablo II'deki eğitim kümesinin 100.000 satırlık bir alt örneği üzerinde eğitilmiştir.

!tab Bölme büyüklükleri ve pozitif sınıf oranları
| Görev | Eğitim (kullanılan) | Tune / Calib / Test | Pozitif oranı | Doğal kayma bağlamları (n) |
|---|---|---|---|---|
| ACSIncome | 147.152 (100.000) | 12.263 ×3 | 0,355 | 2018 CA 195.665; 2014 MI 47.888; 2018 MI 50.008 |
| ACSEmployment | 298.042 (100.000) | 24.837 ×3 | 0,431 | 2018 CA 378.817; 2014 MI 98.180; 2018 MI 99.419 |
| UCI | 27.281 | 2.243 / 2.312 / 2.279 | 0,079 | Yatış kaynağı 7: 56.632 |

## Modeller ve mimariler

Tebliğde istendiği gibi veri setine uygun olan ve olmayan modeller birlikte eğitilmiştir. Tüm modellerin girdisi ön işlenmiş özellik vektörü, çıktısı ise pozitif sınıf olasılığıdır (tek boyutlu, [0, 1] aralığında); sınıf kararı bir eşikle verilir.

* **Lojistik Regresyon (LR):** Özelliklerin doğrusal birleşimini sigmoid ile olasılığa çevirir. Yorumlanabilir ve iyi kalibre bir taban modeldir. L2 cezalı log-loss, lbfgs çözücü.
* **Random Forest (RF) [26]:** Önyükleme örnekleri ve rastgele özellik alt kümeleriyle kurulan 200 karar ağacının olasılık ortalamasıdır. Bölünme ölçütü Gini safsızlığı, `max_features = sqrt`. Karışık tipli tablosal veride güçlü ve sağlam olduğu için seçilmiştir.
* **XGBoost (XGB) [27]:** Ağaçların bir önceki toplamın hatasını düzeltecek şekilde ardışık eklendiği gradyan artırma yöntemidir. Amaç fonksiyonu `binary:logistic`, histogram tabanlı ağaç kurulumu, `subsample = colsample_bytree = 0,8`, `tune` kaybında 50 tur sabırla erken durdurma. Tablosal veride en güçlü yöntemlerden biri olduğu için seçilmiştir [19].
* **1B Evrişimli Sinir Ağı (CNN):** Uygun olmayan mimari kontrolüdür. Tablosal özelliklerin sıralaması ve yerel komşuluğu olmadığı için evrişimin varsaydığı yerellik bu veride anlamlı değildir. d boyutlu girdi vektörü tek kanallı bir dizi (1×d) olarak verilir: Conv1d(1→16, çekirdek 5) → ReLU → MaxPool(4) → Conv1d(16→32, çekirdek 5) → ReLU → AdaptiveMaxPool(16) → düzleştirme (512) → tam bağlı 512→64 → ReLU → Dropout(0,2) → tam bağlı 64→1. Çıkış katmanı tek nöronlu bir logittir; sigmoid ile pozitif sınıf olasılığına çevrilir.

Şekil 3 dört modelin girişten çıkışa blok şemasını vermektedir.

!fig[full] ../outputs/figures/sekil_mimariler.png | Kullanılan model mimarilerinin blok şemaları (d: one-hot sonrası giriş boyutu; ACSIncome 754, ACSEmployment 98, UCI 2.011).

## Deneysel düzenek ve eğitim parametreleri

Deneyler Python 3.12 ile scikit-learn 1.9 [31], XGBoost 3.4, PyTorch 2.15, SHAP 0.54 ve Folktables 0.0.12 kullanılarak, GPU olmadan CPU üzerinde (Intel Core i5-12450H, 15,7 GB RAM, Windows 11) yapılmıştır. Tüm modellerde kayıp fonksiyonu ikili çapraz entropidir (log-loss): L = −[y log p + (1−y) log(1−p)]. Bu kayıp, olasılık çıktısını doğrudan cezalandırdığı için hem ayrım gücünü hem de kalibrasyonu gözetir ve ikili sınıflandırmada standart tercihtir. RF'de ağaçlar Gini safsızlığıyla kurulur. CNN'de sayısal kararlılık için `BCEWithLogits` kullanılmış, Adam optimize edicisi, yığın boyutu 512, en çok 20 epok ve `tune` kaybında 3 epok sabırla erken durdurma uygulanmıştır; öğrenme oranı planı kullanılmamıştır.

Faz 1'de belirlenen başlangıç ayarlarının (ör. RF için 100 ağaç ve derinlik 15, XGBoost için 150 ağaç) yerine Faz 2'de ızgara araması yapılmıştır. Hiperparametreler Tablo III'teki ızgaralardan ilk tohumda (0) `tune` ROC-AUC'sine göre seçilmiş; diğer iki tohum (1, 2) aynı ayarla eğitilmiştir. Böylece tüm sonuçlar 3 tekrarın ortalaması ± standart sapması olarak verilmiştir. Hiperparametre seçimi, CPU süresini sınırlamak için k katlı çapraz doğrulama yerine eğitimden ayrı tutulan sabit bir `tune` kümesinde yapılmış ve sonuçların değişkenliği 3 tohumla ölçülmüştür. Seçilen ayarların kararlılığı ayrıca eğitim kümesinde 5 katlı çapraz doğrulamayla sınanmıştır: UCI'de katlar hasta kimliğine göre (StratifiedGroupKFold) oluşturulmuş, ACS'de katmanlı katlar 100.000 satırlık eğitim alt örneğinde kullanılmıştır; erken durdurma ve F1 eşiği ana deneydeki gibi `tune` kümesinde belirlenmiştir. Tüm modeller aynı bölmeler, aynı ön işleme ve aynı seçim ölçütüyle eğitildiği için karşılaştırma adildir. ACS'de XGBoost ızgarası CPU süresi nedeniyle daraltılmıştır. Accuracy 0,5 eşiğiyle, F1, kesinlik ve duyarlılık ise `tune` kümesinde F1'i en büyükleyen eşikle hesaplanmıştır.

!tab Hiperparametre ızgaraları ve seçilen değerler (parantezde `tune` ROC-AUC)
| Model | Izgara | ACSIncome | ACSEmployment | UCI |
|---|---|---|---|---|
| LR | C ∈ {0,01; 0,1; 1; 10} | C = 1 (0,901) | C = 10 (0,868) | C = 0,1 (0,683) |
| RF | derinlik {12, 24} × yaprak {5, 20} | 24, 5 (0,892) | 24, 5 (0,895) | 24, 20 (0,688) |
| XGB | derinlik {4, 6, 8} × oran {0,05; 0,1}* | 6, 0,1 (0,912) | 4, 0,1 (0,899) | 6, 0,05 (0,692) |
| CNN | lr ∈ {10^-3^; 3·10^-4^}, 16 kanal | 10^-3^ (0,899) | 10^-3^ (0,897) | 10^-3^ (0,657) |
!not *ACS'de oran 0,1 sabit, en çok 1.000 ağaç; UCI'de en çok 2.000 ağaç.

## Kayma senaryoları

Her senaryoda altı şiddet düzeyi (0 = kayma yok) tanımlanmıştır. Her izleme penceresi ACS'de 1.500, UCI'de 750 satırdır ve ham tablodan üretilir. UCI'de Faz 1 bölmesiyle `calib` ve `test` havuzları yaklaşık 2.300 satır olduğu için 1.500 satırlık pencereler büyük ölçüde aynı satırlardan oluşacaktı; bu nedenle UCI'de pencere küçültülmüştür. Pencereler ham tablodan üretildiği için kayma, gerçek bir veri hattında olduğu gibi ön işlemeden önce gerçekleşir.

* **Kovaryat:** seçili sayısal özelliklerin standartlaştırılmış ortalaması z̄ üzerinden w ∝ exp(λ z̄) ağırlıklı yeniden örnekleme, λ ∈ {0; 0,25; 0,5; 0,75; 1; 1,5}.
* **Eksik veri (MCAR):** tüm hücrelerin r ∈ {0; 0,05; 0,10; 0,20; 0,30; 0,40} oranı rastgele silinir.
* **Gürültü:** sayısal özelliklere 𝒩(0, (σ·s~j~)^2^) gürültü (s~j~: eğitim standart sapması); kategorikler σ/2 olasılıkla rastgele bir kategoriyle değiştirilir, σ ∈ {0; …; 1}.
* **Doğal:** pencerenin α ∈ {0; 0,2; …; 1} oranı doğal hedef bağlamdan gelir (ACS: 2018 CA ve 2014 MI; UCI: yatış kaynağı 7).
* **Kavram:** girdiler değişmeden, ilk sayısal özelliğin medyan üstü alt uzayında etiketlerin α ∈ {0; 0,1; …; 0,5} oranı ters çevrilir (P(Y∣X) değişir).
* **Kısayol:** modeller etiketle P(S = Y) = 0,9 olasılıkla uyuşan sahte bir ikili özellik S ile ayrıca eğitilmiş, izlemede bu uyuşma 0,9'dan 0,5'e düşürülmüştür.

Her kurulum (görev × model × tohum) ve senaryo-düzey çifti için 10 pencere üretilmiş; kısayol senaryosu 27 ek kurulumda çalıştırılmıştır. Toplam 54 kurulumda 16.200 izleme penceresi elde edilmiştir. İzlemede LR, RF ve XGB kullanılmış, CNN yalnızca model karşılaştırması için eğitilmiştir.

## Etiketsiz izleme sinyalleri ve birleşimler

Her kurulumda `calib` havuzundan sabit bir referans penceresi R (ACS'de 1.500 satır, UCI'de havuzun üçte biri olan 770 satır) seçilmiş, her izleme penceresi W için 11 sinyal hesaplanmıştır (yüksek değer = daha fazla alarm). **Güven ailesi:** güven düşüşü (c = max(p, 1−p) ortalamasının azalması) [3], entropi artışı, BBSD (referans ve pencere olasılıkları arasında iki örneklemli KS istatistiği) [4], [5] ve ATC [6]. **Veri kayması ailesi:** özellik ortalamalı PSI (eksik değerler ayrı kutuda), sayısal özelliklerde KS ve ölçeklenmiş Wasserstein mesafesi, R ile W'yi ayırt eden lojistik regresyonun çapraz doğrulama ROC-AUC'si (alan sınıflandırıcısı) [4]. **Açıklama ailesi:** pencere başına 400 satırda (XGB için TreeSHAP [22], LR için doğrusal SHAP, RF için yaklaşık Saabas) hesaplanan ortalama |SHAP| önem vektörlerinin toplam varyasyon mesafesi, SHAP uzayında ESD [7] ve permütasyon bağımlılığı [23] ile SHAP önem sıralaması arasındaki Spearman korelasyonunun düşüşü (açıklama–bağımlılık uyuşmazlığı).

Her sinyalin eşiği, `calib` havuzunun referans dışındaki kısmı ile `tune` havuzunun birleşiminden tekrarsız çekilen 100 dağıtım içi pencerenin %95 yüzdeliğidir (nominal %5 yanlış alarm). Eşik pencerelerinin referansla aynı havuzdan değil, ikinci bir bağımsız havuzdan da gelmesi, değerlendirmedeki dağıtım içi pencerelerin de referanstan farklı bir havuzdan (`test`) gelmesiyle tutarlıdır ve havuzlar arası örnekleme farkını eşiğe yansıtır; bu, küçük UCI havuzlarında önemlidir (bkz. Bölüm V-E). Sinyaller dağıtım içi pencerelere göre z-skoruna çevrilip g(z) = sign(z)·log(1+|z|) ile sıkıştırılmıştır. Dört birleşim karşılaştırılmıştır: (1) 11 sinyalin eşit ağırlıklı ortalaması (sabit birleşim; öğrenme gerektirmez), (2) bozulmayı tahmin eden öğrenilmiş lojistik regresyon, (3) önce kayma türünü tahmin edip tür başına uzman modelleri ağırlıklandıran türe duyarlı birleşim, (4) her tür için en iyi üç sinyalin ortalamasını kullanan monoton türe duyarlı birleşim. Öğrenilen birleşimler bir kayma türünü (LOSO) veya bir görevi (LODO) dışarıda bırakarak doğrulanmıştır.

## Performans değerlendirme ölçütleri

**Model düzeyi** (dağıtım içi `test` ve doğal kayma bağlamlarında): accuracy (doğru tahmin oranı), F1 (kesinlik ve duyarlılığın harmonik ortalaması; dengesiz veride azınlık sınıfı başarısını gösterir), ROC-AUC (eşikten bağımsız sıralama başarısı; ana ölçüt), PR-AUC (dengesiz veride pozitif sınıfa odaklı ayrım) için yüksek değer, Brier skoru ve on kutulu beklenen kalibrasyon hatası (ECE) [8] için düşük değer daha iyidir.

**İzleme düzeyi:** Bir pencerede performans bozulması D(W) = 1[AUC(W) < (1−δ)·AUC~ID~], δ = 0,05 olarak tanımlanmıştır. Bozulma AUROC'si sinyalin bozulan ve bozulmayan pencereleri ayırma başarısıdır (yüksek iyi). Uyarı önceliği, ilk alarm düzeyi ile ilk bozulma düzeyi arasındaki adım farkıdır (pozitif = bozulmadan önce uyarı). Yanlış alarm oranı, bozulma olmayan pencerelerde eşik üstü pencere oranıdır (düşük iyi). Ortalamalar için 2.000 tekrarlı bootstrap ile %95 güven aralıkları [28] hesaplanmış, yöntemler eşleşmiş Wilcoxon testiyle [29] karşılaştırılmış ve p-değerleri Holm yöntemiyle [30] düzeltilmiştir. Etiketler yalnızca değerlendirmede kullanılmış, sinyallere girmemiştir.

# Deneysel Sonuçlar

## Model performansı

Tablo IV dört modelin dağıtım içi test performansını, Şekil 4 doğal kayma bağlamlarındaki ROC-AUC değerlerini vermektedir. ACS görevlerinde XGBoost tablodaki tüm ölçütlerde en başarılı modeldir (ROC-AUC 0,911 ve 0,894). UCI'de en yüksek ROC-AUC'yi Random Forest (0,732), en yüksek PR-AUC ve F1'i XGBoost (0,269 ve 0,309) vermiştir; iki model arasındaki ROC-AUC farkı 0,009'dur. Tohumlar arası standart sapma tüm modellerde en fazla 0,006 ROC-AUC'dir. Uygun olmayan mimari olarak seçilen 1B CNN, ACS görevlerinde ağaç modellerine şaşırtıcı derecede yakın kalmış (ACSIncome'da LR ile aynı, 0,900), ancak küçük, yüksek boyutlu ve dengesiz UCI görevinde belirgin biçimde en başarısız model olmuştur (RF'nin 0,732'sine karşı 0,671). UCI'de tüm modellerin doğruluğu (0,916–0,918) test kümesindeki çoğunluk sınıfı oranına (0,916) çok yakındır; bu, doğruluğun bu görevde ayırt edici olmadığını göstermektedir. RF en kötü kalibre edilmiş modeldir (ACSIncome ECE 0,094).

5 katlı çapraz doğrulamada ROC-AUC (ortalama ± std) ACSIncome'da LR 0,899 ± 0,001, RF 0,889 ± 0,002, XGB 0,909 ± 0,001, CNN 0,895 ± 0,001; ACSEmployment'ta LR 0,867 ± 0,002, RF 0,894 ± 0,002, XGB 0,898 ± 0,001, CNN 0,894 ± 0,001; UCI'de LR 0,685 ± 0,012, RF 0,692 ± 0,013, XGB 0,699 ± 0,014, CNN 0,623 ± 0,008 olmuştur. ACS'de sıralama ve değerler test sonuçlarıyla tutarlıdır. UCI'de çapraz doğrulama değerleri test kümesindekinden 0,02–0,05 düşüktür ve en iyi model XGBoost'tur; testteki RF–XGB farkı (0,009) kat standart sapmasından (≈0,013) küçük olduğundan UCI'de iki ağaç topluluğu arasında kesin bir üstünlük iddia edilmemelidir. Bu fark, her katta eğitim verisinin %20 daha az olmasından ve yaklaşık 2.300 satırlık UCI test kümesinin tek bir bölmeye bağlı olmasından kaynaklanabilir. CNN her iki değerlendirmede de UCI'de açık ara en zayıf modeldir.

!tab[full] Dağıtım içi test performansı (3 tohum ortalaması; ROC-AUC std ≤ 0,006; kalın: görevdeki en iyi değer; ACS-I: ACSIncome, ACS-E: ACSEmployment)
| Görev | Model | Acc. | Kesinlik | Duyarlılık | F1 | ROC-AUC | PR-AUC | Brier | ECE |
|---|---|---|---|---|---|---|---|---|---|
| ACS-I | LR | 0,828 | 0,703 | **0,830** | 0,761 | 0,900 | 0,820 | 0,122 | 0,009 |
| | RF | 0,812 | 0,682 | 0,827 | 0,748 | 0,889 | 0,811 | 0,140 | 0,094 |
| | XGB | **0,838** | **0,736** | 0,815 | **0,773** | **0,911** | **0,845** | **0,115** | **0,006** |
| | CNN | 0,825 | 0,710 | 0,815 | 0,759 | 0,900 | 0,829 | 0,122 | 0,009 |
| ACS-E | LR | 0,779 | 0,678 | **0,908** | 0,776 | 0,863 | 0,784 | 0,146 | 0,010 |
| | RF | 0,808 | 0,720 | 0,890 | 0,796 | 0,891 | 0,831 | 0,132 | 0,026 |
| | XGB | **0,811** | **0,724** | 0,888 | **0,798** | **0,894** | **0,837** | **0,129** | **0,007** |
| | CNN | 0,808 | 0,717 | 0,894 | 0,796 | 0,892 | 0,834 | 0,131 | 0,008 |
| UCI | LR | **0,918** | 0,187 | **0,503** | 0,272 | 0,713 | 0,239 | 0,071 | **0,006** |
| | RF | 0,916 | 0,230 | 0,462 | 0,305 | **0,732** | 0,238 | 0,074 | 0,032 |
| | XGB | 0,917 | **0,239** | 0,443 | **0,309** | 0,723 | **0,269** | **0,070** | 0,012 |
| | CNN | 0,916 | 0,150 | 0,464 | 0,226 | 0,671 | 0,216 | 0,072 | 0,007 |
!not Accuracy 0,5 eşiğiyle; kesinlik, duyarlılık ve F1 `tune` kümesinde F1'i en büyükleyen eşikle hesaplanmıştır. UCI'de eğitim kümesi alt örneklenmediği için deterministik LR'nin üç tohumu aynı sonucu vermiştir.

!fig[full] ../outputs/figures/sekil_model_performans.png | Modellerin dağıtım içi test ve doğal kayma bağlamlarındaki ROC-AUC değerleri (3 tohum ortalaması).

Şekil 5 tohum 0 modellerinin karmaşıklık matrislerini vermektedir. UCI'de F1 eşiğinde modeller pozitif örneklerin ancak yaklaşık yarısını yakalayabilmiş (duyarlılık 0,44–0,50), kesinlik ise 0,15–0,24'te kalmıştır; dengesiz bu görevde pozitif tahminlerin çoğu yanlış alarmdır. ACS görevlerinde hatalar iki sınıfa daha dengeli dağılmıştır.

!fig[full] ../outputs/figures/sekil_karmasiklik_matrisleri.png | Dağıtım içi test kümesinde karmaşıklık matrisleri (tohum 0; eşik `tune` kümesinde F1'e göre seçildi).

Şekil 6 CNN'in eğitim ve doğrulama kayıplarını göstermektedir. ACS görevlerinde iki kayıp birlikte azalmış ve aşırı öğrenme gözlenmemiştir. UCI'de doğrulama kaybı ilk epoktan sonra yalnızca çok az azalmış ve eğitim üç tohumda da erken durdurmayla 20 epoktan önce (13–17. epok) sonlanmıştır; bu, ağın dengesiz ve seyrek girdiden sınırlı bilgi öğrenebildiğini göstermektedir.

!fig[full] ../outputs/figures/sekil_cnn_ogrenme_egrileri.png | 1B CNN modelinin üç tohumdaki eğitim (düz) ve doğrulama (kesikli) ikili çapraz entropi kayıpları.

Doğal kaymalarda ACS modellerinin ROC-AUC değerleri ancak sınırlı ölçüde düşmüştür: ACSIncome XGB modelinde AUC 0,911'den 2018 CA'da 0,896'ya, 2014 MI'de 0,893'e, 2018 MI'de 0,882'ye inmiştir. ACSEmployment'ta performans kayma bağlamlarında dağıtım içinden bile yüksektir (XGB 0,901–0,906). UCI'de alan kayması daha belirgindir: AUC XGB'de 0,723'ten 0,663'e, RF'de 0,732'den 0,658'e, XGB'nin doğruluğu 0,917'den 0,883'e düşmüştür. Kalibrasyon doğal kaymada bozulmuştur; ACSIncome XGB modelinin ECE değeri 0,006'dan 2014 MI'de 0,089'a yükselmiştir.

## Kaymaların performansa etkisi

Şekil 7, kayma şiddetine göre göreli ROC-AUC'yi (AUC(W)/AUC~ID~) göstermektedir. Eksik veri, gürültü, kavram ve kısayol kaymaları performansı düzenli biçimde düşürmüştür; en sert düşüş UCI'deki kısayol kaymasındadır (düzey 5'te yaklaşık 0,65). Kovaryat kayması performansı yalnızca ACSIncome'da ve sınırlı ölçüde düşürmüştür. ACS zamansal ve coğrafi kaymalarında hiçbir pencerede AUC %5'ten fazla düşmemiştir (en fazla %3,9); bu senaryolarda verilen her alarm tanım gereği yanlış alarmdır.

!fig[full;sayfa] ../outputs/figures/sekil_bozulma_egrileri.png | Kayma türü ve şiddetine göre göreli ROC-AUC. Kesikli çizgi δ = %5 bozulma eşiğidir.

## Sinyallerin genel karşılaştırması

Tablo V tüm sinyal ve birleşimlerin LOSO protokolündeki özet sonuçlarını, Şekil 8 güven aralıklarını vermektedir. Sinyallerin eşit ağırlıklı ortalaması en yüksek bozulma AUROC'sine (0,819), en yüksek gerçek pozitif oranına (0,81) ve en yüksek erken/zamanında uyarı oranına (%56) ulaşmış, ancak yanlış alarm oranı da yüksek kalmıştır (bozulmayan pencerelerde 0,57, düzey 0'da 0,17). En iyi tek sinyal BBSD'dir (0,813); çok daha düşük yanlış alarm oranıyla (0,37 ve 0,04) sabit birleşime yakın ayırt edicilik sağlamıştır. Eşleşmiş Wilcoxon testlerinde (n = 123 kurulum-senaryo çifti) sabit birleşim 14 karşılaştırmanın 10'unda Holm düzeltmesinden sonra anlamlı olarak daha iyidir (p~Holm~ < 0,01); BBSD (p~Holm~ = 1,00; sabit birleşim eşleşmiş çiftlerin yalnızca %39'unda BBSD'yi geçmektedir), güven düşüşü, entropi ve PSI'den farkı ise anlamlı değildir.

!tab[full] İzleme yöntemlerinin genel karşılaştırması (LOSO, δ = %5; GA: %95 bootstrap güven aralığı; YA: yanlış alarm oranı)
| Yöntem | Aile | AUROC | %95 GA | TPR | YA (boz. yok) | YA (düzey 0) | Erken | Kaçırıldı | Öncelik |
|---|---|---|---|---|---|---|---|---|---|
| **Sabit ağırlıklı birleşim** | Birleşim | **0,819** | 0,783–0,855 | **0,81** | 0,57 | 0,17 | **%56** | **%10** | 1,46 |
| BBSD (çıktı KS) | Güven | 0,813 | 0,773–0,850 | 0,71 | 0,37 | 0,04 | %50 | %16 | 1,03 |
| Türe duyarlı (en iyi-3) | Birleşim | 0,796 | 0,757–0,834 | 0,74 | 0,49 | 0,15 | %48 | %16 | 1,36 |
| KS (sayısal) | Veri | 0,744 | 0,709–0,779 | 0,55 | 0,34 | 0,05 | %34 | %30 | 1,19 |
| Entropi | Güven | 0,736 | 0,682–0,787 | 0,65 | 0,45 | 0,11 | %43 | %24 | 1,46 |
| Wasserstein | Veri | 0,735 | 0,696–0,773 | 0,60 | 0,40 | 0,14 | %39 | %25 | 1,54 |
| Güven düşüşü | Güven | 0,733 | 0,680–0,784 | 0,66 | 0,46 | 0,14 | %46 | %22 | 1,45 |
| PSI | Veri | 0,731 | 0,694–0,769 | 0,68 | 0,56 | 0,21 | %45 | %22 | 1,83 |
| SHAP kayması | Açıklama | 0,716 | 0,676–0,754 | 0,65 | 0,38 | 0,12 | %42 | %22 | 1,13 |
| Açıklama kayması (ESD) | Açıklama | 0,701 | 0,662–0,739 | 0,61 | 0,35 | 0,06 | %39 | %21 | 0,85 |
| Alan sınıflandırıcısı | Veri | 0,696 | 0,658–0,731 | 0,62 | 0,46 | 0,09 | %36 | %25 | 1,13 |
| ATC | Güven | 0,693 | 0,637–0,744 | 0,56 | 0,35 | 0,14 | %39 | %28 | 1,19 |
| Açıkl.–bağımlılık uyuşm. | Açıklama | 0,563 | 0,532–0,593 | 0,29 | 0,18 | 0,05 | %19 | %45 | 0,50 |
| Öğrenilmiş genel birleşim | Birleşim | 0,510 | 0,470–0,550 | 0,14 | 0,19 | 0,09 | %6 | %62 | 1,75 |
| Türe duyarlı (LR uzmanlar) | Birleşim | 0,432 | 0,393–0,470 | 0,17 | 0,19 | 0,08 | %10 | %54 | 0,19 |

!fig ../outputs/figures/sekil_yontem_karsilastirma.png | Yöntemlerin ortalama bozulma AUROC'si ve %95 bootstrap güven aralıkları (LOSO, δ = %5). Kırmızı: birleşimler; mavi: tek sinyaller.

## Kayma türüne göre sinyal davranışı

Şekil 9 bozulma AUROC'sini kayma türlerine göre ayrıştırmaktadır. **Kovaryat** kaymasında ATC ve açıklama–bağımlılık uyuşmazlığı dışındaki sinyaller başarılıdır (0,94–0,97) ve çoğu bozulmadan ortalama 3,5 adım önce uyarır. **Eksik veride** PSI (0,93), BBSD (0,90) ve sabit birleşim (0,88) en iyisidir; yalnızca gözlenen değerleri karşılaştıran KS (0,58) ve Wasserstein (0,57) eksikliği göremez. **Gürültüde** PSI, KS ve Wasserstein (0,92–0,93) güven düşüşünden (0,62) ve ATC'den (0,55) çok daha iyidir; gürültü, modelin güvenini azaltmadan hata oranını artırmaktadır. **UCI alan kaymasında** ATC (0,66) ve açıklama–bağımlılık uyuşmazlığı (0,69) dışındaki sinyaller birbirine yakındır (0,73–0,76). **Kavram kaymasında** girdiler değişmediği için tüm etiketsiz sinyaller şans düzeyindedir (0,43–0,53), oysa ECE düzey 0'da 0,031'den düzey 5'te 0,129'a çıkmıştır. **Kısayol kaymasında** güven düşüşü, entropi, ATC (0,99) ve BBSD (0,98) neredeyse mükemmel, PSI ise şans düzeyindedir (0,50); sahte özelliğin marjinal dağılımı değişmediği için girdi karşılaştırması kaymayı göremez. Açıklama sinyalleri burada da zayıftır (0,70–0,75).

!fig[full=12.5] ../outputs/figures/sekil_bozulma_auroc_isi.png | Kayma türüne göre bozulma tespiti AUROC'si (LOSO; görev × model × tohum ortalaması). Zamansal ve coğrafi kaymalarda bozulan pencere olmadığı için değer tanımsızdır.

!fig[full;sayfa] ../outputs/figures/sekil_sinyal_tepkileri.png | Seçilmiş sinyallerin şiddet düzeyine göre medyan tepkisi, sign·log(1+|z|) ölçeğinde. Noktalı çizgi yaklaşık alarm düzeyidir.

## Zararsız kaymada yanlış alarm

Şekil 10'in zamansal ve coğrafi panelleri çalışmanın en önemli gözlemini içermektedir: PSI ve alan sınıflandırıcısı bu senaryolarda şiddetle birlikte düzenli olarak artmakta ve eşiği açıkça aşmakta, oysa aynı pencerelerde model performansı neredeyse hiç değişmemektedir. Veri kayması sinyalleri, performansın bozulmadığı pencerelerin %34–56'sında alarm vermiştir. Yeşil/sarı/kırmızı çıktıda da sabit birleşim bozulan pencerelerin %76'sını, bozulmayan pencerelerin ise %58'ini kırmızı olarak işaretlemiştir.


## Birleşimlerin genellemesi ve duyarlılık analizleri

Öğrenilmiş birleşimler görülmemiş kayma türlerinde başarısız olmuştur: LR uzmanlı türe duyarlı birleşimin LOSO AUROC'si 0,432 ile şansın altında, öğrenilmiş genel birleşim 0,510'dadır. LOSO'da dışarıda bırakılan kayma türü, tür sınıflandırıcısının eğitiminde yer almadığı için en çok benzeyen başka bir türe atanır; uzmanın negatif ağırlıkları da sinyalin yönünü tersine çevirebilmektedir. Veri seti dışarıda bırakıldığında (LODO) da tür sınıflandırıcısı düzey 3 ve üstündeki pencerelerde eksik veriyi %98 doğru tanırken gürültüyü yalnızca %1, kavram ve alan kaymasını %0 doğrulukla tanımıştır. Negatif ağırlık içermeyen en iyi-3 varyantı bu sorunu büyük ölçüde gidermiş (0,796), ancak sabit birleşimin anlamlı olarak gerisinde kalmıştır (p~Holm~ < 10^-5^).

Tablo VI, sonuçların bozulma eşiğine ve veri seti dışarıda bırakma doğrulamasına göre değişimini göstermektedir. Sabit birleşim ve BBSD üç δ değerinde de ilk iki sırayı korumuştur; LODO'da PSI (0,797) ve sabit birleşim (0,776) öne çıkmaktadır. Doğruluk tabanlı bozulma tanımında en iyi-3 türe duyarlı birleşim (0,841), sabit birleşim (0,838) ve BBSD (0,820) birbirine yakın ilk üç yöntemdir. Nominal %5 hedefle belirlenen eşikler, eşik belirlemede kullanılmayan düzey 0 pencerelerinde BBSD'de %3,9, KS'de %4,2 ve ESD'de %6,3 ile hedefe yakın, PSI'de %23,9, Wasserstein'da %16,1, güven ailesinin diğer sinyallerinde %12–16 yanlış alarm vermiştir. Bu fazlalık büyük ölçüde UCI'den kaynaklanmaktadır: tek sinyallerin düzey 0 yanlış alarm oranı ACS görevlerinde ortalama %6,2 ve %6,5, UCI'de %20,1'dir (PSI %53, Wasserstein %40, BBSD %3,0). İlk tasarımda eşik pencereleri yalnızca referansla aynı `calib` havuzunun kalanından çekiliyordu ve UCI'de bu oran %28,7 idi (PSI %68, Wasserstein %62); eşik havuzuna `tune` havuzunun eklenmesiyle %20,1'e inmiştir. Tek sinyallerin bozulma AUROC değerleri eşikten bağımsız olduğu için bu değişiklikten etkilenmemiştir. UCI'de her biri yaklaşık 2.300 satırlık havuzlar farklı hasta gruplarından oluştuğu için havuzlar arası fark yine de tamamen yakalanamamaktadır; küçük veride eşiklerin daha çok bağımsız havuzla doğrulanması gerekir.

!tab Bozulma eşiği δ ve LODO'ya göre bozulma AUROC'si
| Yöntem | δ = %2 | δ = %5 | δ = %10 | LODO |
|---|---|---|---|---|
| Sabit ağırlıklı birleşim | **0,824** | **0,819** | 0,800 | 0,776 |
| BBSD | 0,804 | 0,813 | **0,831** | 0,765 |
| Türe duyarlı (en iyi-3) | 0,784 | 0,796 | 0,747 | 0,639 |
| Entropi | 0,766 | 0,736 | 0,731 | 0,664 |
| PSI | 0,727 | 0,731 | 0,712 | **0,797** |
| SHAP kayması | 0,729 | 0,716 | 0,695 | 0,721 |
| Açıklama–bağımlılık uyuşm. | 0,587 | 0,563 | 0,500 | 0,587 |
| Türe duyarlı (LR uzmanlar) | 0,623 | 0,432 | 0,494 | 0,556 |

## Hipotezlerin değerlendirilmesi

**H1 desteklenmedi:** gürültüde güven düşüşünün bozulma AUROC'si 0,62, PSI'nin 0,92'dir; eksik veride bu değerler 0,76 ve 0,93'tür. Veri kayması ailesinin gürültüdeki ortalama uyarı önceliği (1,79 adım) güven ailesininkinden (1,08) yüksektir. İstisna, model çıktısının tüm dağılımına bakan BBSD'dir (gürültüde ve eksik veride 0,90). **H2 kısmen desteklendi:** kavram kaymasında tüm etiketsiz sinyaller başarısızdır; kısayol kaymasında PSI başarısızdır, ancak boşluğu açıklama sinyalleri değil güven sinyalleri doldurmuştur. Açıklama–bağımlılık uyuşmazlığı her iki senaryoda da şans düzeyindedir (0,49 ve 0,48). **H3 desteklenmedi:** görülmemiş kayma türünde en iyi sonucu en basit yöntem olan sabit ortalama (0,819) vermiş, bu da BBSD'den (0,813) anlamlı olarak farklı bulunmamıştır (p~Holm~ = 1,00).

# Literatürle Karşılaştırma ve Tartışma

## Model sonuçlarının literatürle karşılaştırılması

Tablo VII sonuçlarımızı aynı veri setlerini kullanan çalışmalarla karşılaştırmaktadır. Eyalet, yıl, bölme ve filtreleme farklı olduğu için karşılaştırma yaklaşıktır; kesin üstünlük çıkarılmamalı, sıralama ve eğilimlere odaklanılmalıdır.

!tab[full] Model sonuçlarının literatürle karşılaştırılması
| Çalışma / Yıl | Veri seti ve protokol | Yöntem | Bildirilen sonuç | Bu çalışma | Değerlendirme |
|---|---|---|---|---|---|
| Ding ve ark. 2021 [11] | ACSIncome, ABD geneli 2018 | LR; GBM | Doğruluk %77,1; %79,7 (eyalet bazlı GBM ≈ %82,8) | CA 2014: LR %82,8; XGB %83,8 | Tek eyalet modelleriyle tutarlı; başarılı |
| Ding ve ark. 2021 [11] | ACSEmployment, ABD geneli 2018 | LR; GBM | Doğruluk %74,3; %78,5 | LR %77,9; XGB %81,1 | Aynı sıralama; başarılı |
| Emi-Johnson ve Nkrumah 2025 [25] | UCI, katmanlı %80/%20 | XGB; LR; RF; DNN | AUC 0,667; 0,642; 0,630; 0,579 | RF 0,732; XGB 0,723; LR 0,713; CNN 0,671 | Sinir ağı en geride, XGB > LR; RF'nin sırası farklı; başarılı |
| Alloghani ve ark. 2019 [33] | 130 hastane, 70/30, farklı hedef | NB; RF | AUC 0,640; 0,602 | RF 0,732; XGB 0,723 | Hedef tanımı farklı; doğrudan karşılaştırılamaz |
| Shang ve ark. 2021 [35]; Liu ve ark. 2024 [36] | UCI, farklı filtreler | RF, XGB, LR, NB, LSTM | RF ve XGB en iyi | RF > XGB > LR > CNN | Ağaç topluluklarının üstünlüğü doğrulandı |
| Cui ve ark. 2018 [34] | 8.756 kayıtlık dengelenmiş alt küme | SVM + SMOTE | Doğruluk %81,0 | XGB %91,7 (dengesiz veri) | Dengeli/dengesiz doğruluk karşılaştırılamaz |
| Gardner ve ark. 2023 [12] | UCI, yatış kaynağı kayması | Çeşitli | Doğruluk ≈ −5,9 puan | XGB: −3,4 puan doğruluk, −0,06 AUC | Resmi bölme değil; etiket kayması içerir |

ACS doğruluklarımızın Ding ve ark.'nın ABD geneli değerlerinden yüksek olmasının (ACSIncome'da 4,1–5,7, ACSEmployment'ta 2,6–3,6 puan) temel nedeni tek bir eyalette (CA) eğitim ve test yapılmasıdır; Ding ve ark. de eyalet bazlı modellerin daha yüksek doğruluğa ulaştığını raporlamıştır. UCI'de AUC değerlerimiz Emi-Johnson ve Nkrumah'ınkilerden 0,06–0,10 yüksektir; bu fark acil servis kaynaklı yatışların alan dışı ayrılmasından ve farklı filtrelerden kaynaklanabilir. Sinir ağının en geride kalması ve ağaç topluluklarının öne çıkması literatürle uyumludur [35], [36]; RF ile XGBoost'un sırası Emi-Johnson ve Nkrumah'ınkinden farklıdır, ancak bizim sonuçlarımızda aradaki fark yalnızca 0,009 AUC'dir ve çapraz doğrulamada sıra XGB > RF olarak Emi-Johnson ve Nkrumah ile örtüşmektedir. Dolayısıyla model düzeyinde sonuçlar literatüre göre başarılıdır; asıl katkı izleme düzeyindedir. UCI'deki doğal kayma düşüşü TableShift'te bildirilenden küçüktür, ancak bölmemiz resmi TableShift bölmesi değildir ve pozitif oranın 0,084'ten 0,117'ye yükselmesi doğruluk farkının bir kısmını etiket kaymasıyla açıklamaktadır.

## Literatürdeki model tercihlerinin sınanması

Faz 1 literatür taramasındaki çalışmalar üç farklı tercih yapmıştır: SMOTE ile aşırı örnekleme [34], [36], olasılıkların sonradan kalibrasyonu [8] ve SHAP ile yorumlama [25], [22]. Bu tercihler ek deneylerle sınanmıştır (aynı hiperparametreler, 3 tohum).

!tab UCI'de dengesizlik önlemlerinin etkisi (dağıtım içi test, 3 tohum ortalaması)
| Model | Strateji | ROC-AUC | PR-AUC | F1 | ECE |
|---|---|---|---|---|---|
| LR | Temel | **0,713** | **0,239** | 0,272 | **0,006** |
| LR | Sınıf ağırlığı | 0,706 | 0,229 | **0,283** | 0,347 |
| LR | SMOTE | 0,691 | 0,228 | 0,260 | 0,326 |
| RF | Temel | **0,735** | **0,261** | **0,300** | **0,028** |
| RF | Sınıf ağırlığı | 0,729 | 0,217 | 0,289 | 0,349 |
| RF | SMOTE | 0,693 | 0,174 | 0,221 | 0,207 |
| XGB | Temel | **0,721** | **0,254** | **0,299** | **0,010** |
| XGB | Sınıf ağırlığı | 0,686 | 0,199 | 0,262 | 0,255 |
| XGB | SMOTE | 0,713 | **0,254** | 0,296 | 0,011 |
!not Modeller bu ek deneyde ana deneydeki hiperparametrelerle yeniden eğitilmiştir; temel satırlar ile Tablo IV arasındaki küçük farklar bu yeniden eğitimden kaynaklanır.

Tablo VIII'e göre sınıf ağırlıklandırma ve yalnızca eğitim kümesine uygulanan SMOTE hiçbir modelde ROC-AUC veya PR-AUC'yi artırmamıştır. Sınıf ağırlıklandırma ECE'yi temel modellerdeki 0,006–0,028 düzeyinden 0,26–0,35'e, SMOTE ise LR ve RF'de 0,21–0,33'e çıkarmıştır (XGB'de 0,011). Bu bulgu, dengelenmiş örneklemde bildirilen yüksek doğruluk değerlerinin [34], [36] doğal sınıf dağılımına taşınamayacağını göstermektedir; dengesiz veride eşiğin doğrulama kümesinde ayarlanması yeterli ve olasılıkları bozmayan bir yaklaşımdır. Platt ve izotonik kalibrasyon RF'nin dağıtım içi ECE'sini ACSIncome'da 0,094'ten 0,009'a (Platt), UCI'de 0,028'den 0,004'e (izotonik) indirmiş, ancak doğal kayma altında ECE kalibrasyondan sonra da dağıtım içi düzeyin belirgin biçimde üstünde kalmıştır (ör. ACSIncome XGB, Platt: dağıtım içi 0,005, doğal kayma 0,063). Bu, Ovadia ve ark.'nın [9] kayma altında kalibrasyonun bozulduğu bulgusunu tablosal veride doğrulamaktadır. UCI XGBoost modelinde ortalama mutlak SHAP değerlerine göre en önemli özellikler taburcu şekli (%23,1) ve önceki yatış sayısıdır (%22,2) (Şekil 11). Alloghani ve ark. [33] da yatış sayısı ve taburcu şeklini öne çıkan değişkenler olarak bildirmiştir; bu örtüşme modelin klinik olarak anlamlı değişkenlere dayandığını düşündürmektedir. Ancak Strack ve ark. [18] ölümle sonuçlanan ve bakımevine (hospice) taburcu edilen yatışları analiz dışı bırakmışken bu çalışmada Faz 1 tanımı korunmuş ve bu kayıtlar çıkarılmamıştır. Kaynak bölmelerdeki 34.115 kaydın 650'si (%1,9) bu gruptadır; ölümle sonuçlanan 434 yatışın hiçbiri yeniden yatış değildir. Bu kayıtların etkisini sınamak için eğitim, `tune` ve test kümelerinden çıkarılarak (sırasıyla 528, 34 ve 57 kayıt) dört model aynı hiperparametrelerle 3 tohumda yeniden eğitilmiştir. Filtrelenmiş test kümesinde ROC-AUC değerleri neredeyse değişmemiştir (RF 0,732 → 0,731; XGB 0,722 → 0,717; LR 0,711 → 0,712; CNN 0,675 → 0,678). Dolayısıyla model sonuçları bu kayıtlara dayanmamaktadır.

!fig ../outputs/figures/sekil_literatur_shap.png | UCI görevinde XGBoost modelinin ortalama mutlak SHAP değerlerine göre ilk 12 özelliği.

## İzleme sonuçlarının literatürle karşılaştırılması

Rabanser ve ark. [4] görüntü verisinde BBSD'nin en iyi yöntemler arasında olduğunu bulmuştu; bu çalışma aynı sonucun tablosal veride ve performans bozulması hedeflendiğinde de geçerli olduğunu göstermektedir. BBSD'nin avantajı yalnızca model çıktısını etkileyen kaymalara bakmasıdır: çıktıyı değiştirmeyen bir girdi kayması büyük olasılıkla kararları da değiştirmez. Alan sınıflandırıcısı ise tüm girdi farklılıklarına duyarlı olduğu için zararsız kaymalarda da alarm vermiş ve Rabanser ve ark.'daki kadar başarılı olmamıştır (0,696). Mougan ve ark. [7] açıklama kaymasının girdi kaymasından daha iyi bir gösterge olduğunu öne sürmüştü; sonuçlarımız bunu desteklememektedir (SHAP kayması 0,716, ESD 0,701, girdi sinyalleri 0,70–0,74). Onların değerlendirmesi kayma tespitine, bizimki performans bozulmasına odaklandığı için iki sonuç kısmen uzlaşabilir: açıklamalar kaymayı görebilir, ancak zararlı kaymayı daha iyi ayırmaz. Kavram kaymasında tüm etiketsiz sinyallerin başarısız olması kuramsal beklentiyle [2], [17] uyumludur ve kısmi, gecikmeli etiket toplamanın vazgeçilmez olduğunu göstermektedir.

## "Kayma tespiti zarar tespiti değildir"

En önemli pratik bulgu, veri kayması sinyallerinin performansı etkilemeyen kaymalarda da güçlü alarm vermesidir. Bu, Ginsberg ve ark.'nın [13] yalnızca zararlı kaymaları hedefleyen test önerisini ve Liu ve ark.'nın [17] gözlemini desteklemektedir. Girdi dağılımı izleme sistemleri "alarm yorgunluğuna" yol açabilir. Bu nedenle iki katmanlı bir yapı önerilmektedir: birinci katmanda model çıktısına dayalı BBSD veya sabit birleşim zarara yakın bir alarm üretir; ikinci katmanda PSI gibi veri kayması sinyalleri alarmı tetiklemek için değil, kaynağını teşhis etmek için kullanılır. Kayma türüne duyarlı birleşimin başarısızlığı da benzer bir ders vermektedir: dağıtımda karşılaşılacak kayma türü önceden bilinemeyeceği için öğrenme gerektirmeyen basit ortalama daha sağlamdır.

## Sınırlılıklar

(i) Proje önerisinde iki TableShift görevinde resmi bölmelerle dış doğrulama planlanmış, ancak çalışma ortamının veri sunucularına erişimi olmadığı için ikinci TableShift görevi çalıştırılamamıştır; UCI bölmeleri de resmi TableShift bölmeleri değildir. (ii) Eğitim kümeleri en fazla 100.000 satırla sınırlandırılmış, ACS'de XGBoost ızgarası daraltılmış, izlemede CNN kullanılmamıştır; ön işleme bu alt örnekte öğrenildiği için ACSIncome'da girdi boyutu Faz 1'deki 757 yerine 754'tür. (iii) RF için SHAP değerleri yaklaşık Saabas yöntemiyle ve pencere başına 400 satırda hesaplanmıştır. (iv) Eksik veri yalnızca MCAR olarak üretilmiş, kavram ve kısayol kayması tek bir mekanizmayla temsil edilmiştir. (v) UCI'de 750 satırlık pencerede yaklaşık 60 pozitif örnek bulunduğu için pencere AUC'si gürültülüdür; doğruluk tabanlı tanımla elde edilen benzer sonuçlar (sabit birleşim 0,838, BBSD 0,820) bu etkinin sınırlı olduğunu düşündürmektedir. Küçük UCI havuzları nedeniyle UCI'de dağıtım içi yanlış alarm oranı, eşik havuzu genişletildikten sonra da nominal %5'in üstündedir (%20,1). (vi) ACS bölmesi Folktables'taki standart uygulamaya uygun olarak kişi düzeyinde rastgele yapılmış, aynı haneden kişilerin farklı bölmelere düşmesi engellenmemiştir. (vii) ACS doğal kaymalarında bozulma olmadığı için bu senaryolarda yalnızca yanlış alarm ölçülebilmiştir. (viii) UCI'de ölüm ve bakımevine taburcu ile sonuçlanan yatışlar Faz 1 tanımı gereği veride bırakılmıştır (kaynak kayıtların %1,9'u); bu kayıtlar çıkarıldığında model ROC-AUC'si en fazla 0,005 değişmiş, ancak izleme deneyleri bu filtreyle yeniden çalıştırılmamıştır.

# Sonuç

Bu çalışmada tablosal sınıflandırma modellerinde performans bozulmasını etiket beklemeden yakalamak için önerilen güven, veri kayması ve açıklama sinyalleri üç görev, dört model, sekiz kayma senaryosu ve 16.200 izleme penceresinde ortak bir protokolle karşılaştırılmıştır. Model düzeyinde ACS görevlerinde XGBoost, UCI görevinde Random Forest ve XGBoost birbirine yakın en iyi iki model, uygun olmayan 1B CNN ise UCI görevinde en kötü sonucu vermiş; ağaç topluluklarının üstünlüğü literatürle uyumlu bulunmuştur. SMOTE ve sınıf ağırlıklandırma modelleri iyileştirmemiş, sonradan kalibrasyon yalnızca dağıtım içi veride işe yaramıştır.

İzleme düzeyinde üç ana sonuç elde edilmiştir. Birincisi, BBSD ve tüm sinyallerin eşit ağırlıklı ortalaması en iyi ve birbirinden ayırt edilemeyen iki yöntemdir. İkincisi, kayma türünü öğrenen birleşimler ve açıklama–bağımlılık uyuşmazlığı sinyali görülmemiş kaymalarda başarısız olmuştur. Üçüncüsü, veri kayması sinyalleri zararsız kaymalarda da güçlü alarm üretmektedir. Uygulayıcılar için öneri, alarm üretiminde model çıktısına dayalı sinyalleri veya basit birleşimleri, teşhis için veri kayması sinyallerini kullanmak ve kavram kayması gibi etiketsiz görülemeyen durumlar için kısmi etiket toplamayı sürdürmektir. Gelecek çalışmalarda resmi TableShift bölmeleriyle dış doğrulama, MAR/MNAR eksik veri ve gerçekçi kavram kayması senaryoları ile eşiklerin konformal yöntemlerle kalibrasyonu planlanmaktadır.

#5 Bilgilendirme

Kod, sonuç tabloları ve şekiller https://github.com/Elifsubaydarli/dagilim-kaymasi-guvenilirlik-izleme-projesi adresinde sunulmaktadır; deneyler `run_all.sh` / `run_all.bat` betiğiyle yeniden üretilebilir. Ham veriler lisans koşulları nedeniyle depoya eklenmemiştir. Her iki yazar çalışmanın tüm aşamalarına eşit düzeyde katkı vermiştir.

#5 Kaynaklar

@1 J. Quiñonero-Candela, M. Sugiyama, A. Schwaighofer ve N. D. Lawrence, Eds., *Dataset Shift in Machine Learning*. Cambridge, MA, USA: MIT Press, 2009, doi: 10.7551/mitpress/9780262170055.001.0001.

@2 J. G. Moreno-Torres, T. Raeder, R. Alaiz-Rodríguez, N. V. Chawla ve F. Herrera, "A unifying view on dataset shift in classification," *Pattern Recognition*, c. 45, sy. 1, ss. 521–530, 2012, doi: 10.1016/j.patcog.2011.06.019.

@3 D. Hendrycks ve K. Gimpel, "A baseline for detecting misclassified and out-of-distribution examples in neural networks," *International Conference on Learning Representations (ICLR)*, 2017, doi: 10.48550/arXiv.1610.02136.

@4 S. Rabanser, S. Günnemann ve Z. C. Lipton, "Failing loudly: An empirical study of methods for detecting dataset shift," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 32, 2019, doi: 10.48550/arXiv.1810.11953.

@5 Z. C. Lipton, Y.-X. Wang ve A. J. Smola, "Detecting and correcting for label shift with black box predictors," *Proc. 35th International Conference on Machine Learning (ICML)*, PMLR c. 80, ss. 3122–3130, 2018, doi: 10.48550/arXiv.1802.03916.

@6 S. Garg, S. Balakrishnan, Z. C. Lipton, B. Neyshabur ve H. Sedghi, "Leveraging unlabeled data to predict out-of-distribution performance," *International Conference on Learning Representations (ICLR)*, 2022, doi: 10.48550/arXiv.2201.04234.

@7 C. Mougan, K. Broelemann, G. Kasneci, T. Tiropanis ve S. Staab, "Explanation shift: Detecting distribution shifts on tabular data via the explanation space," *NeurIPS 2022 Workshop on Distribution Shifts*, 2022, doi: 10.48550/arXiv.2210.12369.

@8 C. Guo, G. Pleiss, Y. Sun ve K. Q. Weinberger, "On calibration of modern neural networks," *Proc. 34th International Conference on Machine Learning (ICML)*, PMLR c. 70, ss. 1321–1330, 2017, doi: 10.48550/arXiv.1706.04599.

@9 Y. Ovadia vd., "Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 32, 2019, doi: 10.48550/arXiv.1906.02530.

@10 P. W. Koh vd., "WILDS: A benchmark of in-the-wild distribution shifts," *Proc. 38th International Conference on Machine Learning (ICML)*, PMLR c. 139, ss. 5637–5664, 2021, doi: 10.48550/arXiv.2012.07421.

@11 F. Ding, M. Hardt, J. Miller ve L. Schmidt, "Retiring Adult: New datasets for fair machine learning," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 34, ss. 6478–6490, 2021, doi: 10.48550/arXiv.2108.04884.

@12 J. Gardner, Z. Popovic ve L. Schmidt, "Benchmarking distribution shift in tabular data with TableShift," *Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track*, c. 36, 2023, doi: 10.48550/arXiv.2312.07577.

@13 T. Ginsberg, Z. Liang ve R. G. Krishnan, "A learning based hypothesis test for harmful covariate shift," *International Conference on Learning Representations (ICLR)*, 2023, doi: 10.48550/arXiv.2212.02742.

@14 J. Gama, I. Žliobaitė, A. Bifet, M. Pechenizkiy ve A. Bouchachia, "A survey on concept drift adaptation," *ACM Computing Surveys*, c. 46, sy. 4, Mak. 44, 2014, doi: 10.1145/2523813.

@15 J. Lu, A. Liu, F. Dong, F. Gu, J. Gama ve G. Zhang, "Learning under concept drift: A review," *IEEE Transactions on Knowledge and Data Engineering*, c. 31, sy. 12, ss. 2346–2363, 2019, doi: 10.1109/TKDE.2018.2876857.

@16 R. Geirhos vd., "Shortcut learning in deep neural networks," *Nature Machine Intelligence*, c. 2, ss. 665–673, 2020, doi: 10.1038/s42256-020-00257-z.

@17 J. Liu, T. Wang, P. Cui ve H. Namkoong, "On the need for a language describing distribution shifts: Illustrations on tabular datasets," *Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track*, c. 36, 2023, doi: 10.48550/arXiv.2307.05284.

@18 B. Strack vd., "Impact of HbA1c measurement on hospital readmission rates: Analysis of 70,000 clinical database patient records," *BioMed Research International*, c. 2014, Mak. 781670, 2014, doi: 10.1155/2014/781670.

@19 L. Grinsztajn, E. Oyallon ve G. Varoquaux, "Why do tree-based models still outperform deep learning on typical tabular data?," *Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track*, c. 35, 2022, doi: 10.48550/arXiv.2207.08815.

@20 D. Guillory, V. Shankar, S. Ebrahimi, T. Darrell ve L. Schmidt, "Predicting with confidence on unseen distributions," *Proc. IEEE/CVF International Conference on Computer Vision (ICCV)*, ss. 1134–1144, 2021, doi: 10.48550/arXiv.2107.03315.

@21 S. M. Lundberg ve S.-I. Lee, "A unified approach to interpreting model predictions," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 30, 2017, doi: 10.48550/arXiv.1705.07874.

@22 S. M. Lundberg vd., "From local explanations to global understanding with explainable AI for trees," *Nature Machine Intelligence*, c. 2, ss. 56–67, 2020, doi: 10.1038/s42256-019-0138-9.

@23 A. Fisher, C. Rudin ve F. Dominici, "All models are wrong, but many are useful: Learning a variable's importance by studying an entire class of prediction models simultaneously," *Journal of Machine Learning Research*, c. 20, sy. 177, ss. 1–81, 2019, doi: 10.48550/arXiv.1801.01489.

@24 E. Breck, S. Cai, E. Nielsen, M. Salib ve D. Sculley, "The ML test score: A rubric for ML production readiness and technical debt reduction," *Proc. IEEE International Conference on Big Data*, ss. 1123–1132, 2017, doi: 10.1109/BigData.2017.8258038.

@25 O. G. Emi-Johnson ve K. J. Nkrumah, "Predicting 30-day hospital readmission in patients with diabetes using machine learning on electronic health record data," *Cureus*, c. 17, sy. 4, Mak. e82437, 2025, doi: 10.7759/cureus.82437.

@26 L. Breiman, "Random forests," *Machine Learning*, c. 45, sy. 1, ss. 5–32, 2001, doi: 10.1023/A:1010933404324.

@27 T. Chen ve C. Guestrin, "XGBoost: A scalable tree boosting system," *Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, ss. 785–794, 2016, doi: 10.1145/2939672.2939785.

@28 B. Efron, "Bootstrap methods: Another look at the jackknife," *The Annals of Statistics*, c. 7, sy. 1, ss. 1–26, 1979, doi: 10.1214/aos/1176344552.

@29 F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, c. 1, sy. 6, ss. 80–83, 1945, doi: 10.2307/3001968.

@30 S. Holm, "A simple sequentially rejective multiple test procedure," *Scandinavian Journal of Statistics*, c. 6, sy. 2, ss. 65–70, 1979.

@31 F. Pedregosa vd., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, c. 12, ss. 2825–2830, 2011.

@32 J. Clore, K. Cios, J. DeShazo ve B. Strack, "Diabetes 130-US Hospitals for Years 1999–2008" [Veri seti], UCI Machine Learning Repository, 2014, doi: 10.24432/C5230J.

@33 M. Alloghani vd., "Implementation of machine learning algorithms to create diabetic patient re-admission profiles," *BMC Medical Informatics and Decision Making*, c. 19, Ek 9, Mak. 253, 2019, doi: 10.1186/s12911-019-0990-x.

@34 S. Cui, D. Wang, Y. Wang, P. Yu ve Y. Jin, "An improved support vector machine-based diabetic readmission prediction," *Computer Methods and Programs in Biomedicine*, c. 166, ss. 123–135, 2018, doi: 10.1016/j.cmpb.2018.10.012.

@35 Y. Shang vd., "The 30-days hospital readmission risk in diabetic patients: Predictive modeling with machine learning classifiers," *BMC Medical Informatics and Decision Making*, c. 21, Ek 2, Mak. 57, 2021, doi: 10.1186/s12911-021-01423-y.

@36 V. B. Liu, L. Y. Sue ve Y. Wu, "Comparison of machine learning models for predicting 30-day readmission rates for patients with diabetes," *Journal of Medical Artificial Intelligence*, c. 7, Mak. 23, 2024, doi: 10.21037/jmai-24-70.

@37 S. I. Amoukou, T. Bewley, S. Mishra, F. Lecue, D. Magazzeni ve M. Veloso, "Sequential harmful shift detection without labels," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 37, 2024, doi: 10.52202/079017-4107.

@38 J. Białek, J. Kivimäki, W. Kuberski ve N. Perrakis, "Estimating model performance under covariate shift without labels," *Advances in Neural Information Processing Systems (NeurIPS)*, c. 38, 2025, doi: 10.52202/085713-5379.

@39 Social Foundations Lab, "Folktables: Datasets derived from US Census data," GitHub deposu. Erişim: Ara. 2026. [Çevrimiçi]. Erişim adresi: https://github.com/socialfoundations/folktables

@40 U.S. Census Bureau, "American Community Survey Public Use Microdata Sample (ACS PUMS)." Erişim: Ara. 2026. [Çevrimiçi]. Erişim adresi: https://www.census.gov/programs-surveys/acs/microdata.html

@41 TableShift, "Datasets: Hospital Readmission." Erişim: Ara. 2026. [Çevrimiçi]. Erişim adresi: https://tableshift.org/datasets.html

@42 Cuong ve Wang, "A comparison of machine learning methods to predict hospital readmission of diabetic patient," *Studies of Applied Economics*, c. 39, sy. 4, 2021, doi: 10.25115/eea.v39i4.4475.
