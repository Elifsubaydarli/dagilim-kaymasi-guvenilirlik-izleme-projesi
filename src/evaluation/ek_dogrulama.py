"""Aşama 5 (ek doğrulama): hocanın beklediği iki ek kontrol.

1. Çapraz doğrulama: ana deneylerde hiperparametre seçimi sabit bir `tune` kümesinde yapıldı.
   Burada seçilen ayarlarla eğitim kümesinde 5 katlı çapraz doğrulama yapılır. UCI'de katlar
   hasta kimliğine göre (StratifiedGroupKFold) oluşturulur; aynı hastanın kayıtları iki katta
   bulunmaz. ACS'de katmanlı 5 kat (eğitim alt örneği tohum 0 ile ana deneydekiyle aynıdır).
   XGBoost ve CNN için erken durdurma ve F1 eşiği, ana deneydeki gibi `tune` kümesinde yapılır.
2. UCI duyarlılık analizi: Strack ve ark. (2014) ölümle sonuçlanan ve bakımevine (hospice)
   taburcu edilen yatışları çıkarmıştır. Faz 1 tanımında bu kayıtlar veride kalmıştı. Burada
   bu kayıtlar eğitim/tune/test'ten çıkarılarak modeller 3 tohumla yeniden eğitilir ve ana
   modellerle aynı (filtrelenmiş) test kümesinde karşılaştırılır.

Kullanım (depo kökünden):
    python src/evaluation/ek_dogrulama.py --cv --tasks DiabetesReadmission ACSIncome ACSEmployment
    python src/evaluation/ek_dogrulama.py --olum
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/

import numpy as np
import pandas as pd
import torch
from scipy import sparse
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, train_test_split

import config as C
import models as M

# Strack ve ark. (2014) ve IDS_mapping.csv: 11, 19, 20, 21 = ölüm; 13, 14 = bakımevi (hospice).
OLUM_HOSPICE = [11, 13, 14, 19, 20, 21]
N_FOLDS = 5


def best_params(task: str) -> dict:
    log = pd.read_csv(C.RESULTS / f"hiperparametre_arama_{task}.csv")
    log = log[(log["task"] == task) & (~log["shortcut"].astype(bool))]
    out = {}
    for name, g in log.groupby("model"):
        out[name] = json.loads(g.loc[g["tune_auc"].idxmax(), "params"])
    return out


def uci_patient_ids() -> pd.Series:
    """data_tasks.prepare_diabetes ile aynı sırada eğitim satırlarının hasta kimlikleri."""
    from data import data_tasks as D
    data = pd.read_csv(C.DATA_DIR / "tableshift_diabetes" / "diabetic_data.csv",
                       na_values=["?"], low_memory=False)
    data = data.dropna(subset=["race"]).copy()
    data["target"] = data["readmitted"].eq("<30").astype(np.int8)
    ood_mask = data["admission_source_id"].eq(7)
    ood_patients = set(data.loc[ood_mask, "patient_nbr"].unique())
    source = data.loc[~ood_mask & ~data["patient_nbr"].isin(ood_patients)]
    plabel = source.groupby("patient_nbr")["target"].max()
    p_train, _ = train_test_split(plabel.index.to_numpy(), test_size=0.20,
                                  random_state=D.RANDOM_STATE, stratify=plabel.to_numpy())
    tr = source.loc[source["patient_nbr"].isin(set(p_train))].reset_index(drop=True)
    cached = C.load_split("DiabetesReadmission", "train")
    feats = C.features("DiabetesReadmission", False)
    assert len(tr) == len(cached)
    assert (tr["target"].to_numpy() == cached["target"].to_numpy()).all()
    assert (tr["discharge_disposition_id"].to_numpy()
            == cached["discharge_disposition_id"].to_numpy()).all()
    assert set(feats) <= set(cached.columns)
    return tr["patient_nbr"]


def fit_eval(task, name, params, seed, train, tune, evals: dict) -> dict:
    feats = C.features(task, False)
    pre = C.build_preprocessor(task, False).fit(train[feats])
    Z = sparse.csr_matrix(pre.transform(train[feats]))
    Zv = sparse.csr_matrix(pre.transform(tune[feats]))
    y, yv = train["target"].to_numpy(), tune["target"].to_numpy()
    est = M.fit_estimator(name, params, seed, Z, y, Zv, yv)
    thr = M.best_f1_threshold(yv, est.predict_proba(Zv)[:, 1])
    out = {}
    for key, frame in evals.items():
        p = est.predict_proba(sparse.csr_matrix(pre.transform(frame[feats])))[:, 1]
        out[key] = M.evaluate(frame["target"].to_numpy(), p, thr)
    return out


def run_cv(tasks, models, resume=False):
    path = C.RESULTS / "capraz_dogrulama_katlar.csv"
    rows = pd.read_csv(path).to_dict("records") if (resume and path.exists()) else []
    done = {(r["task"], r["model"], int(r["fold"])) for r in rows}
    for task in tasks:
        params = best_params(task)
        full = C.load_split(task, "train")
        tune = C.load_split(task, "tune")
        if task == "DiabetesReadmission":
            groups = uci_patient_ids().to_numpy()
            train = full
            splitter = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=0)
            folds = list(splitter.split(train, train["target"], groups))
            for tr_i, va_i in folds:
                assert not set(groups[tr_i]) & set(groups[va_i]), "hasta sızıntısı"
        else:
            train = M.subsample(full, M.MAX_TRAIN, 0)
            splitter = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=0)
            folds = list(splitter.split(train, train["target"]))
        for name in models:
            for k, (tr_i, va_i) in enumerate(folds):
                if (task, name, k) in done:      # --devam: yarıda kalan koşu kaldığı yerden sürer
                    continue
                t0 = time.time()
                res = fit_eval(task, name, params[name], 0, train.iloc[tr_i], tune,
                               {"fold": train.iloc[va_i]})["fold"]
                rows.append({"task": task, "model": name, "fold": k, **res,
                             "seconds": round(time.time() - t0, 1)})
                print(task, name, k, round(res["roc_auc"], 4), f"{time.time()-t0:.0f}s",
                      flush=True)
                pd.DataFrame(rows).to_csv(path, index=False)
    df = pd.read_csv(C.RESULTS / "capraz_dogrulama_katlar.csv")
    metrics = ["accuracy", "precision", "recall", "f1", "roc_auc", "pr_auc", "brier", "ece"]
    summ = df.groupby(["task", "model"])[metrics].agg(["mean", "std"])
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ.reset_index().to_csv(C.RESULTS / "capraz_dogrulama_ozet.csv", index=False)
    return summ


def run_olum(models):
    task = "DiabetesReadmission"
    params = best_params(task)
    tr, tu, te = (C.load_split(task, s) for s in ("train", "tune", "test"))
    keep = lambda f: f[~f["discharge_disposition_id"].isin(OLUM_HOSPICE)]  # noqa: E731
    ftr, ftu, fte = keep(tr), keep(tu), keep(te)
    meta = {"train_removed": len(tr) - len(ftr), "tune_removed": len(tu) - len(ftu),
            "test_removed": len(te) - len(fte), "train_n": len(tr),
            "removed_positive": int(tr["target"].sum() - ftr["target"].sum()
                                    + tu["target"].sum() - ftu["target"].sum()
                                    + te["target"].sum() - fte["target"].sum())}
    print(meta, flush=True)
    rows = []
    for seed in M.SEEDS:
        for name in models:
            for variant, (a, b) in {"Faz 1 tanımı": (tr, tu),
                                    "Ölüm/bakımevi çıkarıldı": (ftr, ftu)}.items():
                res = fit_eval(task, name, params[name], seed, a, b,
                               {"test_filtreli": fte, "test_tam": te})
                for split, r in res.items():
                    rows.append({"model": name, "seed": seed, "egitim": variant,
                                 "test": split, **r})
                print(name, seed, variant, round(res["test_filtreli"]["roc_auc"], 4), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(C.RESULTS / "uci_olum_hospice_duyarlilik.csv", index=False)
    (C.RESULTS / "uci_olum_hospice_meta.json").write_text(json.dumps(meta, indent=2))
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cv", action="store_true")
    ap.add_argument("--olum", action="store_true")
    ap.add_argument("--devam", action="store_true", help="yarıda kalan CV koşusunu sürdür")
    ap.add_argument("--tasks", nargs="*", default=C.TASKS)
    ap.add_argument("--models", nargs="*", default=M.MODELS)
    args = ap.parse_args()
    torch.set_num_threads(4)
    if args.olum:
        run_olum(args.models)
    if args.cv:
        run_cv(args.tasks, args.models, args.devam)


if __name__ == "__main__":
    main()
