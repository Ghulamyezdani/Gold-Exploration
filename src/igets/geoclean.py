"""GeoClean: standardise codes, units, detection limits and coordinates (workflow step 2)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from pyproj import Transformer

UNIT_TO_PPM = {"ppb": 1e-3, "ppm": 1.0, "g/t": 1.0, "pct": 1e4, "%": 1e4}


def parse_censored(value, half_dl: bool = True) -> tuple[float, bool]:
    """'<2' -> (1.0, True): below detection limit replaced by half the detection limit and flagged.

    Numbers pass through unchanged. Empty / non-numeric -> (nan, False).
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan, False
    if isinstance(value, (int, float, np.floating, np.integer)):
        return float(value), False
    s = str(value).strip().replace(",", ".")
    if s.startswith("<"):
        dl = float(s[1:])
        return (dl / 2 if half_dl else dl), True
    if s.startswith(">"):  # over-limit: keep the limit value, flag it
        return float(s[1:]), True
    try:
        return float(s), False
    except ValueError:
        return np.nan, False


def to_ppm(values: pd.Series, units: pd.Series) -> pd.Series:
    factor = units.str.lower().map(UNIT_TO_PPM)
    if factor.isna().any():
        bad = sorted(units[factor.isna()].unique())
        raise ValueError(f"Unknown units: {bad}")
    return values * factor


def reproject_points(df: pd.DataFrame, target_crs: str, x="x", y="y", epsg_col="crs_epsg") -> pd.DataFrame:
    """Reproject rows that were recorded in different coordinate systems into one target CRS."""
    df = df.copy()
    for epsg, idx in df.groupby(df[epsg_col].astype(str)).groups.items():
        src = f"EPSG:{epsg}"
        if src == target_crs:
            continue
        t = Transformer.from_crs(src, target_crs, always_xy=True)
        xx, yy = t.transform(df.loc[idx, x].to_numpy(float), df.loc[idx, y].to_numpy(float))
        df.loc[idx, x], df.loc[idx, y] = xx, yy
    df[epsg_col] = target_crs.split(":")[1]
    return df


def clean_soils(raw: pd.DataFrame, target_crs: str) -> tuple[pd.DataFrame, dict]:
    """Return a clean soil table (x, y, Au_ppm, As_ppm, Sb_ppm + censoring flags) and a QA report."""
    report = {"rows_in": len(raw)}
    df = raw.drop_duplicates(subset=["sample_id"]).copy()
    report["duplicates_removed"] = report["rows_in"] - len(df)

    for col in ["Au", "As_ppm", "Sb_ppm"]:
        parsed = df[col].map(parse_censored)
        df[col] = [p[0] for p in parsed]
        df[f"{col.split('_')[0]}_censored"] = [p[1] for p in parsed]
    df["Au_ppm"] = to_ppm(df["Au"], df["Au_unit"])
    df = reproject_points(df, target_crs)
    df["x"], df["y"] = df["x"].astype(float), df["y"].astype(float)

    report["censored_fraction"] = {e: float(df[f"{e}_censored"].mean()) for e in ["Au", "As", "Sb"]}
    report["unit_conversions"] = int((df["Au_unit"].str.lower() != "ppm").sum())
    report["reprojected_rows"] = int((raw.drop_duplicates("sample_id")["crs_epsg"].astype(str)
                                      != target_crs.split(":")[1]).sum())
    keep = ["sample_id", "campaign", "x", "y", "Au_ppm", "As_ppm", "Sb_ppm",
            "Au_censored", "As_censored", "Sb_censored"]
    df = df[keep].dropna(subset=["x", "y"])
    report["rows_out"] = len(df)
    return df.reset_index(drop=True), report


def clean_soils_generic(raw: pd.DataFrame, target_crs: str, elements: list[str]) -> tuple[pd.DataFrame, dict]:
    """Real-data cleaner: columns sample_id, x, y, crs_epsg and one column per element in ppm
    (e.g. 'As', 'Hg'); values may be numbers or censored strings like '<10'."""
    report = {"rows_in": len(raw)}
    df = raw.drop_duplicates(subset=["sample_id"]).copy()
    report["duplicates_removed"] = report["rows_in"] - len(df)
    keep = ["sample_id", "campaign", "x", "y"]
    cens = {}
    for el in elements:
        col = el.capitalize()
        parsed = df[col].map(parse_censored)
        df[f"{col}_ppm"] = [p[0] for p in parsed]
        df[f"{col}_censored"] = [p[1] for p in parsed]
        cens[col] = float(df[f"{col}_censored"].mean())
        keep += [f"{col}_ppm", f"{col}_censored"]
    report["reprojected_rows"] = int((df["crs_epsg"].astype(str) != target_crs.split(":")[1]).sum())
    df = reproject_points(df, target_crs)
    df["x"], df["y"] = df["x"].astype(float), df["y"].astype(float)
    report["censored_fraction"] = cens
    report["values_per_element"] = {e.capitalize(): int(df[f"{e.capitalize()}_ppm"].notna().sum()) for e in elements}
    df = df[keep].dropna(subset=["x", "y"])  # keep a sample even if one element is missing
    report["rows_out"] = len(df)
    return df.reset_index(drop=True), report
