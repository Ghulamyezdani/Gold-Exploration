"""End-to-end pipeline: data -> EDA -> benchmark -> tuning -> blind test -> importance.

Usage:
    python scripts/run_pipeline.py            # full run (~15-25 min on 4 CPUs)
    python scripts/run_pipeline.py --fast     # quick smoke run (few tuning iterations)
    python scripts/run_pipeline.py --reuse-tuning   # skip the search, reuse saved params
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lithofacies import config as C  # noqa: E402
from lithofacies import data, plots  # noqa: E402
from lithofacies.evaluate import confusion, per_well_scores, report  # noqa: E402
from lithofacies.models import MODEL_NAMES, make_pipeline  # noqa: E402
from lithofacies.training import (grouped_permutation_importance, lowo_predict,  # noqa: E402
                                  model_importance, permutation_ranking,
                                  random_kfold_predict, scored_mask, summarise, tune)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main(fast: bool = False, reuse_tuning: bool = False):
    n_iter = 4 if fast else 25
    previous = (json.loads((C.REPORTS_DIR / "results.json").read_text())
                if reuse_tuning and (C.REPORTS_DIR / "results.json").exists() else None)
    C.REPORTS_DIR.mkdir(exist_ok=True); C.MODEL_DIR.mkdir(exist_ok=True)
    results: dict = {"blind_wells": C.BLIND_WELLS}

    # 1. Data ---------------------------------------------------------------
    df = data.load_raw()
    results["data"] = data.quality_issues(df)
    data.summary(df).to_csv(C.REPORTS_DIR / "well_summary.csv")
    log(f"Loaded {results['data']}")

    # 2. EDA ----------------------------------------------------------------
    plots.facies_distribution(df); plots.facies_by_well(df); plots.log_distributions(df)
    plots.correlation(df); plots.missing_pe(df); plots.well_section(df, "SHRIMPLIN")
    log("EDA figures written")

    train, blind = data.split_blind(df)
    y_tr, y_bl = train[C.TARGET].to_numpy(), blind[C.TARGET].to_numpy()
    m = scored_mask(train)
    results["split"] = {"train_rows": len(train), "blind_rows": len(blind),
                        "train_wells": sorted(train[C.WELL_COL].unique())}

    # 3. Benchmark: raw vs engineered features, default hyperparameters ------
    bench = {}
    for name in MODEL_NAMES:
        for eng, tag in [(False, "raw"), (True, "engineered")]:
            p = lowo_predict(make_pipeline(name, engineered=eng), train)
            bench[(name, tag)] = summarise(y_tr[m], p[m])
            log(f"LOWO {name:18s} {tag:10s} {bench[(name, tag)]}")

    # 4. Hyperparameter tuning (leave-one-well-out, macro F1) ----------------
    tuned, tuned_lowo, blind_scores, blind_preds = {}, {}, {}, {}
    for name in MODEL_NAMES:
        if previous:   # re-use hyperparameters found by an earlier full search
            tuned[name] = previous["tuned"][name]
            best = make_pipeline(name).set_params(**tuned[name]["best_params"])
        else:
            s = tune(name, train, n_iter=n_iter)
            best = s.best_estimator_
            tuned[name] = {"best_params": {k: (v if not isinstance(v, np.generic) else v.item())
                                           for k, v in s.best_params_.items()},
                           "cv_macro_f1_mean_over_wells": round(float(s.best_score_), 4),
                           "n_iter": n_iter}
        p = lowo_predict(best, train)
        tuned_lowo[name] = summarise(y_tr[m], p[m])
        # 5. Blind-well test: fit once on all training wells, score once.
        bp = best.fit(train, y_tr).predict(blind)
        blind_preds[name] = bp
        blind_scores[name] = summarise(y_bl, bp)
        joblib.dump(best, C.MODEL_DIR / f"{name}.joblib")
        log(f"TUNED {name:18s} LOWO {tuned_lowo[name]} | BLIND {blind_scores[name]}")

    # Model selection uses the training-well CV only, never the blind wells.
    best_name = max(tuned_lowo, key=lambda k: tuned_lowo[k]["macro_f1"])
    results.update(tuned=tuned, best_model=best_name)

    rows = []
    for name in MODEL_NAMES:
        rows.append({"model": name,
                     **{f"raw_{k}": v for k, v in bench[(name, "raw")].items()},
                     **{f"eng_{k}": v for k, v in bench[(name, "engineered")].items()},
                     **{f"tuned_{k}": v for k, v in tuned_lowo[name].items()},
                     **{f"blind_{k}": v for k, v in blind_scores[name].items()}})
    table = pd.DataFrame(rows).set_index("model")
    table.to_csv(C.REPORTS_DIR / "model_benchmark.csv")
    results["benchmark"] = table.reset_index().to_dict(orient="records")
    plots.model_comparison(pd.DataFrame({
        "Raw logs (LOWO CV)": table["raw_macro_f1"],
        "+ Feature engineering (LOWO CV)": table["eng_macro_f1"],
        "+ Tuning (LOWO CV)": table["tuned_macro_f1"],
        "Blind wells (test)": table["blind_macro_f1"]}))

    # 6. Best model in detail -------------------------------------------------
    best = joblib.load(C.MODEL_DIR / f"{best_name}.joblib")
    bp = blind_preds[best_name]
    (C.REPORTS_DIR / "classification_report_blind.txt").write_text(
        f"Best model: {best_name}\nBlind wells: {C.BLIND_WELLS}\n\n" + report(y_bl, bp))
    per_well_scores(blind, bp).round(4).to_csv(C.REPORTS_DIR / "blind_per_well.csv")
    plots.confusion_matrix_plot(confusion(y_bl, bp, normalize="true"),
                                f"{best_name} - blind wells (row-normalised)",
                                "08_confusion_blind.png")
    confusion(y_bl, bp).to_csv(C.REPORTS_DIR / "confusion_blind_counts.csv")
    full_pred = pd.Series(0, index=df.index)
    full_pred[df[C.WELL_COL].isin(C.BLIND_WELLS).to_numpy()] = bp
    for w in C.BLIND_WELLS:
        plots.well_section(df, w, pred=full_pred, fname=f"09_blind_{w.replace(' ', '_')}.png")

    # Leave-one-well-out over ALL 9 real wells with the tuned best model
    p_all = lowo_predict(best, df)
    mall = scored_mask(df)
    results["lowo_all_9_wells"] = summarise(df[C.TARGET].to_numpy()[mall], p_all[mall])
    per_well_scores(df[mall], p_all[mall]).round(4).to_csv(C.REPORTS_DIR / "lowo_all_wells_per_well.csv")
    plots.confusion_matrix_plot(confusion(df[C.TARGET][mall], p_all[mall], normalize="true"),
                                f"{best_name} - leave-one-well-out, 9 wells",
                                "10_confusion_lowo_all.png")
    log(f"LOWO all 9 wells: {results['lowo_all_9_wells']}")

    # Random row split (leaky, for comparison only)
    pr = random_kfold_predict(best, df[mall].reset_index(drop=True))
    results["random_5fold_LEAKY"] = summarise(df[C.TARGET][mall], pr)
    log(f"Random 5-fold (leaky): {results['random_5fold_LEAKY']}")

    # 7. Feature importance ----------------------------------------------------
    best.fit(train, y_tr)
    perm = permutation_ranking(best, blind)
    perm.to_csv(C.REPORTS_DIR / "permutation_importance_blind.csv", index=False)
    plots.importance_plot(perm, f"Permutation importance - {best_name} (drop in macro F1)",
                          "11_permutation_importance.png")
    grouped = grouped_permutation_importance(best, blind)
    grouped.to_csv(C.REPORTS_DIR / "grouped_permutation_importance_blind.csv", index=False)
    plots.importance_plot(grouped, f"Importance by input log - {best_name} (drop in macro F1)",
                          "13_grouped_importance.png")
    results["importance_by_log"] = grouped.set_index("feature")["importance"].round(4).to_dict()
    mi = model_importance(best)
    if mi is not None:
        mi.to_csv(C.REPORTS_DIR / "model_feature_importance.csv", index=False)
        plots.importance_plot(mi, f"{best_name} built-in importance", "12_model_importance.png")

    (C.REPORTS_DIR / "results.json").write_text(json.dumps(results, indent=2, default=str))
    log(f"Done. Best model: {best_name}. Results in {C.REPORTS_DIR}")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--reuse-tuning", action="store_true",
                    help="use hyperparameters from reports/results.json instead of searching")
    main(**vars(ap.parse_args()))
