"""Phase 2: log QC, well paths (MD -> TVD, x, y) and porosity labels.

Equations
---------
* Shale volume:      IGR = (GR - GR_clean) / (GR_shale - GR_clean),  Vsh = IGR (linear)
                     or Larionov (older rocks) Vsh = 0.33 (2^(2 IGR) - 1)
* Density porosity:  PHID = (rho_ma - RHOB) / (rho_ma - rho_fl)
* Effective porosity PHIE = PHID - Vsh * PHID_shale   (shale-corrected density porosity)
* Archie:            Sw = (a Rw / (PHIE^m Rt))^(1/n)
"""
from __future__ import annotations

import numpy as np
import pandas as pd


# ------------------------------------------------------------------------ QC
def despike(v: np.ndarray, window: int = 11, n_mad: float = 4.0) -> np.ndarray:
    """Replace samples that sit more than n_mad robust deviations from a running median."""
    s = pd.Series(v)
    med = s.rolling(window, center=True, min_periods=1).median()
    resid = s - med
    mad = resid.abs().rolling(window * 5, center=True, min_periods=1).median() * 1.4826
    bad = resid.abs() > n_mad * mad.clip(lower=1e-6)
    return np.where(bad, med, v)


def qc_logs(df: pd.DataFrame, badhole_in: float = 1.0) -> pd.DataFrame:
    """Despike, apply physical limits and flag bad hole (caliper - bit size > badhole_in inches)."""
    df = df.copy().sort_values("MD").reset_index(drop=True)
    limits = {"GR": (0, 300), "RHOB": (1.5, 3.1), "NPHI": (-0.05, 0.8), "DT": (40, 200), "RT": (0.05, 5000)}
    for c, (lo, hi) in limits.items():
        if c in df:
            v = df[c].to_numpy(float)
            v = np.where((v < lo) | (v > hi), np.nan, v)
            ok = np.isfinite(v)
            if ok.sum() > 20:
                v[ok] = despike(v[ok])
            df[c] = v
    bad = np.zeros(len(df), bool)
    if "CALI" in df:
        bs = df["BS"] if "BS" in df else pd.Series(np.nanmedian(df["CALI"]), index=df.index)
        bad = ((df["CALI"] - bs) > badhole_in).to_numpy()
    df["BADHOLE"] = bad
    return df


# --------------------------------------------------------------- well paths
def minimum_curvature(md, inc, azi):
    """Minimum-curvature survey -> (north, east, tvd) offsets from the first station."""
    md, inc, azi = (np.asarray(a, float) for a in (md, inc, azi))
    I, A = np.radians(inc), np.radians(azi)
    dmd = np.diff(md)
    i1, i2, a1, a2 = I[:-1], I[1:], A[:-1], A[1:]
    cos_dl = np.cos(i2 - i1) - np.sin(i1) * np.sin(i2) * (1 - np.cos(a2 - a1))
    dl = np.arccos(np.clip(cos_dl, -1, 1))
    rf = np.where(dl > 1e-9, 2 / np.where(dl > 1e-9, dl, 1) * np.tan(dl / 2), 1.0)
    dn = dmd / 2 * (np.sin(i1) * np.cos(a1) + np.sin(i2) * np.cos(a2)) * rf
    de = dmd / 2 * (np.sin(i1) * np.sin(a1) + np.sin(i2) * np.sin(a2)) * rf
    dv = dmd / 2 * (np.cos(i1) + np.cos(i2)) * rf
    z = np.zeros(1)
    return np.r_[z, np.cumsum(dn)], np.r_[z, np.cumsum(de)], md[0] + np.r_[z, np.cumsum(dv)]


def add_well_path(df: pd.DataFrame, survey: pd.DataFrame, x0: float, y0: float, kb: float = 0.0) -> pd.DataFrame:
    """Add TVDSS, X, Y to every log sample. kb = elevation of the depth datum above sea level."""
    s = survey.sort_values("md")
    md, inc, azi = s["md"].to_numpy(), s["inc"].to_numpy(), s["azi"].to_numpy()
    if md[0] > 0:  # assume vertical from the datum to the first station
        md, inc, azi = np.r_[0.0, md], np.r_[0.0, inc], np.r_[azi[0], azi]
    n, e, tvd = minimum_curvature(md, inc, azi)
    df = df.copy()
    df["TVDSS"] = np.interp(df["MD"], md, tvd) - kb
    df["X"] = x0 + np.interp(df["MD"], md, e)
    df["Y"] = y0 + np.interp(df["MD"], md, n)
    return df


def zone_flag(df: pd.DataFrame, tops: pd.DataFrame, well: str, top: str, base: str) -> np.ndarray:
    t = tops[tops["well"] == well].set_index("top")["md"]
    if top not in t or base not in t:
        return np.zeros(len(df), bool)
    return ((df["MD"] >= t[top]) & (df["MD"] < t[base])).to_numpy()


# ------------------------------------------------------------- petrophysics
def vshale_gr(gr, gr_clean, gr_shale, method: str = "linear"):
    igr = np.clip((np.asarray(gr, float) - gr_clean) / (gr_shale - gr_clean), 0, 1)
    if method == "larionov_old":
        return 0.33 * (2 ** (2 * igr) - 1)
    if method == "larionov_tertiary":
        return 0.083 * (2 ** (3.7 * igr) - 1)
    return igr


def density_porosity(rhob, rho_ma: float = 2.65, rho_fl: float = 1.0):
    return (rho_ma - np.asarray(rhob, float)) / (rho_ma - rho_fl)


def archie_sw(rt, phie, rw: float, a: float = 1.0, m: float = 2.0, n: float = 2.0):
    phie = np.clip(np.asarray(phie, float), 1e-3, None)
    return np.clip((a * rw / (phie ** m * np.asarray(rt, float))) ** (1 / n), 0, 1)


def compute_petrophysics(df: pd.DataFrame, p: dict) -> tuple[pd.DataFrame, dict]:
    """Add VSH, PHID, PHIE, SW. Returns the frame and the parameters actually used."""
    df = df.copy()
    gr = df["GR"].to_numpy(float)
    gr_clean = p.get("gr_clean") or np.nanpercentile(gr, p.get("gr_clean_pct", 5))
    gr_shale = p.get("gr_shale") or np.nanpercentile(gr, p.get("gr_shale_pct", 95))
    df["VSH"] = vshale_gr(gr, gr_clean, gr_shale, p.get("vsh_method", "linear"))
    df["PHID"] = density_porosity(df["RHOB"], p.get("rho_ma", 2.65), p.get("rho_fl", 1.0))
    phid_sh = p.get("phid_shale", "auto")
    if phid_sh == "auto":
        sh = (df["VSH"] > 0.8) & np.isfinite(df["PHID"]) & ~df.get("BADHOLE", False)
        phid_sh = float(np.nanmedian(df.loc[sh, "PHID"])) if sh.sum() > 20 else 0.10
    phie = df["PHID"] - df["VSH"] * phid_sh
    phie = np.where(df.get("BADHOLE", False), np.nan, phie)  # density unreliable in washouts
    df["PHIE"] = np.clip(phie, 0, 0.40)
    archie = (p.get("rw", 0.07), p.get("a", 1), p.get("m", 2), p.get("n", 2))
    if "RT" in df:
        df["SW"] = archie_sw(df["RT"], df["PHIE"], *archie)
        rho_hc = p.get("rho_hc")
        if rho_hc:
            # Hydrocarbon correction: light oil/gas lowers the fluid density the tool sees, so
            # PHID reads too high. Iterate Sw -> fluid density -> porosity a few times.
            # The density tool reads the flushed zone: Sxo ~ Sw ** sxo_exponent (0.2 is a
            # common rule of thumb; 1.0 = no invasion, which is how the synthetic data is built).
            rho_w, k = p.get("rho_fl", 1.0), p.get("sxo_exponent", 0.2)
            rho_ma = p.get("rho_ma", 2.65)
            for _ in range(5):
                sxo = df["SW"].to_numpy() ** k
                rho_f = sxo * rho_w + (1 - sxo) * rho_hc
                phid = (rho_ma - df["RHOB"].to_numpy()) / (rho_ma - rho_f)
                ph = np.where(df.get("BADHOLE", False), np.nan, phid - df["VSH"].to_numpy() * phid_sh)
                df["PHIE"] = np.clip(ph, 0, 0.40)
                df["SW"] = archie_sw(df["RT"], df["PHIE"], *archie)
    used = {"gr_clean": float(gr_clean), "gr_shale": float(gr_shale), "phid_shale": float(phid_sh)}
    return df, used
