"""Ek görseller: 1B CNN öğrenme eğrileri ve ID/OOD güvenilirlik (kalibrasyon) diyagramları."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/: config ve aşama paketleri

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config as C
import models as M


def cnn_curves():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3), constrained_layout=True)
    for ax, task in zip(axes, C.TASKS):
        for s in M.SEEDS:
            h = pd.read_csv(C.RESULTS / f"cnn_history_{task}_s{s}.csv")
            ax.plot(h.epoch, h.train_loss, "-", color=f"C{s}", label=f"eğitim (tohum {s})")
            ax.plot(h.epoch, h.val_loss, "--", color=f"C{s}", label=f"doğrulama (tohum {s})")
        ax.set_title(C.TASK_LABEL[task])
        ax.set_xlabel("Epok")
        ax.set_ylabel("BCE kaybı")
    axes[0].legend(fontsize=6)
    fig.savefig(C.FIGURES / "sekil_cnn_ogrenme_egrileri.png", dpi=200, bbox_inches="tight")


def reliability():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.3), constrained_layout=True)
    for ax, task in zip(axes, C.TASKS):
        ood = list(C.ood_splits(task))[0]
        for split, ls in (("test", "-"), (ood, "--")):
            frame = C.load_split(task, split)
            for i, name in enumerate(M.MONITORED):
                fm = M.load_model(task, name, 0)
                p, y = fm.predict_proba(frame), frame["target"].to_numpy()
                bins = np.clip((p * 10).astype(int), 0, 9)
                df = pd.DataFrame({"b": bins, "p": p, "y": y}).groupby("b").mean()
                ax.plot(df.p, df.y, ls, marker="o", ms=2.5, color=f"C{i}",
                        label=f"{name} – {'ID' if split == 'test' else 'OOD'}")
        ax.plot([0, 1], [0, 1], "k:", lw=0.8)
        ax.set_title(f"{C.TASK_LABEL[task]} (OOD: {C.ood_splits(task)[ood]})", fontsize=8)
        ax.set_xlabel("Ortalama tahmin olasılığı")
        ax.set_ylabel("Gözlenen pozitif oranı")
    axes[0].legend(fontsize=6)
    fig.savefig(C.FIGURES / "sekil_guvenilirlik_diyagrami.png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    cnn_curves()
    reliability()
