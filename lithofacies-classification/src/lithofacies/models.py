"""The four benchmarked classifiers, each wrapped in a leakage-safe pipeline."""
from __future__ import annotations

import numpy as np
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from xgboost import XGBClassifier

from . import config as C
from .features import PEImputer, RawFeatures, WellLogFeatures

MODEL_NAMES = ["LogisticRegression", "SVM", "RandomForest", "XGBoost"]


class XGBFacies(XGBClassifier):
    """XGBoost expects labels 0..8; facies are 1..9. Shift in and out.

    Also applies balanced sample weights (XGBoost has no class_weight option),
    so rare facies such as dolomite are not ignored - this targets macro F1.
    """

    def fit(self, X, y, **kw):
        y = np.asarray(y)
        kw.setdefault("sample_weight", compute_sample_weight("balanced", y))
        return super().fit(X, y - 1, **kw)

    def predict(self, X, **kw):
        return super().predict(X, **kw) + 1


def make_estimator(name: str):
    if name == "LogisticRegression":
        return LogisticRegression(C=1.0, max_iter=5000, class_weight="balanced")
    if name == "SVM":
        return SVC(C=10, gamma="scale", kernel="rbf", class_weight="balanced",
                   random_state=C.RANDOM_STATE)
    if name == "RandomForest":
        return RandomForestClassifier(n_estimators=500, min_samples_leaf=1,
                                      class_weight="balanced_subsample", n_jobs=-1,
                                      random_state=C.RANDOM_STATE)
    if name == "XGBoost":
        return XGBFacies(n_estimators=400, learning_rate=0.05, max_depth=4,
                         subsample=0.8, colsample_bytree=0.7, tree_method="hist",
                         n_jobs=4, random_state=C.RANDOM_STATE, verbosity=0)
    raise ValueError(name)


def make_pipeline(name: str, engineered: bool = True, **feat_kw) -> Pipeline:
    feats = WellLogFeatures(**feat_kw) if engineered else RawFeatures()
    steps = [("pe", PEImputer()), ("features", feats)]
    if name in ("LogisticRegression", "SVM"):
        steps.append(("scale", StandardScaler()))
    steps.append(("clf", make_estimator(name)))
    return Pipeline(steps)


# Search spaces for RandomizedSearchCV (prefix clf__ = classifier parameter).
PARAM_SPACES = {
    "LogisticRegression": {"clf__C": [0.01, 0.03, 0.1, 0.3, 1, 3, 10]},
    "SVM": {"clf__C": [0.3, 1, 3, 10, 30, 100],
            "clf__gamma": ["scale", 0.003, 0.01, 0.03, 0.1]},
    "RandomForest": {"clf__n_estimators": [300, 500, 800],
                     "clf__max_features": ["sqrt", 0.2, 0.35, 0.5],
                     "clf__min_samples_leaf": [1, 2, 4, 8],
                     "clf__max_depth": [None, 12, 20]},
    "XGBoost": {"clf__n_estimators": [200, 400, 700],
                "clf__learning_rate": [0.02, 0.05, 0.1],
                "clf__max_depth": [3, 4, 6, 8],
                "clf__min_child_weight": [1, 3, 5],
                "clf__subsample": [0.6, 0.8, 1.0],
                "clf__colsample_bytree": [0.3, 0.5, 0.7],
                "clf__reg_lambda": [1, 3, 10]},
}
