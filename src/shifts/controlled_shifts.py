"""Aşama 3 (kaymalar): kontrollü ve doğal kayma üreteçleri. Her senaryo 6 şiddet düzeyi (0 = kayma yok) tanımlar ve
ham (ön işleme öncesi) tablodan `n` satırlık bir izleme penceresi örnekler.

Senaryolar (proje önerisi Tablo 1):
* covariate   – kovaryat kayması: seçili sayısal özelliklere göre üstel ağırlıklı yeniden
                 örnekleme, w ∝ exp(λ·z̄); şiddet = λ (gerçekleşen SMD ayrıca kaydedilir)
* missing     – MCAR eksik veri: tüm girdi hücrelerinin oranı r kadarı silinir
* noise       – gürültü: sayısallara N(0, (σ·std)²), kategoriklere σ/2 olasılıkla eğitim
                 marjinalinden rastgele kategori
* temporal / geographic / domain – doğal kaymalar: pencerenin α oranı doğal hedef
                 bağlamından (2018 CA, 2014 MI, yatış kaynağı 7) gelir
* concept     – kavram kayması P(Y|X): alt uzayda (ilk sayısal özellik > eğitim medyanı)
                 etiketlerin α oranı ters çevrilir; girdiler değişmez
* shortcut    – kısayol kayması: eğitimde P(S=Y)=0,9 olan sahte özellik testte 0,5'e iner

Faz 1 taslağındaki Gauss gürültüsü ve MCAR eksik veri işlevleri burada `noise` ve `missing`
senaryoları olarak tamamlanmıştır (ShiftGenerator.window).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import numpy as np
import pandas as pd

import config as C

LEVELS = {
    "covariate": [0.0, 0.25, 0.5, 0.75, 1.0, 1.5],
    "missing": [0.0, 0.05, 0.10, 0.20, 0.30, 0.40],
    "noise": [0.0, 0.10, 0.25, 0.50, 0.75, 1.00],
    "temporal": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    "geographic": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    "domain": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    "concept": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
    "shortcut": [0.9, 0.82, 0.74, 0.66, 0.58, 0.5],
}
SHIFT_LABEL = {
    "covariate": "Kovaryat", "missing": "Eksik veri", "noise": "Gürültü",
    "temporal": "Zamansal (doğal)", "geographic": "Coğrafi (doğal)",
    "domain": "Alan/kurum (doğal)", "concept": "Kavram", "shortcut": "Kısayol",
}
COVARIATE_FEATURES = {
    "ACSIncome": ["AGEP", "WKHP"],
    "ACSEmployment": ["AGEP"],
    "DiabetesReadmission": ["num_medications", "number_inpatient"],
}
NATURAL_POOL = {"temporal": "ood_temporal", "geographic": "ood_geo2014",
                "domain": "ood_domain"}


def scenarios_for(task: str, shortcut: bool) -> list[str]:
    if shortcut:
        return ["shortcut"]
    natural = ["domain"] if task == "DiabetesReadmission" else ["temporal", "geographic"]
    return ["covariate", "missing", "noise", *natural, "concept"]


class ShiftGenerator:
    def __init__(self, task: str, train: pd.DataFrame, test: pd.DataFrame,
                 natural: dict[str, pd.DataFrame] | None = None):
        self.task, self.test, self.natural = task, test.reset_index(drop=True), natural or {}
        self.num, self.cat = C.NUMERIC[task], C.CATEGORICAL[task]
        Xn = C.normalize_missing_values(train[self.num]).astype(float)
        self.mu, self.sd = Xn.mean(), Xn.std().replace(0, 1.0)
        self.cat_marg = {c: train[c].dropna().to_numpy() for c in self.cat}
        self.sub_feat = self.num[0]
        self.sub_thr = float(Xn[self.sub_feat].median())

    def _uniform(self, rng, n):
        return self.test.sample(n=n, replace=len(self.test) < n,
                                random_state=int(rng.integers(1 << 31))).reset_index(drop=True)

    def window(self, kind: str, level: int, n: int, rng: np.random.Generator) -> pd.DataFrame:
        s = LEVELS[kind][level]
        if kind == "covariate":
            feats = COVARIATE_FEATURES[self.task]
            Z = ((C.normalize_missing_values(self.test[feats]).astype(float) - self.mu[feats])
                 / self.sd[feats]).fillna(0.0)
            score = Z.sum(axis=1).to_numpy() / np.sqrt(len(feats))
            w = np.exp(s * (score - score.max()))
            idx = rng.choice(len(self.test), size=n, replace=False, p=w / w.sum())
            return self.test.iloc[idx].reset_index(drop=True)
        if kind in ("temporal", "geographic", "domain"):
            k = int(round(s * n))
            pool = self.natural[NATURAL_POOL[kind]]
            a = self._uniform(rng, n - k)
            b = pool.sample(n=k, random_state=int(rng.integers(1 << 31)))
            return pd.concat([a, b], ignore_index=True)
        W = self._uniform(rng, n)
        if s == 0:
            return W
        if kind == "missing":
            cols = self.num + self.cat
            M = rng.random((n, len(cols))) < s
            W[cols] = W[cols].mask(M)
            return W
        if kind == "noise":
            for c in self.num:
                x = C.normalize_missing_values(W[[c]])[c].astype(float)
                W[c] = x + rng.normal(0, s * self.sd[c], size=n)
            for c in self.cat:
                flip = rng.random(n) < s / 2
                if flip.any():
                    W.loc[flip, c] = rng.choice(self.cat_marg[c], size=int(flip.sum()))
            return W
        if kind == "concept":
            x = C.normalize_missing_values(W[[self.sub_feat]])[self.sub_feat].astype(float)
            region = (x > self.sub_thr).to_numpy()
            flip = region & (rng.random(n) < s)
            W.loc[flip, "target"] = 1 - W.loc[flip, "target"]
            return W
        if kind == "shortcut":
            y = W["target"].to_numpy()
            agree = rng.random(n) < s
            W[C.SHORTCUT_COL] = np.where(agree, y, 1 - y).astype(float)
            return W
        raise ValueError(kind)

    def realized_smd(self, W: pd.DataFrame) -> float:
        feats = COVARIATE_FEATURES[self.task]
        x = C.normalize_missing_values(W[feats]).astype(float)
        return float(((x.mean() - self.mu[feats]) / self.sd[feats]).abs().mean())
