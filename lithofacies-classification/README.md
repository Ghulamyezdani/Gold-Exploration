# Machine-Learning Lithofacies Classification from Well Logs

Predicting **9 lithofacies** at every half-foot of a well from wireline logs, for reservoir
characterisation of the Panoma gas field (Council Grove Group, Kansas). Built on the public
**SEG 2016 machine-learning contest dataset** (Hall, 2016, *The Leading Edge*).

| | |
|---|---|
| Data | 4,149 labelled samples: 9 wells + 1 core-based pseudo-well |
| Inputs | GR, ILD_log10, DeltaPHI, PHIND, PE (logs) + NM_M, RELPOS (geologic) |
| Models | Logistic Regression, SVM (RBF), Random Forest, XGBoost |
| Evaluation | **Whole wells held out** (blind wells + leave-one-well-out CV) |
| Metrics | Accuracy, macro F1, adjacent-facies accuracy, confusion matrix |

## Results

All scores below are on wells the model never saw during training or tuning.

**Blind test wells (SHANKLE + LUKE G U, 910 samples)**, tuned models:

| Model | Accuracy | Macro F1 | Weighted F1 | Adjacent-facies accuracy |
|---|---|---|---|---|
| Logistic Regression | 0.490 | 0.430 | 0.495 | 0.870 |
| SVM (RBF) | 0.523 | 0.458 | 0.527 | 0.891 |
| Random Forest *(selected by CV)* | 0.545 | 0.439 | 0.535 | 0.899 |
| **XGBoost** | **0.574** | **0.492** | **0.574** | **0.901** |

**Leave-one-well-out over all 9 wells** (Random Forest, tuned): accuracy **0.539**, macro F1
**0.469**, adjacent accuracy **0.868**. Per-well accuracy ranges from 0.38 (CROSS H CATTLE)
to 0.63 (ALEXANDER D, LUKE G U); see `reports/lowo_all_wells_per_well.csv`.

**Effect of feature engineering and tuning** (macro F1, leave-one-well-out on the 7 training wells):

| Model | Raw logs | + Feature engineering | + Hyperparameter tuning |
|---|---|---|---|
| Logistic Regression | 0.350 | 0.354 | 0.378 |
| SVM | 0.343 | 0.388 | 0.411 (+20%) |
| Random Forest | 0.398 | 0.415 | 0.424 (+6.5%) |
| XGBoost | 0.410 | 0.405 | 0.421 |

![benchmark](reports/figures/07_model_comparison.png)

### Why these numbers are lower than many online notebooks

Samples are 0.5 ft apart, so neighbours are near duplicates. With a **random row split** the
same tuned Random Forest scores **0.750 accuracy / 0.744 macro F1**, about 21 points higher than on
unseen wells. That gap is leakage, not skill, so it is reported only as a warning
(`random_5fold_LEAKY` in `reports/results.json`). For reference, the winning entry of the
original contest scored about 0.64 F1 on its two blind wells.

**Most errors are between geologically adjacent facies** (CSiS vs FSiS, WS vs PS, MS vs SiSh).
Counting a neighbouring facies as correct, about **90%** of blind-well samples are classified
correctly.

![confusion](reports/figures/08_confusion_blind.png)

### Feature importance

Shuffling all features derived from one input together (grouped permutation importance,
drop in macro F1 on the blind wells, Random Forest):

| NM_M | PHIND | PE | ILD_log10 | GR | RELPOS | DeltaPHI |
|---|---|---|---|---|---|---|
| 0.126 | 0.096 | 0.058 | 0.046 | 0.032 | 0.005 | -0.021 |

The marine/non-marine indicator matters most (it splits clastic from carbonate facies); within
each group, porosity (PHIND), photoelectric factor (PE) and resistivity separate the facies.

![importance](reports/figures/13_grouped_importance.png)

## Method

1. **Data checks** (`data.py`). 4,149 rows, 10 "wells". *Recruit F9* is a pseudo-well
   built from core of facies 9 (bafflestone); it is used for training only and never scored.
   PE is missing in 917 rows (all of ALEXANDER D and KIMZEY A). 3 pairs of rows share a depth at
   formation boundaries; they are reported and kept.
2. **Preprocessing** (`features.py`), inside a scikit-learn `Pipeline` so nothing is fitted on test wells:
   * PE imputation with a random-forest regressor trained on the other logs (+ an "imputed" flag);
   * standardisation for Logistic Regression and SVM.
3. **Feature engineering**, computed within each well from logs only (never from labels):
   central-difference depth gradients, rolling mean / std over 3 and 7 samples, values of the
   samples directly above and below, per-well z-scores, GR×PE and ILD/PHIND ratios
   (7 inputs → 50 features).
4. **Models** (`models.py`): balanced class weights in every model (XGBoost through sample
   weights) because the classes are imbalanced (940 CSiS vs 141 dolomite).
5. **Validation design** (`training.py`):
   * SHANKLE and LUKE G U are held out as **blind wells** and used once, at the end;
   * hyperparameters are tuned with `RandomizedSearchCV` (25 candidates per model) scored by
     **macro F1** on **leave-one-well-out** folds of the 7 training wells;
   * the final model is chosen by that CV score (Random Forest), not by the blind wells.
6. **Evaluation** (`evaluate.py`): accuracy, macro and weighted F1, adjacent-facies accuracy
   (SEG contest definition), per-class report, per-well scores, confusion matrices.
7. **Interpretation**: per-feature and grouped permutation importance plus tree importance.

## Repository layout

```
lithofacies-classification/
├── data/raw/facies_vectors.csv     SEG 2016 data (also auto-downloaded if missing)
├── src/lithofacies/
│   ├── config.py                   paths, facies codes, colours, adjacency, blind wells
│   ├── data.py                     loading, validation, quality report, blind split
│   ├── features.py                 PE imputer + depth-context feature engineering
│   ├── models.py                   4 pipelines + hyperparameter search spaces
│   ├── training.py                 leave-one-well-out CV, tuning, importance
│   ├── evaluate.py                 metrics, confusion matrix, reports
│   └── plots.py                    EDA and evaluation figures
├── scripts/
│   ├── run_pipeline.py             end-to-end run → reports/ and models/
│   ├── build_notebook.py           builds + executes the walkthrough notebook
│   └── predict.py                  classify a new well CSV with a saved model
├── notebooks/lithofacies_classification.ipynb   executed walkthrough
├── reports/                        results.json, CSV tables, figures/
└── tests/test_pipeline.py          data, leakage and model tests (pytest)
```

## Reproduce

```bash
cd lithofacies-classification
pip install -r requirements.txt
python scripts/run_pipeline.py                  # full run incl. tuning (~20 min, 4 CPUs)
python scripts/run_pipeline.py --reuse-tuning   # reuse tuned params (~5 min)
python scripts/build_notebook.py                # re-execute the notebook
pytest -q tests
python scripts/predict.py my_well.csv --model models/RandomForest.joblib
```

Random seed 42 throughout; results above come from `reports/results.json`.

## Limitations

* Nine wells from one field are a small sample of geology; scores vary a lot by well.
* Nonmarine sandstone occurs almost only in CROSS H CATTLE and SHANKLE, so it is poorly learned
  whenever one of them is held out (SS recall 0.27 on the blind wells).
* Mudstone (MS) is rare in the blind wells (21 samples) and confused with SiSh and WS.
* PE is model-imputed for two wells, which adds uncertainty there.

## Data source

Hall, B. (2016). Facies classification using machine learning. *The Leading Edge*, 35(10),
906–909. Data: github.com/seg/2016-ml-contest (from the Kansas Geological Survey,
Dubois et al., 2007).
