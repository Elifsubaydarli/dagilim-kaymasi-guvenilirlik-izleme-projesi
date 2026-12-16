"""Aşama 2 – modeller (LR, RF, XGBoost, 1B CNN).

`import models as M` ile `train_models.py` içindeki her şey kullanılabilir. Önbellekteki
eğitilmiş modeller sınıflara `models.FittedModel`, `models.TorchCNNClassifier` ve
`models.CNN1D` adlarıyla başvurur; bu adlar burada korunur.
"""

from .train_models import *  # noqa: F401,F403
from .train_models import CNN1D, FittedModel, TorchCNNClassifier

for _cls in (CNN1D, FittedModel, TorchCNNClassifier):
    _cls.__module__ = __name__   # yeni kayıtlar da "models.*" yoluyla saklanır
del _cls
