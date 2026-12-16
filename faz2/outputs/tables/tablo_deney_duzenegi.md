### Yazılım ve donanım

| Bileşen | Değer |
|---|---|
| İşletim sistemi | Windows 11 (10.0.26300) |
| Python | 3.12.7 |
| numpy | 2.5.3 |
| pandas | 2.3.3 |
| scikit-learn | 1.9.1 |
| xgboost | 3.4.1 |
| torch | 2.15.0 |
| scipy | 1.18.1 |
| statsmodels | 0.15.0 |
| shap | 0.54.1 |
| folktables | 0.0.12 |
| imbalanced-learn | 0.14.2 |
| matplotlib | 3.11.2 |
| CPU | 12th Gen Intel(R) Core(TM) i5-12450H (8 çekirdek / 12 iş parçacığı) |
| RAM | 15,7 GB |
| GPU | Intel(R) UHD Graphics, NVIDIA GeForce RTX 3050 Laptop GPU; eğitimde kullanılmadı (CUDA: False) |
| Torch iş parçacığı | 4 |

### Eğitim parametreleri

| Model | Parametre | Değer |
|---|---|---|
| Ortak | Tohumlar | 0, 1, 2 (3 tekrar) |
| Ortak | Eğitim kümesi | tohuma bağlı katmanlı alt örnekleme. en çok 100.000 satır |
| Ortak | Model seçim ölçütü | `tune` ROC-AUC (tohum 0'da ızgara araması) |
| Ortak | Sınıflandırma eşiği | `tune` kümesinde F1'i en büyükleyen eşik (0,02–0,98) |
| LR | Kayıp / çözücü | L2 cezalı ikili log-loss / lbfgs, max_iter 3000 |
| LR | Izgara | C ∈ {0,01; 0,1; 1; 10} |
| RF | Bölünme ölçütü | Gini; 200 ağaç; max_features = sqrt |
| RF | Izgara | max_depth ∈ {12, 24} × min_samples_leaf ∈ {5, 20} |
| XGB | Kayıp | binary:logistic (ikili log-loss); hist; subsample = colsample = 0,8 |
| XGB | Izgara (UCI) | derinlik {4, 6, 8} × lr {0,05; 0,1}; en çok 2.000 ağaç |
| XGB | Izgara (ACS) | derinlik {4, 6, 8}; lr 0,1; en çok 1.000 ağaç |
| XGB | Erken durdurma | `tune` log-loss, 50 tur |
| CNN | Kayıp / optimizer | BCEWithLogits / Adam |
| CNN | Epoch / batch | en çok 20 epoch / 512 |
| CNN | Öğrenme oranı (ızgara) | {1e-3, 3e-4} |
| CNN | Erken durdurma | `tune` kaybı, sabır 3 epoch; en iyi ağırlıklar geri yüklenir |
| CNN | Dropout | 0,2 |
