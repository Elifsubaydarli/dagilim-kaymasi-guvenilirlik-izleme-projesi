"""Hoca kılavuzunun istediği ek çıktılar (yalnızca eğitilmiş modellerden hesaplanır).

* tables/tablo_model_test_ort_std.md  : her görev ve modelde test metrikleri (3 tohum ort ± std)
* figures/sekil_karmasiklik_matrisleri.png, tables/tablo_karmasiklik.md
      test kümesi, `tune` kümesinde seçilen F1 eşiği, tohum 0
* tables/tablo_tahmin_ornekleri.md    : XGBoost (tohum 0) en emin doğru / yanlış tahmin örnekleri
* tables/tablo_deney_duzenegi.md      : yazılım, kütüphane sürümleri, donanım, eğitim parametreleri
* figures/sekil_is_akisi.png          : genel iş akışı (bölmeler, ön işleme, sızıntı önlemi)
* figures/sekil_mimariler.png         : dört modelin blok diyagramı (giriş boyutu görevden ölçülür)
"""

from __future__ import annotations

import importlib.metadata as md
import os
import platform
import subprocess

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from sklearn.metrics import confusion_matrix

import config as C
import models as M

MODEL_LABEL = {"LR": "Lojistik Regresyon", "RF": "Random Forest", "XGB": "XGBoost",
               "CNN": "1B CNN"}
METRICS = ["accuracy", "precision", "recall", "f1", "roc_auc", "pr_auc", "brier", "ece"]


def fmt(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------ 1) ort ± std tablosu
def perf_table():
    rows = []
    for task in C.TASKS:
        p = pd.read_csv(C.RESULTS / f"model_performans_{task}.csv")
        p = p[p.split == "test"]
        for m in M.MODELS:
            q = p[p.model == m]
            r = {"Görev": C.TASK_LABEL[task], "Model": m}
            for k in METRICS:
                r[k] = f"{fmt(q[k].mean())} ± {fmt(q[k].std(ddof=1))}"
            rows.append(r)
    df = pd.DataFrame(rows).rename(columns={
        "accuracy": "Accuracy", "precision": "Precision", "recall": "Recall", "f1": "F1",
        "roc_auc": "ROC-AUC", "pr_auc": "PR-AUC", "brier": "Brier", "ece": "ECE"})
    (C.TABLES / "tablo_model_test_ort_std.md").write_text(
        "Dağıtım içi test kümesi, 3 tohum ortalaması ± standart sapma. Accuracy 0,5 eşiğiyle; "
        "Precision/Recall/F1 `tune` kümesinde seçilen F1 eşiğiyle.\n\n" + md_table(df),
        encoding="utf-8")


# ------------------------------------------------------------ 2) karmaşıklık matrisleri
def confusion():
    fig, axes = plt.subplots(3, 4, figsize=(12, 8.5), constrained_layout=True)
    rows = []
    for i, task in enumerate(C.TASKS):
        test = C.load_split(task, "test")
        y = test["target"].to_numpy()
        for j, m in enumerate(M.MODELS):
            fm = M.load_model(task, m, 0)
            p = fm.predict_proba(test)
            cm = confusion_matrix(y, (p >= fm.threshold).astype(int), labels=[0, 1])
            tn, fp, fn, tp = cm.ravel()
            rows.append({"Görev": C.TASK_LABEL[task], "Model": m,
                         "Eşik": fmt(fm.threshold, 2), "TN": tn, "FP": fp, "FN": fn, "TP": tp})
            ax = axes[i, j]
            ax.imshow(cm / cm.sum(axis=1, keepdims=True), cmap="Blues", vmin=0, vmax=1)
            for a in range(2):
                for b in range(2):
                    share = cm[a, b] / cm[a].sum()
                    ax.text(b, a, f"{cm[a, b]:,}".replace(",", ".") + f"\n(%{share * 100:.1f})"
                            .replace(".", ","), ha="center", va="center", fontsize=8,
                            color="white" if share > 0.5 else "black")
            ax.set_xticks([0, 1], ["Tahmin 0", "Tahmin 1"])
            ax.set_yticks([0, 1], ["Gerçek 0", "Gerçek 1"])
            ax.set_title(f"{C.TASK_LABEL[task]} – {m} (eşik {fmt(fm.threshold, 2)})",
                         fontsize=8)
    fig.suptitle("Karmaşıklık matrisleri: dağıtım içi test kümesi, tohum 0, "
                 "eşik `tune` kümesinde F1'e göre seçildi", fontsize=9)
    fig.savefig(C.FIGURES / "sekil_karmasiklik_matrisleri.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    (C.TABLES / "tablo_karmasiklik.md").write_text(
        "Test kümesi, tohum 0; eşik `tune` kümesinde F1'i en büyükleyen değer.\n\n"
        + md_table(pd.DataFrame(rows)), encoding="utf-8")


# ------------------------------------------------------------ 3) tahmin örnekleri
SHOW = {"ACSIncome": ["AGEP", "WKHP", "SCHL", "OCCP", "COW"],
        "ACSEmployment": ["AGEP", "SCHL", "MAR", "DIS", "MIL"],
        "DiabetesReadmission": ["age", "number_inpatient", "number_emergency",
                                "discharge_disposition_id", "num_medications"]}


def examples():
    out = ["XGBoost, tohum 0, dağıtım içi test kümesi. Her görevde modelin en emin olduğu "
           "doğru ve yanlış tahminlerden birer örnek (p = pozitif sınıf olasılığı; eşik `tune` "
           "kümesinde seçildi).\n"]
    for task in C.TASKS:
        test = C.load_split(task, "test").reset_index(drop=True)
        fm = M.load_model(task, "XGB", 0)
        p = fm.predict_proba(test)
        y = test["target"].to_numpy()
        yhat = (p >= fm.threshold).astype(int)
        picks = {
            "Doğru pozitif (en emin)": np.where((y == 1) & (yhat == 1))[0],
            "Doğru negatif (en emin)": np.where((y == 0) & (yhat == 0))[0],
            "Yanlış pozitif (en emin)": np.where((y == 0) & (yhat == 1))[0],
            "Yanlış negatif (en emin)": np.where((y == 1) & (yhat == 0))[0],
        }
        rows = []
        for kind, idx in picks.items():
            if len(idx) == 0:
                continue
            # tahmin 1 ise en yüksek p, tahmin 0 ise en düşük p "en emin" örnektir
            conf = p[idx] if "pozitif" in kind else 1 - p[idx]
            k = idx[int(np.argmax(conf))]
            r = {"Tür": kind, "Gerçek": int(y[k]), "p": fmt(p[k])}
            r.update({c: test.loc[k, c] for c in SHOW[task]})
            rows.append(r)
        out.append(f"\n**{C.TASK_LABEL[task]}** (eşik {fmt(fm.threshold, 2)})\n\n"
                   + md_table(pd.DataFrame(rows)))
    (C.TABLES / "tablo_tahmin_ornekleri.md").write_text("".join(out), encoding="utf-8")


# ------------------------------------------------------------ 4) deney düzeneği
def _wmic(q):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", q], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=60)
        return r.stdout.strip()
    except Exception:
        return "?"


def setup_table():
    import torch
    cpu = _wmic("(Get-CimInstance Win32_Processor | Select-Object -First 1).Name")
    cores = _wmic("$p=Get-CimInstance Win32_Processor; \"$(($p|Measure-Object NumberOfCores -Sum).Sum)/$(($p|Measure-Object NumberOfLogicalProcessors -Sum).Sum)\"")
    cores = cores.replace("/", " çekirdek / ") + " iş parçacığı"
    ram = _wmic("[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)")
    gpu = _wmic("(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join ', '")
    pk = ["numpy", "pandas", "scikit-learn", "xgboost", "torch", "scipy", "statsmodels",
          "shap", "folktables", "imbalanced-learn", "matplotlib"]
    env = [("İşletim sistemi", f"{platform.system()} {platform.release()} ({platform.version()})"),
           ("Python", platform.python_version()),
           *[(k, md.version(k)) for k in pk],
           ("CPU", f"{cpu} ({cores})"), ("RAM", f"{ram} GB".replace(".", ",")),
           ("GPU", f"{gpu}; eğitimde kullanılmadı (CUDA: {torch.cuda.is_available()})"),
           ("Torch iş parçacığı", "4")]
    train = [
        ("Ortak", "Tohumlar", "0, 1, 2 (3 tekrar)"),
        ("Ortak", "Eğitim kümesi", f"tohuma bağlı katmanlı alt örnekleme, en çok {M.MAX_TRAIN:,} satır".replace(",", ".")),
        ("Ortak", "Model seçim ölçütü", "`tune` ROC-AUC (tohum 0'da ızgara araması)"),
        ("Ortak", "Sınıflandırma eşiği", "`tune` kümesinde F1'i en büyükleyen eşik (0,02–0,98)"),
        ("LR", "Kayıp / çözücü", "L2 cezalı ikili log-loss / lbfgs, max_iter 3000"),
        ("LR", "Izgara", "C ∈ {0,01; 0,1; 1; 10}"),
        ("RF", "Bölünme ölçütü", "Gini; 200 ağaç; max_features = sqrt"),
        ("RF", "Izgara", "max_depth ∈ {12, 24} × min_samples_leaf ∈ {5, 20}"),
        ("XGB", "Kayıp", "binary:logistic (ikili log-loss); hist; subsample = colsample = 0,8"),
        ("XGB", "Izgara (UCI)", "derinlik {4, 6, 8} × lr {0,05; 0,1}; en çok 2.000 ağaç"),
        ("XGB", "Izgara (ACS)", "derinlik {4, 6, 8}; lr 0,1; en çok 1.000 ağaç"),
        ("XGB", "Erken durdurma", "`tune` log-loss, 50 tur"),
        ("CNN", "Kayıp / optimizer", "BCEWithLogits / Adam"),
        ("CNN", "Epoch / batch", "en çok 20 epoch / 512"),
        ("CNN", "Öğrenme oranı (ızgara)", "{1e-3, 3e-4}"),
        ("CNN", "Erken durdurma", "`tune` kaybı, sabır 3 epoch; en iyi ağırlıklar geri yüklenir"),
        ("CNN", "Dropout", "0,2"),
    ]
    txt = ("### Yazılım ve donanım\n\n" + md_table(pd.DataFrame(env, columns=["Bileşen", "Değer"]))
           + "\n### Eğitim parametreleri\n\n"
           + md_table(pd.DataFrame(train, columns=["Model", "Parametre", "Değer"])))
    (C.TABLES / "tablo_deney_duzenegi.md").write_text(txt, encoding="utf-8")


# ------------------------------------------------------------ 5) diyagramlar
def _box(ax, x, y, w, h, text, fc="#E8EEF7", fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=fc, ec="#33415C",
                                lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _arrow(ax, x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="->", lw=0.9,
                                                        color="#33415C"))


def pipeline_diagram():
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
    _box(ax, 0.1, 3.9, 2.2, 1.0, "Ham veri\nACS PUMS 2014/2018 CA, MI\nUCI Diabetes 130-US")
    _box(ax, 2.7, 3.9, 2.6, 1.0, "Görev tanımı (Faz 1)\nFolktables ACSIncome,\nACSEmployment; UCI <30 gün")
    _box(ax, 5.7, 3.9, 2.9, 1.0, "Bölme (random_state = 42)\nACS: 2014 CA %80 / %20\nUCI: hasta bazlı %80 / %20")
    _box(ax, 9.0, 3.9, 2.9, 1.0, "%20 iç doğrulama → üçe\ntune | calib | test")
    _box(ax, 0.1, 2.1, 3.3, 1.2, "Ön işleme yalnızca EĞİTİMDE fit\n−1 / '?' → NaN; sayısal: medyan +\nStandardScaler; kategorik: doldurma\n+ one-hot (görülmeyen → 0)", fc="#FDEBD3")
    _box(ax, 3.8, 2.1, 2.7, 1.2, "Model eğitimi\nLR, RF, XGBoost, 1B CNN\n3 tohum; ızgara `tune`", fc="#DFF2E1")
    _box(ax, 6.9, 2.1, 2.3, 1.2, "Test (dağıtım içi)\n+ doğal kayma kümeleri\n(2018 CA, MI; acil servis)")
    _box(ax, 9.6, 2.1, 2.3, 1.2, "İzleme referansı ve\n%5 yanlış alarm eşiği\n(`calib` kümesi)")
    _box(ax, 0.1, 0.3, 3.3, 1.2, "Kontrollü kaymalar (test havuzu)\nkovaryat, eksik veri, gürültü,\nkavram, kısayol; 6 şiddet")
    _box(ax, 3.8, 0.3, 2.7, 1.2, "11 etiketsiz sinyal\n+ 4 birleşim yöntemi")
    _box(ax, 6.9, 0.3, 2.3, 1.2, "Değerlendirme: bozulma\nAUROC, uyarı önceliği,\nyanlış alarm; LOSO/LODO")
    _box(ax, 9.6, 0.3, 2.3, 1.2, "Wilcoxon + Holm;\ntrafik ışığı çıktısı")
    for a, b in [((2.3, 4.4), (2.7, 4.4)), ((5.3, 4.4), (5.7, 4.4)), ((8.6, 4.4), (9.0, 4.4)),
                 ((7.1, 3.9), (1.8, 3.3)), ((3.4, 2.7), (3.8, 2.7)), ((6.5, 2.7), (6.9, 2.7)),
                 ((9.2, 2.7), (9.6, 2.7)), ((10.4, 3.9), (10.7, 3.3)), ((5.1, 2.1), (1.8, 1.5)),
                 ((3.4, 0.9), (3.8, 0.9)), ((6.5, 0.9), (6.9, 0.9)), ((9.2, 0.9), (9.6, 0.9))]:
        _arrow(ax, *a, *b)
    ax.text(6, 5.1, "Genel iş akışı ve sızıntı önlemi: hiçbir dönüştürücü, eşik veya "
            "hiperparametre test/kayma kümelerinde öğrenilmez; UCI'de hasta kimlikleri "
            "bölmeler arasında örtüşmez.", ha="center", fontsize=8)
    fig.savefig(C.FIGURES / "sekil_is_akisi.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def architecture_diagram():
    dims = {}
    for task in C.TASKS:
        fm = M.load_model(task, "LR", 0)
        dims[task] = int(fm.est.coef_.shape[1])
    dtxt = ", ".join(f"{C.TASK_LABEL[t]} {d:,}".replace(",", ".") for t, d in dims.items())
    fig, axes = plt.subplots(4, 1, figsize=(12, 10))
    specs = {
        "LR": ["Giriş x ∈ ℝ^d\n(one-hot + ölçekli)", "Doğrusal bileşim\nz = wᵀx + b\n(L2 ceza)",
               "Sigmoid σ(z)", "Çıkış: 1 nöron\nP(y=1)"],
        "RF": ["Giriş x ∈ ℝ^d", "200 karar ağacı\n(bootstrap örnek,\n√d özellik / bölünme, Gini)",
               "Yaprak sınıf\noranları", "Ortalama → P(y=1)"],
        "XGB": ["Giriş x ∈ ℝ^d", "Ardışık ağaçlar f₁…f_K\n(her ağaç önceki hatayı\nazaltır; derinlik 4–8)",
                "Toplam skor\nΣ f_k(x)", "Sigmoid → P(y=1)"],
        "CNN": ["Giriş 1 × d\n(özellik vektörü\ntek kanallı dizi)",
                "Conv1d 1→16, k=5\nReLU, MaxPool(4)", "Conv1d 16→32, k=5\nReLU,\nAdaptiveMaxPool(16)",
                "Flatten 512 → FC 64\nReLU, Dropout 0,2", "FC 64 → 1\nSigmoid → P(y=1)"],
    }
    why = {"LR": "Yorumlanabilir doğrusal taban çizgisi",
           "RF": "Doğrusal olmayan ilişkiler, torbalama ile düşük varyans",
           "XGB": "Tablosal veride güçlü artırmalı ağaçlar",
           "CNN": "Uygun olmayan mimari kontrolü: sütun sırasında komşuluk yok"}
    for ax, (m, blocks) in zip(axes, specs.items()):
        ax.set_xlim(0, 12); ax.set_ylim(0, 1.6); ax.axis("off")
        n = len(blocks); w = 10.6 / n - 0.35
        for k, b in enumerate(blocks):
            x = 0.6 + k * (w + 0.35)
            _box(ax, x, 0.15, w, 1.0, b, fc="#DFF2E1" if k == n - 1 else "#E8EEF7")
            if k:
                _arrow(ax, x - 0.33, 0.65, x - 0.02, 0.65)
        ax.text(0.0, 1.42, f"{MODEL_LABEL[m]} — {why[m]}", fontsize=9, fontweight="bold")
    fig.suptitle(f"Model mimarileri (d = one-hot sonrası giriş boyutu: {dtxt})", fontsize=9)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "sekil_mimariler.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return dims


if __name__ == "__main__":
    perf_table()
    confusion()
    examples()
    setup_table()
    pipeline_diagram()
    print("giris_boyutlari", architecture_diagram())
