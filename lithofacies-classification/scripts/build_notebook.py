"""Build and execute notebooks/lithofacies_classification.ipynb (walkthrough)."""
from pathlib import Path

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
md("""# Lithofacies classification from well logs (SEG 2016)

This notebook walks through the project step by step. The heavy work (benchmarking four models
and hyperparameter tuning) is done by `scripts/run_pipeline.py`; here we reload its results,
re-train the selected model with the tuned hyperparameters and inspect it.

**Task.** Predict one of 9 lithofacies for every half-foot sample of a well, from 5 wireline
logs (GR, ILD_log10, DeltaPHI, PHIND, PE) and 2 geologic variables (NM_M, RELPOS).

**Key design choice.** Every score is measured on *wells the model has never seen*, because
that is how the model would be used (classify a newly drilled well)."""),
code("""import sys, json
sys.path.insert(0, "../src")
import numpy as np, pandas as pd
from IPython.display import Image, display
from lithofacies import config as C, data, plots
from lithofacies.models import make_pipeline
from lithofacies.evaluate import scores, report, confusion, per_well_scores
pd.set_option("display.precision", 3)"""),
md("## 1. Data and quality checks"),
code("""df = data.load_raw()
print(data.quality_issues(df))
data.summary(df)"""),
md("""* **4,149 samples, 9 real wells + 1 pseudo-well.** *Recruit F9* (80 samples) is a pseudo-well
  built from core descriptions of facies 9 (bafflestone) to give that rare class more examples.
  It is used for training only and never scored.
* **PE is missing in 917 rows**: all of ALEXANDER D and KIMZEY A plus 12 rows of Recruit F9.
  Dropping them would lose 22% of the data, so PE is predicted from the other logs by a random
  forest regressor that is fitted only on the training wells of each fold.
* **3 pairs of rows share a depth** at formation boundaries; they are kept and reported."""),
md("## 2. Exploratory data analysis"),
code("""for f in ["01_facies_distribution", "02_facies_by_well", "03_log_distributions_by_facies",
          "04_correlation", "05_missing_pe", "06_well_SHRIMPLIN"]:
    display(Image(filename=f"../reports/figures/{f}.png", width=800))"""),
md("""Observations
* The classes are imbalanced (CSiS 940 samples vs dolomite 141), so **macro F1** (every facies
  weighted equally) is reported next to accuracy.
* Nonmarine sandstone (SS) appears almost only in CROSS H CATTLE and SHANKLE, so any model
  struggles on whichever of these wells is held out.
* GR, PE and NM_M separate the clastic (facies 1-3) from the carbonate (5-9) groups; within
  each group the log responses overlap, so most errors are between neighbouring facies."""),
md("""## 3. Train / blind-test split by well

Neighbouring samples are 0.5 ft apart and nearly identical. A random row split would put near
copies of test samples in training and inflate scores, so complete wells are held out:
* **Blind test wells:** SHANKLE and LUKE G U, never used for training, tuning or model choice.
* **Training wells:** the other 7 wells + Recruit F9. Tuning uses leave-one-well-out CV here."""),
code("""train, blind = data.split_blind(df)
print(len(train), "training rows |", len(blind), "blind rows")
res = json.load(open("../reports/results.json"))
best = res["best_model"]; params = res["tuned"][best]["best_params"]
print("Selected model (by training-well CV):", best); params"""),
md("## 4. Benchmark of the four models"),
code("""bench = pd.read_csv("../reports/model_benchmark.csv", index_col=0)
cols = ["raw_macro_f1", "eng_macro_f1", "tuned_macro_f1", "blind_accuracy", "blind_macro_f1",
        "blind_adjacent_accuracy"]
bench[cols]"""),
code("""display(Image(filename="../reports/figures/07_model_comparison.png", width=800))"""),
md("## 5. Re-train the selected model and test on the blind wells"),
code("""model = make_pipeline(best).set_params(**params)
model.fit(train, train[C.TARGET])
pred = model.predict(blind)
print({k: round(v, 3) for k, v in scores(blind[C.TARGET], pred).items()})
print(report(blind[C.TARGET], pred))"""),
code("""per_well_scores(blind, pred)"""),
code("""cm = confusion(blind[C.TARGET], pred, normalize="true")
plots.confusion_matrix_plot(cm, f"{best} - blind wells", "nb_confusion.png")
display(Image(filename="../reports/figures/nb_confusion.png", width=600))"""),
md("""Most errors fall on the diagonal's neighbours (e.g. CSiS <-> FSiS, WS <-> PS). The
**adjacent accuracy** counts a prediction as correct if it is the true facies or a geologically
adjacent one; it is the measure a geologist would use when the boundary between two
neighbouring facies is itself uncertain."""),
code("""full = pd.Series(0, index=df.index)
full[df[C.WELL_COL].isin(C.BLIND_WELLS).to_numpy()] = pred
for w in C.BLIND_WELLS:
    plots.well_section(df, w, pred=full, fname=f"nb_{w.replace(' ', '_')}.png")
    display(Image(filename=f"../reports/figures/nb_{w.replace(' ', '_')}.png", width=800))"""),
md("## 6. Robustness: other evaluation schemes"),
code("""pd.DataFrame({
  "Blind wells (SHANKLE, LUKE G U)": {k: v for k, v in res["benchmark"][[r["model"] for r in res["benchmark"]].index(best)].items() if k.startswith("blind_")},
}).T"""),
code("""pd.DataFrame({"Leave-one-well-out, all 9 wells": res["lowo_all_9_wells"],
              "Random 5-fold rows (LEAKY)": res["random_5fold_LEAKY"]}).T"""),
md("""The random row split scores much higher than either well-based scheme. That gap is the
leakage from neighbouring samples, not real skill, which is why it is not used to report
performance."""),
md("## 7. Feature importance"),
code("""display(Image(filename="../reports/figures/11_permutation_importance.png", width=700))
pd.Series(res["importance_by_log"], name="summed permutation importance")"""),
md("""## 8. Conclusions
* Tree ensembles (Random Forest, XGBoost) beat the linear and kernel baselines on unseen wells.
* Depth-context features (rolling means/stds, gradients, neighbouring samples) and tuning
  improve the scores over raw logs.
* Most remaining errors are between geologically adjacent facies.
* Limits: 9 wells is a small sample of geology; SS occurs in only two wells; PE is imputed for
  two wells; scores vary a lot from well to well (see `reports/lowo_all_wells_per_well.csv`)."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3",
                                                               "display_name": "Python 3"}})
out = ROOT / "notebooks" / "lithofacies_classification.ipynb"
ExecutePreprocessor(timeout=1200, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(out.parent)}})
nbf.write(nb, out)
print("wrote", out)
