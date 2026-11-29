import numpy as np
import pandas as pd
import pytest

from igets.geoclean import clean_soils, parse_censored, to_ppm
from igets.grid import Grid
from igets.models.fuzzy import fuzzy_gamma, logistic_membership
from igets.models.wofe import weights
from igets.validate import success_rate


def test_parse_censored():
    assert parse_censored("<2") == (1.0, True)
    assert parse_censored(">100") == (100.0, True)
    assert parse_censored(3.5) == (3.5, False)
    assert parse_censored("4,2") == (4.2, False)
    v, f = parse_censored("n/a")
    assert np.isnan(v) and not f


def test_units_to_ppm():
    out = to_ppm(pd.Series([1000.0, 1.0]), pd.Series(["ppb", "ppm"]))
    assert np.allclose(out, [1.0, 1.0])
    with pytest.raises(ValueError):
        to_ppm(pd.Series([1.0]), pd.Series(["furlongs"]))


def test_clean_soils_reprojects_and_dedups():
    raw = pd.DataFrame({
        "sample_id": ["a", "a", "b"], "campaign": ["c"] * 3,
        "x": [750000.0, 750000.0, -84.6], "y": [1550000.0, 1550000.0, 14.0],
        "crs_epsg": ["32616", "32616", "4326"], "Au": ["<2", "<2", 0.005], "Au_unit": ["ppb", "ppb", "ppm"],
        "As_ppm": [5, 5, "<1"], "Sb_ppm": [0.3, 0.3, 0.4]})
    df, rep = clean_soils(raw, "EPSG:32616")
    assert rep["duplicates_removed"] == 1 and len(df) == 2
    assert df.loc[0, "Au_ppm"] == pytest.approx(0.001) and df.loc[0, "Au_censored"]
    assert 700000 < df.loc[1, "x"] < 800000  # lon/lat converted to UTM metres


def test_grid_indexing_roundtrip():
    g = Grid(0, 0, 1000, 500, 250, "EPSG:32616")
    assert g.shape == (2, 4)
    X, Y = g.centres()
    assert np.array_equal(g.cell_index(X, Y), np.arange(8))
    assert g.cell_index([-10], [10])[0] == -1


def test_membership_direction_and_range():
    x = np.linspace(0, 10, 101)
    up = logistic_membership(x, "increasing", 50, 10)
    down = logistic_membership(x, "decreasing", 50, 10)
    assert np.all(np.diff(up) >= 0) and np.all(np.diff(down) <= 0)
    assert up.min() >= 0 and up.max() <= 1


def test_fuzzy_gamma_bounds():
    a, b = np.array([0.2, 0.9]), np.array([0.5, 0.8])
    prod, alg_sum = a * b, 1 - (1 - a) * (1 - b)
    g = fuzzy_gamma([a, b], 0.5)
    assert np.all(g >= prod - 1e-12) and np.all(g <= alg_sum + 1e-12)
    assert np.allclose(fuzzy_gamma([a, b], 0.0), prod)
    assert np.allclose(fuzzy_gamma([a, b], 1.0), alg_sum)


def test_wofe_positive_association():
    B = np.array([1] * 10 + [0] * 90)
    D = np.array([1] * 8 + [0] * 2 + [1] * 2 + [0] * 88)
    w = weights(B, D)
    assert w["W+"] > 0 and w["W-"] < 0 and w["C"] > 0


def test_success_rate_perfect_model():
    score = np.arange(100, dtype=float)
    pos = (score >= 90).astype(int)
    a, c = success_rate(score, pos, np.ones(100, bool))
    assert c[9] == 1.0  # all positives captured in the top 10 % of area
