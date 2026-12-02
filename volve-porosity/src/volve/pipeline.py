"""End-to-end pipeline, phases 1-6, driven by a YAML config.

    python scripts/run_pipeline.py --config config/synthetic.yaml

The same code runs on the real Volve data once the files are converted to the simple
formats described in docs/DATA_FORMATS.md and listed in config/volve.yaml.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import attributes, io, modelling, petrophysics, plots, predict, training, welltie

PROJECT = Path(__file__).resolve().parents[2]


def _p(path):
    if path is None:
        return None
    p = Path(path)
    return p if p.is_absolute() else PROJECT / p


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(config: str | Path) -> dict:
    cfg = yaml.safe_load(Path(config).read_text())
    d, crop, pp = cfg["data"], cfg.get("crop", {}), cfg.get("petro", {})
    out = _p(cfg["output_dir"])
    figs = out / "figures"
    figs.mkdir(parents=True, exist_ok=True)
    top_name, base_name = cfg["tops"]["top"], cfg["tops"]["base"]
    seg_bytes = d.get("segy_bytes", {"iline": 189, "xline": 193})
    results: dict = {"config": Path(config).name}

    # ---------------------------------------------------------------- Phase 1
    log("Phase 1  inventory")
    raw = io.read_las_dir(_p(d["las_dir"]), {**io.DEFAULT_ALIASES, **cfg.get("aliases", {})})
    heads = io.read_wellheads(_p(d["wellheads"])).set_index("well")
    dev, tops, cs = io.read_deviation(_p(d["deviation"])), io.read_tops(_p(d["tops"])), io.read_checkshots(_p(d["checkshots"]))
    inv = []
    for w, df in raw.items():
        t = tops[tops["well"] == w].set_index("top")["md"]
        row = {"well": w, "md_min": df["MD"].min(), "md_max": df["MD"].max(),
               **{c: c in df and df[c].notna().mean() > 0.5 for c in ["GR", "RHOB", "NPHI", "DT", "DTS", "RT", "CALI"]},
               "top_hugin_md": t.get(top_name, np.nan), "base_hugin_md": t.get(base_name, np.nan),
               "has_survey": w in set(dev["well"]), "has_head": w in heads.index, "has_checkshots": w in set(cs["well"])}
        if np.isfinite(row["top_hugin_md"]) and np.isfinite(row["base_hugin_md"]):
            z = (df["MD"] >= row["top_hugin_md"]) & (df["MD"] < row["base_hugin_md"])
            row["hugin_m_md"] = row["base_hugin_md"] - row["top_hugin_md"]
            row["rhob_cover_hugin"] = float(df.loc[z, "RHOB"].notna().mean()) if "RHOB" in df else 0.0
        else:
            row["hugin_m_md"], row["rhob_cover_hugin"] = 0.0, 0.0
        row["usable"] = bool(row["GR"] and row["RHOB"] and row["DT"] and row["hugin_m_md"] > 10 and row["rhob_cover_hugin"] > 0.5
                             and row["has_survey"] and row["has_head"] and row["has_checkshots"])
        inv.append(row)
    inv = pd.DataFrame(inv)
    inv.to_csv(out / "well_inventory.csv", index=False)
    summary = io.segy_summary(_p(d["segy"]), **seg_bytes)
    io.save_json(summary, out / "seismic_header.json")
    usable = inv.loc[inv["usable"], "well"].tolist()
    log(f"  {len(raw)} wells read, {len(usable)} usable: {', '.join(usable)}")
    cube = io.load_cube(_p(d["segy"]), il_range=crop.get("il"), xl_range=crop.get("xl"), t_range=crop.get("t_ms"), **seg_bytes)
    log(f"  seismic crop {cube.data.shape} ({cube.data.nbytes / 1e6:.0f} MB), dt {cube.dt} ms")

    # ---------------------------------------------------------------- Phase 2
    log("Phase 2  log QC and petrophysics")
    wells, petro_rows = {}, []
    for w in usable:
        df = petrophysics.qc_logs(raw[w], pp.get("badhole_in", 1.0))
        h = heads.loc[w]
        df = petrophysics.add_well_path(df, dev[dev["well"] == w], h["x"], h["y"], h.get("kb", 0.0))
        df["IN_ZONE"] = petrophysics.zone_flag(df, tops, w, top_name, base_name)
        df, used = petrophysics.compute_petrophysics(df, pp)
        z = df[df["IN_ZONE"]]
        rec = {"well": w, **used, "phie_mean_hugin": float(z["PHIE"].mean()), "vsh_mean_hugin": float(z["VSH"].mean()),
               "badhole_frac_hugin": float(z["BADHOLE"].mean())}
        if "PHI_TRUE" in z:
            ok = z["PHIE"].notna()
            rec["phie_vs_true_rmse_pu"] = float(np.sqrt(np.mean((z.loc[ok, "PHIE"] - z.loc[ok, "PHI_TRUE"]) ** 2)) * 100)
        if "PHIF_CPI" in z:
            ok = z["PHIE"].notna() & z["PHIF_CPI"].notna()
            rec["phie_vs_equinor_cpi_rmse_pu"] = float(np.sqrt(np.mean((z.loc[ok, "PHIE"] - z.loc[ok, "PHIF_CPI"]) ** 2)) * 100)
        petro_rows.append(rec)
        wells[w] = df
        plots.log_plot(df, w, figs / "logs" / f"{w}.png")
    petro = pd.DataFrame(petro_rows)
    petro.to_csv(out / "petrophysics_summary.csv", index=False)
    plots.crossplots(wells, figs / "crossplots.png")
    proc = out / "processed_logs"
    proc.mkdir(exist_ok=True)
    for w, df in wells.items():
        df.to_csv(proc / f"{w}.csv", index=False, float_format="%.5g")

    # ---------------------------------------------------------------- Phase 3
    log("Phase 3  well-to-seismic tie")
    top_t = io.read_horizon(_p(d["top_horizon"]), cube)
    base_t = io.read_horizon(_p(d["base_horizon"]), cube)
    tc = cfg.get("tie", {})
    if tc.get("wavelet", "statistical") == "ricker":
        wav = welltie.ricker(tc.get("ricker_hz", 25), 1.0)
    else:
        ii, jj = [], []
        for df in wells.values():
            i, j = cube.index_of(df["X"].iloc[-1], df["Y"].iloc[-1])
            ii.append(int(np.clip(i, 0, cube.data.shape[0] - 1)))
            jj.append(int(np.clip(j, 0, cube.data.shape[1] - 1)))
        tw_t, tw = welltie.statistical_wavelet(cube.data[ii, jj], cube.dt)
        t1 = np.arange(tw_t[0], tw_t[-1] + 0.5, 1.0)
        wav = (t1, np.interp(t1, tw_t, tw))
    ties = []
    for w in list(wells):
        df, info = welltie.tie_well(wells[w], cs[cs["well"] == w], cube, wav, tc.get("max_shift_ms", 20))
        wells[w] = df
        z = df[df["IN_ZONE"]]
        ties.append({"well": w, "shift_ms": info["shift_ms"], "corr_after": info["corr"], "corr_before": info["corr_before"]})
        plots.tie_plot(w, info, z["TWT"].min(), z["TWT"].max(), figs / "ties" / f"{w}.png")
    ties = pd.DataFrame(ties)
    ties.to_csv(out / "well_ties.csv", index=False)
    min_corr = tc.get("min_corr", 0.5)
    for w in ties.loc[ties["corr_after"] < min_corr, "well"]:
        log(f"  dropping {w}: tie correlation below {min_corr}")
        wells.pop(w)
    log(f"  mean tie correlation {ties['corr_after'].mean():.2f} (before shift {ties['corr_before'].mean():.2f})")

    # ---------------------------------------------------------------- Phase 4
    log("Phase 4  attributes and training table")
    attrs = attributes.compute_all(cube.data, cube.dt)
    mid = cube.data.shape[0] // 2
    plots.section_plot(cube, cube.data, mid, top_t, base_t, figs / "section_amplitude.png", "Amplitude, inline")
    plots.section_plot(cube, attrs["rel_ai"], mid, top_t, base_t, figs / "section_rel_ai.png", "Relative AI, inline")
    label = cfg.get("label", "PHIE")
    table = training.build_training_table(wells, cube, attrs, top_t, base_t, cfg.get("upscale", {}).get("window_ms", 8), label)
    table.to_csv(out / "training_table.csv", index=False, float_format="%.6g")
    feats = cfg["model"]["features"]
    pairs = training.correlated_pairs(table, feats, 0.95)
    log(f"  {len(table)} rows from {table['well'].nunique()} wells; near-duplicate feature pairs: {pairs or 'none'}")

    # ---------------------------------------------------------------- Phase 5
    log("Phase 5  blind-well validation")
    mc = cfg["model"]
    models = modelling.make_models(feats, mc.get("seed", 0), mc.get("tune", False))
    metrics, oof = modelling.blind_well_cv(table, models, label)
    if "PHI_TRUE" in table:
        oof["PHI_TRUE"] = table["PHI_TRUE"]
    summ = modelling.summarise(metrics, oof, label)
    leaky = modelling.random_kfold_scores(table, models, label)
    metrics.to_csv(out / "cv_metrics_per_well.csv", index=False)
    summ.to_csv(out / "cv_summary.csv")
    leaky.to_csv(out / "cv_random_kfold_LEAKY.csv")
    oof.to_csv(out / "blind_well_predictions.csv", index=False)
    best = next(m for m in summ.index if m != modelling.BASELINE)
    log("\n" + summ.round(3).to_string())
    plots.metrics_plot(metrics, figs / "cv_rmse_by_model.png")
    plots.blind_well_plot(oof, [modelling.BASELINE, best], label, figs / "blind_wells.png",
                          extra="PHI_TRUE" if "PHI_TRUE" in oof else None)
    est, bfeats = models[best]
    imp = modelling.importance(table, est, bfeats, label)
    imp.to_csv(out / "permutation_importance.csv", header=["rmse_increase_pu"])
    plots.importance_plot(imp, figs / "importance.png")
    sv = modelling.shap_values(table, est, bfeats, label) if best in ("Random Forest", "XGBoost") else None
    if sv is not None:
        import shap
        import matplotlib.pyplot as plt

        shap.summary_plot(sv, table[bfeats], show=False)
        plt.savefig(figs / "shap_summary.png", dpi=150, bbox_inches="tight")
        plt.close("all")

    # ---------------------------------------------------------------- Phase 6
    log(f"Phase 6  field-wide prediction with a {mc.get('n_bootstrap', 20)}-member {best} ensemble")
    base_est = est.estimator if isinstance(est, modelling.GroupedSearch) else est
    ens = predict.bootstrap_ensemble(table, base_est, bfeats, label, mc.get("n_bootstrap", 20), mc.get("seed", 0))
    maps = predict.predict_maps(attrs, top_t, base_t, cube.samples, ens, bfeats, table)
    well_xy = pd.DataFrame([{"well": w, "x": df.loc[df["IN_ZONE"], "X"].iloc[0], "y": df.loc[df["IN_ZONE"], "Y"].iloc[0]}
                            for w, df in wells.items()])
    maps["dist_to_well_m"] = predict.distance_to_wells(cube, well_xy[["x", "y"]].to_numpy())
    cov = predict.blind_coverage(table, base_est, bfeats, oof[best].to_numpy(), label, n=10, seed=mc.get("seed", 0))
    cov.to_csv(out / "uncertainty_coverage_blind_wells.csv", index=False)
    log(f"  P10-P90 coverage on blind wells: ensemble only {cov['coverage_ensemble_only'].mean():.0%}, "
        f"ensemble + residual {cov['coverage_ensemble_plus_residual'].mean():.0%} (80 % if calibrated)")
    s_map = predict.map_residual_sd(oof, best, label)
    maps["phi_width_total"] = 2 * 1.2816 * np.sqrt((maps["phi_width"] / (2 * 1.2816)) ** 2 + s_map ** 2)
    zones = predict.rank_sweet_spots(maps, cube, n=3)
    zones.to_csv(out / "sweet_spots.csv")
    np.savez_compressed(out / "maps.npz", **maps, top_t=top_t, base_t=base_t, ilines=cube.ilines, xlines=cube.xlines)
    faults = pd.read_csv(_p(d["faults"])) if d.get("faults") else None
    truth_path = d.get("truth_map")
    truth = np.load(_p(truth_path)) if truth_path and _p(truth_path).exists() else None
    both = maps["phi_mean"] if truth is None else np.r_[maps["phi_mean"].ravel(), truth.ravel()]
    lo, hi = np.nanpercentile(both, [2, 98])  # one colour scale for predicted and true maps
    plots.map_plot(maps["phi_mean"], cube, "Predicted mean PHIE, Hugin", figs / "map_porosity.png", well_xy, faults,
                   "viridis", "PHIE (v/v)", lo, hi, zones)
    plots.map_plot(maps["phi_width"], cube, "Model uncertainty: ensemble P90 − P10", figs / "map_uncertainty.png",
                   well_xy, faults, "magma_r", "PHIE (v/v)")
    plots.map_plot(maps["phi_width_total"], cube, "Total P90 − P10 (ensemble + blind-well error)",
                   figs / "map_uncertainty_total.png", well_xy, faults, "magma_r", "PHIE (v/v)")
    plots.map_plot(maps["extrapolation"], cube, "Share of samples outside training range", figs / "map_extrapolation.png",
                   well_xy, faults, "Greys", "fraction", 0, 1)
    plots.map_plot(top_t, cube, "Top Hugin (TWT)", figs / "map_top_hugin.png", well_xy, faults, "cividis_r", "ms")
    if truth is not None:
        plots.map_plot(truth, cube, "TRUE mean porosity (synthetic only)", figs / "map_truth.png", well_xy, faults,
                       "viridis", "PHI (v/v)", lo, hi)
        ok = np.isfinite(maps["phi_mean"])
        results["map_vs_truth"] = {
            "rmse_pu": float(np.sqrt(np.mean((maps["phi_mean"][ok] - truth[ok]) ** 2)) * 100),
            "corr": float(np.corrcoef(maps["phi_mean"][ok], truth[ok])[0, 1]),
            "abs_error_vs_width_corr": float(np.corrcoef(np.abs(maps["phi_mean"][ok] - truth[ok]), maps["phi_width"][ok])[0, 1]),
        }
    width_near = np.nanmean(maps["phi_width"][maps["dist_to_well_m"] < 250])
    width_far = np.nanmean(maps["phi_width"][maps["dist_to_well_m"] > 750])

    results.update({
        "wells_read": len(raw), "wells_used": sorted(wells), "training_rows": len(table),
        "tie_corr_mean": float(ties["corr_after"].mean()), "tie_corr_min": float(ties["corr_after"].min()),
        "phie_label_rmse_vs_truth_pu": float(petro["phie_vs_true_rmse_pu"].mean()) if "phie_vs_true_rmse_pu" in petro else None,
        "best_model": best, "cv_summary": summ.round(4).reset_index().to_dict("records"),
        "leaky_random_kfold": leaky.round(4).reset_index().to_dict("records"),
        "top_importance": imp.round(3).head(5).to_dict(),
        "uncertainty_width_near_wells": float(width_near), "uncertainty_width_far_from_wells": float(width_far),
        "p10_p90_coverage_blind_ensemble_only": float(cov["coverage_ensemble_only"].mean()),
        "p10_p90_coverage_blind_with_residual": float(cov["coverage_ensemble_plus_residual"].mean()),
        "map_residual_sd_pu": s_map * 100,
        "sweet_spots": zones.round(4).reset_index().to_dict("records"),
    })
    (out / "results.json").write_text(json.dumps(results, indent=2, default=float))
    log(f"Done. Outputs in {out}")
    return results
