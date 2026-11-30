"""Metrics: accuracy, macro F1, adjacent-facies accuracy, confusion matrix."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score)

from . import config as C

LABELS = list(range(1, 10))


def adjacent_accuracy(y_true, y_pred) -> float:
    """Share of samples predicted as the true facies *or* a geologic neighbour."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    ok = [p == t or p in C.ADJACENT_FACIES[t] for t, p in zip(y_true, y_pred)]
    return float(np.mean(ok))


def scores(y_true, y_pred) -> dict:
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        # Macro F1 averages over the facies present in the truth or the predictions
        # (a facies absent from a test well cannot be scored, so it is not a 0).
        "macro_f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "weighted_f1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "adjacent_accuracy": adjacent_accuracy(y_true, y_pred),
    }


def per_well_scores(df: pd.DataFrame, y_pred) -> pd.DataFrame:
    d = df[[C.WELL_COL, C.TARGET]].assign(pred=np.asarray(y_pred))
    rows = {w: scores(g[C.TARGET], g["pred"]) for w, g in d.groupby(C.WELL_COL)}
    return pd.DataFrame(rows).T


def confusion(y_true, y_pred, normalize=None) -> pd.DataFrame:
    cm = confusion_matrix(y_true, y_pred, labels=LABELS, normalize=normalize)
    return pd.DataFrame(cm, index=C.FACIES_LABELS, columns=C.FACIES_LABELS)


def report(y_true, y_pred) -> str:
    present = sorted(set(np.asarray(y_true)) | set(np.asarray(y_pred)))
    return classification_report(y_true, y_pred, labels=present,
                                 target_names=[C.FACIES[k][0] for k in present],
                                 zero_division=0, digits=3)
