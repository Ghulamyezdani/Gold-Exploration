"""Phase 3: well-to-seismic tie.

1. Time-depth: check-shots give TWT at a few depths; the sonic gives fine detail between them.
   We integrate the sonic, then add a smooth *drift* curve so it honours every check-shot.
2. Acoustic impedance AI = Vp * RHOB, blocked into regular time bins, reflectivity,
   convolution with a wavelet -> synthetic seismogram.
3. Search a bulk time shift that maximises the correlation between synthetic and the
   seismic trace extracted along the well path. Record the correlation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

FT_PER_M = 3.28084


def vp_from_dt(dt_us_ft):
    """Sonic slowness (us/ft) -> P velocity (m/s)."""
    return 1e6 / (np.asarray(dt_us_ft, float) * FT_PER_M)


def ricker(f_hz: float, dt_ms: float, length_ms: float = 128.0):
    t = np.arange(-length_ms / 2, length_ms / 2 + dt_ms / 2, dt_ms) / 1000.0
    a = (np.pi * f_hz * t) ** 2
    return t * 1000, (1 - 2 * a) * np.exp(-a)


def statistical_wavelet(traces: np.ndarray, dt_ms: float, length_ms: float = 128.0):
    """Zero-phase wavelet with the average amplitude spectrum of the traces (rows = traces)."""
    tr = np.atleast_2d(traces) * np.hanning(np.atleast_2d(traces).shape[-1])
    amp = np.abs(np.fft.rfft(tr, axis=-1)).mean(0)
    w = np.fft.fftshift(np.fft.irfft(amp, n=tr.shape[-1]))
    mid, half = len(w) // 2, int(round(length_ms / 2 / dt_ms))
    w = w[mid - half: mid + half + 1] * np.hanning(2 * half + 1)
    return np.arange(-half, half + 1) * dt_ms, w / np.abs(w).max()


def sonic_twt(tvd, dt_us_ft, cs_tvd, cs_twt):
    """TWT (ms) for every log sample: integrated sonic, drift-corrected to the check-shots."""
    tvd = np.asarray(tvd, float)
    v = vp_from_dt(pd.Series(dt_us_ft).interpolate(limit_direction="both").to_numpy())
    dz = np.r_[0.0, np.diff(tvd)]
    t_son = np.cumsum(2000.0 * dz / v)  # ms, relative
    t_cs0 = np.interp(tvd[0], cs_tvd, cs_twt)
    t_son = t_son + t_cs0
    inside = (cs_tvd >= tvd[0]) & (cs_tvd <= tvd[-1])
    if inside.sum() >= 2:
        drift = cs_twt[inside] - np.interp(cs_tvd[inside], tvd, t_son)
        # linear-in-depth drift keeps the sonic's character but honours the check-shots
        coef = np.polyfit(cs_tvd[inside], drift, 1)
        t_son = t_son + np.polyval(coef, tvd)
    return t_son


def block_to_time(twt, values, t_axis):
    """Mean of `values` inside each regular time bin centred on t_axis."""
    dt = t_axis[1] - t_axis[0]
    idx = np.rint((np.asarray(twt) - t_axis[0]) / dt).astype(int)
    ok = (idx >= 0) & (idx < len(t_axis)) & np.isfinite(values)
    s = np.bincount(idx[ok], np.asarray(values)[ok], len(t_axis))
    n = np.bincount(idx[ok], None, len(t_axis))
    out = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    return pd.Series(out).interpolate(limit_area="inside").to_numpy()


def synthetic_seismogram(twt, ai, wavelet, dt_ms=1.0):
    t = np.arange(np.floor(np.nanmin(twt)), np.ceil(np.nanmax(twt)) + dt_ms, dt_ms)
    ai_t = block_to_time(twt, ai, t)
    ai_t = pd.Series(ai_t).bfill().ffill().to_numpy()
    rc = np.r_[0.0, np.diff(ai_t) / (ai_t[1:] + ai_t[:-1])]
    return t, np.convolve(rc, wavelet, mode="same")


def corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 5:
        return np.nan
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


def best_shift(t_syn, syn, t_seis, seis, max_shift_ms=20.0, step_ms=1.0):
    """Shift d (ms) maximising corr(seis(t), syn(t - d)). Positive d = synthetic moves later."""
    shifts = np.arange(-max_shift_ms, max_shift_ms + step_ms / 2, step_ms)
    window = (t_seis >= t_syn[0] + max_shift_ms) & (t_seis <= t_syn[-1] - max_shift_ms)
    if window.sum() < 5:
        window = (t_seis >= t_syn[0]) & (t_seis <= t_syn[-1])
    cc = np.array([corr(seis[window], np.interp(t_seis[window] - d, t_syn, syn, left=np.nan, right=np.nan)) for d in shifts])
    k = int(np.nanargmax(cc))
    return float(shifts[k]), float(cc[k]), float(cc[shifts == 0][0])


def seismic_along_path(cube, twt, x, y):
    """Seismic trace following a (deviated) well: value at the nearest trace for each sample time."""
    t_axis = cube.samples
    sel = (t_axis >= np.nanmin(twt)) & (t_axis <= np.nanmax(twt))
    ts = t_axis[sel]
    order = np.argsort(twt)
    xs = np.interp(ts, np.asarray(twt)[order], np.asarray(x)[order])
    ys = np.interp(ts, np.asarray(twt)[order], np.asarray(y)[order])
    i, j = cube.index_of(xs, ys)
    k = np.nonzero(sel)[0]
    ok = cube.inside(i, j)
    out = np.full(len(ts), np.nan)
    out[ok] = cube.data[i[ok], j[ok], k[ok]]
    return ts, out


def tie_well(df: pd.DataFrame, cs: pd.DataFrame, cube, wavelet, max_shift_ms=20.0) -> tuple[pd.DataFrame, dict]:
    """Full tie for one well. Adds TWT (tied) to df; returns figure data and scores."""
    df = df.copy()
    twt0 = sonic_twt(df["TVDSS"].to_numpy(), df["DT"].to_numpy(), cs["tvdss"].to_numpy(), cs["twt_ms"].to_numpy())
    ai = vp_from_dt(df["DT"]) * df["RHOB"].interpolate(limit_direction="both").to_numpy()
    t_syn, syn = synthetic_seismogram(twt0, ai, wavelet[1], dt_ms=wavelet[0][1] - wavelet[0][0])
    t_seis, seis = seismic_along_path(cube, twt0, df["X"], df["Y"])
    # normalise amplitudes before comparing
    syn = syn / (np.nanstd(syn) + 1e-12)
    seis_n = seis / (np.nanstd(seis) + 1e-12)
    shift, cc, cc0 = best_shift(t_syn, syn, t_seis, seis_n, max_shift_ms)
    df["TWT"] = twt0 + shift
    info = {"shift_ms": shift, "corr": cc, "corr_before": cc0,
            "t_syn": t_syn + shift, "syn": syn, "t_seis": t_seis, "seis": seis_n}
    return df, info
