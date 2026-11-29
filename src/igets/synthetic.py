"""Generate a SYNTHETIC low-sulphidation epithermal gold district.

Why synthetic?  The company's Nicaragua data room is private, and there was no time to download
and clean public data before the interview.  The generator writes *real file formats* (GeoTIFF,
GeoPackage, CSV) with *realistic problems* (mixed units, censored values, mixed CRS, sampling bias),
so the rest of the pipeline is exactly what would run on a real data room.

Geological logic encoded (mineral-systems approach):
  * Regional NE "feeder" faults + NE/NW secondary faults  -> PATHWAY
  * Deposits form near fault intersections in andesite/tuff -> TRAP
  * Magnetite destroyed around deposits (magnetic low), K added (sericite/adularia), Th unchanged
                                                           -> ALTERATION (K/Th high, mag low)
  * Au, As, Sb leak to surface soils; strongly above outcropping deposits, weakly above blind ones
                                                           -> LEAKAGE
  * Only some outcropping deposits have historical workings -> LABELS (others are 'blind', for testing)
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.features import shapes
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter
from shapely.geometry import LineString, Point, shape

UNITS = ["intrusive", "sediments", "andesite", "tuff", "rhyolite"]
RASTER_RES = 100.0  # survey grids are finer than the 250 m model grid, as in real data


def _smooth_field(rng, shape_, sigma):
    f = gaussian_filter(rng.standard_normal(shape_), sigma)
    return (f - f.mean()) / f.std()


def generate(cfg: dict, root: Path) -> dict:
    rng = np.random.default_rng(cfg.get("seed", 42))
    xmin, ymin, xmax, ymax = cfg["bounds"]
    crs = cfg["crs"]
    out = root / cfg["paths"]["raw"]
    out.mkdir(parents=True, exist_ok=True)

    nx = int((xmax - xmin) / RASTER_RES)
    ny = int((ymax - ymin) / RASTER_RES)
    transform = from_origin(xmin, ymax, RASTER_RES, RASTER_RES)
    xs = xmin + RASTER_RES / 2 + np.arange(nx) * RASTER_RES
    ys = ymax - RASTER_RES / 2 - np.arange(ny) * RASTER_RES
    X, Y = np.meshgrid(xs, ys)

    # ---------------- geology ----------------
    f = _smooth_field(rng, (ny, nx), 25)
    q = np.quantile(f, [0.12, 0.27, 0.62, 0.85])
    litho = np.digitize(f, q)  # 0..4 -> UNITS
    litho = litho.astype(np.int32)
    geoms = [
        {"geometry": shape(g), "unit": UNITS[int(v)]}
        for g, v in shapes(litho, transform=transform)
    ]
    geology = gpd.GeoDataFrame(geoms, crs=crs).dissolve(by="unit", as_index=False)
    geology.to_file(out / cfg["layers"]["geology"], driver="GPKG")

    # ---------------- faults ----------------
    faults = []
    def add_fault(cx, cy, strike, length, kind):
        a = np.deg2rad(strike)
        dx, dy = np.sin(a) * length / 2, np.cos(a) * length / 2
        faults.append({"geometry": LineString([(cx - dx, cy - dy), (cx + dx, cy + dy)]),
                       "strike": strike % 180, "dip": float(rng.uniform(60, 85)), "kind": kind})
    for _ in range(3):  # regional NE feeder faults
        add_fault(rng.uniform(xmin + 5e3, xmax - 5e3), rng.uniform(ymin + 5e3, ymax - 5e3),
                  rng.normal(45, 6), rng.uniform(22e3, 32e3), "feeder")
    for _ in range(9):  # NE secondary
        add_fault(rng.uniform(xmin, xmax), rng.uniform(ymin, ymax), rng.normal(40, 10),
                  rng.uniform(5e3, 14e3), "secondary")
    for _ in range(9):  # NW secondary
        add_fault(rng.uniform(xmin, xmax), rng.uniform(ymin, ymax), rng.normal(135, 10),
                  rng.uniform(5e3, 14e3), "secondary")
    faults = gpd.GeoDataFrame(faults, crs=crs).clip((xmin, ymin, xmax, ymax))
    faults = faults[~faults.geometry.is_empty].reset_index(drop=True)
    faults.to_file(out / cfg["layers"]["faults"], driver="GPKG")

    # intersections
    inter = []
    geomlist = list(faults.geometry)
    for i in range(len(geomlist)):
        for j in range(i + 1, len(geomlist)):
            p = geomlist[i].intersection(geomlist[j])
            if p.geom_type == "Point":
                inter.append((p.x, p.y, i, j))

    # ---------------- true deposits ----------------
    def unit_at(x, y):
        c = int((x - xmin) / RASTER_RES); r = int((ymax - y) / RASTER_RES)
        c = min(max(c, 0), nx - 1); r = min(max(r, 0), ny - 1)
        return UNITS[litho[r, c]]

    deposits = []
    favourable = {"andesite": 0.95, "tuff": 0.85, "rhyolite": 0.35, "sediments": 0.08, "intrusive": 0.05}
    tries = 0
    while len(deposits) < 30 and tries < 5000:
        tries += 1
        if inter and rng.random() < 0.55:  # near an intersection
            x0, y0, i, _ = inter[rng.integers(len(inter))]
            x, y = x0 + rng.normal(0, 400), y0 + rng.normal(0, 400)
            fi = i
        else:  # along a fault (feeders preferred)
            w = np.where(faults["kind"] == "feeder", 3.0, 1.0)
            fi = rng.choice(len(faults), p=w / w.sum())
            p = faults.geometry[fi].interpolate(rng.random(), normalized=True)
            x, y = p.x + rng.normal(0, 250), p.y + rng.normal(0, 250)
        if not (xmin + 500 < x < xmax - 500 and ymin + 500 < y < ymax - 500):
            continue
        if rng.random() > favourable[unit_at(x, y)]:
            continue
        if any((x - d["x"]) ** 2 + (y - d["y"]) ** 2 < 1500 ** 2 for d in deposits):
            continue
        blind = rng.random() < 0.4
        deposits.append({
            "x": x, "y": y, "size": float(rng.uniform(0.6, 1.6)),
            "blind": blind,
            "depth_top_m": float(rng.uniform(150, 400) if blind else rng.uniform(0, 80)),
            "vein_strike": float(faults["strike"][fi]), "vein_dip": float(faults["dip"][fi]),
            "host": unit_at(x, y),
        })
    dep = pd.DataFrame(deposits)

    def halo(sigma, weight_col="size", blind_factor=1.0):
        g = np.zeros_like(X)
        for d in deposits:
            w = d["size"] * (blind_factor if d["blind"] else 1.0)
            g += w * np.exp(-((X - d["x"]) ** 2 + (Y - d["y"]) ** 2) / (2 * sigma ** 2))
        return g

    # ---------------- geophysics ----------------
    lith_mag = np.array([220, 30, 90, -10, -60])[litho]
    rtp = (gaussian_filter(lith_mag.astype(float), 6) + 90 * _smooth_field(rng, (ny, nx), 18)
           - 140 * halo(650) + rng.normal(0, 4, (ny, nx)))
    k_base = np.array([1.2, 1.5, 1.8, 2.4, 3.4])[litho]
    th_base = np.array([5.0, 8.0, 6.0, 9.5, 14.0])[litho]
    k = gaussian_filter(k_base, 4) + 0.25 * _smooth_field(rng, (ny, nx), 10) + 1.3 * halo(700) \
        + rng.normal(0, 0.08, (ny, nx))
    th = gaussian_filter(th_base, 4) + 1.0 * _smooth_field(rng, (ny, nx), 10) - 0.8 * halo(700) \
         + rng.normal(0, 0.3, (ny, nx))
    k, th = np.clip(k, 0.05, None), np.clip(th, 0.5, None)
    # survey footprint: magnetics missing a corner (real surveys rarely cover the whole licence)
    rtp[(X > xmax - 6e3) & (Y < ymin + 5e3)] = np.nan

    def write(arr, name, unit):
        with rasterio.open(out / name, "w", driver="GTiff", height=ny, width=nx, count=1,
                           dtype="float32", crs=crs, transform=transform, nodata=np.nan) as dst:
            dst.write(arr.astype("float32"), 1)
            dst.update_tags(units=unit)
    write(rtp, cfg["layers"]["rtp"], "nT")
    write(k, cfg["layers"]["k"], "%")
    write(th, cfg["layers"]["th"], "ppm")

    # ---------------- historical workings (labels) ----------------
    work = []
    for d in deposits:
        if not d["blind"] and rng.random() < 0.8:
            for _ in range(rng.integers(1, 4)):
                work.append({"geometry": Point(d["x"] + rng.normal(0, 150), d["y"] + rng.normal(0, 150)),
                             "type": rng.choice(["adit", "shaft", "pit"])})
    for _ in range(2):  # small artisanal pits on nothing important (label noise, as in reality)
        work.append({"geometry": Point(rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)), "type": "pit"})
    workings = gpd.GeoDataFrame(work, crs=crs)
    workings.to_file(out / cfg["layers"]["workings"], driver="GPKG")

    # ---------------- soil geochemistry (biased sampling, messy) ----------------
    rows = []
    patches = []
    wk = workings.geometry
    for i in range(7):  # most campaigns were run around known workings (sampling bias)
        p = wk.iloc[rng.integers(len(wk))]
        patches.append((p.x, p.y, rng.uniform(2.5e3, 5e3), rng.uniform(2.5e3, 5e3)))
    for i in range(3):  # a few grassroots campaigns elsewhere
        patches.append((rng.uniform(xmin + 4e3, xmax - 4e3), rng.uniform(ymin + 4e3, ymax - 4e3),
                        rng.uniform(3e3, 6e3), rng.uniform(3e3, 6e3)))
    to_ll = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    sid = 0
    for pi, (cx, cy, w, h) in enumerate(patches):
        campaign = f"C{1988 + 3 * pi}"
        for sx in np.arange(cx - w / 2, cx + w / 2, 200):
            for sy in np.arange(cy - h / 2, cy + h / 2, 100):
                if not (xmin < sx < xmax and ymin < sy < ymax):
                    continue
                sx_, sy_ = sx + rng.normal(0, 10), sy + rng.normal(0, 10)
                d2 = [((sx_ - d["x"]) ** 2 + (sy_ - d["y"]) ** 2, d) for d in deposits]
                au = rng.lognormal(np.log(3), 0.6)     # ppb
                as_ = rng.lognormal(np.log(8), 0.5)    # ppm
                sb = rng.lognormal(np.log(0.4), 0.5)   # ppm
                for r2, d in d2:
                    leak = d["size"] * (0.12 if d["blind"] else 1.0)
                    au *= 1 + 60 * leak * np.exp(-r2 / (2 * 300 ** 2))
                    as_ *= 1 + 12 * leak * np.exp(-r2 / (2 * 550 ** 2))
                    sb *= 1 + 9 * leak * np.exp(-r2 / (2 * 550 ** 2))
                rec = {"sample_id": f"S{sid:05d}", "campaign": campaign, "x": sx_, "y": sy_,
                       "crs_epsg": crs.split(":")[1], "Au": au, "Au_unit": "ppb", "As_ppm": as_, "Sb_ppm": sb}
                if campaign == "C1991":  # old campaign: Au reported in ppm and coords in lat/lon
                    lon, lat = to_ll.transform(sx_, sy_)
                    rec.update(x=round(lon, 6), y=round(lat, 6), crs_epsg="4326", Au=au / 1000, Au_unit="ppm")
                rows.append(rec); sid += 1
    soils = pd.DataFrame(rows)
    # censoring (values below detection limit reported as text, e.g. "<2")
    au_dl = np.where(soils["Au_unit"] == "ppb", 2.0, 0.002)
    soils["Au"] = [f"<{dl:g}" if v < dl else round(v, 4) for v, dl in zip(soils["Au"], au_dl)]
    soils["As_ppm"] = [f"<1" if v < 1 else round(v, 2) for v in soils["As_ppm"]]
    soils["Sb_ppm"] = [f"<0.2" if v < 0.2 else round(v, 3) for v in soils["Sb_ppm"]]
    dup = soils.sample(frac=0.01, random_state=1)  # accidental duplicate rows
    soils = pd.concat([soils, dup]).reset_index(drop=True)
    soils.to_csv(out / cfg["layers"]["soils"], index=False)

    # ---------------- drill collars (validation only) ----------------
    holes = []
    for hi in range(55):
        if rng.random() < 0.6:
            d = deposits[rng.integers(len(deposits))]
            x, y = d["x"] + rng.normal(0, 350), d["y"] + rng.normal(0, 350)
        else:
            x, y = rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)
        r = min(np.hypot(x - d_["x"], y - d_["y"]) for d_ in deposits)
        near = [d_ for d_ in deposits if np.hypot(x - d_["x"], y - d_["y"]) == r][0]
        grade = float(near["size"] * 8 * np.exp(-r / 250) + rng.lognormal(np.log(0.05), 0.6))
        holes.append({"hole_id": f"DH{hi:03d}", "x": x, "y": y, "azimuth": float(rng.uniform(0, 360)),
                      "dip": -55.0, "depth_m": float(rng.uniform(150, 450)),
                      "best_au_gpt": round(grade, 2),
                      "best_from_m": round(near["depth_top_m"] + rng.uniform(0, 60), 1)})
    pd.DataFrame(holes).to_csv(out / cfg["layers"]["collars"], index=False)

    # ---------------- ground truth (evaluation only, never used for training) ----------------
    dep.to_csv(out / "_truth_deposits.csv", index=False)
    return {"n_deposits": len(dep), "n_blind": int(dep["blind"].sum()), "n_workings": len(workings),
            "n_soils": len(soils), "n_faults": len(faults)}
