"""End-to-end run:  python -m igets.pipeline --config config/demo.yaml

Ingest -> Clean -> Grid -> Features -> Models (ML, fuzzy, WofE, analogue) -> Validate -> Map -> Targets
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import yaml
from scipy.spatial import cKDTree

from . import plots
from .features import build_features, model_columns
from .geoclean import clean_soils, clean_soils_generic
from .grid import Grid
from .integrate import combine
from .library.analogues import analogue_model
from .models import fuzzy, ml, wofe
from .targets import make_targets
from .validate import (auc_vs_background, blind_deposit_check, captured_at, drill_check,
                       hide_and_rediscover, success_rate)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def write_raster(path, arr, grid):
    with rasterio.open(path, "w", driver="GTiff", height=grid.ny, width=grid.nx, count=1,
                       dtype="float32", crs=grid.crs, transform=grid.transform, nodata=np.nan) as dst:
        dst.write(np.asarray(arr, "float32").reshape(grid.shape), 1)


def run(config_path: str, root: str = ".", synthetic: bool = True, quick: bool = False) -> dict:
    root = Path(root)
    cfg = yaml.safe_load(open(root / config_path))
    raw = root / cfg["paths"]["raw"]
    out = root / cfg["paths"]["out"]
    (out / "figures").mkdir(parents=True, exist_ok=True)
    L = cfg["layers"]
    seed = cfg.get("seed", 42)

    # 1 INGEST (generate the synthetic data room if needed)
    if synthetic and not (raw / L["soils"]).exists():
        from .synthetic import generate
        log(f"generating synthetic data room -> {raw}")
        log(f"  {generate(cfg, root)}")
    geology = gpd.read_file(raw / L["geology"])
    faults = gpd.read_file(raw / L["faults"]).to_crs(cfg["crs"])
    workings = gpd.read_file(raw / L["workings"]).to_crs(cfg["crs"])
    collars = pd.read_csv(raw / L["collars"]) if L.get("collars") and (raw / L["collars"]).exists() else None
    occ = (gpd.read_file(raw / L["occurrences"]).to_crs(cfg["crs"])
           if L.get("occurrences") and (raw / L["occurrences"]).exists() else None)
    soils_raw = pd.read_csv(raw / L["soils"])

    # 2 CLEAN
    if "geochem" in cfg:
        soils, qa = clean_soils_generic(soils_raw, cfg["crs"], cfg["geochem"]["elements"])
    else:
        soils, qa = clean_soils(soils_raw, cfg["crs"])
    log(f"GeoClean: {qa}")

    # 3 GRID
    grid = Grid.from_config(cfg)
    log(f"grid {grid.nx} x {grid.ny} = {grid.nx * grid.ny} cells of {grid.cell} m")

    # 4 FEATURES
    feats, extra = build_features(grid, cfg, {"rtp": raw / L["rtp"], "k": raw / L["k"], "th": raw / L["th"],
                                              "geology": geology, "faults": faults, "soils": soils})
    cols = model_columns(feats)
    valid = feats["valid"].to_numpy() == 1
    log(f"{len(cols)} features; valid cells {valid.sum()}; PCA loadings {extra['pca_loadings']}")

    # labels
    wxy = np.c_[workings.geometry.x, workings.geometry.y]
    dist_pos = cKDTree(wxy).query(feats[["x", "y"]].to_numpy())[0]
    labels = (dist_pos <= cfg["labels"]["positive_radius"]).astype(int)
    workings_cells = np.unique(grid.cell_index(wxy[:, 0], wxy[:, 1]))
    neg_mask = dist_pos > cfg["labels"]["negative_min_dist"]
    blocks = grid.blocks(cfg["block_size"])
    log(f"positive cells {labels[valid].sum()}")

    # 5a ML
    Xall = feats[cols].to_numpy(float)
    Xall = np.where(np.isfinite(Xall), Xall, np.nanmedian(Xall, axis=0))
    tr = ml.training_set(feats, labels, dist_pos, cfg["labels"]["negative_min_dist"], seed)
    cv = ml.compare_models(Xall[tr], labels[tr], blocks[tr], seed)
    log("model comparison (spatial vs random CV):\n" + cv.round(3).to_string())
    tree_models = cv[cv["model"] != "logistic"]
    best = tree_models.iloc[0]["model"]
    ml_mean, ml_std, final = ml.fit_predict_bootstrap(best, Xall[tr], labels[tr], Xall,
                                                      n_boot=5 if quick else 20, seed=seed)
    ml_mean[~valid] = np.nan
    log(f"best tree model: {best}")

    # 5b knowledge-driven: fuzzy + WofE
    fz_score, comps = fuzzy.fuzzy_model(feats, cfg)
    fz_score[~valid] = np.nan
    wofe_tab = wofe.wofe_table(feats[valid], labels[valid])
    log("weights of evidence:\n" + wofe_tab.to_string())

    # 5c analogue
    an_score, an_details = analogue_model(feats, cfg)
    an_score[~valid] = np.nan

    # 6 VALIDATE
    scores = {"ml": ml_mean, "fuzzy": fz_score, "analogue": an_score}
    aucs = {"ml": float(cv.loc[cv["model"] == best, "spatial_auc"].iloc[0]),
            "fuzzy": auc_vs_background(fz_score, labels, neg_mask, valid),
            "analogue": auc_vs_background(an_score, labels, neg_mask, valid)}
    log(f"AUCs (ML = spatial CV; fuzzy/analogue = no training): {aucs}")

    # 7 MAP: integrate
    integ, weights = combine(scores, aucs, ml_std, valid)
    integ.loc[~valid, ["prospectivity", "confidence"]] = np.nan
    scores_all = {**scores, "combined": integ["prospectivity"].to_numpy()}
    curves = {k: success_rate(np.nan_to_num(v, nan=-1), labels, valid) for k, v in scores_all.items()}
    sr10 = {k: captured_at(a, c, 0.10) for k, (a, c) in curves.items()}
    log(f"weights {weights}; workings captured in top 10% area: {sr10}")

    def retrain(lab):
        tr2 = ml.training_set(feats, lab, cKDTree(feats[["x", "y"]].to_numpy()[lab == 1]).query(
            feats[["x", "y"]].to_numpy())[0], cfg["labels"]["negative_min_dist"], seed)
        m = ml.make_models(seed)[best].fit(Xall[tr2], lab[tr2])
        p = m.predict_proba(Xall)[:, 1]; p[~valid] = np.nan
        return p
    hr = hide_and_rediscover(feats, Xall, labels, wxy, grid, retrain,
                             {"fuzzy": fz_score, "analogue": an_score}, valid)
    hr_rate = hr[["ml", "fuzzy", "analogue"]].mean().to_dict()
    log(f"hide-and-rediscover ({len(hr)} districts) rate in top 10%: {hr_rate}")

    truth_path = raw / "_truth_deposits.csv"
    blind = None
    if truth_path.exists():
        truth = pd.read_csv(truth_path)
        blind = blind_deposit_check(scores_all, truth, grid, valid)
        log("blind deposits (synthetic truth, never used):\n" + blind.to_string())
    else:
        truth = None
    drill = ({k: drill_check(np.nan_to_num(v, nan=-1), valid, collars, grid) for k, v in scores_all.items()}
             if collars is not None else None)
    occ_check = None
    if occ is not None:  # independent test: known prospects/occurrences never used as labels
        oi = grid.cell_index(occ.geometry.x.to_numpy(), occ.geometry.y.to_numpy())
        oi = oi[(oi >= 0)]
        oi = oi[valid[oi]]
        occ_check = {}
        for k, v in scores_all.items():
            r = pd.Series(v[valid]).rank(pct=True)
            rank = np.full(len(v), np.nan); rank[valid] = r.to_numpy()
            occ_check[k] = {"n": int(len(oi)), "mean_pct_rank": round(float(np.nanmean(rank[oi])), 3),
                            "in_top10pct": round(float(np.nanmean(rank[oi] >= 0.9)), 3),
                            "in_top20pct": round(float(np.nanmean(rank[oi] >= 0.8)), 3)}
        log(f"independent occurrences check: {occ_check}")

    # SHAP for cells in the top 10 % (explanations for targets)
    top = np.flatnonzero(valid & (integ["prospectivity"].to_numpy() >= np.nanquantile(
        integ["prospectivity"][valid], 0.90)))
    sv = ml.shap_values(final, Xall[top])
    shap_df = pd.DataFrame(0.0, index=feats.index, columns=cols)
    shap_df.iloc[top] = sv
    shap_global = pd.Series(np.abs(sv).mean(0), index=cols)

    # 8 TARGETS
    tdf, tgdf = make_targets(feats, integ, comps, an_details, shap_df, faults, workings_cells, grid, cfg)
    log(f"{len(tdf)} targets; top 5:\n" + tdf.head(5)[["rank", "x", "y", "area_km2", "prospectivity_max",
                                                       "confidence_class", "status", "drill_azimuth",
                                                       "depth_window_m"]].to_string())

    # ---------------- outputs ----------------
    for name, arr in {"ml_probability": ml_mean, "ml_uncertainty": ml_std, "fuzzy_score": fz_score,
                      "analogue_score": an_score, "prospectivity": integ["prospectivity"],
                      "confidence": integ["confidence"]}.items():
        write_raster(out / f"{name}.tif", arr, grid)
    tdf.to_csv(out / "targets.csv", index=False)
    if len(tgdf):
        tgdf.to_file(out / "targets.gpkg", driver="GPKG")
    cells = pd.concat([feats, integ, comps.add_prefix("fz_")], axis=1)
    cells["label"] = labels
    cells.to_csv(out / "cells.csv.gz", index=False)
    cv.to_csv(out / "cv_results.csv", index=False)
    wofe_tab.to_csv(out / "wofe.csv", index=False)
    hr.to_csv(out / "hide_and_rediscover.csv", index=False)

    label = cfg.get("plot_label", "SYNTHETIC demo district")
    plots.data_overview(feats, grid, faults, workings, out / "figures" / "01_input_layers.png", label)
    plots.model_maps(integ, scores, grid, faults, workings, tgdf if len(tgdf) else None, truth,
                     out / "figures" / "02_models_and_targets.png", label)
    plots.success_curves(curves, out / "figures" / "03_success_rate.png")
    plots.cv_comparison(cv, out / "figures" / "04_spatial_vs_random_cv.png")
    plots.shap_bar(shap_global, out / "figures" / "05_shap_importance.png")

    metrics = {
        "study_area": cfg["name"], "cells": int(grid.nx * grid.ny), "valid_cells": int(valid.sum()),
        "features": cols, "positive_cells": int(labels[valid].sum()), "geoclean": qa,
        "pca_loadings_pc1": {k: float(v) for k, v in extra["pca_loadings"].items()},
        "cv": cv.round(4).to_dict(orient="records"), "best_model": best,
        "auc": {k: round(v, 4) for k, v in aucs.items()}, "weights": {k: round(v, 3) for k, v in weights.items()},
        "workings_in_top10pct_area": {k: round(v, 3) for k, v in sr10.items()},
        "hide_and_rediscover_top10pct": {k: round(float(v), 3) for k, v in hr_rate.items()},
        "n_districts": int(len(hr)),
        "blind_deposits_top10pct": None if blind is None else
            dict(zip(blind["method"], blind["blind_found_top10pct"].round(3))),
        "n_blind": None if blind is None else int(blind["n_blind"].iloc[0]),
        "drill_check": drill, "occurrence_check": occ_check, "n_targets": int(len(tdf)),
        "shap_top": shap_global.sort_values(ascending=False).head(8).round(4).to_dict(),
    }
    json.dump(metrics, open(out / "metrics.json", "w"), indent=2, default=float)
    log(f"done -> {out}")
    return metrics


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config/demo.yaml")
    ap.add_argument("--root", default=".")
    ap.add_argument("--no-synthetic", action="store_true", help="use real files only, never generate")
    ap.add_argument("--quick", action="store_true", help="fewer bootstrap models (faster)")
    a = ap.parse_args()
    run(a.config, a.root, synthetic=not a.no_synthetic, quick=a.quick)


if __name__ == "__main__":
    main()
