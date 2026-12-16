"""Aşama 1 (veri): üç görevin ham özellik tablolarını ve bölmelerini hazırlar.

Faz 1 ile aynı görev tanımları kullanılır:
* ACSIncome ve ACSEmployment: Folktables 0.0.12, 2014 CA kaynak; 2018 CA (zamansal),
  2014 MI ve 2018 MI (coğrafi) değerlendirme bağlamları.
* UCI Diabetes 130-US Hospitals: `readmitted == "<30"` pozitif; `admission_source_id == 7`
  (acil servis) alan dışı; eksik `race` satırları çıkarılır; hasta kimliği örtüşmez.

Faz 1'de kaynak veri %80 eğitim / %20 iç doğrulama olarak bölünmüştü (random_state=42).
Faz 2'de iç doğrulama bölümü üçe ayrılır: `tune` (hiperparametre ve erken durdurma),
`calib` (izleme referansı ve eşik kalibrasyonu) ve `test` (dağıtım içi test ve kontrollü
kaymaların kaynak havuzu). UCI'de bölme hasta düzeyinde yapılır (Faz 1 ile aynı
%80/%20 hasta bölmesi; iç doğrulama hastaları üçe ayrılır).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri


import numpy as np
import pandas as pd
from folktables import ACSDataSource, ACSEmployment, ACSIncome
from sklearn.model_selection import train_test_split

import config as C

RANDOM_STATE = 42
FOLK_TASKS = {"ACSIncome": ACSIncome, "ACSEmployment": ACSEmployment}


def _load_acs(task_name: str, year: int, state: str) -> pd.DataFrame:
    source = ACSDataSource(
        survey_year=str(year), horizon="1-Year", survey="person",
        root_dir=str(C.DATA_DIR / "folktables"),
    )
    raw = source.get_data(states=[state], download=False)
    task = FOLK_TASKS[task_name]
    filtered = task._preprocess(raw.copy())
    X = filtered[task.features].copy().replace(-1, np.nan).reset_index(drop=True)
    y = np.asarray(task.target_transform(filtered[task.target])).astype(np.int8).ravel()
    X["target"] = y
    return X


def _three_way(frame: pd.DataFrame, stratify_col: str | None, seed: int):
    a, rest = train_test_split(frame, test_size=2 / 3, random_state=seed,
                               stratify=None if stratify_col is None else frame[stratify_col])
    b, c = train_test_split(rest, test_size=0.5, random_state=seed,
                            stratify=None if stratify_col is None else rest[stratify_col])
    return a, b, c


def prepare_acs(task_name: str) -> dict:
    src = _load_acs(task_name, 2014, "CA")
    train, internal = train_test_split(src, test_size=0.20, random_state=RANDOM_STATE,
                                       stratify=src["target"])
    tune, calib, test = _three_way(internal, "target", RANDOM_STATE)
    splits = {"train": train, "tune": tune, "calib": calib, "test": test}
    splits["ood_temporal"] = _load_acs(task_name, 2018, "CA")       # 2018 CA
    splits["ood_geo2014"] = _load_acs(task_name, 2014, "MI")        # 2014 MI
    splits["ood_geo2018"] = _load_acs(task_name, 2018, "MI")        # 2018 MI
    return splits


def prepare_diabetes() -> dict:
    data = pd.read_csv(C.DATA_DIR / "tableshift_diabetes" / "diabetic_data.csv",
                       na_values=["?"], low_memory=False)
    data = data.dropna(subset=["race"]).copy()
    data["target"] = data["readmitted"].eq("<30").astype(np.int8)
    feats = C.NUMERIC["DiabetesReadmission"] + C.CATEGORICAL["DiabetesReadmission"]
    ood_mask = data["admission_source_id"].eq(7)
    ood_patients = set(data.loc[ood_mask, "patient_nbr"].unique())
    ood = data.loc[ood_mask]
    source = data.loc[~ood_mask & ~data["patient_nbr"].isin(ood_patients)]
    plabel = source.groupby("patient_nbr")["target"].max()
    # Faz 1 ile aynı: hastalar %80 eğitim / %20 iç doğrulama (random_state=42, katmanlı).
    p_train, p_val = train_test_split(plabel.index.to_numpy(), test_size=0.20,
                                      random_state=RANDOM_STATE, stratify=plabel.to_numpy())
    # Faz 1 iç doğrulama hastaları ACS'deki gibi üçe bölünür: tune / calib / test.
    p_tune, p_calib, p_test = _three_way(
        pd.DataFrame({"p": p_val, "y": plabel.loc[p_val].to_numpy()}), "y", RANDOM_STATE)
    p_tune, p_calib, p_test = p_tune["p"].to_numpy(), p_calib["p"].to_numpy(), p_test["p"].to_numpy()
    groups = {"train": p_train, "tune": p_tune, "calib": p_calib, "test": p_test}
    splits = {k: source.loc[source["patient_nbr"].isin(set(v)), feats + ["target"]]
              for k, v in groups.items()}
    allp = [set(v) for v in groups.values()] + [ood_patients]
    for i in range(len(allp)):
        for j in range(i + 1, len(allp)):
            assert not (allp[i] & allp[j]), "hasta kimliği çakışması"
    splits["ood_domain"] = ood[feats + ["target"]]
    return splits


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="*", default=C.TASKS)
    args = ap.parse_args()
    C.CACHE.mkdir(parents=True, exist_ok=True)
    rows = []
    for task in args.tasks:
        splits = prepare_diabetes() if task == "DiabetesReadmission" else prepare_acs(task)
        for name, frame in splits.items():
            frame = frame.reset_index(drop=True)
            frame.to_parquet(C.CACHE / f"{task}__{name}.parquet")
            rows.append({"task": task, "split": name, "n": len(frame),
                         "positive": int(frame["target"].sum()),
                         "positive_rate": round(float(frame["target"].mean()), 4)})
            print(rows[-1], flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(C.RESULTS / "bolme_ozeti.csv", index=False)


if __name__ == "__main__":
    main()
