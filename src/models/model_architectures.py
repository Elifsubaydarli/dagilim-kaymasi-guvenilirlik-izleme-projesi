"""Faz 1'de seçilen dört modelin planı ve Faz 2'deki gerçek tanımlarına bağlantısı.

Faz 1'de yalnızca plan olan bu dosya artık `train_models.py` içindeki gerçek kurucu
(`make_estimator`) ve hiperparametre ızgarasına (`grid_for`) bağlanır. Eğitim
`python src/models/train_models.py` ile yapılır.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    name: str
    purpose: str
    suitability: str
    key: str = ""          # train_models.py içindeki kısa ad (LR, RF, XGB, CNN)
    loss: str = ""         # Faz 2'de kullanılan kayıp / bölünme ölçütü


MODEL_PLAN = (
    ModelSpec(
        name="Lojistik Regresyon",
        purpose="Başlangıç sınıflandırıcısı",
        suitability="Tablosal veri için uygun; doğrusal karşılaştırma noktası.",
        key="LR",
        loss="L2 cezalı ikili çapraz entropi (log-loss), lbfgs",
    ),
    ModelSpec(
        name="Random Forest",
        purpose="Doğrusal olmayan ilişkiler",
        suitability="Tablosal veri için uygun; ağaç topluluğu.",
        key="RF",
        loss="Gini safsızlığı; olasılık = yaprak oranlarının ortalaması",
    ),
    ModelSpec(
        name="XGBoost",
        purpose="Artırmalı ağaç karşılaştırması",
        suitability="Tablosal sınıflandırma için seçilen yöntem.",
        key="XGB",
        loss="binary:logistic (ikili log-loss), hist, erken durdurma",
    ),
    ModelSpec(
        name="1B CNN",
        purpose="Düşük uygunluk kontrolü",
        suitability="Tablo sütunlarının doğal sırası olmadığından kontrol modeli.",
        key="CNN",
        loss="BCEWithLogits (ikili çapraz entropi), Adam, erken durdurma",
    ),
)


def get_model_plan() -> tuple[ModelSpec, ...]:
    """Faz 1'de seçilmiş model tanımlarını döndürür."""
    return MODEL_PLAN


def search_grid(task: str, key: str) -> list[dict]:
    """Modelin Faz 2'de taranan hiperparametre ızgarası (`train_models.grid_for`)."""
    from models.train_models import grid_for
    return grid_for(task, key)


def build_estimator(key: str, params: dict, seed: int = 0):
    """Plandaki modelin gerçek tahmincisini kurar (`train_models.make_estimator`)."""
    from models.train_models import make_estimator
    return make_estimator(key, params, seed)
