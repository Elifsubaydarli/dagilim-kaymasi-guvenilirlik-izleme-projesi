"""Ortak ayarlar: klasör yolları, görev tanımları ve bölme yükleme.

Kod 5 aşamaya ayrılmıştır (hepsi `src/` altında):
1. data/       – veri yükleme, bölme ve ön işleme
2. models/     – LR, RF, XGBoost, 1B CNN eğitimi ve ızgara araması
3. shifts/     – kontrollü ve doğal kaymalar
4. signals/    – 11 etiketsiz sinyal ve izleme
5. evaluation/ – analiz, istatistik testleri, şekil/tablolar, literatür deneyleri

Ön işleme kuralları `data/preprocessing.py` içindedir (Faz 1 ile aynı); burada yeniden
dışa aktarılır. Önbellekteki eğitilmiş modeller bu fonksiyonlara `config.*` adıyla
başvurduğundan bu adlar korunmalıdır.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd

SRC = Path(__file__).resolve().parent                     # src/
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from data.preprocessing import (  # noqa: E402  (ön işleme Faz 1 ile ortak)
    CATEGORICAL_FEATURES as CATEGORICAL,
    NUMERIC_FEATURES as NUMERIC,
    SHORTCUT_COL,
    build_preprocessor,
    features,
    normalize_missing_values,
    stringify_categories,
)

ROOT = SRC.parent                                          # depo kökü
OUT = ROOT / "faz2" / "outputs"                            # Faz 2 çıktıları
RESULTS = OUT / "results"
FIGURES = OUT / "figures"
TABLES = OUT / "tables"
# Varsayılan: depo kök klasörü (data/ burada). Başka yer için DKGI_WORK ortam değişkeni.
WORK = Path(os.environ.get("DKGI_WORK", ROOT))
DATA_DIR = WORK / "data"                                   # ham veriler (git dışı)
CACHE = WORK / "cache"                                     # parquet ve model önbelleği

TASKS = ["ACSIncome", "ACSEmployment", "DiabetesReadmission"]
TASK_LABEL = {"ACSIncome": "ACSIncome", "ACSEmployment": "ACSEmployment",
              "DiabetesReadmission": "UCI Readmission"}

__all__ = ["CATEGORICAL", "NUMERIC", "SHORTCUT_COL", "build_preprocessor", "features",
           "normalize_missing_values", "stringify_categories", "ROOT", "OUT", "RESULTS",
           "FIGURES", "TABLES", "WORK", "DATA_DIR", "CACHE", "TASKS", "TASK_LABEL",
           "load_split", "ood_splits"]


def load_split(task: str, split: str) -> pd.DataFrame:
    return pd.read_parquet(CACHE / f"{task}__{split}.parquet")


def ood_splits(task: str) -> dict[str, str]:
    """Doğal kayma bağlamları: ad -> açıklama."""
    if task == "DiabetesReadmission":
        return {"ood_domain": "Yatış kaynağı 7 (acil servis)"}
    return {"ood_temporal": "2018 CA (zamansal)", "ood_geo2014": "2014 MI (coğrafi)",
            "ood_geo2018": "2018 MI (zamansal+coğrafi)"}
