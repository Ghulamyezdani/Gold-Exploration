"""Figures for EDA and model evaluation (static PNGs for the README)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from . import config as C

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, BLUE_LIGHT, ORANGE = "#257de0", "#a8cdf5", "#f47230"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.size": 10, "axes.edgecolor": "#b3b3b3", "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
})


def _save(fig, name):
    C.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIG_DIR / name)
    plt.close(fig)


def facies_distribution(df):
    counts = df[C.TARGET].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 3.6))
    bars = ax.bar(C.FACIES_LABELS, counts.values, color=C.FACIES_COLORS,
                  edgecolor="white", linewidth=2)
    ax.bar_label(bars, fmt="%d", color=INK2, fontsize=9, padding=2)
    ax.set_ylabel("Samples")
    ax.set_title(f"Facies class balance ({len(df):,} samples)", loc="left")
    ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    _save(fig, "01_facies_distribution.png")


def facies_by_well(df):
    tab = pd.crosstab(df[C.WELL_COL], df[C.TARGET]).reindex(columns=range(1, 10), fill_value=0)
    tab = tab.loc[tab.sum(1).sort_values().index]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    left = np.zeros(len(tab))
    for k, lab, col in zip(range(1, 10), C.FACIES_LABELS, C.FACIES_COLORS):
        ax.barh(tab.index, tab[k], left=left, color=col, label=lab, edgecolor="white", linewidth=1)
        left += tab[k].to_numpy()
    ax.set_xlabel("Samples")
    ax.set_title("Facies counts per well", loc="left")
    ax.legend(ncol=9, loc="upper center", bbox_to_anchor=(0.45, -0.12), frameon=False,
              fontsize=8, handlelength=1)
    _save(fig, "02_facies_by_well.png")


def log_distributions(df):
    fig, axes = plt.subplots(1, 5, figsize=(14, 4), sharey=False)
    pal = dict(zip(range(1, 10), C.FACIES_COLORS))
    for ax, c in zip(axes, C.LOGS):
        sns.boxplot(data=df, x=C.TARGET, y=c, hue=C.TARGET, palette=pal, ax=ax,
                    fliersize=1, linewidth=0.8, legend=False)
        ax.set_xticks(range(9)); ax.set_xticklabels(C.FACIES_LABELS, rotation=90, fontsize=8)
        ax.set_xlabel(""); ax.set_title(c, loc="left")
    fig.suptitle("Log response by facies", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, "03_log_distributions_by_facies.png")


def correlation(df):
    corr = df[C.LOGS + C.GEO + [C.TARGET]].corr()
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1,
                square=True, cbar_kws={"shrink": 0.7}, ax=ax, annot_kws={"size": 8},
                linewidths=1, linecolor="white")
    ax.set_title("Pearson correlation", loc="left")
    _save(fig, "04_correlation.png")


def missing_pe(df):
    pct = df.groupby(C.WELL_COL)["PE"].apply(lambda s: 100 * s.isna().mean()).sort_values()
    fig, ax = plt.subplots(figsize=(7, 3.6))
    bars = ax.barh(pct.index, pct.values, color=[ORANGE if v > 0 else BLUE_LIGHT for v in pct])
    ax.bar_label(bars, fmt="%.0f%%", padding=3, color=INK2, fontsize=9)
    ax.set_xlim(0, 115); ax.set_xlabel("PE log missing (%)")
    ax.set_title("Missing PE log by well", loc="left")
    _save(fig, "05_missing_pe.png")


def well_section(df, well, pred=None, fname=None):
    """Classic log-track plot: five logs + true facies (+ predicted)."""
    d = df[df[C.WELL_COL] == well].sort_values(C.DEPTH)
    cmap = mcolors.ListedColormap(C.FACIES_COLORS)
    ntr = 7 if pred is not None else 6
    fig, axes = plt.subplots(1, ntr, figsize=(2 * ntr, 9), sharey=True)
    for ax, c in zip(axes, C.LOGS):
        ax.plot(d[c], d[C.DEPTH], color=INK, lw=0.8)
        ax.set_title(c, fontsize=9); ax.xaxis.grid(True, color=GRID)
    def strip(ax, vals, title):
        ax.imshow(np.repeat(np.asarray(vals)[:, None], 20, 1), aspect="auto", cmap=cmap,
                  vmin=1, vmax=9, interpolation="none",
                  extent=[0, 1, d[C.DEPTH].max(), d[C.DEPTH].min()])
        ax.set_xticks([]); ax.set_title(title, fontsize=9)
    strip(axes[5], d[C.TARGET], "True facies")
    if pred is not None:
        strip(axes[6], pd.Series(np.asarray(pred), index=df.index).loc[d.index], "Predicted")
    axes[0].set_ylim(d[C.DEPTH].max(), d[C.DEPTH].min()); axes[0].set_ylabel("Depth (ft)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in C.FACIES_COLORS]
    fig.legend(handles, C.FACIES_LABELS, ncol=9, loc="lower center", frameon=False, fontsize=8)
    fig.suptitle(f"Well {well}", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    _save(fig, fname or f"06_well_{well.replace(' ', '_')}.png")


def model_comparison(table: pd.DataFrame, fname="07_model_comparison.png"):
    """Grouped horizontal bars: macro F1 for each model at each stage."""
    stages = list(table.columns)
    shades = ["#cfe3fa", "#7fb3ee", BLUE, "#174f8f"][-len(stages):]
    fig, ax = plt.subplots(figsize=(8, 0.9 * len(table) + 1.6))
    h = 0.8 / len(stages); y = np.arange(len(table))
    for i, (st, col) in enumerate(zip(stages, shades)):
        b = ax.barh(y + i * h, table[st], height=h - 0.04, color=col, label=st)
        ax.bar_label(b, fmt="%.3f", padding=3, fontsize=8, color=INK2)
    ax.set_yticks(y + h * (len(stages) - 1) / 2); ax.set_yticklabels(table.index)
    ax.invert_yaxis(); ax.set_xlim(0, max(1.0, table.max().max() * 1.15))
    ax.set_xlabel("Macro F1"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.set_title("Model benchmark (macro F1)", loc="left")
    _save(fig, fname)


def confusion_matrix_plot(cm: pd.DataFrame, title, fname):
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    sns.heatmap(cm, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, square=True,
                cbar_kws={"shrink": 0.7, "label": "Share of true class"}, ax=ax,
                annot_kws={"size": 8}, linewidths=1, linecolor="white")
    ax.set_xlabel("Predicted facies"); ax.set_ylabel("True facies")
    ax.set_title(title, loc="left")
    _save(fig, fname)


def importance_plot(imp: pd.DataFrame, title, fname, top=20):
    d = imp.head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 0.28 * len(d) + 1.2))
    ax.barh(d["feature"], d["importance"], color=BLUE,
            xerr=d["std"] if "std" in d else None, error_kw={"ecolor": INK2, "lw": 0.8})
    ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("Importance"); ax.set_title(title, loc="left")
    _save(fig, fname)
