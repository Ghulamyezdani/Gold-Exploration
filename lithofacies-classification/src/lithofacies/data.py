"""Loading, validating and splitting the SEG 2016 facies dataset."""
from __future__ import annotations

import urllib.request

import pandas as pd

from . import config as C


def download(force: bool = False) -> None:
    """Download facies_vectors.csv from the SEG 2016 contest repository."""
    if C.RAW_CSV.exists() and not force:
        return
    C.RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(C.DATA_URL, C.RAW_CSV)


def load_raw() -> pd.DataFrame:
    """Read the raw CSV, fix dtypes and sort each well by depth."""
    download()
    df = pd.read_csv(C.RAW_CSV)
    df[C.WELL_COL] = df[C.WELL_COL].astype(str)
    df["Formation"] = df["Formation"].astype(str)
    df[C.TARGET] = df[C.TARGET].astype(int)
    validate(df)
    return df.sort_values([C.WELL_COL, C.DEPTH], kind="stable").reset_index(drop=True)


def validate(df: pd.DataFrame) -> None:
    """Fail fast if the file is not what the rest of the pipeline expects."""
    required = [C.TARGET, "Formation", C.WELL_COL, C.DEPTH, *C.LOGS, *C.GEO]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if not df[C.TARGET].between(1, 9).all():
        raise ValueError("Facies codes must be integers 1-9")
    if df[[c for c in required if c != "PE"]].isna().any().any():
        raise ValueError("Unexpected missing values outside the PE log")


def quality_issues(df: pd.DataFrame) -> dict:
    """Data-quality findings that are reported (not silently fixed).

    The public file has 3 pairs of rows sharing a (well, depth): they sit on
    formation boundaries and differ in Formation/NM_M, i.e. the sample was
    logged once for each zone. They are kept so the dataset stays at the
    published 4,149 rows; within a well, rows are ordered stably by depth.
    """
    dup = df[df.duplicated([C.WELL_COL, C.DEPTH], keep=False)]
    return {
        "rows": len(df),
        "wells": df[C.WELL_COL].nunique(),
        "real_wells": df.loc[df[C.WELL_COL] != C.PSEUDO_WELL, C.WELL_COL].nunique(),
        "pe_missing_rows": int(df["PE"].isna().sum()),
        "duplicate_depth_rows": len(dup),
    }


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-well sample count, depth range and PE availability."""
    g = df.groupby(C.WELL_COL)
    return pd.DataFrame({
        "samples": g.size(),
        "top_ft": g[C.DEPTH].min(),
        "base_ft": g[C.DEPTH].max(),
        "PE_missing_pct": g["PE"].apply(lambda s: round(100 * s.isna().mean(), 1)),
        "n_facies": g[C.TARGET].nunique(),
    }).sort_values("samples", ascending=False)


def split_blind(df: pd.DataFrame, blind_wells=None):
    """Hold out whole wells as a blind test set (no depth leakage)."""
    blind_wells = blind_wells or C.BLIND_WELLS
    is_blind = df[C.WELL_COL].isin(blind_wells)
    return df[~is_blind].reset_index(drop=True), df[is_blind].reset_index(drop=True)
