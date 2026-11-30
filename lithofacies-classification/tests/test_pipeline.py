import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lithofacies import config as C, data  # noqa: E402
from lithofacies.evaluate import adjacent_accuracy, scores  # noqa: E402
from lithofacies.features import PEImputer, WellLogFeatures  # noqa: E402
from lithofacies.models import MODEL_NAMES, make_pipeline  # noqa: E402
from lithofacies.training import lowo_splits  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return data.load_raw()


def test_dataset_shape(df):
    q = data.quality_issues(df)
    assert q["rows"] == 4149
    assert q["wells"] == 10 and q["real_wells"] == 9
    assert q["pe_missing_rows"] == 917


def test_blind_split_has_no_shared_wells(df):
    tr, bl = data.split_blind(df)
    assert set(tr[C.WELL_COL]).isdisjoint(bl[C.WELL_COL])
    assert len(tr) + len(bl) == len(df)


def test_lowo_never_tests_on_pseudo_well_and_never_overlaps(df):
    tr, _ = data.split_blind(df)
    wells = tr[C.WELL_COL].to_numpy()
    for a, b in lowo_splits(tr):
        assert set(wells[a]).isdisjoint(wells[b])
        assert C.PSEUDO_WELL not in set(wells[b])
        assert C.PSEUDO_WELL in set(wells[a])


def test_pe_imputer_fills_everything(df):
    out = PEImputer(n_estimators=10).fit(df).transform(df)
    assert out["PE"].notna().all()
    assert out["PE_imputed"].sum() == 917


def test_features_do_not_mix_wells():
    a = pd.DataFrame({C.WELL_COL: ["A"] * 3 + ["B"] * 3, C.DEPTH: [1, 2, 3] * 2,
                      "GR": [0, 0, 0, 100, 100, 100], "ILD_log10": 1.0, "DeltaPHI": 1.0,
                      "PHIND": 1.0, "PE": 1.0, "NM_M": 1, "RELPOS": 0.5})
    f = WellLogFeatures(windows=(3,), lags=(1,)).fit(a).transform(a)
    assert (f.loc[:2, "GR_mean3"] == 0).all()          # well A never sees well B's 100s
    assert (f.loc[3:, "GR_up1"] == 100).all()
    assert (f["GR_grad"] == 0).all()
    assert not f.isna().any().any()


def test_metrics():
    y = np.array([1, 2, 3, 9])
    assert scores(y, y)["accuracy"] == 1.0
    assert adjacent_accuracy(y, np.array([2, 3, 2, 8])) == 1.0   # all geologic neighbours
    assert adjacent_accuracy(y, np.array([5, 5, 5, 1])) == 0.0


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_every_model_fits_and_predicts_valid_facies(df, name):
    tr, bl = data.split_blind(df)
    pred = make_pipeline(name).fit(tr, tr[C.TARGET]).predict(bl.head(200))
    assert set(np.unique(pred)) <= set(range(1, 10))
