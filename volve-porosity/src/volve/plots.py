"""Figures for every phase. All functions save a PNG and return its path."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

INK, MUTED, GRID = "#1f2933", "#6b7785", "#e3e7eb"
BLUE, ORANGE, TEAL, RED = "#2a6fdb", "#e07b39", "#1f8a83", "#c2410c"
plt.rcParams.update({"axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 9, "axes.titleweight": "bold", "axes.titlesize": 10})


def _save(fig, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def log_plot(df: pd.DataFrame, well: str, path):
    z = df[df["IN_ZONE"]]
    pad = 30
    d = df[(df["MD"] > z["MD"].min() - pad) & (df["MD"] < z["MD"].max() + pad)] if len(z) else df
    fig, ax = plt.subplots(1, 5, figsize=(10, 7), sharey=True)
    ax[0].plot(d["GR"], d["MD"], color="#4d7c0f", lw=0.6)
    ax[0].set_xlabel("GR (gAPI)")
    ax[1].plot(d["RHOB"], d["MD"], color=RED, lw=0.6)
    ax[1].set_xlabel("RHOB (g/cm³)")
    ax1b = ax[1].twiny()
    ax1b.plot(d["NPHI"], d["MD"], color=BLUE, lw=0.6)
    ax1b.set_xlim(0.45, -0.15)
    ax1b.set_xlabel("NPHI (v/v)", color=BLUE)
    ax1b.grid(False)
    ax[2].plot(d["DT"], d["MD"], color=INK, lw=0.6)
    ax[2].set_xlabel("DT (us/ft)")
    ax[3].fill_betweenx(d["MD"], 0, d["VSH"], color="#a3a3a3", lw=0)
    ax[3].set_xlim(0, 1)
    ax[3].set_xlabel("Vsh")
    ax[4].plot(d["PHIE"], d["MD"], color=TEAL, lw=0.7, label="PHIE (logs)")
    if "PHI_TRUE" in d:
        ax[4].plot(d["PHI_TRUE"], d["MD"], color=ORANGE, lw=0.6, ls="--", label="true (synthetic)")
    ax[4].set_xlim(0, 0.35)
    ax[4].set_xlabel("PHIE (v/v)")
    ax[4].legend(loc="lower right", fontsize=7)
    for a in ax:
        if len(z):
            a.axhspan(z["MD"].min(), z["MD"].max(), color="#fde68a", alpha=0.35, lw=0)
        if d["BADHOLE"].any():
            bh = d[d["BADHOLE"]]["MD"]
            a.scatter(np.full(len(bh), a.get_xlim()[0]), bh, s=2, color=RED, marker="s")
    ax[0].invert_yaxis()
    ax[0].set_ylabel("MD (m)  — shaded: Hugin, red ticks: bad hole")
    fig.suptitle(f"{well}: logs and porosity", fontweight="bold")
    return _save(fig, path)


def crossplots(wells: dict, path):
    d = pd.concat([w[w["IN_ZONE"]].assign(well=n) for n, w in wells.items()]).dropna(subset=["PHIE", "NPHI", "RHOB", "DT"])
    d = d.iloc[:: max(1, len(d) // 6000)]
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
    sc = ax[0].scatter(d["NPHI"], d["RHOB"], c=d["VSH"], s=3, cmap="viridis", vmin=0, vmax=0.8)
    ax[0].invert_yaxis()
    ax[0].set_xlabel("NPHI (v/v)")
    ax[0].set_ylabel("RHOB (g/cm³)")
    ax[0].set_title("Neutron–density, Hugin")
    vp = 1e6 / (d["DT"] * 3.28084)
    ax[1].scatter(d["PHIE"], vp, c=d["VSH"], s=3, cmap="viridis", vmin=0, vmax=0.8)
    ax[1].set_xlabel("PHIE (v/v)")
    ax[1].set_ylabel("Vp (m/s)")
    ax[1].set_title("Velocity falls as porosity rises")
    fig.colorbar(sc, ax=ax, label="Vsh", shrink=0.85)
    return _save(fig, path)


def tie_plot(well, info, top_t, base_t, path):
    fig, ax = plt.subplots(figsize=(3.2, 7))
    ax.plot(info["syn"], info["t_syn"], color=BLUE, lw=1, label="synthetic")
    ax.plot(info["seis"] + 0.0, info["t_seis"], color=INK, lw=1, label="seismic at well")
    for t, lab in ((top_t, "top Hugin"), (base_t, "base Hugin")):
        ax.axhline(t, color=ORANGE, lw=0.8, ls="--")
        ax.text(ax.get_xlim()[1] if ax.get_xlim() else 0, t, " " + lab, color=ORANGE, va="center", fontsize=7)
    ax.invert_yaxis()
    ax.set_ylabel("TWT (ms)")
    ax.set_title(f"{well}\nr = {info['corr']:.2f}, shift {info['shift_ms']:+.0f} ms")
    ax.legend(loc="lower left", fontsize=7)
    return _save(fig, path)


def blind_well_plot(oof: pd.DataFrame, models, label, path, extra=None):
    wells = oof["well"].unique()
    n = len(wells)
    fig, ax = plt.subplots(1, n, figsize=(1.6 * n + 1, 5), sharex=True)
    ax = np.atleast_1d(ax)
    colors = {models[0]: MUTED, models[-1]: TEAL}
    for a, w in zip(ax, wells):
        d = oof[oof["well"] == w].sort_values("twt")
        a.plot(d[label], d["twt"], color=INK, lw=1.4, label="PHIE (upscaled log)")
        for m in models:
            a.plot(d[m], d["twt"], color=colors.get(m, BLUE), lw=1.1, label=m)
        if extra is not None and extra in d:
            a.plot(d[extra], d["twt"], color=ORANGE, lw=0.8, ls=":", label="true (synthetic)")
        a.set_title(w, fontsize=8)
        a.invert_yaxis()
        a.set_xlim(0.05, 0.32)
        a.tick_params(labelsize=7)
    ax[0].set_ylabel("TWT (ms)")
    ax[0].legend(loc="upper center", bbox_to_anchor=(n / 2 + 0.5, -0.08), ncol=4, fontsize=8, frameon=False)
    fig.suptitle("Blind-well predictions (each well predicted by a model that never saw it)", fontweight="bold")
    return _save(fig, path)


def metrics_plot(metrics: pd.DataFrame, path):
    order = metrics.groupby("model")["rmse_pu"].mean().sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(7, 0.55 * len(order) + 1.2))
    for k, m in enumerate(order):
        v = metrics[metrics["model"] == m]["rmse_pu"]
        ax.scatter(v, np.full(len(v), k), color=MUTED, s=14, zorder=2)
        ax.scatter(v.mean(), k, color=TEAL, s=70, marker="D", zorder=3)
        ax.text(v.mean(), k + 0.28, f"{v.mean():.2f}", ha="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(order)), order)
    ax.set_xlabel("Blind-well RMSE (porosity units, %)  — dots: each well, diamond: mean")
    ax.set_ylim(-0.6, len(order) - 0.3)
    return _save(fig, path)


def importance_plot(imp: pd.Series, path):
    fig, ax = plt.subplots(figsize=(6, 0.35 * len(imp) + 1))
    imp = imp.sort_values()
    ax.barh(imp.index, imp.values, color=TEAL)
    ax.set_xlabel("Increase in blind-well RMSE when shuffled (p.u.)")
    ax.set_title("Permutation importance (blind wells)")
    return _save(fig, path)


def map_plot(grid, cube, title, path, wells_xy=None, faults=None, cmap="viridis", label="", vmin=None, vmax=None, zones=None):
    I, J = np.meshgrid(cube.ilines, cube.xlines, indexing="ij")
    X, Y = cube.transform.to_xy(I, J)
    fig, ax = plt.subplots(figsize=(6, 5.2))
    pc = ax.pcolormesh(X, Y, grid, cmap=cmap, shading="auto", vmin=vmin, vmax=vmax)
    fig.colorbar(pc, ax=ax, label=label, shrink=0.85)
    if faults is not None:
        ax.plot(faults["x"], faults["y"], color="#111", lw=1.6, label="fault")
    if wells_xy is not None:
        ax.scatter(wells_xy["x"], wells_xy["y"], s=22, color="white", edgecolor="#111", zorder=3)
        for _, r in wells_xy.iterrows():
            ax.annotate(r["well"].replace("SYN-", ""), (r["x"], r["y"]), xytext=(3, 3), textcoords="offset points", fontsize=7)
    if zones is not None and len(zones):
        for rank, r in zones.iterrows():
            ax.scatter(r["x"], r["y"], s=140, facecolor="none", edgecolor=RED, lw=1.8, zorder=4)
            ax.annotate(f"#{rank}", (r["x"], r["y"]), xytext=(7, -10), textcoords="offset points", color=RED, fontweight="bold")
    ax.set_xlim(X.min(), X.max())
    ax.set_ylim(Y.min(), Y.max())
    ax.set_aspect("equal")
    ax.set_xlabel("Easting (m)")
    ax.set_ylabel("Northing (m)")
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.tick_params(axis="x", labelrotation=30)
    ax.grid(False)
    ax.set_title(title)
    return _save(fig, path)


def section_plot(cube, data, il_index, top_t, base_t, path, title="Inline section"):
    fig, ax = plt.subplots(figsize=(8, 4))
    v = np.nanpercentile(np.abs(data[il_index]), 98)
    ax.imshow(data[il_index].T, aspect="auto", cmap="seismic", vmin=-v, vmax=v,
              extent=[cube.xlines[0], cube.xlines[-1], cube.samples[-1], cube.samples[0]])
    ax.plot(cube.xlines, top_t[il_index], color=ORANGE, lw=1.2, label="top Hugin")
    ax.plot(cube.xlines, base_t[il_index], color=TEAL, lw=1.2, label="base Hugin")
    ax.set_xlabel("Crossline")
    ax.set_ylabel("TWT (ms)")
    ax.set_title(f"{title} {cube.ilines[il_index]}")
    ax.legend(loc="lower right", fontsize=7)
    ax.grid(False)
    return _save(fig, path)
