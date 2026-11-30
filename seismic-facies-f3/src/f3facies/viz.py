"""Figures: facies sections, confusion matrices, per-class scores, training curves."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from .data import CLASS_COLORS, CLASS_NAMES  # noqa: E402

FACIES_CMAP = ListedColormap(CLASS_COLORS)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
ERR = "#ec4647"

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.titlesize": 10, "axes.titleweight": "bold", "figure.dpi": 110,
    "axes.spines.top": False, "axes.spines.right": False,
})


def facies_legend(ax_or_fig, loc="lower center", ncol=6, **kw):
    handles = [Patch(facecolor=c, edgecolor="white", label=n) for c, n in zip(CLASS_COLORS, CLASS_NAMES)]
    return ax_or_fig.legend(handles=handles, loc=loc, ncol=ncol, frameon=False, fontsize=8, **kw)


def section_panel(seis, gt, pred, title="", conf=None):
    """seis/gt/pred: (depth, width). Panels: amplitude | ground truth | prediction | errors (| confidence)."""
    n = 4 + (conf is not None)
    fig, axes = plt.subplots(1, n, figsize=(3.3 * n, 3.4), sharey=True)
    vmax = np.percentile(np.abs(seis), 99)
    axes[0].imshow(seis, cmap="gray", vmin=-vmax, vmax=vmax, aspect="auto")
    axes[0].set_title("Seismic amplitude")
    axes[1].imshow(gt, cmap=FACIES_CMAP, vmin=0, vmax=5, aspect="auto", interpolation="nearest")
    axes[1].set_title("Interpreted facies (label)")
    axes[2].imshow(pred, cmap=FACIES_CMAP, vmin=0, vmax=5, aspect="auto", interpolation="nearest")
    axes[2].set_title(f"CNN prediction  (PA {np.mean(gt == pred):.1%})")
    axes[3].imshow(seis, cmap="gray", vmin=-vmax, vmax=vmax, aspect="auto", alpha=0.45)
    err = np.ma.masked_where(gt == pred, np.ones_like(gt))
    axes[3].imshow(err, cmap=ListedColormap([ERR]), aspect="auto", interpolation="nearest")
    axes[3].set_title("Misclassified pixels")
    if conf is not None:
        im = axes[4].imshow(conf, cmap="Blues", vmin=0.3, vmax=1, aspect="auto")
        axes[4].set_title("Confidence (max prob.)")
        fig.colorbar(im, ax=axes[4], fraction=0.046, pad=0.02)
    axes[0].set_ylabel("Time sample")
    for a in axes:
        a.set_xlabel("Trace")
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold")
    facies_legend(fig, loc="lower center", bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    return fig


def confusion_figure(cm, title="Confusion matrix (row-normalised recall)"):
    cm = np.asarray(cm, dtype=float)
    rn = cm / np.maximum(cm.sum(1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    ax.imshow(rn, cmap="Blues", vmin=0, vmax=1)
    short = [n.replace(" North Sea", " NS").replace("Rijnland / ", "") for n in CLASS_NAMES]
    ax.set_xticks(range(6), short, rotation=35, ha="right")
    ax.set_yticks(range(6), short)
    ax.set_xlabel("Predicted facies")
    ax.set_ylabel("True facies")
    for i in range(6):
        for j in range(6):
            if rn[i, j] >= 0.005:
                ax.text(j, i, f"{rn[i, j]:.2f}", ha="center", va="center", fontsize=8,
                        color="white" if rn[i, j] > 0.55 else INK)
    ax.set_title(title, loc="left")
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    return fig


def per_class_figure(results: dict, metric="iou", title="Per-class IoU on the test sets"):
    """results: {label: scores dict}. Grouped horizontal bars, one group per facies."""
    labels = list(results)
    series_colors = ["#257de0", "#f47230", "#00b894"][: len(labels)]
    y = np.arange(6)
    h = 0.8 / len(labels)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for k, (lab, col) in enumerate(zip(labels, series_colors)):
        vals = results[lab][metric]
        ax.barh(y + (k - (len(labels) - 1) / 2) * h, vals, height=h * 0.9, color=col, label=lab)
        for yy, v in zip(y, vals):
            ax.text(v + 0.01, yy + (k - (len(labels) - 1) / 2) * h, f"{v:.2f}", va="center", fontsize=7, color=INK2)
    ax.set_yticks(y, CLASS_NAMES)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.08)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_xlabel(metric.upper() if metric == "iou" else "Class accuracy")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.set_title(title, loc="left")
    fig.tight_layout()
    return fig


def curves_figure(histories: dict, key="val_miou", title="Validation mIoU during training"):
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    fig, ax = plt.subplots(figsize=(7, 4))
    for (name, hist), c in zip(histories.items(), colors):
        pts = [(h["epoch"], h[key]) for h in hist if key in h]
        if pts:
            e, v = zip(*pts)
            ax.plot(e, v, color=c, lw=2, marker="o", ms=4, label=name)
    ax.yaxis.grid(True, color=GRID)
    ax.set_xlabel("Epoch")
    ax.set_ylabel(key.replace("val_", "validation ").replace("miou", "mIoU"))
    ax.legend(frameon=False, fontsize=8)
    ax.set_title(title, loc="left")
    fig.tight_layout()
    return fig
