"""Phase 4b: upscale logs to seismic resolution and sample attributes along each well."""
from __future__ import annotations

import numpy as np
import pandas as pd


def upscale_to_samples(twt, values, t_samples, window_ms: float, min_coverage: float = 0.5):
    """Boxcar average of a log over +/- window/2 around each seismic sample time.

    Logs sample every ~0.15 m; seismic resolves ~10-20 m. A window of 1-3 seismic samples
    (4-12 ms at Hugin velocities ~ 7-22 m) brings both to a comparable scale.
    Returns (mean, fraction of the window covered by valid log samples).
    """
    twt, values = np.asarray(twt, float), np.asarray(values, float)
    order = np.argsort(twt)
    twt, values = twt[order], values[order]
    ok = np.isfinite(values)
    mean = np.full(len(t_samples), np.nan)
    cov = np.zeros(len(t_samples))
    for n, t in enumerate(t_samples):
        lo, hi = np.searchsorted(twt, [t - window_ms / 2, t + window_ms / 2])
        if hi - lo == 0:
            continue
        v = values[lo:hi][ok[lo:hi]]
        cov[n] = len(v) / (hi - lo)
        if len(v):
            mean[n] = v.mean()
    mean[cov < min_coverage] = np.nan
    return mean, cov


def build_training_table(wells: dict[str, pd.DataFrame], cube, attrs: dict[str, np.ndarray],
                         top_t: np.ndarray, base_t: np.ndarray, window_ms: float,
                         label: str = "PHIE", extra_labels=("PHI_TRUE",)) -> pd.DataFrame:
    """One row per (well, seismic sample) inside the Hugin.

    Each df in `wells` needs TWT (tied), X, Y, IN_ZONE and the label column.
    Features: every attribute plus `rel_pos`, the relative position between the top and
    base Hugin horizons (0 = top, 1 = base), available everywhere in the volume.
    """
    rows = []
    for well, df in wells.items():
        z = df[df["IN_ZONE"]]
        if len(z) < 10 or "TWT" not in z:
            continue
        t0, t1 = z["TWT"].min(), z["TWT"].max()
        ts = cube.samples[(cube.samples >= t0) & (cube.samples <= t1)]
        if len(ts) == 0:
            continue
        y, cov = upscale_to_samples(z["TWT"], z[label], ts, window_ms)
        order = np.argsort(z["TWT"].to_numpy())
        tw = z["TWT"].to_numpy()[order]
        xs = np.interp(ts, tw, z["X"].to_numpy()[order])
        ys = np.interp(ts, tw, z["Y"].to_numpy()[order])
        md = np.interp(ts, tw, z["MD"].to_numpy()[order])
        i, j, k = cube.index_of(xs, ys, ts)
        ok = cube.inside(i, j, k) & np.isfinite(y)
        rec = pd.DataFrame({"well": well, "md": md, "x": xs, "y": ys, "il": cube.ilines[np.clip(i, 0, len(cube.ilines) - 1)],
                            "xl": cube.xlines[np.clip(j, 0, len(cube.xlines) - 1)], "twt": ts, "coverage": cov})
        for name, vol in attrs.items():
            rec[name] = np.where(ok, vol[np.clip(i, 0, vol.shape[0] - 1), np.clip(j, 0, vol.shape[1] - 1), np.clip(k, 0, vol.shape[2] - 1)], np.nan)
        ii, jj = np.clip(i, 0, top_t.shape[0] - 1), np.clip(j, 0, top_t.shape[1] - 1)
        thick = np.maximum(base_t[ii, jj] - top_t[ii, jj], 1e-3)
        rec["rel_pos"] = (ts - top_t[ii, jj]) / thick
        rec[label] = y
        for extra in extra_labels:
            if extra in z:
                rec[extra] = upscale_to_samples(z["TWT"], z[extra], ts, window_ms)[0]
        rows.append(rec[ok])
    table = pd.DataFrame() if not rows else pd.concat(rows, ignore_index=True)
    return table.dropna(subset=list(attrs) + [label]).reset_index(drop=True)


def correlated_pairs(table: pd.DataFrame, features, threshold: float = 0.95) -> list[tuple[str, str, float]]:
    """Feature pairs with |Pearson r| above threshold: candidates to drop as near-duplicates."""
    c = table[features].corr().abs()
    out = []
    for a_i, a in enumerate(features):
        for b in features[a_i + 1:]:
            if c.loc[a, b] > threshold:
                out.append((a, b, float(c.loc[a, b])))
    return out
