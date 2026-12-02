import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from volve import attributes, io, modelling, petrophysics, training, welltie  # noqa: E402


def test_minimum_curvature_vertical_and_straight():
    md = np.arange(0, 1000, 30.0)
    n, e, tvd = petrophysics.minimum_curvature(md, np.zeros_like(md), np.zeros_like(md))
    assert np.allclose(tvd, md) and np.allclose(n, 0) and np.allclose(e, 0)
    n, e, tvd = petrophysics.minimum_curvature(md, np.full_like(md, 60.0), np.full_like(md, 90.0))
    assert np.allclose(tvd[-1], md[-1] * 0.5) and np.allclose(e[-1], md[-1] * np.sin(np.radians(60)))


def test_density_porosity_and_vsh():
    assert petrophysics.density_porosity(2.65) == pytest.approx(0)
    assert petrophysics.density_porosity(1.0) == pytest.approx(1)
    assert petrophysics.vshale_gr([30, 75, 120], 30, 120).tolist() == pytest.approx([0, 0.5, 1])


def test_archie_water_zone():
    # Sw = 1 when Rt = Rw / phi^2
    assert petrophysics.archie_sw(0.07 / 0.2 ** 2, 0.2, 0.07) == pytest.approx(1.0)


def test_envelope_and_freq_of_sine():
    dt = 2.0
    t = np.arange(0, 1000, dt) / 1000
    x = np.sin(2 * np.pi * 30 * t)
    mid = slice(100, -100)
    assert np.allclose(attributes.envelope(x)[mid], 1, atol=0.02)
    assert np.allclose(attributes.inst_freq(x, dt)[mid], 30, atol=0.5)


def test_coherence_high_for_identical_traces():
    tr = np.random.default_rng(0).normal(size=100)
    cube = np.broadcast_to(tr, (5, 5, 100))
    assert attributes.coherence(cube)[2, 2, 10:-10].min() > 0.99


def test_best_shift_recovers_known_shift():
    _, w = welltie.ricker(25, 1.0)
    rc = np.zeros(400)
    rc[[80, 150, 230, 300]] = [1, -0.6, 0.8, -1]
    t = np.arange(400.0)
    syn = np.convolve(rc, w, "same")
    seis = np.interp(t - 7, t, syn)  # seismic is 7 ms later
    shift, cc, _ = welltie.best_shift(t, syn, t, seis, 20)
    assert shift == pytest.approx(7) and cc > 0.99


def test_upscaling_averages_window():
    twt = np.arange(0, 100, 0.1)
    v = (twt // 10 % 2).astype(float)  # 10 ms blocks of 0 and 1
    mean, cov = training.upscale_to_samples(twt, v, np.array([10.0, 50.0]), 20)
    assert mean == pytest.approx([0.5, 0.5], abs=0.02) and (cov == 1).all()


def test_blind_cv_never_trains_on_test_well():
    rng = np.random.default_rng(0)
    t = pd.DataFrame({"well": np.repeat(list("ABCD"), 25), "twt": np.tile(np.arange(25), 4), "md": 0.0,
                      "rel_ai": rng.normal(size=100), "f2": rng.normal(size=100)})
    t["PHIE"] = 0.2 + 0.02 * t["rel_ai"]
    seen = []

    class Spy(modelling.LinearRegression):
        def fit(self, X, y):
            seen.append(len(y))
            return super().fit(X, y)

    m, oof = modelling.blind_well_cv(t, {"spy": (Spy(), ["rel_ai"])})
    assert seen == [75] * 4 and set(m["blind_well"]) == set("ABCD")
    assert np.allclose(oof["spy"], t["PHIE"])


def test_segy_roundtrip(tmp_path):
    il, xl, s = np.arange(10, 14), np.arange(20, 25), np.arange(1000, 1040, 4.0)
    X, Y = np.meshgrid(xl * 25.0, il * 25.0)
    data = np.random.default_rng(1).normal(size=(4, 5, 10)).astype(np.float32)
    p = tmp_path / "t.sgy"
    io.write_segy(p, data, il, xl, s, X, Y)
    c = io.load_cube(p)
    assert np.allclose(c.data, data) and np.allclose(c.samples, s)
    i, j = c.index_of(X[2, 3], Y[2, 3])
    assert (int(i), int(j)) == (2, 3)
    c2 = io.load_cube(p, il_range=(11, 12), t_range=(1008, 1020))
    assert c2.data.shape == (2, 5, 4)


def test_las_roundtrip(tmp_path):
    df = pd.DataFrame({"MD": np.arange(1000, 1010, 0.5), "GR": 50.0, "RHOB": 2300.0, "DT": np.nan})
    io.write_las(tmp_path / "w.las", "W-1", df, {"RHOB": "kg/m3"})
    name, out = io.read_las(tmp_path / "w.las")
    assert name == "W-1" and out["RHOB"].iloc[0] == pytest.approx(2.3) and out["DT"].isna().all()
