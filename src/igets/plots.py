"""Figures for the report / interview."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _extent(grid):
    return [grid.xmin / 1e3, grid.xmax / 1e3, grid.ymin / 1e3, grid.ymax / 1e3]


def _overlay(ax, faults=None, workings=None, targets=None, truth=None):
    if faults is not None:
        for g in faults.geometry:
            x, y = g.xy
            ax.plot(np.array(x) / 1e3, np.array(y) / 1e3, color="k", lw=0.6, alpha=0.7)
    if targets is not None and len(targets):
        for g in targets.geometry:
            for p in getattr(g, "geoms", [g]):
                x, y = p.exterior.xy
                ax.plot(np.array(x) / 1e3, np.array(y) / 1e3, color="cyan", lw=1.2)
    if workings is not None:
        ax.scatter(workings.geometry.x / 1e3, workings.geometry.y / 1e3, marker="^", s=18,
                   c="red", edgecolor="k", lw=0.4, label="historical workings (labels)", zorder=5)
    if truth is not None:
        b = truth[truth["blind"]]
        ax.scatter(b["x"] / 1e3, b["y"] / 1e3, marker="*", s=70, facecolor="none", edgecolor="yellow",
                   lw=1.0, label="blind deposits (hidden, synthetic truth)", zorder=6)


def map_panel(fig, ax, arr, grid, title, cmap="viridis", **ov):
    im = ax.imshow(arr.reshape(grid.shape), extent=_extent(grid), cmap=cmap, origin="upper")
    _overlay(ax, **ov)
    ax.set_title(title, fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)


def data_overview(feats, grid, faults, workings, path, label="SYNTHETIC demo district"):
    fig, axs = plt.subplots(2, 3, figsize=(13, 8))
    items = [("rtp", "Aeromagnetics RTP (nT)", "RdYlBu_r"), ("k_th_ratio", "Radiometrics K/Th", "magma"),
             (next(c for c in ("as_z", "hg_z", "au_z") if c in feats.columns), "Soil pathfinder (z-score, IDW)", "YlOrRd"), ("dist_fault", "Distance to fault (m)", "cividis_r"),
             ("tilt", "Tilt derivative (deg)", "RdBu_r"), ("host_membership", "Host-rock favourability", "Greens")]
    for ax, (c, t, cm) in zip(axs.ravel(), items):
        map_panel(fig, ax, feats[c].to_numpy(), grid, t, cm, faults=faults if c == "dist_fault" else None,
                  workings=workings)
    fig.suptitle(f"Input layers on the model grid ({label})", fontsize=12)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def model_maps(integ, scores, grid, faults, workings, targets, truth, path, label="SYNTHETIC demo"):
    fig, axs = plt.subplots(2, 3, figsize=(14, 9))
    panels = [(integ["rank_ml"], "1  Data-driven: ML (rank)", "viridis"),
              (integ["rank_fuzzy"], "2  Knowledge-driven: fuzzy gamma (rank)", "viridis"),
              (integ["rank_analogue"], "3  Analogue similarity (rank)", "viridis"),
              (integ["prospectivity"], "Combined prospectivity", "inferno"),
              (integ["confidence"], "Confidence (agreement + ML certainty)", "RdYlGn"),
              (integ["prospectivity"], "Ranked targets (cyan)" + (" + blind deposits" if truth is not None else " + faults"), "inferno")]
    for i, (ax, (a, t, cm)) in enumerate(zip(axs.ravel(), panels)):
        map_panel(fig, ax, np.asarray(a, float), grid, t, cm, workings=workings,
                  faults=faults if i == 5 else None, targets=targets if i >= 3 else None,
                  truth=truth if i == 5 else None)
    axs[1, 2].legend(loc="lower left", fontsize=7)
    fig.suptitle(f"Three approaches side by side -> one prospectivity map ({label})", fontsize=12)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def success_curves(curves: dict, path):
    fig, ax = plt.subplots(figsize=(6, 5))
    for name, (a, c) in curves.items():
        ax.plot(a * 100, c * 100, label=name)
    ax.plot([0, 100], [0, 100], "k--", lw=0.8, label="random")
    ax.axvline(10, color="grey", lw=0.6)
    ax.set_xlabel("% of licence area (highest score first)")
    ax.set_ylabel("% of known workings captured")
    ax.set_title("Success-rate curves")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def cv_comparison(cv_df, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(cv_df))
    ax.bar(x - 0.2, cv_df["random_auc"], 0.4, label="random k-fold (leaky)", color="#c0c0c0")
    ax.bar(x + 0.2, cv_df["spatial_auc"], 0.4, label="spatial block CV (honest)", color="#1f4e79")
    ax.set_xticks(x); ax.set_xticklabels(cv_df["model"])
    ax.set_ylim(0.5, 1.0); ax.set_ylabel("ROC-AUC (out-of-fold)")
    ax.set_title("Why random train/test splits fail on maps")
    ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def shap_bar(mean_abs: "pd.Series", path):
    s = mean_abs.sort_values().tail(12)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.barh(s.index, s.values, color="#1f4e79")
    ax.set_xlabel("mean |SHAP| (impact on predicted probability)")
    ax.set_title("What drives the ML model")
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
