"""Aşama 4 (sinyaller): 11 etiketsiz izleme sinyali ve kontrollü kayma benchmark'ının çalıştırılması.

Her kurulum = (görev, model, tohum, kısayol?) için:
1. `calib` havuzundan sabit bir referans penceresi (n_ref) seçilir; referans istatistikleri
   (olasılıklar, SHAP önemleri, bağımlılık sıralaması, PSI kutuları, ATC eşiği) hesaplanır.
2. `calib` havuzunun referans dışındaki kısmı ile `tune` havuzunun birleşiminden B adet
   dağıtım içi pencere çekilir; her sinyalin eşiği bu pencerelerde %95 yüzdelik (≈%5 yanlış
   alarm) olarak belirlenir. İlk sürümde eşik pencereleri yalnızca `calib` kalanından
   çekiliyordu; küçük UCI havuzlarında (~2.300 satır) bu, havuzlar arası örnekleme farkını
   eşiğe yansıtmadığı için dağıtım içi test pencerelerinde yanlış alarmı şişiriyordu.
3. `test` havuzundan her senaryo × şiddet düzeyi için R pencere üretilir; sinyaller ve gerçek
   performans (etiketli; yalnızca değerlendirme için) kaydedilir.

Sinyaller (yüksek değer = daha fazla alarm):
* conf_drop    – ortalama maksimum olasılıktaki düşüş (güven)
* entropy      – ortalama tahmin entropisindeki artış (belirsizlik)
* bbsd_ks      – BBSD: model çıktılarının referansa göre KS istatistiği [Rabanser+19]
* atc          – ATC ile tahmin edilen doğruluk düşüşü [Garg+22]
* psi          – ham özellikler üzerinde ortalama PSI
* ks_num       – sayısal özelliklerde ortalama KS
* wasserstein  – sayısal özelliklerde ortalama (std ile ölçeklenmiş) Wasserstein
* domain_auc   – alan ayırt edici sınıflandırıcı (referans vs pencere) CV-AUC
* shap_shift   – ortalama |SHAP| önem vektörünün (normalize) L1 kayması
* esd_auc      – Explanation Shift Detector: SHAP uzayında ayırt edici CV-AUC [Mougan+22]
* dep_mismatch – açıklama–bağımlılık uyuşmazlığı: SHAP sıralaması ile etiketsiz permütasyon
                  bağımlılığı sıralaması arasındaki Spearman korelasyonunun referansa göre düşüşü
Gecikmeli-etiket referansı (izlemede kullanılmaz): ece, brier.

Faz 1 taslağındaki ECE, PSI, entropi, KS ve Wasserstein hesapları burada gerçek izleme
koduyla tamamlanmıştır; Brier gecikmeli-etiket referansı olarak eklenmiştir.
Kullanım: python src/signals/drift_signals.py --tasks <görev> --out izleme_<görev>.parquet
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import os
import time
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from scipy import sparse
from scipy.stats import ks_2samp, spearmanr, wasserstein_distance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

import config as C
import models as M
from shifts import controlled_shifts as S

SIGNALS = ["conf_drop", "entropy", "bbsd_ks", "atc", "psi", "ks_num", "wasserstein",
           "domain_auc", "shap_shift", "esd_auc", "dep_mismatch"]
SIGNAL_LABEL = {
    "conf_drop": "Güven düşüşü", "entropy": "Entropi", "bbsd_ks": "BBSD (çıktı KS)",
    "atc": "ATC", "psi": "PSI", "ks_num": "KS (sayısal)", "wasserstein": "Wasserstein",
    "domain_auc": "Alan sınıflandırıcı", "shap_shift": "SHAP kayması",
    "esd_auc": "Açıklama kayması (ESD)", "dep_mismatch": "Açıklama–bağımlılık uyuşm.",
}
SIGNAL_FAMILY = {
    "conf_drop": "Güven/belirsizlik", "entropy": "Güven/belirsizlik",
    "bbsd_ks": "Güven/belirsizlik", "atc": "Güven/belirsizlik",
    "psi": "Veri kayması", "ks_num": "Veri kayması", "wasserstein": "Veri kayması",
    "domain_auc": "Veri kayması", "shap_shift": "Açıklama", "esd_auc": "Açıklama",
    "dep_mismatch": "Açıklama",
}
N_WIN, N_REF, N_EXPL, B_ID, R_WIN = 1500, 1500, 400, 100, 10
# UCI'de Faz 1 bölmesiyle calib/test havuzları ~2.300 satır olduğundan pencere 750 satırdır.
N_WIN_TASK = {"DiabetesReadmission": 750}


def n_win(task: str) -> int:
    return N_WIN_TASK.get(task, N_WIN)


# ------------------------------------------------------------------ yardımcılar
def raw_groups(fm: M.FittedModel) -> list[np.ndarray]:
    """Dönüştürülmüş sütunları ham özelliklere eşler (one-hot blokları)."""
    ct = fm.pre.named_steps["columns"]
    num_cols = ct.transformers_[0][2]
    oh = ct.named_transformers_["categorical"].named_steps["onehot"]
    groups, start = [], 0
    for _ in num_cols:
        groups.append(np.array([start]))
        start += 1
    for cats in oh.categories_:
        groups.append(np.arange(start, start + len(cats)))
        start += len(cats)
    return groups


def entropy(p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def psi_feature(ref: pd.Series, win: pd.Series, numeric: bool, edges=None) -> float:
    eps = 1e-4
    if numeric:
        r = pd.to_numeric(ref, errors="coerce").to_numpy(float)
        w = pd.to_numeric(win, errors="coerce").to_numpy(float)
        def hist(x):
            nan = np.isnan(x)
            h = np.histogram(x[~nan], bins=edges)[0]
            return np.append(h, nan.sum()) / len(x)
        a, b = hist(r), hist(w)
    else:
        r, w = ref.astype(str), win.astype(str)
        cats = r.value_counts().index[:20]
        a = np.append(r.isin(cats).groupby(r).size().reindex(cats, fill_value=0).to_numpy(),
                      (~r.isin(cats)).sum()) / len(r)
        b = np.append(w[w.isin(cats)].value_counts().reindex(cats, fill_value=0).to_numpy(),
                      (~w.isin(cats)).sum()) / len(w)
    a, b = a + eps, b + eps
    return float(np.sum((b - a) * np.log(b / a)))


def cv_auc(A, B, seed) -> float:
    X = sparse.vstack([A, B]).tocsr() if sparse.issparse(A) else np.vstack([A, B])
    y = np.r_[np.zeros(A.shape[0]), np.ones(B.shape[0])]
    clf = LogisticRegression(C=1.0, solver="liblinear", max_iter=500)
    p = cross_val_predict(clf, X, y, cv=StratifiedKFold(3, shuffle=True, random_state=seed),
                          method="predict_proba")[:, 1]
    return float(roc_auc_score(y, p))


# ------------------------------------------------------------------ izleyici
class Monitor:
    def __init__(self, fm: M.FittedModel, ref: pd.DataFrame, calib_full: pd.DataFrame,
                 seed: int):
        self.fm, self.seed = fm, seed
        if fm.name == "RF":
            fm.est.n_jobs = 1
        if fm.name == "XGB":
            fm.est.set_params(n_jobs=1)
            self.booster = fm.est.get_booster()
        self.groups = raw_groups(fm)
        self.task = fm.task
        self.num, self.cat = C.NUMERIC[self.task], C.CATEGORICAL[self.task]
        if fm.shortcut:
            self.num = self.num + [C.SHORTCUT_COL]
        self.raw_cols = self.num + self.cat
        self.ref = ref.reset_index(drop=True)
        self.Zr = sparse.csr_matrix(fm.transform(self.ref))
        self.pr = fm.predict_proba_t(self.Zr)
        self.conf_r = np.maximum(self.pr, 1 - self.pr).mean()
        self.ent_r = entropy(self.pr).mean()
        rn = C.normalize_missing_values(self.ref[self.num]).apply(pd.to_numeric,
                                                                   errors="coerce")
        self.ref_num = rn
        self.sd_num = rn.std().replace(0, 1.0).fillna(1.0)
        self.edges = {c: np.unique(np.nanpercentile(rn[c], np.linspace(0, 100, 11)))
                      for c in self.num}
        for c in self.num:
            e = self.edges[c]
            self.edges[c] = np.r_[-np.inf, e[1:-1], np.inf] if len(e) > 2 else \
                np.array([-np.inf, np.inf])
        # ATC eşiği (etiketli kalibrasyon havuzu; dağıtım içi etiketler kullanılabilir)
        pc = fm.predict_proba(calib_full)
        yc = calib_full["target"].to_numpy()
        conf_c = np.maximum(pc, 1 - pc)
        self.acc_c = accuracy_score(yc, pc >= 0.5)
        self.atc_t = float(np.quantile(conf_c, 1 - self.acc_c))
        # açıklama referansı
        rng = np.random.default_rng(seed)
        self.expl_idx = rng.choice(len(self.ref), N_EXPL, replace=False)
        Zs = self.Zr[self.expl_idx]
        self.phi_r = self.shap_raw(Zs)
        self.imp_r = np.abs(self.phi_r).mean(0)
        self.dep_rho_r = self.dep_rho(Zs, self.phi_r, rng)

    # ---- açıklamalar
    def shap_raw(self, Z) -> np.ndarray:
        name = self.fm.name
        if name == "XGB":
            contrib = self.booster.predict(xgb.DMatrix(Z), pred_contribs=True)[:, :-1]
        elif name == "LR":
            coef = self.fm.est.coef_.ravel()
            mu = np.asarray(self.Zr.mean(0)).ravel()
            contrib = (Z.toarray() - mu) * coef
        else:  # RF: Saabas yaklaşık TreeSHAP (shap approximate=True)
            contrib = self._rf_explainer().shap_values(Z.toarray(), approximate=True,
                                                       check_additivity=False)
            contrib = contrib[..., 1] if contrib.ndim == 3 else contrib
        return np.column_stack([contrib[:, g].sum(1) for g in self.groups])

    def _rf_explainer(self):
        if not hasattr(self, "_expl"):
            import shap
            self._expl = shap.TreeExplainer(self.fm.est)
        return self._expl

    def dep_rho(self, Zs, phi, rng) -> float:
        """Etiketsiz permütasyon bağımlılığı ile SHAP önem sıralaması uyumu (Spearman)."""
        Zs = Zs.tocsc()
        base = self.fm.predict_proba_t(Zs.tocsr())
        mats = []
        perm = rng.permutation(Zs.shape[0])
        for g in self.groups:
            Zp = Zs
            cols = Zs[:, g][perm]
            Zp = sparse.hstack([Zp[:, :g[0]], cols, Zp[:, g[-1] + 1:]]).tocsr()
            mats.append(Zp)
        P = self.fm.predict_proba_t(sparse.vstack(mats).tocsr()).reshape(len(self.groups), -1)
        dep = np.abs(P - base[None, :]).mean(1)
        imp = np.abs(phi).mean(0)
        rho = spearmanr(imp, dep).statistic
        return float(0.0 if np.isnan(rho) else rho)

    # ---- sinyaller
    def signals(self, W: pd.DataFrame, rng: np.random.Generator) -> dict:
        Zw = sparse.csr_matrix(self.fm.transform(W))
        pw = self.fm.predict_proba_t(Zw)
        out = {
            "conf_drop": self.conf_r - np.maximum(pw, 1 - pw).mean(),
            "entropy": entropy(pw).mean() - self.ent_r,
            "bbsd_ks": ks_2samp(self.pr, pw).statistic,
            "atc": self.acc_c - float((np.maximum(pw, 1 - pw) > self.atc_t).mean()),
        }
        wn = C.normalize_missing_values(W[self.num]).apply(pd.to_numeric, errors="coerce")
        psis = [psi_feature(self.ref_num[c], wn[c], True, self.edges[c]) for c in self.num]
        psis += [psi_feature(self.ref[c], W[c], False) for c in self.cat]
        out["psi"] = float(np.mean(psis))
        ks, ws = [], []
        for c in self.num:
            a, b = self.ref_num[c].dropna().to_numpy(), wn[c].dropna().to_numpy()
            if len(b) < 10:
                ks.append(1.0)
                ws.append(np.nan)
                continue
            ks.append(ks_2samp(a, b).statistic)
            ws.append(wasserstein_distance(a / self.sd_num[c], b / self.sd_num[c]))
        out["ks_num"] = float(np.mean(ks))
        out["wasserstein"] = float(np.nanmean(ws)) if np.isfinite(ws).any() else 0.0
        out["domain_auc"] = cv_auc(self.Zr, Zw, self.seed)
        idx = rng.choice(len(W), N_EXPL, replace=False)
        Zs = Zw[idx]
        phi = self.shap_raw(Zs)
        imp = np.abs(phi).mean(0)
        a = self.imp_r / (self.imp_r.sum() + 1e-12)
        b = imp / (imp.sum() + 1e-12)
        out["shap_shift"] = float(0.5 * np.abs(a - b).sum())
        out["esd_auc"] = cv_auc(self.phi_r, phi, self.seed)
        out["dep_mismatch"] = self.dep_rho_r - self.dep_rho(Zs, phi, rng)
        # gerçek performans (etiketli; yalnızca değerlendirme)
        y = W["target"].to_numpy()
        out.update({
            "perf_auc": roc_auc_score(y, pw) if 0 < y.mean() < 1 else np.nan,
            "perf_acc": accuracy_score(y, pw >= 0.5),
            "perf_f1": f1_score(y, pw >= self.fm.threshold, zero_division=0),
            "ece": M.ece_score(y, pw), "brier": brier_score_loss(y, pw),
        })
        return out


# ------------------------------------------------------------------ deney
def run_setup(task: str, model: str, seed: int, shortcut: bool,
              id_only: bool = False) -> pd.DataFrame:
    t0 = time.time()
    fm = M.load_model(task, model, seed, shortcut)
    calib, test = C.load_split(task, "calib"), C.load_split(task, "test")
    train = C.load_split(task, "train")
    if shortcut:
        calib = M.add_shortcut(calib, M.SHORTCUT_P_TRAIN, 202)
        test = M.add_shortcut(test, M.SHORTCUT_P_TRAIN, 103)
    rng = np.random.default_rng(1000 + seed)
    ref_idx = rng.choice(len(calib), min(N_REF, len(calib) // 3), replace=False)
    ref = calib.iloc[ref_idx]
    # Eşik pencereleri: referans dışındaki calib satırları + ayrı hasta/kişi grubundan gelen
    # `tune` satırları (bkz. modül açıklaması). Etiketler kullanılmaz.
    tune = C.load_split(task, "tune")
    if shortcut:
        tune = M.add_shortcut(tune, M.SHORTCUT_P_TRAIN, 102)
    rest = calib.drop(index=calib.index[ref_idx])
    id_pool = pd.concat([rest, tune], ignore_index=True)
    mon = Monitor(fm, ref, calib, seed)
    rows = []
    base = {"task": task, "model": model, "seed": seed, "shortcut": shortcut}
    for b in range(B_ID):
        # Tekrarsız alt örnekleme (m-out-of-n bootstrap): tekrarlı satırlar PSI ve alan
        # sınıflandırıcı gibi sinyalleri yapay olarak şişirdiği için kullanılmaz.
        W = id_pool.sample(n=min(n_win(task), len(id_pool)), replace=False,
                        random_state=int(rng.integers(1 << 31)))
        rows.append({**base, "phase": "id_calib", "scenario": "none", "level": 0,
                     "severity": 0.0, "rep": b, **mon.signals(W, rng)})
    if id_only:
        return pd.DataFrame(rows)
    natural = {}
    if not shortcut:
        for kind in S.scenarios_for(task, shortcut):
            if kind in S.NATURAL_POOL:
                natural[S.NATURAL_POOL[kind]] = C.load_split(task, S.NATURAL_POOL[kind])
    gen = S.ShiftGenerator(task, train, test, natural)
    for kind in S.scenarios_for(task, shortcut):
        for lvl, sev in enumerate(S.LEVELS[kind]):
            for r in range(R_WIN):
                W = gen.window(kind, lvl, n_win(task), rng)
                sig = mon.signals(W, rng)
                if kind == "covariate":
                    sig["realized_smd"] = gen.realized_smd(W)
                rows.append({**base, "phase": "shift", "scenario": kind, "level": lvl,
                             "severity": sev, "rep": r, **sig})
    df = pd.DataFrame(rows)
    df["id_auc_full"] = roc_auc_score(test["target"], fm.predict_proba(test))
    df["id_acc_full"] = accuracy_score(test["target"], fm.predict_proba(test) >= 0.5)
    print(task, model, seed, shortcut, f"{time.time() - t0:.0f}s", flush=True)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="*", default=C.TASKS)
    ap.add_argument("--models", nargs="*", default=M.MONITORED)
    ap.add_argument("--seeds", nargs="*", type=int, default=M.SEEDS)
    ap.add_argument("--shortcut", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=None)
    ap.add_argument("--id-only", action="store_true",
                    help="yalnızca dağıtım içi eşik pencerelerini yeniden üret")
    args = ap.parse_args()
    setups = [(t, m, s) for t in args.tasks for m in args.models for s in args.seeds]
    dfs = Parallel(n_jobs=args.jobs, verbose=0)(
        delayed(run_setup)(t, m, s, args.shortcut, args.id_only) for t, m, s in setups)
    df = pd.concat(dfs, ignore_index=True)
    if args.id_only:
        path = C.CACHE / "runs" / args.out
        old = pd.read_parquet(path)
        df = pd.concat([df, old[old.phase != "id_calib"]], ignore_index=True)
        for k in ("id_auc_full", "id_acc_full"):
            df[k] = df.groupby(["task", "model", "seed", "shortcut"])[k].transform("max")
        df.to_parquet(path)
        print("updated", args.out, len(df))
        return
    out = args.out or f"izleme_pencereleri{'_shortcut' if args.shortcut else ''}.parquet"
    (C.CACHE / "runs").mkdir(exist_ok=True, parents=True)
    df.to_parquet(C.CACHE / "runs" / out)
    print("saved", out, len(df))


if __name__ == "__main__":
    from signals import drift_signals as _m  # paralel işçiler için modül adı
    _m.main()
