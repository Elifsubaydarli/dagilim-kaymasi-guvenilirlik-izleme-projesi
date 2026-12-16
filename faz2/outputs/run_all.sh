#!/usr/bin/env bash
# Faz 2 deneylerinin tamamını 5 aşamada sırayla çalıştırır (4 çekirdekli CPU'da ~3-4 saat).
# Kod depo kökündeki src/ klasöründedir.
# Ham veriler depo kökündeki data/ altında olmalıdır (başka yer için DKGI_WORK=/klasör):
#   data/folktables/2014/1-Year/ss14pca.csv, ss14pmi.csv
#   data/folktables/2018/1-Year/psam_p06.csv, psam_p26.csv
#   data/tableshift_diabetes/diabetic_data.csv
set -euo pipefail
cd "$(dirname "$0")/../.."
python src/data/data_tasks.py                                   # 1) bölmeler -> cache/*.parquet
python src/models/train_models.py                               # 2) LR, RF, XGB, CNN x 3 tohum
python src/models/train_models.py --shortcut --models LR RF XGB # 2) kısayol senaryosu modelleri
for t in DiabetesReadmission ACSIncome ACSEmployment; do        # 3-4) kaymalar + sinyaller
  python src/signals/drift_signals.py --tasks "$t" --out "izleme_${t}.parquet"
done
python src/signals/drift_signals.py --shortcut --out izleme_shortcut.parquet
python src/evaluation/analysis.py                               # 5) tablolar, şekiller, testler
python src/evaluation/literatur_deneyleri.py                    # 5) SMOTE, kalibrasyon, SHAP
python src/evaluation/ek_dogrulama.py --cv --olum             # 5) çapraz doğrulama + UCI duyarlılık
