"""Turn the raw USGS downloads into the pipeline's standard data room for a REAL study area:
the Comstock–Pyramid district, western Nevada (Walker Lane) — low-sulphidation epithermal gold, the same deposit
style as Nicaragua.

Run:  python scripts/prepare_nevada.py  [raw_download_dir]  [output_dir]

Sources (all public, USGS):
  * Geology + faults ...... USGS State Geologic Map Compilation, Nevada (mrdata.usgs.gov/geology/state, NV.zip)
  * Mineral deposits ...... USGS Mineral Resources Data System (mrdata.usgs.gov/mrds, mrds-csv.zip)
  * Geochemistry .......... USGS National Geochemical Survey (mrdata.usgs.gov/geochem, ngs.zip)
  * Radiometrics K, Th .... USGS NURE-based radiometric grids of North America (mrdata.usgs.gov/radiometric)
  * Aeromagnetics ......... USGS Data Series 234, Nevada merged magnetic grid magnv.grd (pubs.usgs.gov/ds/2006/234)
"""
import sys
from pathlib import Path

import geopandas as gpd
import harmonica as hm
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt
from shapely.geometry import box

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/nevada_download")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "datasets/nevada")
OUT.mkdir(parents=True, exist_ok=True)
EX = RAW / "ex"

# study area in UTM zone 11N (EPSG:32611), 100 x 100 km, plus a margin for filters and interpolation
X0, Y0, X1, Y1 = 255000, 4330000, 355000, 4430000
MARGIN = 10000
aoi_utm = box(X0 - MARGIN, Y0 - MARGIN, X1 + MARGIN, Y1 + MARGIN)
aoi_ll = gpd.GeoSeries([aoi_utm], crs=32611).to_crs(4326)
BB = tuple(aoi_ll.total_bounds)
report = {}


def log(k, v):
    report[k] = v
    print(f"{k}: {v}")


# ------------------------------------------------------------------ 1. magnetics: total field -> RTP
mag = hm.load_oasis_montaj_grid(RAW / "magnv.grd")          # Lambert conformal conic, 500 m cells, nT
LCC = "+proj=lcc +lat_1=33 +lat_2=45 +lat_0=35 +lon_0=-117 +x_0=0 +y_0=0 +datum=NAD27 +units=m +no_defs"
nanmask = np.isnan(mag.values)
idx = distance_transform_edt(nanmask, return_distances=False, return_indices=True)
filled = mag.copy(data=mag.values[tuple(idx)])              # fill gaps before the Fourier transform
# Earth's field near Reno: inclination ~63.5 deg, declination ~14 deg E (IGRF, survey era)
rtp = hm.reduction_to_pole(filled, inclination=63.5, declination=14.0)
rtp = rtp.where(~nanmask)
# subset to the study area (in LCC metres) and write a north-up GeoTIFF
t_lcc = Transformer.from_crs(32611, LCC, always_xy=True)
cx, cy = t_lcc.transform([X0 - MARGIN, X1 + MARGIN, X0 - MARGIN, X1 + MARGIN], [Y0 - MARGIN, Y0 - MARGIN, Y1 + MARGIN, Y1 + MARGIN])
sub = rtp.sel(easting=slice(min(cx), max(cx)), northing=slice(min(cy), max(cy)))
arr = sub.values[::-1, :].astype("float32")
dx = float(sub.easting[1] - sub.easting[0])
tr = from_origin(float(sub.easting[0]) - dx / 2, float(sub.northing[-1]) + dx / 2, dx, dx)
with rasterio.open(OUT / "rtp_nT.tif", "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1,
                   dtype="float32", crs=LCC, transform=tr, nodata=np.nan, compress="deflate") as d:
    d.write(arr, 1)
log("magnetics", f"RTP grid {arr.shape}, {np.isfinite(arr).mean():.0%} covered, range {np.nanmin(arr):.0f}..{np.nanmax(arr):.0f} nT")

# ------------------------------------------------------------------ 2. radiometrics K and Th
# USGS grids of North America: 2 km cells, DNAG transverse Mercator on a sphere. Smoothly (bilinear) resampled to a
# 500 m UTM grid here, so the 2 km cells do not show as blocks on the 500 m model grid.
from rasterio.warp import Resampling, reproject  # noqa: E402
DNAG = "+proj=tmerc +lat_0=0 +lon_0=-100 +k=0.926 +x_0=0 +y_0=0 +R=6370997 +units=m +no_defs"
res = 500
gx0, gy1 = X0 - MARGIN, Y1 + MARGIN
gw, gh = int((X1 - X0 + 2 * MARGIN) / res), int((Y1 - Y0 + 2 * MARGIN) / res)
gtr = from_origin(gx0, gy1, res, res)
for name, src in [("k_pct.tif", "ex/rad/NAMrad_K.flt"), ("th_ppm.tif", "ex/rad/NAMrad_Th.flt")]:
    with rasterio.open(RAW / src) as s:
        a = s.read(1).astype("float32")
        a[(a == s.nodata) | (a < 0)] = np.nan
        dst = np.full((gh, gw), np.nan, dtype="float32")
        reproject(a, dst, src_transform=s.transform, src_crs=DNAG, src_nodata=np.nan, dst_transform=gtr,
                  dst_crs="EPSG:32611", dst_nodata=np.nan, resampling=Resampling.bilinear)
    with rasterio.open(OUT / name, "w", driver="GTiff", height=gh, width=gw, count=1, dtype="float32",
                       crs="EPSG:32611", transform=gtr, nodata=np.nan, compress="deflate") as d:
        d.write(dst, 1)
    log(name, f"{dst.shape}, {np.isfinite(dst).mean():.0%} covered, range {np.nanmin(dst):.2f}..{np.nanmax(dst):.2f}, "
              f"median {np.nanmedian(dst):.2f}")

# ------------------------------------------------------------------ 3. geology -> rock classes
geo = gpd.read_file(EX / "geol/NV_geol_poly.shp", bbox=BB)
units = pd.read_csv(EX / "geol/NV_units.csv")
geo = geo.merge(units[["unit_link", "rocktype1", "unit_age", "unit_name"]], left_on="UNIT_LINK", right_on="unit_link", how="left")


def rock_class(row):
    """Detailed rock type where the units table has it; otherwise the polygon's own generalised class."""
    r = str(row["rocktype1"]).lower() if pd.notna(row["rocktype1"]) else ""
    if any(k in r for k in ("andesite", "dacite", "latite")):
        return "andesite"
    if any(k in r for k in ("rhyolite", "tuff", "trachyte")):
        return "rhyolite_tuff"
    if "basalt" in r:
        return "basalt"            # here mostly the 'Andesite and basalt flows' unit
    if any(k in r for k in ("granit", "diorite", "gabbro", "monzonite", "tonalite")):
        return "intrusive"
    if any(k in r for k in ("alluvium", "gravel", "playa", "lake")):
        return "alluvium"
    if "water" in r:
        return "water"
    if "sandstone" in r:
        return "sedimentary"
    gen = str(row["GENERALIZE"]).lower()
    if "unconsolidated" in gen:
        return "alluvium"
    if "water" in gen:
        return "water"
    if "metamorphic" in gen:
        return "metavolcanic"
    if "igneous, volcanic" in gen:
        return "volcanic_undiff"
    if "intrusive" in gen:
        return "intrusive"
    if "sedimentary" in gen and "igneous" not in gen:
        return "sedimentary"
    return "mixed_igneous_sedimentary"


geo["unit"] = geo.apply(rock_class, axis=1)
geo = geo.to_crs(32611).clip(aoi_utm)
geo = geo[["unit", "geometry"]].dissolve(by="unit", as_index=False)
geo.to_file(OUT / "geology.gpkg", driver="GPKG")
log("geology", geo.assign(km2=geo.area / 1e6)[["unit", "km2"]].round(0).to_dict("records"))

# ------------------------------------------------------------------ 4. faults with strike
st = gpd.read_file(EX / "geol/NV_structure.shp", bbox=BB)
st = st[st["DESCRIPT"].str.contains("fault", case=False, na=False)].to_crs(32611).clip(aoi_utm)
st = st.explode(index_parts=False)
st = st[st.geometry.geom_type == "LineString"]


def strike(g):
    (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]
    return float(np.degrees(np.arctan2(x1 - x0, y1 - y0)) % 180)


faults = gpd.GeoDataFrame({"strike": st.geometry.map(strike), "dip": 70.0,  # dips are not in the state map: 70 deg assumed
                           "kind": st["DESCRIPT"].str.extract(r"(certain|approximate|concealed)")[0].fillna("other").to_numpy()},
                          geometry=st.geometry.simplify(25).to_numpy(), crs=32611)
faults = faults[faults.length > 100].reset_index(drop=True)
faults.to_file(OUT / "faults.gpkg", driver="GPKG")
log("faults", f"{len(faults)} fault segments; kinds {faults['kind'].value_counts().to_dict()}")

# ------------------------------------------------------------------ 5. MRDS gold sites: labels and independent test set
m = pd.read_csv(EX / "mrds/mrds.csv", low_memory=False)
m = m[m["commod1"].str.contains("Gold", na=False)]
txt = (m["model"].fillna("") + " " + m["dep_type"].fillna("")).str.lower()
m = m[~txt.str.contains("placer")]                       # lode gold only (placers are transported gold)
pts = gpd.GeoDataFrame(m, geometry=gpd.points_from_xy(m.longitude, m.latitude), crs=4326).to_crs(32611)
pts = pts[pts.within(box(X0, Y0, X1, Y1))]
keep = ["site_name", "dev_stat", "model", "dep_type", "geometry"]
prod = pts[pts["dev_stat"].isin(["Producer", "Past Producer"])][keep]
occ = pts[pts["dev_stat"].isin(["Prospect", "Occurrence"])][keep]
prod.to_file(OUT / "workings.gpkg", driver="GPKG")
occ.to_file(OUT / "occurrences.gpkg", driver="GPKG")
log("labels", f"{len(prod)} past-producing / producing lode-gold mines (positive labels); "
              f"{len(occ)} prospects + occurrences kept for an independent test")
log("label_models", prod["model"].fillna("not classified").value_counts().head(5).to_dict())

# ------------------------------------------------------------------ 6. geochemistry (NGS): As and Hg, censored values
n = gpd.read_file(EX / "ngs/ngs.shp")                     # NAD27 geographic (EPSG:4267)
n = n[n.within(box(*gpd.GeoSeries([aoi_utm], crs=32611).to_crs(4267).total_bounds))]


def censored(v):
    if pd.isna(v):
        return np.nan
    return f"<{abs(v):g}" if v < 0 else float(v)        # NGS stores 'below detection' as a negative limit


as_best = n["AS_AA"].where(n["AS_AA"].notna(), n["AS_ICP40"])   # sensitive AA method first, else ICP
soils = pd.DataFrame({"sample_id": n["LABNO"].astype(str), "campaign": n["CATEGORY"].astype(str),
                      "x": n.geometry.x.round(6), "y": n.geometry.y.round(6), "crs_epsg": "4267",
                      "As": as_best.map(censored), "Hg": n["HG_AA"].map(censored)})
soils.to_csv(OUT / "soils.csv", index=False)
log("geochemistry", f"{len(soils)} samples; As measured {soils['As'].notna().sum()}, Hg measured {soils['Hg'].notna().sum()}")

import json  # noqa: E402
json.dump(report, open(OUT / "prepare_report.json", "w"), indent=1, default=str)
print("done ->", OUT)
