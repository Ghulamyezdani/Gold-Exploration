"""Turn the prospectivity map into ranked, drill-ready targets (workflow step 8).

Every target gets: location, depth window, orientation (hole azimuth/dip), supporting evidence,
confidence, and red flags. Slide 2: "Drill-ready targets: Location, Depth, Orientation, Supporting evidence".
"""
from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.features import shapes
from scipy import ndimage
from shapely.geometry import shape

from .library.analogues import DEPTH_WINDOW_M, nearest_analogues

FEATURE_LABELS = {
    "dist_fault": "close to a fault", "dist_intersection": "close to a fault intersection",
    "fault_density": "high fault density", "intersection_density": "many fault intersections",
    "host_membership": "favourable host rock", "dist_contact": "near a lithological contact",
    "rtp": "magnetic field level", "mag_residual": "magnetic low (magnetite destruction)",
    "tilt": "tilt-derivative low", "k": "potassium high", "th": "thorium level",
    "k_th_ratio": "high K/Th (sericite/adularia alteration)", "k_residual": "K above host-rock norm",
    "au_z": "soil Au anomaly", "as_z": "soil As anomaly", "sb_z": "soil Sb anomaly", "hg_z": "soil Hg anomaly",
    "pathfinder_pc1": "combined pathfinder anomaly (PCA factor)", "geochem_coverage": "soil sampling coverage",
}


def _label(f):
    return FEATURE_LABELS.get(f, f.replace("host_", "host: "))


def _split_large(lab, n, prosp, grid, tc):
    """Very large patches are not drill targets: inside any patch bigger than max_area_km2 keep only its best
    cells (raising the threshold step by step), which splits it into several compact targets."""
    max_cells = int(tc.get("max_area_km2", 1e9) * 1e6 / grid.cell ** 2)
    out, nxt = lab.copy(), n + 1
    for t in range(1, n + 1):
        cells = np.flatnonzero(lab == t)
        if len(cells) <= max_cells:
            continue
        out[cells] = 0
        q = 0.0
        while True:
            q = min(q + 0.1, 0.9)
            keep = cells[prosp[cells] >= np.quantile(prosp[cells], q)]
            m = np.zeros(lab.size, bool); m[keep] = True
            sub, k = ndimage.label(m.reshape(grid.shape), structure=np.ones((3, 3)))
            sub = sub.ravel()
            if np.bincount(sub)[1:].max() <= max_cells or q >= 0.9:
                break
        for j in range(1, k + 1):
            out[sub == j] = nxt; nxt += 1
    return out, nxt - 1


def make_targets(feats, integ, comps, analog_details, shap_df, faults, workings_cells, grid, cfg):
    tc = cfg["targets"]
    valid = feats["valid"].to_numpy() == 1
    prosp = integ["prospectivity"].to_numpy()
    thr = np.nanquantile(prosp[valid], 1 - tc["top_area_fraction"])
    mask = (prosp >= thr) & valid
    lab, n = ndimage.label(mask.reshape(grid.shape), structure=np.ones((3, 3)))
    lab = lab.ravel()
    lab, n = _split_large(lab, n, prosp, grid, tc)
    sizes = np.bincount(lab)
    keep = [i for i in range(1, n + 1) if sizes[i] >= tc["min_cells"]]
    dtype = cfg["deposit_type"]
    sim_cols = [c for c in analog_details.columns if c.startswith("sim_")]

    rows, polys = [], []
    for t in keep:
        cells = np.flatnonzero(lab == t)
        peak = cells[np.nanargmax(prosp[cells])]
        sub = feats.iloc[cells]
        # orientation from the dominant nearest structure
        fid = int(sub["nearest_fault_id"].mode().iloc[0])
        strike = float(faults["strike"].iloc[fid]); dip = float(faults["dip"].iloc[fid])
        dip_dir = (strike + 90) % 360                       # right-hand-rule convention
        drill_az = (dip_dir + 180) % 360                    # drill from the hanging wall, into the dip
        # depth window: deposit-type model, refined by whether gold leaks to surface
        lo, hi = DEPTH_WINDOW_M.get(dtype, (0, 500))
        leak_col = "au_z" if "au_z" in sub.columns else max(
            [c for c in sub.columns if c.endswith("_z")], key=lambda c: sub[c].mean())
        surface_signal = (sub[leak_col].mean() > 1.5) and sub["geochem_coverage"].mean() > 0.5
        depth = (lo, min(hi, 150)) if surface_signal else (max(lo, 150), min(hi, 400))
        # evidence
        top_feats = shap_df.iloc[cells].mean().sort_values(ascending=False).head(3).index.tolist()
        comp_mean = comps.iloc[cells].mean().round(2).to_dict()
        best_type = analog_details.iloc[cells][sim_cols].mean().idxmax().replace("sim_", "")
        analogues = nearest_analogues(best_type, feats["unit"].iloc[peak])
        flags = []
        bad = [c[:-2].capitalize() for c in ("as_z", "sb_z", "hg_z") if c in sub.columns and sub[c].mean() > 2]
        if bad:
            flags.append(f"elevated {'/'.join(bad)}: check refractory ore / deleterious elements")
        if sub["geochem_coverage"].mean() < 0.3:
            flags.append("no soil coverage: sample before drilling")
        conf = float(integ["confidence"].iloc[cells].mean())
        status = "brownfield (historical workings)" if np.isin(cells, workings_cells).any() else "greenfield"
        area_km2 = len(cells) * grid.cell ** 2 / 1e6
        rows.append({
            "target_id": t, "x": round(float(feats["x"].iloc[peak])), "y": round(float(feats["y"].iloc[peak])),
            "area_km2": round(area_km2, 3), "prospectivity_max": round(float(prosp[cells].max()), 3),
            "prospectivity_mean": round(float(np.nanmean(prosp[cells])), 3),
            "confidence": round(conf, 3),
            "confidence_class": "High" if conf >= 0.75 else "Medium" if conf >= 0.55 else "Low",
            "ml_rank": round(float(integ["rank_ml"].iloc[cells].mean()), 2),
            "fuzzy_rank": round(float(integ["rank_fuzzy"].iloc[cells].mean()), 2),
            "analogue_rank": round(float(integ["rank_analogue"].iloc[cells].mean()), 2),
            "status": status, "host": feats["unit"].iloc[peak],
            "structure_strike": round(strike), "structure_dip": round(dip), "dip_direction": round(dip_dir),
            "drill_azimuth": round(drill_az), "drill_dip": -55,
            "depth_window_m": f"{depth[0]}-{depth[1]}",
            "depth_basis": "surface Au leakage -> near-surface" if surface_signal else
                           "alteration without surface leakage -> blind target",
            "key_evidence": "; ".join(_label(f) for f in top_feats),
            "pathway": comp_mean["pathway"], "trap": comp_mean["trap"],
            "alteration": comp_mean["alteration"], "leakage": comp_mean["leakage"],
            "best_deposit_model": best_type, "analogues": "; ".join(analogues),
            "red_flags": "; ".join(flags) if flags else "none",
        })
        m = (lab == t).reshape(grid.shape).astype("uint8")
        geom = [shape(g) for g, v in shapes(m, mask=m.astype(bool), transform=grid.transform) if v == 1]
        polys.append(gpd.GeoSeries(geom).union_all())

    df = pd.DataFrame(rows)
    if df.empty:
        return df, gpd.GeoDataFrame(df)
    area_term = np.clip(df["area_km2"] / 1.0, 0, 1)
    df["rank_score"] = (0.5 * df["prospectivity_max"] + 0.3 * df["confidence"] + 0.2 * area_term).round(3)
    order = df["rank_score"].sort_values(ascending=False).index
    df = df.loc[order].reset_index(drop=True)
    polys = [polys[i] for i in order]
    df.insert(0, "rank", np.arange(1, len(df) + 1))
    df["explanation"] = df.apply(_explain, axis=1)
    gdf = gpd.GeoDataFrame(df, geometry=polys, crs=grid.crs)
    return df, gdf


def _explain(r) -> str:
    return (f"Target {r['rank']}: {r['confidence_class']} confidence ({r['confidence']:.2f}); "
            f"ML/fuzzy/analogue ranks {r['ml_rank']:.2f}/{r['fuzzy_rank']:.2f}/{r['analogue_rank']:.2f}. "
            f"Driven by {r['key_evidence']}. Best match {r['best_deposit_model']} "
            f"(analogues: {r['analogues']}). Drill az {r['drill_azimuth']} deg at {r['drill_dip']} deg, "
            f"to cut a {r['structure_strike']} deg-striking structure dipping {r['structure_dip']} deg; "
            f"test {r['depth_window_m']} m ({r['depth_basis']}). Red flags: {r['red_flags']}.")
