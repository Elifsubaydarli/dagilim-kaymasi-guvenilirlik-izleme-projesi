"""Erken uyarı değerlendirmesi, sinyal birleşimleri, istatistiksel testler ve görseller.

Girdi: `signals/drift_signals.py` çıktısı pencere tabloları (cache/runs/*.parquet).
Çıktı: faz2/outputs/results/*.csv, faz2/outputs/tables/*.md, faz2/outputs/figures/*.png

Tanımlar
* Bozulma olayı: pencere ROC-AUC < (1-δ)·AUC_ID (AUC_ID: modelin tüm `test` havuzundaki AUC'si),
  δ = %5 (duyarlılık: %2, %10). İkincil ölçüt olarak doğruluk da raporlanır.
* Eşik: her kurulum için dağıtım içi bootstrap pencerelerinde (calib havuzu) %95 yüzdelik
  → nominal yanlış alarm oranı %5.
* Bozulma AUROC'si: bir senaryodaki tüm pencerelerde, sinyalin bozulan/bozulmayan pencereleri
  ayırma başarısı.
* Uyarı önceliği (lead): düzey ortalamalarında ilk alarm düzeyi (pencerelerin ≥%50'si eşik
  üstü) ile ilk bozulma düzeyi (ortalama AUC < (1-δ)·AUC_ID) arasındaki adım farkı;
  pozitif = bozulmadan önce uyarı.
* Birleşimler: (i) sabit ağırlıklı ortalama z, (ii) öğrenilmiş genel lojistik birleşim,
  (iii) kayma türüne duyarlı birleşim (tür sınıflandırıcı + türe özgü ağırlıklar).
  (ii) ve (iii) "bir kayma türü dışarıda" (LOSO) ve "bir veri seti dışarıda" (LODO) ile
  değerlendirilir.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import warnings

warnings.filterwarnings("ignore")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from statsmodels.stats.multitest import multipletests

import config as C
from shifts.controlled_shifts import LEVELS, SHIFT_LABEL
from signals.drift_signals import SIGNAL_FAMILY, SIGNAL_LABEL, SIGNALS

SETUP = ["task", "model", "seed", "shortcut"]
DELTAS = [0.02, 0.05, 0.10]
DELTA = 0.05
Q = 0.95
MIN_CLASS = 10   # AUROC için her sınıfta gereken en az pencere (aksi halde tanımsız)
COMBOS = ["fixed_mean_z", "learned_global", "shift_aware", "shift_aware_topk"]
TOPK = 3
COMBO_LABEL = {"fixed_mean_z": "Sabit ağırlıklı (ort. z)",
               "learned_global": "Öğrenilmiş genel birleşim",
               "shift_aware": "Kayma türüne duyarlı (LR uzmanlar)",
               "shift_aware_topk": "Kayma türüne duyarlı (en iyi-3 sinyal)"}
METHODS = SIGNALS + COMBOS
LABEL = {**SIGNAL_LABEL, **COMBO_LABEL}
plt.rcParams.update({"figure.dpi": 150, "savefig.dpi": 200, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})


def slog(x):
    return np.sign(x) * np.log1p(np.abs(x))


# ------------------------------------------------------------------ yükleme
def load_windows() -> pd.DataFrame:
    files = sorted((C.CACHE / "runs").glob("izleme_*.parquet"))
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    df["shortcut"] = df["shortcut"].astype(bool)
    return df


def add_z(df: pd.DataFrame) -> pd.DataFrame:
    """Her kurulumun ID pencerelerine göre z-skoru ve %95 eşiklerini ekler."""
    out = []
    for _, g in df.groupby(SETUP):
        g = g.copy()
        idw = g[g.phase == "id_calib"]
        for s in SIGNALS:
            mu, sd = idw[s].mean(), idw[s].std()
            g[f"z_{s}"] = (g[s] - mu) / (sd if sd > 1e-12 else 1e-12)
            g[f"thr_{s}"] = idw[s].quantile(Q)
        out.append(g)
    return pd.concat(out, ignore_index=True)


def label_degradation(df, delta, metric="auc"):
    ref = df["id_auc_full"] if metric == "auc" else df["id_acc_full"]
    return (df[f"perf_{metric}"] < (1 - delta) * ref).astype(int)


# ------------------------------------------------------------------ birleşimler
def zfeat(df):
    return slog(df[[f"z_{s}" for s in SIGNALS]].to_numpy())


def fit_shift_aware(train: pd.DataFrame, ycol: str):
    Xtr = zfeat(train)
    kind = np.where(train["phase"] == "id_calib", "none", train["scenario"])
    kind = np.where((train["phase"] == "shift") & (train["level"] == 0), "none", kind)
    type_clf = LogisticRegression(max_iter=2000, C=1.0).fit(Xtr, kind)
    experts = {}
    glob = LogisticRegression(max_iter=2000, C=1.0, class_weight="balanced").fit(
        Xtr, train[ycol])
    for k in type_clf.classes_:
        m = kind == k
        yk = train[ycol].to_numpy()[m]
        if k == "none" or len(np.unique(yk)) < 2 or yk.sum() < 10:
            experts[k] = glob
        else:
            experts[k] = LogisticRegression(max_iter=2000, C=1.0,
                                            class_weight="balanced").fit(Xtr[m], yk)
    # monoton varyant: her tür için eğitimde en yüksek bozulma AUROC'lu TOPK sinyalin
    # ortalama z'si (negatif ağırlık yok; sinyallerin tümü "yüksek = alarm" yönlüdür)
    topk = {}
    yall = train[ycol].to_numpy()
    def best(mask):
        y = yall[mask]
        if len(np.unique(y)) < 2:
            mask, y = np.ones(len(yall), bool), yall
        auc = [roc_auc_score(y, Xtr[mask, j]) for j in range(Xtr.shape[1])]
        return np.argsort(auc)[::-1][:TOPK]
    for k in type_clf.classes_:
        topk[k] = best(kind == k) if k != "none" else best(np.ones(len(yall), bool))
    return type_clf, experts, glob, topk


def score_shift_aware_topk(model, df):
    type_clf, _, _, topk = model
    X = zfeat(df)
    P = type_clf.predict_proba(X)
    s = np.zeros(len(df))
    for j, k in enumerate(type_clf.classes_):
        s += P[:, j] * X[:, topk[k]].mean(1)
    return s


def score_shift_aware(model, df):
    type_clf, experts = model[0], model[1]
    X = zfeat(df)
    P = type_clf.predict_proba(X)
    s = np.zeros(len(df))
    for j, k in enumerate(type_clf.classes_):
        s += P[:, j] * experts[k].predict_proba(X)[:, 1]
    return s, type_clf.classes_[P.argmax(1)]


def combo_scores(df: pd.DataFrame, holdout_col: str, ycol: str) -> pd.DataFrame:
    """LOSO (holdout_col='scenario') veya LODO (holdout_col='task') birleşim skorları.

    Dağıtım içi pencereler ikiye ayrılır: rep < 50 öğrenilen birleşimlerin eğitimine
    ("kayma yok" sınıfı), rep >= 50 eşik kalibrasyonuna girer; böylece eşikler eğitimde
    görülmemiş pencerelerden hesaplanır. Yalnızca kayma pencereleri döndürülür.
    """
    df = df.copy()
    df["fixed_mean_z"] = slog(df[[f"z_{s}" for s in SIGNALS]].to_numpy()).mean(1)
    idw = df.phase == "id_calib"
    id_train, id_thr = idw & (df.rep < 50), idw & (df.rep >= 50)
    shift = df.phase == "shift"
    parts = []
    for h in df.loc[shift, holdout_col].unique():
        tr_mask = (shift & (df[holdout_col] != h)) | id_train
        if holdout_col == "task":
            tr_mask &= df["task"] != h
            thr_mask = id_thr & (df["task"] == h)
        else:
            thr_mask = id_thr
        model = fit_shift_aware(df[tr_mask], ycol)
        te = df[(shift & (df[holdout_col] == h)) | thr_mask].copy()
        te["shift_aware"], te["pred_type"] = score_shift_aware(model, te)
        te["learned_global"] = model[2].predict_proba(zfeat(te))[:, 1]
        te["shift_aware_topk"] = score_shift_aware_topk(model, te)
        ref = te[te.phase == "id_calib"]
        out = te[te.phase == "shift"].copy()
        for c in COMBOS:
            q95 = ref.groupby(SETUP)[c].quantile(Q).rename(f"thr_{c}")
            q99 = ref.groupby(SETUP)[c].quantile(0.99).rename(f"thr99_{c}")
            out = out.merge(q95, left_on=SETUP, right_index=True).merge(
                q99, left_on=SETUP, right_index=True)
        parts.append(out)
    return pd.concat(parts, ignore_index=True)


# ------------------------------------------------------------------ metrikler
def evaluate_methods(df: pd.DataFrame, ycol: str) -> pd.DataFrame:
    rows = []
    sh = df[df.phase == "shift"]
    for key, g in sh.groupby(SETUP + ["scenario"]):
        y = g[ycol].to_numpy()
        lvl_perf = g.groupby("level")["perf_auc"].mean()
        ref = g["id_auc_full"].iloc[0]
        delta = float(ycol.split("_")[-1]) / 100 if ycol.startswith("deg_") else DELTA
        deg_lvls = lvl_perf.index[lvl_perf < (1 - delta) * ref]
        deg_level = int(deg_lvls.min()) if len(deg_lvls) else None
        for m in METHODS:
            s = g[m].to_numpy()
            thr = g[f"thr_{m}"].iloc[0]
            alarm = s > thr
            auroc = roc_auc_score(y, s) if min(y.sum(), (1 - y).sum()) >= MIN_CLASS else np.nan
            frac = pd.Series(alarm).groupby(g["level"].to_numpy()).mean()
            al = frac.index[frac >= 0.5]
            alarm_level = int(al.min()) if len(al) else None
            if deg_level is None and alarm_level is None:
                outcome, lead = "sessiz-doğru", np.nan
            elif deg_level is None:
                outcome, lead = "yanlış alarm", np.nan
            elif alarm_level is None:
                outcome, lead = "kaçırıldı", np.nan
            else:
                lead = deg_level - alarm_level
                outcome = "erken" if lead > 0 else ("zamanında" if lead == 0 else "geç")
            rows.append({**dict(zip(SETUP + ["scenario"], key)), "method": m,
                         "det_auroc": auroc,
                         "tpr": alarm[y == 1].mean() if (y == 1).any() else np.nan,
                         "fpr": alarm[y == 0].mean() if (y == 0).any() else np.nan,
                         "fpr_level0": alarm[g["level"].to_numpy() == 0].mean(),
                         "deg_level": deg_level, "alarm_level": alarm_level,
                         "lead": lead, "outcome": outcome, "deg_rate": y.mean()})
    return pd.DataFrame(rows)


def boot_ci(x, n=2000, seed=0):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    bs = rng.choice(x, (n, len(x))).mean(1)
    return x.mean(), np.quantile(bs, 0.025), np.quantile(bs, 0.975)


# ------------------------------------------------------------------ görseller
def savefig(fig, name):
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIGURES / name, bbox_inches="tight")
    plt.close(fig)


def md_table(df: pd.DataFrame, path, floatfmt=3):
    def fmt(v):
        if isinstance(v, float):
            return "" if np.isnan(v) else f"{v:.{floatfmt}f}"
        return str(v)
    lines = ["| " + " | ".join(map(str, df.columns)) + " |",
             "|" + "|".join(["---"] * len(df.columns)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(fmt(v) for v in r.values) + " |")
    C.TABLES.mkdir(parents=True, exist_ok=True)
    (C.TABLES / path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def fig_model_performance():
    perf = pd.concat([pd.read_csv(f) for f in C.RESULTS.glob("model_performans_*.csv")
                      if "shortcut" not in f.name])
    split_lbl = {"test": "Dağıtım içi test", "ood_temporal": "2018 CA", "ood_geo2014": "2014 MI",
                 "ood_geo2018": "2018 MI", "ood_domain": "Yatış kaynağı 7"}
    perf["Bağlam"] = perf["split"].map(split_lbl)
    agg = (perf.groupby(["task", "model", "split", "Bağlam"])
           [["accuracy", "f1", "precision", "recall", "roc_auc", "pr_auc", "brier", "ece"]]
           .agg(["mean", "std"]))
    agg.columns = [f"{a}_{b}" for a, b in agg.columns]
    agg = agg.reset_index()
    agg.to_csv(C.RESULTS / "model_performans_ozet.csv", index=False)
    tab = agg.copy()
    for m in ["accuracy", "f1", "roc_auc", "pr_auc", "brier", "ece"]:
        tab[m] = tab[f"{m}_mean"].map("{:.3f}".format) + " ± " + tab[f"{m}_std"].map("{:.3f}".format)
    order = {"LR": 0, "RF": 1, "XGB": 2, "CNN": 3}
    tab = tab.sort_values(["task", "split", "model"], key=lambda s: s.map(order) if s.name == "model" else s)
    md_table(tab[["task", "Bağlam", "model", "accuracy", "f1", "roc_auc", "pr_auc", "brier", "ece"]]
             .rename(columns={"task": "Görev", "model": "Model", "accuracy": "Accuracy",
                              "f1": "F1", "roc_auc": "ROC-AUC", "pr_auc": "PR-AUC",
                              "brier": "Brier", "ece": "ECE"}), "tablo_model_performans.md")
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.4))
    for ax, task in zip(axes, C.TASKS):
        d = agg[agg.task == task]
        sns.barplot(data=d, x="model", y="roc_auc_mean", hue="Bağlam", ax=ax,
                    order=["LR", "RF", "XGB", "CNN"], palette="Set2")
        ax.set_title(C.TASK_LABEL[task])
        ax.set_ylim(0.5, 0.95)
        ax.set_xlabel("")
        ax.set_ylabel("ROC-AUC (3 tohum ort.)")
        ax.legend(fontsize=7, loc="lower right")
    savefig(fig, "sekil_model_performans.png")
    # hiperparametre tablosu
    hp = pd.concat([pd.read_csv(f) for f in C.RESULTS.glob("hiperparametre_arama_*.csv")])
    hp = hp[~hp["shortcut"].astype(bool)].drop_duplicates().reset_index(drop=True)
    best = hp.loc[hp.groupby(["task", "model"])["tune_auc"].idxmax()]
    md_table(best[["task", "model", "params", "tune_auc"]].rename(
        columns={"task": "Görev", "model": "Model", "params": "Seçilen parametreler",
                 "tune_auc": "Ayar AUC"}), "tablo_hiperparametreler.md")
    return agg


def fig_degradation(df):
    sh = df[df.phase == "shift"].copy()
    sh["rel_auc"] = sh["perf_auc"] / sh["id_auc_full"]
    scen = [s for s in LEVELS if s in sh.scenario.unique()]
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.2), sharey=True, constrained_layout=True)
    for ax, s in zip(axes.ravel(), scen):
        d = sh[sh.scenario == s]
        sns.lineplot(data=d, x="level", y="rel_auc", hue="task", style="model", ax=ax,
                     errorbar=("ci", 95), markers=True, dashes=False, legend=(s == scen[0]))
        ax.axhline(1 - DELTA, color="r", ls="--", lw=0.8)
        ax.set_title(SHIFT_LABEL[s])
        ax.set_xlabel("Şiddet düzeyi")
        ax.set_ylabel("Göreli AUC")
    for ax in axes.ravel()[len(scen):]:
        ax.axis("off")
    if scen:
        axes.ravel()[0].legend(fontsize=6, ncol=2)
    savefig(fig, "sekil_bozulma_egrileri.png")


def fig_signal_response(df):
    sh = df[df.phase == "shift"]
    sel = ["conf_drop", "bbsd_ks", "atc", "psi", "domain_auc", "shap_shift", "esd_auc",
           "dep_mismatch"]
    scen = [s for s in LEVELS if s in sh.scenario.unique()]
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.2), sharey=True, constrained_layout=True)
    for ax, s in zip(axes.ravel(), scen):
        d = sh[sh.scenario == s]
        m = d.groupby("level")[[f"z_{x}" for x in sel]].median()
        for x in sel:
            ax.plot(m.index, slog(m[f"z_{x}"]), marker="o", ms=3, label=SIGNAL_LABEL[x])
        ax.axhline(slog(1.645), color="k", ls=":", lw=0.8)
        ax.set_title(SHIFT_LABEL[s])
        ax.set_xlabel("Şiddet düzeyi")
        ax.set_ylabel("sign·log(1+|z|) (medyan)")
    for ax in axes.ravel()[len(scen):]:
        ax.axis("off")
    axes.ravel()[0].legend(fontsize=6)
    savefig(fig, "sekil_sinyal_tepkileri.png")


def fig_heatmap(res, value, name, title, fmt=".2f", cmap="viridis", center=None):
    piv = res.groupby(["method", "scenario"])[value].mean().unstack()
    piv = piv.reindex([m for m in METHODS if m in piv.index])
    piv = piv[[s for s in LEVELS if s in piv.columns]]
    piv.index = [LABEL[m] for m in piv.index]
    piv.columns = [SHIFT_LABEL[c] for c in piv.columns]
    fig, ax = plt.subplots(figsize=(8, 5.2))
    sns.heatmap(piv, annot=True, fmt=fmt, cmap=cmap, center=center, ax=ax,
                cbar_kws={"shrink": 0.7})
    ax.set_title(title)
    savefig(fig, name)
    return piv


# ------------------------------------------------------------------ ana akış
def main():
    df = add_z(load_windows())
    for d in DELTAS:
        df[f"deg_{int(d * 100)}"] = label_degradation(df, d)
    df["deg_acc_5"] = label_degradation(df, 0.05, "acc")
    ycol = f"deg_{int(DELTA * 100)}"
    # ---- model performansı
    fig_model_performance()
    # ---- bozulma ve sinyal eğrileri
    fig_degradation(df)
    fig_signal_response(df)
    lvl = (df[df.phase == "shift"].assign(rel_auc=lambda d: d.perf_auc / d.id_auc_full)
           .groupby(["task", "scenario", "level", "severity"])
           [["rel_auc", "perf_auc", "perf_acc", "ece", "brier"]].mean().reset_index())
    lvl.to_csv(C.RESULTS / "bozulma_duzey_ozeti.csv", index=False)
    # ---- birleşimler (LOSO) ve değerlendirme
    loso = combo_scores(df, "scenario", ycol)
    res = evaluate_methods(loso, ycol)
    res.to_csv(C.RESULTS / "erken_uyari_sonuclari_LOSO.csv", index=False)
    # ID yanlış alarm oranı (eşik kalibrasyon pencereleri dışındaki seviye-0 pencereler)
    summ = []
    for m in METHODS:
        r = res[res.method == m]
        mu, lo, hi = boot_ci(r.det_auroc)
        summ.append({"Yöntem": LABEL[m], "Aile": SIGNAL_FAMILY.get(m, "Birleşim"),
                     "Bozulma AUROC": mu, "%95 GA alt": lo, "%95 GA üst": hi,
                     "TPR": r.tpr.mean(), "Yanlış alarm (bozulmayan)": r.fpr.mean(),
                     "Yanlış alarm (düzey 0)": r.fpr_level0.mean(),
                     "Erken/zamanında (%)": 100 * r.outcome.isin(["erken", "zamanında"]).mean(),
                     "Kaçırıldı (%)": 100 * (r.outcome == "kaçırıldı").mean(),
                     "Ort. öncelik (adım)": r.lead.mean()})
    summ = pd.DataFrame(summ).sort_values("Bozulma AUROC", ascending=False)
    summ.to_csv(C.RESULTS / "yontem_ozeti_LOSO.csv", index=False)
    md_table(summ, "tablo_yontem_ozeti.md")
    piv = fig_heatmap(res, "det_auroc", "sekil_bozulma_auroc_isi.png",
                      "Bozulma tespiti AUROC (LOSO; görev×model×tohum ort.)")
    md_table(piv.reset_index().rename(columns={"index": "Yöntem"}), "tablo_auroc_senaryo.md")
    pl = fig_heatmap(res, "lead", "sekil_uyari_onceligi_isi.png",
                     "Ortalama uyarı önceliği (adım; + = bozulmadan önce)", fmt=".1f",
                     cmap="RdBu", center=0)
    md_table(pl.reset_index().rename(columns={"index": "Yöntem"}), "tablo_oncelik_senaryo.md")
    fig_heatmap(res, "fpr", "sekil_yanlis_alarm_isi.png",
                "Bozulmayan pencerelerde alarm oranı", cmap="magma_r")
    # sonuç dağılımı
    oc = (res.groupby(["method", "outcome"]).size().unstack(fill_value=0))
    oc = oc.div(oc.sum(1), axis=0) * 100
    oc = oc.reindex([m for m in METHODS])
    oc.index = [LABEL[m] for m in oc.index]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cols = [c for c in ["erken", "zamanında", "geç", "kaçırıldı", "yanlış alarm", "sessiz-doğru"]
            if c in oc.columns]
    oc[cols].plot.barh(stacked=True, ax=ax, colormap="tab10", width=0.8)
    ax.set_xlabel("Senaryo-kurulum oranı (%)")
    ax.legend(fontsize=7, bbox_to_anchor=(1, 1))
    savefig(fig, "sekil_uyari_sonuclari.png")
    # ---- istatistiksel testler: en iyi birleşim vs tek sinyaller (eşleşmiş Wilcoxon, Holm)
    best_combo = max(COMBOS, key=lambda c: res[res.method == c].det_auroc.mean())
    pv = res.pivot_table(index=SETUP + ["scenario"], columns="method", values="det_auroc")
    tests = []
    for m in METHODS:
        if m == best_combo:
            continue
        d = pv[[best_combo, m]].dropna()
        stat, p = wilcoxon(d[best_combo], d[m]) if len(d) > 5 else (np.nan, np.nan)
        tests.append({"Karşılaştırma": f"{LABEL[best_combo]} vs {LABEL[m]}", "n": len(d),
                      "Ort. fark": (d[best_combo] - d[m]).mean(),
                      "Kazanma oranı": (d[best_combo] > d[m]).mean(), "W": stat, "p": p})
    tests = pd.DataFrame(tests)
    tests["p_Holm"] = multipletests(tests["p"].fillna(1), method="holm")[1]
    tests.to_csv(C.RESULTS / "wilcoxon_testleri.csv", index=False)
    md_table(tests, "tablo_wilcoxon.md", floatfmt=4)
    # ---- birleşim karşılaştırma grafiği (GA'lı)
    top = summ.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 5))
    colors = ["#d62728" if y in COMBO_LABEL.values() else "#1f77b4" for y in top["Yöntem"]]
    ax.barh(top["Yöntem"], top["Bozulma AUROC"], color=colors,
            xerr=[top["Bozulma AUROC"] - top["%95 GA alt"], top["%95 GA üst"] - top["Bozulma AUROC"]])
    ax.axvline(0.5, color="k", ls=":")
    ax.set_xlabel("Ortalama bozulma AUROC (%95 bootstrap GA)")
    ax.set_xlim(0.3, 1)
    savefig(fig, "sekil_yontem_karsilastirma.png")
    # ---- LODO
    if df.task.nunique() > 1:
        lodo = combo_scores(df[~df.shortcut], "task", ycol)
        rl = evaluate_methods(lodo, ycol)
        rl.to_csv(C.RESULTS / "erken_uyari_sonuclari_LODO.csv", index=False)
        lodo_s = rl.groupby("method").det_auroc.mean().reindex(METHODS)
    else:
        lodo = loso.copy()
        lodo_s = pd.Series(np.nan, index=METHODS)
    # ---- δ duyarlılığı
    sens = []
    for d in DELTAS:
        yc = f"deg_{int(d * 100)}"
        r = evaluate_methods(combo_scores(df, "scenario", yc), yc)
        g = r.groupby("method")[["det_auroc", "tpr", "fpr", "lead"]].mean()
        g["delta"] = d
        sens.append(g.reset_index())
    sens = pd.concat(sens)
    sens.to_csv(C.RESULTS / "delta_duyarlilik.csv", index=False)
    sp = sens.pivot(index="method", columns="delta", values="det_auroc").reindex(METHODS)
    sp.index = [LABEL[m] for m in sp.index]
    sp.columns = [f"δ={c:.0%}" for c in sp.columns]
    sp["LODO (δ=5%)"] = lodo_s.values
    md_table(sp.reset_index().rename(columns={"index": "Yöntem"}), "tablo_delta_lodo.md")
    # ---- eşik (yanlış alarm hedefi) duyarlılığı: ID kalib. vs seviye-0 gözlenen FPR
    fprq = []
    for q in [0.90, 0.95, 0.99]:
        for key, g in df.groupby(SETUP):
            idw = g[g.phase == "id_calib"]
            l0 = g[(g.phase == "shift") & (g.level == 0)]
            for s in SIGNALS:
                fprq.append({"q": q, "signal": s, "fpr": (l0[s] > idw[s].quantile(q)).mean()})
    fprq = pd.DataFrame(fprq).groupby(["signal", "q"]).fpr.mean().unstack()
    fprq.index = [SIGNAL_LABEL[s] for s in fprq.index]
    fprq.columns = [f"hedef {1 - c:.0%}" for c in fprq.columns]
    md_table(fprq.reset_index().rename(columns={"index": "Sinyal"}), "tablo_esik_fpr.md")
    # ---- trafik ışığı: yeşil < q95 ≤ sarı < q99 ≤ kırmızı (ID eşik pencereleri)
    sa = loso[loso.phase == "shift"].copy()
    tls = []
    for c in ["fixed_mean_z", "shift_aware_topk"]:
        isik = np.select([sa[c] > sa[f"thr99_{c}"], sa[c] > sa[f"thr_{c}"]],
                         ["kırmızı", "sarı"], "yeşil")
        t = pd.crosstab(sa[ycol].map({0: "Bozulma yok", 1: "Bozulma var"}), isik,
                        normalize="index") * 100
        t = t.reindex(columns=["yeşil", "sarı", "kırmızı"], fill_value=0)
        t.index = [f"{LABEL[c]} – {i}" for i in t.index]
        tls.append(t)
    tl = pd.concat(tls)
    tl.to_csv(C.RESULTS / "trafik_isigi.csv")
    md_table(tl.reset_index().rename(columns={"index": "Birleşim – durum"}),
             "tablo_trafik_isigi.md", 1)
    fig, ax = plt.subplots(figsize=(6, 2.6))
    tl.plot.barh(stacked=True, ax=ax, color=["#2ca02c", "#ffbf00", "#d62728"])
    ax.set_xlabel("Pencere oranı (%)")
    ax.set_ylabel("")
    ax.legend(fontsize=7, bbox_to_anchor=(1, 1))
    savefig(fig, "sekil_trafik_isigi.png")
    # kayma türü tanıma doğruluğu (LODO: türler bilinir, veri seti dışarıda)
    lt = lodo[(lodo.phase == "shift") & (lodo.level >= 3)]
    type_acc = (lt.pred_type == lt.scenario).groupby(lt.scenario).mean()
    type_acc.to_csv(C.RESULTS / "kayma_turu_tanima_LODO.csv")
    # ---- H1/H2/RQ2 özetleri
    fam = res[res.method.isin(SIGNALS)].assign(family=lambda d: d.method.map(SIGNAL_FAMILY))
    fam_s = fam.groupby(["scenario", "family"])[["det_auroc", "lead"]].mean().unstack()
    fam_s.to_csv(C.RESULTS / "aile_senaryo_ozeti.csv")
    json.dump({"best_combo": best_combo, "n_windows": int(len(df)),
               "n_setups": int(df.groupby(SETUP).ngroups),
               "type_recognition_LODO_level>=3": type_acc.round(3).to_dict()},
              open(C.RESULTS / "analiz_meta.json", "w"), ensure_ascii=False, indent=2)
    # ---- kalibrasyon (gecikmeli etiket) ve doğruluk tabanlı bozulma
    cal = (df[df.phase == "shift"].groupby(["scenario", "level"])[["ece", "brier", "perf_acc"]]
           .mean().reset_index())
    cal.to_csv(C.RESULTS / "kalibrasyon_duzey.csv", index=False)
    r_acc = evaluate_methods(combo_scores(df, "scenario", "deg_acc_5"), "deg_acc_5")
    r_acc.groupby("method").det_auroc.mean().reindex(METHODS).rename(index=LABEL).to_csv(
        C.RESULTS / "dogruluk_tabanli_auroc.csv")
    print(summ.to_string())
    print(tests.to_string())


if __name__ == "__main__":
    main()
