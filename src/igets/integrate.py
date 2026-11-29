"""Combine the three approaches into prospectivity + confidence (workflow step 7).

* Each score is converted to a percentile rank (0-1) so the scales are comparable.
* Prospectivity = weighted mean of the three ranks; weights come from each method's validation skill
  (AUC - 0.5), so a method that does not beat random gets almost no say.
* Confidence = agreement between the three methods (low spread = high confidence), combined with the
  ML ensemble's own uncertainty.  Slide 5: "Higher when the three approaches agree, lower when they conflict."
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .validate import pct_rank


def combine(scores: dict, aucs: dict, ml_std: np.ndarray, valid: np.ndarray) -> tuple[pd.DataFrame, dict]:
    ranks = {k: pct_rank(v, valid) for k, v in scores.items()}
    raw_w = {k: max(aucs[k] - 0.5, 0.02) for k in scores}
    tot = sum(raw_w.values())
    w = {k: v / tot for k, v in raw_w.items()}
    R = np.vstack([ranks[k] for k in scores])
    prosp = sum(w[k] * ranks[k] for k in scores)
    with np.errstate(invalid="ignore"):
        agreement = np.clip(1.0 - np.nanstd(R, axis=0) / 0.5, 0, 1)
    # relative ML uncertainty (bootstrap spread / mean), so high-probability cells are not penalised
    # just because their absolute spread is larger
    rel = ml_std / (scores["ml"] + 0.05)
    unc = pct_rank(rel, valid)
    confidence = 0.7 * agreement + 0.3 * (1.0 - unc)
    out = pd.DataFrame({f"rank_{k}": ranks[k] for k in scores})
    out["prospectivity"] = prosp
    out["agreement"] = agreement
    out["confidence"] = confidence
    out["confidence_class"] = pd.cut(confidence, [-1, 0.55, 0.75, 2], labels=["Low", "Medium", "High"])
    return out, w
