"""Feature engineering: geology becomes features (workflow step 4).

PATHWAY    dist_fault, fault_density, dist_intersection, intersection_density
TRAP       host_* (one-hot), host_membership, dist_contact
ALTERATION rtp, mag_residual, tilt, k, th, k_th_ratio, k_residual
LEAKAGE    au_z, as_z, sb_z, pathfinder_pc1, geochem_coverage
"""
from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.warp import reproject
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
from sklearn.decomposition import PCA

from .grid import Grid

FEATURE_GROUPS = {
    "pathway": ["dist_fault", "fault_density", "dist_intersection", "intersection_density"],
    "trap": ["host_membership", "dist_contact"],
    "alteration": ["rtp", "mag_residual", "tilt", "k", "th", "k_th_ratio", "k_residual"],
    "leakage": ["au_z", "as_z", "sb_z", "pathfinder_pc1", "geochem_coverage"],
}


# ---------------------------------------------------------------- rasters
def raster_to_grid(path, grid: Grid) -> np.ndarray:
    """Resample any GeoTIFF (any CRS / resolution) onto the model grid by cell averaging."""
    dst = np.full(grid.shape, np.nan, dtype="float64")
    with rasterio.open(path) as src:
        reproject(source=rasterio.band(src, 1), destination=dst, src_transform=src.transform,
                  src_crs=src.crs, src_nodata=src.nodata, dst_transform=grid.transform,
                  dst_crs=grid.crs, dst_nodata=np.nan, resampling=Resampling.average)
    return dst


def _fill(a: np.ndarray) -> np.ndarray:
    """Fill NaNs with the nearest valid value (needed before FFT / smoothing)."""
    mask = np.isnan(a)
    if not mask.any():
        return a
    idx = distance_transform_edt(mask, return_distances=False, return_indices=True)
    return a[tuple(idx)]


def tilt_derivative(field: np.ndarray, cell: float, upward_m: float = 200.0) -> np.ndarray:
    """Tilt angle (degrees) = arctan(VDR / THDR).

    Derivatives amplify short-wavelength noise, so the field is first upward-continued by `upward_m`
    (multiply the spectrum by exp(-|k| h)); the vertical derivative is |k| times the spectrum.
    """
    f = _fill(field)
    ny, nx = f.shape
    kx = 2 * np.pi * np.fft.fftfreq(nx, d=cell)
    ky = 2 * np.pi * np.fft.fftfreq(ny, d=cell)
    K = np.sqrt(kx[None, :] ** 2 + ky[:, None] ** 2)
    F = np.fft.fft2(f - f.mean()) * np.exp(-K * upward_m)
    f = np.real(np.fft.ifft2(F)) + f.mean()
    vdr = np.real(np.fft.ifft2(F * K))
    gy, gx = np.gradient(f, cell)
    thdr = np.hypot(gx, gy)
    tilt = np.degrees(np.arctan2(vdr, thdr + 1e-12))
    tilt[np.isnan(field)] = np.nan
    return tilt


# ---------------------------------------------------------------- structures
def densify(lines: gpd.GeoSeries, step: float = 25.0) -> np.ndarray:
    pts = []
    for g in lines:
        n = max(int(g.length / step), 1)
        for d in np.linspace(0, g.length, n + 1):
            p = g.interpolate(d)
            pts.append((p.x, p.y))
    return np.array(pts)


def fault_intersections(faults: gpd.GeoDataFrame) -> np.ndarray:
    """Points where faults cross. An STR-tree finds candidate pairs, so thousands of real faults stay fast."""
    from shapely.strtree import STRtree
    pts = []
    geoms = list(faults.geometry)
    tree = STRtree(geoms)
    for i, g in enumerate(geoms):
        for j in tree.query(g):
            if j <= i:
                continue
            p = g.intersection(geoms[j])
            if p.is_empty:
                continue
            for q in getattr(p, "geoms", [p]):
                if q.geom_type == "Point":
                    pts.append((q.x, q.y))
    return np.array(pts) if pts else np.empty((0, 2))


def _density(points: np.ndarray, grid: Grid, sigma_m: float, weight: float = 1.0) -> np.ndarray:
    counts = np.zeros(grid.ny * grid.nx)
    idx = grid.cell_index(points[:, 0], points[:, 1]) if len(points) else np.array([], int)
    np.add.at(counts, idx[idx >= 0], weight)
    return gaussian_filter(counts.reshape(grid.shape), sigma_m / grid.cell)


# ---------------------------------------------------------------- geochemistry
def robust_z(v: np.ndarray) -> np.ndarray:
    med = np.nanmedian(v)
    mad = np.nanmedian(np.abs(v - med)) * 1.4826
    return (v - med) / (mad if mad > 0 else np.nanstd(v))


def idw(xy_s, v, xy_t, k=16, power=2.0, max_dist=600.0, min_dist=125.0):  # noqa: E501
    """Inverse-distance weighting. Cells farther than max_dist from any sample -> NaN (no coverage).
    min_dist (half a cell) stops a single sample that sits on a cell centre from dominating it."""
    tree = cKDTree(xy_s)
    d, i = tree.query(xy_t, k=k, distance_upper_bound=max_dist)
    valid = np.isfinite(d)
    w = np.where(valid, 1.0 / np.maximum(d, min_dist) ** power, 0.0)
    vals = np.where(valid, v[np.minimum(i, len(v) - 1)], 0.0)
    wsum = w.sum(1)
    out = np.where(wsum > 0, (w * vals).sum(1) / np.where(wsum > 0, wsum, 1), np.nan)
    return out


# ---------------------------------------------------------------- main
def build_features(grid: Grid, cfg: dict, layers: dict) -> tuple[pd.DataFrame, dict]:
    """layers: dict with keys rtp/k/th (paths), geology/faults (GeoDataFrames), soils (clean DataFrame)."""
    X, Y = grid.centres()
    feats = pd.DataFrame({"x": X, "y": Y})
    extra = {}

    # ---- alteration: magnetics
    rtp = raster_to_grid(layers["rtp"], grid)
    feats["rtp"] = rtp.ravel()
    regional = gaussian_filter(_fill(rtp), 2000 / grid.cell)
    feats["mag_residual"] = (rtp - regional).ravel()
    feats["tilt"] = tilt_derivative(rtp, grid.cell).ravel()

    # ---- alteration: radiometrics
    k = raster_to_grid(layers["k"], grid)
    th = raster_to_grid(layers["th"], grid)
    feats["k"], feats["th"] = k.ravel(), th.ravel()
    feats["k_th_ratio"] = (k / np.clip(th, 0.1, None)).ravel()

    # ---- trap: lithology
    geology = layers["geology"].to_crs(grid.crs)
    units = sorted(geology["unit"].unique())
    code = {u: i + 1 for i, u in enumerate(units)}
    lith = rasterize(((g, code[u]) for g, u in zip(geology.geometry, geology["unit"])),
                     out_shape=grid.shape, transform=grid.transform, fill=0, dtype="int32")
    inv = {v: u for u, v in code.items()}
    unit_flat = np.array([inv.get(v, "unknown") for v in lith.ravel()])
    feats["unit"] = unit_flat
    for u in units:
        feats[f"host_{u}"] = (unit_flat == u).astype(int)
    feats["host_membership"] = pd.Series(unit_flat).map(cfg.get("host_membership", {})).fillna(0.0).to_numpy()
    edge = np.zeros(grid.shape, bool)
    edge[:, 1:] |= lith[:, 1:] != lith[:, :-1]
    edge[1:, :] |= lith[1:, :] != lith[:-1, :]
    feats["dist_contact"] = (distance_transform_edt(~edge) * grid.cell).ravel()
    # K residual: potassium above the typical value for that rock unit (removes lithology effect)
    kr = feats.groupby("unit")["k"].transform("median")
    feats["k_residual"] = feats["k"] - kr

    # ---- pathway: faults
    faults = layers["faults"].to_crs(grid.crs)
    fpts = densify(faults.geometry, 25.0)
    tree = cKDTree(fpts)
    feats["dist_fault"], nearest = tree.query(np.c_[X, Y])
    feats["fault_density"] = (_density(fpts, grid, 1000, weight=0.025) /
                              (grid.cell / 1000) ** 2).ravel()  # km of fault per km2 (smoothed)
    ipts = fault_intersections(faults)
    if len(ipts):
        feats["dist_intersection"] = cKDTree(ipts).query(np.c_[X, Y])[0]
        feats["intersection_density"] = _density(ipts, grid, 1500).ravel()
    else:
        feats["dist_intersection"] = 1e5
        feats["intersection_density"] = 0.0
    # record which fault is nearest to each cell (used later for target orientation)
    seg_owner = np.concatenate([np.full(max(int(g.length / 25.0), 1) + 1, i)
                                for i, g in enumerate(faults.geometry)])
    feats["nearest_fault_id"] = seg_owner[nearest]
    extra["faults"] = faults
    extra["intersections"] = ipts

    # ---- leakage: soil geochemistry (elements configurable; default = synthetic demo's Au, As, Sb)
    gc = cfg.get("geochem", {})
    elements = gc.get("elements", ["au", "as", "sb"])
    max_d = gc.get("idw_max_dist", 600.0)
    k_n = gc.get("idw_k", 16)
    min_d = gc.get("idw_min_dist", grid.cell / 2)
    soils = layers["soils"]
    xy_s = soils[["x", "y"]].to_numpy()
    logs = {}
    for el in elements:
        col = f"{el.capitalize()}_ppm"
        logs[el] = np.log10(soils[col].to_numpy(float))
        ok = np.isfinite(logs[el])  # each element is interpolated only from samples where it was measured
        z = robust_z(logs[el][ok])
        feats[f"{el}_z"] = idw(xy_s[ok], z, np.c_[X, Y], k=k_n, max_dist=max_d, min_dist=min_d)
    # pathfinder association: first principal component of the log-transformed elements (complete samples)
    L = np.column_stack([logs[e] for e in elements])
    full = np.isfinite(L).all(1)
    Ls = (L[full] - L[full].mean(0)) / L[full].std(0)
    pca = PCA(n_components=len(elements)).fit(Ls)
    pc1 = Ls @ pca.components_[0]
    if pca.components_[0].sum() < 0:
        pc1 = -pc1
    feats["pathfinder_pc1"] = idw(xy_s[full], pc1, np.c_[X, Y], k=k_n, max_dist=max_d, min_dist=min_d)
    extra["pca_loadings"] = dict(zip([e.capitalize() for e in elements], np.abs(pca.components_[0]).round(3)))
    extra["pca_explained"] = pca.explained_variance_ratio_.round(3).tolist()
    cov = cKDTree(xy_s).query(np.c_[X, Y])[0]
    feats["geochem_coverage"] = (cov <= max_d).astype(int)
    for c in [f"{e}_z" for e in elements] + ["pathfinder_pc1"]:
        feats[c] = feats[c].fillna(0.0)  # no sample -> background value; coverage flag tells the model

    feats["valid"] = np.isfinite(feats[["rtp", "k", "th"]]).all(1).astype(int)
    return feats, extra


def model_columns(feats: pd.DataFrame) -> list[str]:
    cols = [c for g in FEATURE_GROUPS.values() for c in g if c in feats.columns]
    cols += [c for c in feats.columns if c.endswith("_z") and c not in cols]
    cols += [c for c in feats.columns if c.startswith("host_") and c != "host_membership"]
    return cols
