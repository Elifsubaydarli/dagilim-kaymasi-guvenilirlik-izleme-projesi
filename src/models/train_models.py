"""Aşama 2 (modeller): dört modelin (LR, RF, XGBoost, 1B CNN) eğitimi, hiperparametre seçimi ve
dağıtım içi / doğal kayma bağlamlarında performans ölçümü.

Kayıp fonksiyonları:
* Lojistik Regresyon: L2 cezalı ikili çapraz entropi (log-loss), lbfgs.
* Random Forest: Gini safsızlığı (bölünme ölçütü); olasılık = yaprak oranlarının ortalaması.
* XGBoost: `binary:logistic` (ikili log-loss), hist ağaç yöntemi, erken durdurma.
* 1B CNN: BCEWithLogits (ikili çapraz entropi), Adam, erken durdurma.

Hiperparametreler tohum 0 ile `tune` bölümünde ROC-AUC'ye göre seçilir; diğer tohumlar
aynı ayarla yeniden eğitilir. Eğitim kümesi tohuma bağlı katmanlı alt örneklemeyle en fazla
100.000 satıra sınırlanır (CPU bütçesi; bkz. rapor).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import itertools
import json
import time

import joblib
import numpy as np
import pandas as pd
import torch
import xgboost as xgb
from scipy import sparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             f1_score, precision_score, recall_score, roc_auc_score)

import config as C

MAX_TRAIN = 100_000
SEEDS = [0, 1, 2]
MODELS = ["LR", "RF", "XGB", "CNN"]
MONITORED = ["LR", "RF", "XGB"]          # izleme deneylerinde kullanılan modeller
SHORTCUT_P_TRAIN = 0.9                  # P(S = Y) eğitimde; korelasyon ≈ 0,8


# ---------------------------------------------------------------- yardımcılar
def ece_score(y, p, n_bins: int = 10) -> float:
    edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1], right=True), 0, n_bins - 1)
    ece = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            ece += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(ece)


def add_shortcut(frame: pd.DataFrame, p_agree: float, seed: int) -> pd.DataFrame:
    """Etiketle P(S=Y)=p_agree olasılıkla uyuşan sahte ikili özellik ekler."""
    rng = np.random.default_rng(seed)
    y = frame["target"].to_numpy()
    agree = rng.random(len(y)) < p_agree
    out = frame.copy()
    out[C.SHORTCUT_COL] = np.where(agree, y, 1 - y).astype(float)
    return out


def subsample(frame: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    if len(frame) <= n:
        return frame
    frac = n / len(frame)
    return (frame.groupby("target", group_keys=False)
            .sample(frac=frac, random_state=seed).reset_index(drop=True))


# ---------------------------------------------------------------- 1B CNN
class CNN1D(torch.nn.Module):
    """One-hot/ölçekli özellik vektörünü 1 kanallı bir dizi gibi işleyen evrişimli ağ."""

    def __init__(self, d: int, channels: int = 16):
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Conv1d(1, channels, kernel_size=5, padding=2), torch.nn.ReLU(),
            torch.nn.MaxPool1d(4),
            torch.nn.Conv1d(channels, 2 * channels, kernel_size=5, padding=2), torch.nn.ReLU(),
            torch.nn.AdaptiveMaxPool1d(16),
            torch.nn.Flatten(),
            torch.nn.Linear(2 * channels * 16, 64), torch.nn.ReLU(), torch.nn.Dropout(0.2),
            torch.nn.Linear(64, 1),
        )

    def forward(self, x):
        return self.net(x.unsqueeze(1)).squeeze(1)


class TorchCNNClassifier:
    def __init__(self, lr=1e-3, channels=16, batch_size=512, max_epochs=20, patience=3,
                 seed=0):
        self.lr, self.channels, self.batch_size = lr, channels, batch_size
        self.max_epochs, self.patience, self.seed = max_epochs, patience, seed
        self.history: list[dict] = []

    @staticmethod
    def _dense(X):
        X = X.toarray() if sparse.issparse(X) else np.asarray(X)
        return torch.from_numpy(X.astype(np.float32))

    def fit(self, X, y, X_val, y_val):
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        self.model = CNN1D(X.shape[1], self.channels)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        loss_fn = torch.nn.BCEWithLogitsLoss()
        Xv, yv = self._dense(X_val), torch.from_numpy(np.asarray(y_val, np.float32))
        X = X.tocsr() if sparse.issparse(X) else X
        y = np.asarray(y, np.float32)
        best, best_state, wait = np.inf, None, 0
        rng = np.random.default_rng(self.seed)
        for epoch in range(self.max_epochs):
            self.model.train()
            order = rng.permutation(X.shape[0])
            tot = 0.0
            for s in range(0, len(order), self.batch_size):
                b = order[s:s + self.batch_size]
                xb, yb = self._dense(X[b]), torch.from_numpy(y[b])
                opt.zero_grad()
                loss = loss_fn(self.model(xb), yb)
                loss.backward()
                opt.step()
                tot += float(loss) * len(b)
            self.model.eval()
            with torch.no_grad():
                vl = float(loss_fn(self.model(Xv), yv))
            self.history.append({"epoch": epoch + 1, "train_loss": tot / len(order),
                                 "val_loss": vl})
            if vl < best - 1e-4:
                best, wait = vl, 0
                best_state = {k: v.clone() for k, v in self.model.state_dict().items()}
            else:
                wait += 1
                if wait >= self.patience:
                    break
        self.model.load_state_dict(best_state)
        return self

    def predict_proba(self, X):
        self.model.eval()
        out = []
        X = X.tocsr() if sparse.issparse(X) else X
        with torch.no_grad():
            for s in range(0, X.shape[0], 4096):
                out.append(torch.sigmoid(self.model(self._dense(X[s:s + 4096]))).numpy())
        p = np.concatenate(out)
        return np.column_stack([1 - p, p])


# ---------------------------------------------------------------- model sarmalayıcı
class FittedModel:
    """Ham tabloyu alıp pozitif sınıf olasılığı döndüren ön işleme + tahminci."""

    def __init__(self, task, name, pre, est, shortcut=False, threshold=0.5, params=None):
        self.task, self.name, self.pre, self.est = task, name, pre, est
        self.shortcut, self.threshold, self.params = shortcut, threshold, params or {}
        self.cols = C.features(task, shortcut)

    def transform(self, X: pd.DataFrame):
        return self.pre.transform(X[self.cols])

    def predict_proba_t(self, Z) -> np.ndarray:
        return self.est.predict_proba(Z)[:, 1]

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.predict_proba_t(self.transform(X))


def make_estimator(name, params, seed):
    n_trees = params.get("n_estimators", 2000)
    if name == "LR":
        return LogisticRegression(C=params["C"], max_iter=3000, solver="lbfgs")
    if name == "RF":
        return RandomForestClassifier(n_estimators=200, max_depth=params["max_depth"],
                                      min_samples_leaf=params["min_samples_leaf"],
                                      max_features="sqrt", n_jobs=-1, random_state=seed)
    if name == "XGB":
        return xgb.XGBClassifier(n_estimators=n_trees, learning_rate=params["learning_rate"],
                                 max_depth=params["max_depth"], subsample=0.8,
                                 colsample_bytree=0.8, tree_method="hist",
                                 objective="binary:logistic", eval_metric="logloss",
                                 early_stopping_rounds=50, n_jobs=4, random_state=seed)
    if name == "CNN":
        return TorchCNNClassifier(lr=params["lr"], channels=params["channels"], seed=seed)
    raise ValueError(name)


GRIDS = {
    "LR": [{"C": c} for c in (0.01, 0.1, 1.0, 10.0)],
    "RF": [{"max_depth": d, "min_samples_leaf": m} for d, m in
           itertools.product((12, 24), (5, 20))],
    "XGB": [{"max_depth": d, "learning_rate": lr} for d, lr in
            itertools.product((4, 6, 8), (0.05, 0.1))],
    "CNN": [{"lr": lr, "channels": ch} for lr, ch in itertools.product((1e-3, 3e-4), (16,))],
}


def grid_for(task, name):
    """ACS görevlerinde (100k satır) CPU bütçesi için daraltılmış XGBoost ızgarası."""
    if name == "XGB" and task.startswith("ACS"):
        return [{"max_depth": d, "learning_rate": 0.1, "n_estimators": 1000} for d in (4, 6, 8)]
    return GRIDS[name]


def fit_estimator(name, params, seed, Z, y, Zv, yv):
    est = make_estimator(name, params, seed)
    if name == "XGB":
        est.fit(Z, y, eval_set=[(Zv, yv)], verbose=False)
    elif name == "CNN":
        est.fit(Z, y, Zv, yv)
    else:
        est.fit(Z, y)
    return est


def best_f1_threshold(y, p) -> float:
    grid = np.linspace(0.02, 0.98, 97)
    scores = [f1_score(y, p >= t, zero_division=0) for t in grid]
    return float(grid[int(np.argmax(scores))])


def evaluate(y, p, thr) -> dict:
    yhat05 = p >= 0.5
    yhat = p >= thr
    return {"n": int(len(y)), "pos_rate": float(y.mean()),
            "accuracy": accuracy_score(y, yhat05),
            "f1": f1_score(y, yhat, zero_division=0),
            "precision": precision_score(y, yhat, zero_division=0),
            "recall": recall_score(y, yhat, zero_division=0),
            "roc_auc": roc_auc_score(y, p), "pr_auc": average_precision_score(y, p),
            "brier": brier_score_loss(y, p), "ece": ece_score(y, p)}


def model_path(task, name, seed, shortcut=False):
    tag = "_shortcut" if shortcut else ""
    return C.CACHE / "models" / f"{task}__{name}{tag}__s{seed}.joblib"


def load_model(task, name, seed, shortcut=False) -> FittedModel:
    return joblib.load(model_path(task, name, seed, shortcut))


def train_task(task: str, models: list[str], shortcut: bool, log: list, perf: list):
    (C.CACHE / "models").mkdir(parents=True, exist_ok=True)
    full_train = C.load_split(task, "train")
    tune, test = C.load_split(task, "tune"), C.load_split(task, "test")
    if shortcut:
        full_train = add_shortcut(full_train, SHORTCUT_P_TRAIN, 101)
        tune = add_shortcut(tune, SHORTCUT_P_TRAIN, 102)
        test = add_shortcut(test, SHORTCUT_P_TRAIN, 103)
    eval_sets = {"test": test}
    if not shortcut:
        for s in C.ood_splits(task):
            eval_sets[s] = C.load_split(task, s)
    best_params: dict[str, dict] = {}
    for seed in SEEDS:
        train = subsample(full_train, MAX_TRAIN, seed)
        pre = C.build_preprocessor(task, shortcut).fit(train[C.features(task, shortcut)])
        Z, y = pre.transform(train[C.features(task, shortcut)]), train["target"].to_numpy()
        Zv, yv = pre.transform(tune[C.features(task, shortcut)]), tune["target"].to_numpy()
        Z, Zv = sparse.csr_matrix(Z), sparse.csr_matrix(Zv)
        for name in models:
            t0 = time.time()
            if seed == SEEDS[0] and name not in best_params:
                scores = []
                for params in grid_for(task, name):
                    est = fit_estimator(name, params, seed, Z, y, Zv, yv)
                    auc = roc_auc_score(yv, est.predict_proba(Zv)[:, 1])
                    scores.append((auc, params))
                    log.append({"task": task, "model": name, "shortcut": shortcut,
                                "params": json.dumps(params), "tune_auc": auc})
                    print(task, name, params, round(auc, 4), flush=True)
                best_params[name] = max(scores, key=lambda t: t[0])[1]
            params = best_params[name]
            est = fit_estimator(name, params, seed, Z, y, Zv, yv)
            extra = {}
            if name == "XGB":
                extra["best_iteration"] = int(est.best_iteration)
            if name == "CNN":
                extra["epochs"] = len(est.history)
                pd.DataFrame(est.history).assign(task=task, seed=seed).to_csv(
                    C.RESULTS / f"cnn_history_{task}_s{seed}{'_shortcut' if shortcut else ''}.csv",
                    index=False)
            thr = best_f1_threshold(yv, est.predict_proba(Zv)[:, 1])
            fm = FittedModel(task, name, pre, est, shortcut, thr, {**params, **extra})
            joblib.dump(fm, model_path(task, name, seed, shortcut))
            for sname, frame in eval_sets.items():
                p = fm.predict_proba(frame)
                perf.append({"task": task, "model": name, "seed": seed, "shortcut": shortcut,
                             "split": sname, "params": json.dumps(fm.params),
                             "threshold": thr, "train_n": len(train),
                             "fit_seconds": round(time.time() - t0, 1),
                             **evaluate(frame["target"].to_numpy(), p, thr)})
            print(perf[-1]["task"], name, seed, "test AUC",
                  round([r for r in perf if r["model"] == name and r["seed"] == seed
                         and r["task"] == task and r["split"] == "test"
                         and r["shortcut"] == shortcut][0]["roc_auc"], 4),
                  f"{time.time() - t0:.0f}s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="*", default=C.TASKS)
    ap.add_argument("--models", nargs="*", default=MODELS)
    ap.add_argument("--shortcut", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(4)
    log, perf = [], []
    for task in args.tasks:
        train_task(task, args.models, args.shortcut, log, perf)
        tag = "_shortcut" if args.shortcut else ""
        pd.DataFrame(log).to_csv(C.RESULTS / f"hiperparametre_arama{tag}_{task}.csv", index=False)
        pd.DataFrame([r for r in perf if r["task"] == task]).to_csv(
            C.RESULTS / f"model_performans{tag}_{task}.csv", index=False)


if __name__ == "__main__":
    import models as _m  # sınıfların pickle yolu "models.*" olsun (models/__init__.py)
    _m.main()
