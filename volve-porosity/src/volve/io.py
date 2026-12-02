"""Reading and writing: LAS logs, deviation surveys, tops, check-shots, SEG-Y, horizons.

Every reader returns plain pandas / NumPy objects with *canonical* curve names
(GR, RHOB, NPHI, DT, DTS, RT, CALI, BS) and SI-ish units:

* depth in metres, DT in us/ft, RHOB in g/cm3, NPHI in v/v, RT in ohm.m.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

NULLS = (-999.25, -999.0, -9999.0, -99999.0)

# Mnemonic aliases. Extend this when a real file uses a name not listed here.
DEFAULT_ALIASES: dict[str, list[str]] = {
    "GR": ["GR", "GRC", "GR_EDTC", "SGR", "HGR", "GRD", "ECGR"],
    "RHOB": ["RHOB", "RHOZ", "DEN", "HROM", "ZDEN", "RHO"],
    "NPHI": ["NPHI", "TNPH", "NPOR", "HTNP", "NEU", "CNC", "NPHI_LS"],
    "DT": ["DT", "DTC", "DTCO", "AC", "DT24", "DTCOMP"],
    "DTS": ["DTS", "DTSM", "DT_SHEAR", "DTSH"],
    "RT": ["RT", "RDEP", "RD", "ILD", "AT90", "RLA5", "HDRS", "RLLD"],
    "CALI": ["CALI", "CAL", "HCAL", "C1", "CALX"],
    "BS": ["BS", "BIT", "BITSIZE"],
    # Equinor's own interpreted curves, if present: useful as a cross-check only.
    "PHIF_CPI": ["PHIF"],
    "VSH_CPI": ["VSH"],
    "SW_CPI": ["SW"],
    # Synthetic data only: the true porosity used to generate the logs.
    "PHI_TRUE": ["PHI_TRUE"],
}


# --------------------------------------------------------------------------- LAS
def read_las(path: str | Path, aliases: dict[str, list[str]] | None = None) -> tuple[str, pd.DataFrame]:
    """Read one LAS file -> (well name, DataFrame with MD + canonical curves)."""
    import lasio

    aliases = aliases or DEFAULT_ALIASES
    las = lasio.read(str(path))
    well = str(las.well.WELL.value).strip() or Path(path).stem
    raw = las.df()
    depth_unit = (las.curves[0].unit or "m").upper()
    md = raw.index.to_numpy(dtype=float)
    if depth_unit in ("F", "FT", "FEET"):
        md = md * 0.3048

    out = pd.DataFrame({"MD": md})
    upper = {c.upper(): c for c in raw.columns}
    units = {c.mnemonic.upper(): (c.unit or "").lower() for c in las.curves}
    for canon, names in aliases.items():
        for name in names:
            if name.upper() in upper:
                col = upper[name.upper()]
                v = raw[col].to_numpy(dtype=float)
                v = np.where(np.isin(np.round(v, 2), NULLS), np.nan, v)
                out[canon] = _standardise_units(canon, v, units.get(name.upper(), ""))
                break
    return well, out


def _standardise_units(canon: str, v: np.ndarray, unit: str) -> np.ndarray:
    med = np.nanmedian(v) if np.isfinite(v).any() else np.nan
    if canon in ("DT", "DTS") and ("us/m" in unit or "us/m" in unit.replace("µ", "u") or med > 250):
        return v * 0.3048  # us/m -> us/ft
    if canon == "RHOB" and ("kg" in unit or med > 100):
        return v / 1000.0
    if canon in ("NPHI", "PHIF_CPI", "PHI_TRUE") and ("%" in unit or "pu" in unit or med > 1.0):
        return v / 100.0
    return v


def read_las_dir(folder: str | Path, aliases=None) -> dict[str, pd.DataFrame]:
    wells = {}
    for p in sorted(Path(folder).glob("*.[lL][aA][sS]")):
        name, df = read_las(p, aliases)
        wells[name] = df
    return wells


def write_las(path: str | Path, well: str, df: pd.DataFrame, units: dict[str, str]) -> None:
    import lasio

    las = lasio.LASFile()
    las.well.WELL.value = well
    las.well.NULL.value = -999.25
    las.append_curve("DEPT", df["MD"].to_numpy(), unit="m")
    for c in df.columns:
        if c == "MD":
            continue
        las.append_curve(c, np.nan_to_num(df[c].to_numpy(), nan=-999.25), unit=units.get(c, ""))
    las.write(str(path), version=2.0)


# ----------------------------------------------------------------- tables (CSV)
def read_wellheads(path) -> pd.DataFrame:
    """CSV with columns: well, x, y  (surface location, same CRS as the seismic)."""
    return pd.read_csv(path)


def read_deviation(path) -> pd.DataFrame:
    """CSV with columns: well, md, inc, azi  (metres, degrees, grid north)."""
    return pd.read_csv(path)


def read_tops(path) -> pd.DataFrame:
    """CSV with columns: well, top, md."""
    return pd.read_csv(path)


def read_checkshots(path) -> pd.DataFrame:
    """CSV with columns: well, tvdss, twt_ms."""
    return pd.read_csv(path)


# ---------------------------------------------------------------------- SEG-Y
@dataclass
class GridTransform:
    """Affine map between map coordinates (x, y) and fractional (inline, crossline)."""

    A: np.ndarray  # 3x2: [x, y, 1] @ A -> [il, xl]
    B: np.ndarray  # 3x2: [il, xl, 1] @ B -> [x, y]

    @classmethod
    def fit(cls, il, xl, x, y) -> "GridTransform":
        il, xl, x, y = (np.asarray(a, float) for a in (il, xl, x, y))
        P = np.c_[x, y, np.ones_like(x)]
        Q = np.c_[il, xl, np.ones_like(il)]
        A, *_ = np.linalg.lstsq(P, np.c_[il, xl], rcond=None)
        B, *_ = np.linalg.lstsq(Q, np.c_[x, y], rcond=None)
        return cls(A, B)

    def to_ilxl(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        r = np.stack([x, y, np.ones_like(x)], -1) @ self.A
        return r[..., 0], r[..., 1]

    def to_xy(self, il, xl):
        il, xl = np.asarray(il, float), np.asarray(xl, float)
        r = np.stack([il, xl, np.ones_like(il)], -1) @ self.B
        return r[..., 0], r[..., 1]


@dataclass
class Cube:
    data: np.ndarray       # [n_il, n_xl, n_t] float32
    ilines: np.ndarray
    xlines: np.ndarray
    samples: np.ndarray    # ms
    transform: GridTransform

    @property
    def dt(self) -> float:
        return float(self.samples[1] - self.samples[0])

    def index_of(self, x, y, t=None):
        """Nearest (i_il, i_xl[, i_t]) array indices for map coordinates (and time)."""
        il, xl = self.transform.to_ilxl(x, y)
        dil = self.ilines[1] - self.ilines[0] if len(self.ilines) > 1 else 1
        dxl = self.xlines[1] - self.xlines[0] if len(self.xlines) > 1 else 1
        i = np.rint((il - self.ilines[0]) / dil).astype(int)
        j = np.rint((xl - self.xlines[0]) / dxl).astype(int)
        if t is None:
            return i, j
        k = np.rint((np.asarray(t, float) - self.samples[0]) / self.dt).astype(int)
        return i, j, k

    def inside(self, i, j, k=None):
        ok = (i >= 0) & (i < self.data.shape[0]) & (j >= 0) & (j < self.data.shape[1])
        if k is not None:
            ok &= (k >= 0) & (k < self.data.shape[2])
        return ok


def _coords(f):
    import segyio

    tf = segyio.TraceField
    il = f.attributes(tf.INLINE_3D)[:]
    xl = f.attributes(tf.CROSSLINE_3D)[:]
    x = f.attributes(tf.CDP_X)[:].astype(float)
    y = f.attributes(tf.CDP_Y)[:].astype(float)
    sc = f.attributes(tf.SourceGroupScalar)[:].astype(float)
    if not np.any(x):  # some files store coordinates in source X/Y instead
        x = f.attributes(tf.SourceX)[:].astype(float)
        y = f.attributes(tf.SourceY)[:].astype(float)
    factor = np.where(sc < 0, -1.0 / np.where(sc == 0, 1, sc), np.where(sc == 0, 1, sc))
    return il, xl, x * factor, y * factor


def segy_summary(path, iline=189, xline=193) -> dict:
    """Header facts you need before doing anything else with a SEG-Y file."""
    import segyio

    with segyio.open(str(path), iline=iline, xline=xline) as f:
        il, xl, x, y = _coords(f)
        s = f.samples
        return {
            "file": Path(path).name,
            "n_traces": int(f.tracecount),
            "inline_range": [int(f.ilines.min()), int(f.ilines.max()), int(np.diff(f.ilines).min() if len(f.ilines) > 1 else 1)],
            "xline_range": [int(f.xlines.min()), int(f.xlines.max()), int(np.diff(f.xlines).min() if len(f.xlines) > 1 else 1)],
            "n_samples": int(len(s)),
            "sample_interval": float(s[1] - s[0]),
            "first_sample": float(s[0]),
            "last_sample": float(s[-1]),
            "domain_guess": "time (ms)" if s[-1] < 10000 and (s[1] - s[0]) <= 8 else "depth (m) or check units",
            "x_range": [float(x.min()), float(x.max())],
            "y_range": [float(y.min()), float(y.max())],
            "sorting": "inline" if f.sorting == segyio.TraceSortingFormat.INLINE_SORTING else "crossline/other",
        }


def load_cube(path, iline=189, xline=193, il_range=None, xl_range=None, t_range=None) -> Cube:
    """Read a cropped sub-cube, one inline at a time (keeps RAM low on big files)."""
    import segyio

    with segyio.open(str(path), iline=iline, xline=xline) as f:
        ils, xls, s = np.asarray(f.ilines), np.asarray(f.xlines), np.asarray(f.samples, float)
        il_ok = np.ones(len(ils), bool) if il_range is None else (ils >= il_range[0]) & (ils <= il_range[1])
        xl_ok = np.ones(len(xls), bool) if xl_range is None else (xls >= xl_range[0]) & (xls <= xl_range[1])
        t_ok = np.ones(len(s), bool) if t_range is None else (s >= t_range[0]) & (s <= t_range[1])
        data = np.empty((il_ok.sum(), xl_ok.sum(), t_ok.sum()), np.float32)
        for n, il in enumerate(ils[il_ok]):
            data[n] = f.iline[il][xl_ok][:, t_ok]
        il_h, xl_h, x, y = _coords(f)
    return Cube(data, ils[il_ok], xls[xl_ok], s[t_ok], GridTransform.fit(il_h, xl_h, x, y))


def write_segy(path, data: np.ndarray, ilines, xlines, samples, x: np.ndarray, y: np.ndarray, scalar=-100) -> None:
    """Write an inline-sorted post-stack cube. x, y are [n_il, n_xl] trace coordinates."""
    import segyio

    spec = segyio.spec()
    spec.sorting = 2
    spec.format = 5
    spec.ilines = list(map(int, ilines))
    spec.xlines = list(map(int, xlines))
    spec.samples = list(samples)
    dt_us = int(round((samples[1] - samples[0]) * 1000))
    tf = segyio.TraceField
    mult = -scalar if scalar < 0 else 1.0 / scalar
    with segyio.create(str(path), spec) as f:
        n = 0
        for i, il in enumerate(ilines):
            for j, xl in enumerate(xlines):
                f.header[n] = {
                    tf.INLINE_3D: int(il), tf.CROSSLINE_3D: int(xl),
                    tf.CDP_X: int(round(x[i, j] * mult)), tf.CDP_Y: int(round(y[i, j] * mult)),
                    tf.SourceGroupScalar: int(scalar),
                    tf.TRACE_SAMPLE_INTERVAL: dt_us, tf.TRACE_SAMPLE_COUNT: len(samples),
                    tf.DelayRecordingTime: int(round(samples[0])),
                }
                f.trace[n] = data[i, j].astype(np.float32)
                n += 1
        f.bin.update(hdt=dt_us, hns=len(samples))


# ------------------------------------------------------------------- horizons
def read_horizon(path, cube: Cube) -> np.ndarray:
    """Grid an x, y, twt CSV (e.g. an OpendTect export) onto the cube -> [n_il, n_xl] ms."""
    from scipy.interpolate import griddata

    h = pd.read_csv(path)
    il, xl = cube.transform.to_ilxl(h["x"].to_numpy(), h["y"].to_numpy())
    I, J = np.meshgrid(cube.ilines, cube.xlines, indexing="ij")
    z = h["twt"].to_numpy(float)
    g = griddata((il, xl), z, (I, J), method="linear")
    if np.isnan(g).any():
        g2 = griddata((il, xl), z, (I, J), method="nearest")
        g = np.where(np.isnan(g), g2, g)
    return g


def save_json(obj, path) -> None:
    Path(path).write_text(json.dumps(obj, indent=2, default=float))
