"""Literatürdeki model çalışmalarının yöntem tercihlerini projede sınayan ek deneyler.

Faz 1 literatür taramasındaki çalışmalar (Cui ve ark. 2018; Liu ve ark. 2024) UCI yeniden
yatış görevinde sınıf dengesizliği için SMOTE kullanmış, Guo ve ark. (2017) olasılık
kalibrasyonunu, Emi-Johnson ve Nkrumah (2025) ile Lundberg ve ark. (2020) SHAP tabanlı
açıklamayı önermiştir. Bu betik üç soruyu sınar:

A. Dengesizlik: temel eğitim, sınıf ağırlıklandırma ve SMOTE (yalnızca eğitim kümesinde)
   ROC-AUC, PR-AUC, F1, duyarlılık ve kalibrasyonu nasıl etkiler? (UCI; LR, RF, XGB; 3 tohum)
B. Kalibrasyon: `calib` havuzunda öğrenilen Platt ve izotonik kalibrasyon dağıtım içi ve
   doğal kayma altında ECE/Brier'i düzeltir mi? (UCI ve ACSIncome; LR, RF, XGB; 3 tohum)
C. SHAP: XGBoost'un en önemli özellikleri literatürde bildirilenlerle örtüşüyor mu? (UCI)

Seçilen hiperparametreler ana deneydekilerle aynıdır (tables/tablo_hiperparametreler.md).
Kullanım:  python src/evaluation/literatur_deneyleri.py   (önce src/data/data_tasks.py çalışmış olmalı)
           --cizim: yalnızca kayıtlı CSV'lerden şekil ve tabloları üretir
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import warnings

os.environ.setdefault("OMP_NUM_THREADS", "4")
warnings.filterwarnings("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from imblearn.over_sampling import SMOTE
from scipy import sparse
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

import config as C
import models as M
from signals import drift_signals as MON

SEEDS = M.SEEDS
BEST = {
    "DiabetesReadmission": {"LR": {"C": 0.1}, "RF": {"max_depth": 24, "min_samples_leaf": 5},
                            "XGB": {"max_depth": 4, "learning_rate": 0.05}},
    "ACSIncome": {"LR": {"C": 1.0}, "RF": {"max_depth": 24, "min_samples_leaf": 5},
                  "XGB": {"max_depth": 8, "learning_rate": 0.1, "n_estimators": 1000}},
}
STRATEJI = {"temel": "Temel (dengesizlik önlemi yok)", "agirlik": "Sınıf ağırlıklandırma",
            "smote": "SMOTE (eğitimde aşırı örnekleme)"}
MODEL_AD = {"LR": "Lojistik Regresyon", "RF": "Random Forest", "XGB": "XGBoost"}


def veri(task, seed):
    tr = M.subsample(C.load_split(task, "train"), M.MAX_TRAIN, seed)
    feats = C.features(task)
    pre = C.build_preprocessor(task).fit(tr[feats])
    T = lambda d: sparse.csr_matrix(pre.transform(d[feats]))
    sp = {k: C.load_split(task, k) for k in ["tune", "calib", "test", *C.ood_splits(task)]}
    return pre, T(tr), tr["target"].to_numpy(), {k: (T(v), v["target"].to_numpy()) for k, v in sp.items()}


def egit(name, params, seed, Z, y, Zv, yv, strateji):
    if strateji == "smote":
        Z, y = SMOTE(random_state=seed).fit_resample(Z, y)
        Z = sparse.csr_matrix(Z)
    est = M.make_estimator(name, params, seed)
    if strateji == "agirlik":
        w = (y == 0).sum() / max((y == 1).sum(), 1)
        if name == "LR":
            est.set_params(class_weight="balanced")
        elif name == "RF":
            est.set_params(class_weight="balanced_subsample")
        else:
            est.set_params(scale_pos_weight=w)
    if name == "XGB":
        est.fit(Z, y, eval_set=[(Zv, yv)], verbose=False)
    else:
        est.fit(Z, y)
    return est


def deney_dengesizlik():
    task, rows = "DiabetesReadmission", []
    for seed in SEEDS:
        pre, Z, y, sp = veri(task, seed)
        Zv, yv = sp["tune"]
        for name in ["LR", "RF", "XGB"]:
            for st in STRATEJI:
                est = egit(name, BEST[task][name], seed, Z, y, Zv, yv, st)
                thr = M.best_f1_threshold(yv, est.predict_proba(Zv)[:, 1])
                for split in ["test", "ood_domain"]:
                    Zs, ys = sp[split]
                    r = M.evaluate(ys, est.predict_proba(Zs)[:, 1], thr)
                    rows.append({"model": name, "strateji": st, "seed": seed, "split": split, **r})
                print("dengesizlik", name, st, seed, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(C.RESULTS / "literatur_dengesizlik.csv", index=False)
    return df


def platt(p_cal, y_cal):
    lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / np.clip(1 - p, 1e-6, 1)).reshape(-1, 1)
    m = LogisticRegression(C=1e6).fit(lg(p_cal), y_cal)
    return lambda p: m.predict_proba(lg(p))[:, 1]


def izotonik(p_cal, y_cal):
    m = IsotonicRegression(out_of_bounds="clip", y_min=1e-6, y_max=1 - 1e-6).fit(p_cal, y_cal)
    return m.predict


def deney_kalibrasyon():
    rows = []
    for task in ["DiabetesReadmission", "ACSIncome"]:
        for seed in SEEDS:
            pre, Z, y, sp = veri(task, seed)
            Zv, yv = sp["tune"]
            Zc, yc = sp["calib"]
            for name in ["LR", "RF", "XGB"]:
                est = egit(name, BEST[task][name], seed, Z, y, Zv, yv, "temel")
                pc = est.predict_proba(Zc)[:, 1]
                yontem = {"Kalibrasyonsuz": lambda p: p, "Platt": platt(pc, yc), "İzotonik": izotonik(pc, yc)}
                for split in ["test", *C.ood_splits(task)]:
                    Zs, ys = sp[split]
                    p = est.predict_proba(Zs)[:, 1]
                    for yad, f in yontem.items():
                        q = f(p)
                        rows.append({"task": task, "model": name, "seed": seed, "split": split,
                                     "yontem": yad, "ece": M.ece_score(ys, q),
                                     "brier": M.brier_score_loss(ys, q),
                                     "roc_auc": M.roc_auc_score(ys, q)})
                print("kalibrasyon", task, name, seed, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(C.RESULTS / "literatur_kalibrasyon.csv", index=False)
    return df


def deney_shap():
    task, seed = "DiabetesReadmission", 0
    pre, Z, y, sp = veri(task, seed)
    Zv, yv = sp["tune"]
    est = egit("XGB", BEST[task]["XGB"], seed, Z, y, Zv, yv, "temel")
    fm = M.FittedModel(task, "XGB", pre, est)
    groups = MON.raw_groups(fm)
    Zt, _ = sp["test"]
    contrib = est.get_booster().predict(xgb.DMatrix(Zt), pred_contribs=True)[:, :-1]
    phi = np.column_stack([contrib[:, g].sum(1) for g in groups])
    names = C.NUMERIC[task] + C.CATEGORICAL[task]
    imp = pd.Series(np.abs(phi).mean(0), index=names).sort_values(ascending=False)
    out = imp.rename("ortalama_abs_shap").to_frame()
    out["pay"] = out["ortalama_abs_shap"] / out["ortalama_abs_shap"].sum()
    out.to_csv(C.RESULTS / "literatur_shap_onem.csv")
    return out


def sekiller(dg, kal, shap_imp):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    t = dg[dg.split == "test"].groupby(["model", "strateji"])[["pr_auc", "recall", "ece"]].mean()
    renk = {"temel": "#0F3D3E", "agirlik": "#9DB8B5", "smote": "#F2A541"}
    for i, (met, baslik) in enumerate([("pr_auc", "PR-AUC"), ("recall", "Duyarlılık (F1 eşiğinde)"), ("ece", "ECE (düşük iyi)")]):
        tab = t[met].unstack()[list(STRATEJI)]
        tab.index = [MODEL_AD[m] for m in tab.index]
        tab.plot.bar(ax=ax[i], rot=0, color=[renk[s] for s in tab.columns], legend=(i == 0))
        ax[i].set_title(f"UCI: {baslik}")
        ax[i].grid(axis="y", alpha=.3)
    ax[0].get_legend().remove()
    fig.legend([STRATEJI[s] for s in STRATEJI], loc="lower center", ncol=3, fontsize=10, frameon=False)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(C.FIGURES / "sekil_literatur_dengesizlik.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for i, task in enumerate(["DiabetesReadmission", "ACSIncome"]):
        d = kal[kal.task == task].copy()
        d["bağlam"] = np.where(d.split == "test", "Dağıtım içi", "Doğal kayma")
        tab = d.groupby(["model", "bağlam", "yontem"])["ece"].mean().unstack()[["Kalibrasyonsuz", "Platt", "İzotonik"]]
        tab.index = [f"{m}\n{b}" for m, b in tab.index]
        tab.plot.bar(ax=ax[i], rot=0, color=["#C8553D", "#9DB8B5", "#0F3D3E"], legend=False)
        ax[i].set_title(f"{C.TASK_LABEL[task]}: ECE (düşük iyi)")
        ax[i].tick_params(axis="x", labelsize=8)
        ax[i].grid(axis="y", alpha=.3)
    fig.legend(["Kalibrasyonsuz", "Platt", "İzotonik"], loc="lower center", ncol=3, fontsize=10, frameon=False)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(C.FIGURES / "sekil_literatur_kalibrasyon.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    top = shap_imp["pay"].head(12)[::-1]
    ax.barh(top.index, top.values, color="#0F3D3E")
    ax.set_title("UCI XGBoost: ortalama |SHAP| payı (ilk 12 özellik)")
    ax.grid(axis="x", alpha=.3)
    plt.tight_layout()
    fig.savefig(C.FIGURES / "sekil_literatur_shap.png", dpi=200)
    plt.close(fig)


def tablolar(dg, kal, shap_imp):
    def md(df, path):
        cols = list(df.columns)
        lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        for _, r in df.iterrows():
            lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        (C.TABLES / path).write_text("\n".join(lines) + "\n", encoding="utf-8")

    t = dg.groupby(["model", "strateji", "split"])[["roc_auc", "pr_auc", "f1", "recall", "brier", "ece"]].mean().reset_index()
    t["model"] = t["model"].map(MODEL_AD)
    t["strateji"] = t["strateji"].map(STRATEJI)
    t["split"] = t["split"].map({"test": "Dağıtım içi", "ood_domain": "Doğal kayma"})
    md(t.rename(columns={"model": "Model", "strateji": "Strateji", "split": "Bağlam", "roc_auc": "ROC-AUC",
                         "pr_auc": "PR-AUC", "f1": "F1", "recall": "Duyarlılık", "brier": "Brier", "ece": "ECE"}),
       "tablo_literatur_dengesizlik.md")
    kal = kal.assign(baglam=np.where(kal.split == "test", "Dağıtım içi", "Doğal kayma"))
    k = kal.groupby(["task", "model", "baglam", "yontem"])[["ece", "brier"]].mean().unstack("yontem")
    k.columns = [f"{a.upper()} {b}" for a, b in k.columns]
    k = k.reset_index()
    k["task"] = k["task"].map(C.TASK_LABEL)
    md(k.rename(columns={"task": "Görev", "model": "Model", "baglam": "Bağlam"}), "tablo_literatur_kalibrasyon.md")
    s = shap_imp.head(10).reset_index().rename(columns={"index": "Özellik", "ortalama_abs_shap": "Ort. mutlak SHAP", "pay": "Pay"})
    md(s, "tablo_literatur_shap.md")


def main():
    dg = deney_dengesizlik()
    kal = deney_kalibrasyon()
    shap_imp = deney_shap()
    sekiller(dg, kal, shap_imp)
    tablolar(dg, kal, shap_imp)
    print("bitti")


def sadece_cizim():
    """Deneyleri yeniden çalıştırmadan şekil ve tabloları kayıtlı CSV'lerden üretir."""
    dg = pd.read_csv(C.RESULTS / "literatur_dengesizlik.csv")
    kal = pd.read_csv(C.RESULTS / "literatur_kalibrasyon.csv")
    shap_imp = pd.read_csv(C.RESULTS / "literatur_shap_onem.csv", index_col=0)
    sekiller(dg, kal, shap_imp)
    tablolar(dg, kal, shap_imp)


if __name__ == "__main__":
    import sys
    sadece_cizim() if "--cizim" in sys.argv else main()
