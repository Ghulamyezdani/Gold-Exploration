"""A synthetic, Volve-*like* field for developing and testing the pipeline before the real
data is downloaded.  NOTHING here is real Volve data.

The model
---------
* Faulted dome. Top Hugin ~2,780-2,950 m TVDSS, thickness 80-140 m, a NE-SW normal fault
  with ~45 m throw. A poorer-quality lobe sits on the downthrown side, next to the fault
  (inspired by the F-1 / F-1 A story, but invented).
* Layering follows the structure: thin beds are indexed by position relative to the horizons.
* Porosity: PHI_TRUE is effective porosity; total porosity adds 0.10 x Vsh of clay-bound water.
* Rock physics (Han 1986, brine sand): Vp = 5.59 - 6.93 phit - 2.18 C  (km/s),
  rho = rho_ma (1 - phit) + rho_fl phit. Oil above the OWC lowers rho_fl.
* Seismic: AI -> reflectivity in time -> 25 Hz Ricker -> 4 ms, plus band-limited noise.
* Wells: deviated from one platform (as at Volve) plus two vertical wells, with LAS logs
  (GR, RHOB, NPHI, DT, RT, CALI, BS and the true porosity PHI_TRUE), deviation surveys,
  formation tops, check-shots (with a small datum error per well), horizons and a fault trace.
* Realistic problems: -999.25 nulls, spikes, washouts (CALI up, RHOB down).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d

from . import io
from .petrophysics import minimum_curvature
from .welltie import ricker

X0, Y0, DX = 435_000.0, 6_475_000.0, 25.0
IL0, XL0 = 10_000, 2_000
V_OVERBURDEN = 2_150.0   # average velocity from sea level to the model top (m/s)
Z_TOP, Z_BOT, DZ = 2_400.0, 3_400.0, 0.5
OWC = 2_935.0
TOP, BASE = "Hugin Fm. Top", "Hugin Fm. Base"


class SyntheticField:
    def __init__(self, n_il: int = 100, n_xl: int = 100, seed: int = 42):
        self.n_il, self.n_xl, self.rng = n_il, n_xl, np.random.default_rng(seed)
        self.L = max(n_il, n_xl) * DX
        r = self.rng
        # porosity trend map (smooth random field) on the unit square
        g = gaussian_filter(r.normal(size=(121, 121)), 12)
        g = (g - g.min()) / (g.max() - g.min())
        self._phi_map = RegularGridInterpolator((np.linspace(0, 1, 121),) * 2, 0.17 + 0.09 * g,
                                                bounds_error=False, fill_value=None)
        # 1D layer series indexed by relative position (conformable thin beds)
        h = np.linspace(-1, 2, 3001)
        self._h = h
        self._bed = gaussian_filter1d(r.normal(size=h.size), 4)
        self._bed /= np.abs(self._bed).max()
        self._shale = np.clip(gaussian_filter1d(r.normal(size=h.size), 6) * 4 - 0.6, 0, 1)
        self._over = gaussian_filter1d(r.normal(size=8001), 10)
        self._over /= np.abs(self._over).max()

    # ---------------------------------------------------------- geometry
    def uv(self, x, y):
        return (np.asarray(x) - X0) / self.L, (np.asarray(y) - Y0) / self.L

    def fault_u(self, v):
        return 0.66 - 0.25 * (v - 0.5)

    def downthrown(self, x, y):
        u, v = self.uv(x, y)
        return u > self.fault_u(v)

    def top_hugin(self, x, y):
        u, v = self.uv(x, y)
        dome = -130 * np.exp(-((u - 0.45) ** 2 + (v - 0.45) ** 2) / 0.09)
        return 2_930 + dome + 25 * v + 45 * self.downthrown(x, y)

    def thickness(self, x, y):
        u, v = self.uv(x, y)
        return 85 + 45 * (1 - u) * v + 10 * np.sin(5 * u)

    def phi_map(self, x, y):
        u, v = self.uv(x, y)
        base = self._phi_map(np.c_[np.ravel(u), np.ravel(v)]).reshape(np.shape(u))
        poor = 0.07 * np.exp(-((u - 0.78) ** 2 + (v - 0.55) ** 2) / 0.012) * self.downthrown(x, y)
        return base - poor

    # ---------------------------------------------------------- properties
    def properties(self, x, y, z):
        """Rock properties at (x, y, TVDSS). Arrays broadcast together."""
        x, y, z = np.broadcast_arrays(*(np.asarray(a, float) for a in (x, y, z)))
        top, thk = self.top_hugin(x, y), self.thickness(x, y)
        rel = (z - top) / thk
        hug = (rel >= 0) & (rel < 1)
        below = rel >= 1
        bed = np.interp(rel, self._h, self._bed)
        shale_bed = np.interp(rel, self._h, self._shale)
        over = np.interp(z - top, np.linspace(-1000, 600, 8001), self._over)

        vsh = np.where(hug, 0.10 + 0.55 * shale_bed, np.where(below, 0.45 + 0.15 * bed, 0.78 + 0.12 * over))
        phi_h = self.phi_map(x, y) * (1 - 0.9 * shale_bed) + 0.025 * bed - 0.00004 * (z - 2_900)
        phi = np.where(hug, phi_h, np.where(below, 0.06 + 0.02 * bed, 0.04 + 0.015 * over))
        phi = np.clip(phi, 0.01, 0.33)                 # EFFECTIVE porosity (the label we want)
        phit = phi + 0.10 * vsh                        # + clay-bound water = total porosity
        sw = np.where(hug & (z < OWC), 0.18 + 0.4 * vsh, 1.0)
        rho_fl = sw * 1.03 + (1 - sw) * 0.80           # oil lowers fluid density (hydrocarbon effect)
        rho_ma = 2.65 * (1 - vsh) + 2.72 * vsh
        rho = rho_ma * (1 - phit) + rho_fl * phit
        vp = (5.59 - 6.93 * phit - 2.18 * vsh) * 1000 - 120 * (1 - sw)  # small fluid effect
        return {"phi": phi, "phit": phit, "vsh": vsh, "sw": sw, "rho": rho, "vp": vp, "in_hugin": hug}

    def twt_of_depth(self, x, y, z_grid):
        """TWT (ms) for a vertical column at (x, y) on z_grid (TVDSS m, >= Z_TOP)."""
        p = self.properties(x, y, z_grid)
        dt = 2000 * np.r_[0, np.diff(z_grid)] / p["vp"]
        return 2000 * Z_TOP / V_OVERBURDEN + np.cumsum(dt), p

    # ---------------------------------------------------------- seismic
    def seismic(self, t0=2_300.0, t1=2_900.0, dt=4.0, f_hz=25.0, snr=6.0):
        ils = IL0 + np.arange(self.n_il)
        xls = XL0 + np.arange(self.n_xl)
        I, J = np.meshgrid(np.arange(self.n_il), np.arange(self.n_xl), indexing="ij")
        X, Y = X0 + J * DX, Y0 + I * DX
        z = np.arange(Z_TOP, Z_BOT + DZ, DZ)
        t_fine = np.arange(t0 - 100, t1 + 100, 0.5)
        _, w = ricker(f_hz, 0.5)
        samples = np.arange(t0, t1 + dt / 2, dt)
        data = np.zeros((self.n_il, self.n_xl, samples.size), np.float32)
        top_t = np.zeros((self.n_il, self.n_xl))
        base_t = np.zeros_like(top_t)
        truth = np.zeros_like(top_t)
        step = int(round(dt / 0.5))
        k0 = int(round((t0 - t_fine[0]) / 0.5))
        for i in range(self.n_il):
            for j in range(self.n_xl):
                x, y = X[i, j], Y[i, j]
                twt, p = self.twt_of_depth(x, y, z)
                ai = p["rho"] * p["vp"]
                ai_t = np.interp(t_fine, twt, ai)
                rc = np.r_[0, np.diff(ai_t) / (ai_t[1:] + ai_t[:-1])]
                tr = np.convolve(rc, w, mode="same")
                data[i, j] = tr[k0::step][: samples.size]
                top, thk = self.top_hugin(x, y), self.thickness(x, y)
                top_t[i, j] = np.interp(top, z, twt)
                base_t[i, j] = np.interp(top + thk, z, twt)
                truth[i, j] = p["phi"][p["in_hugin"]].mean()
        # band-limited noise
        noise = self.rng.normal(size=data.shape)
        noise = np.apply_along_axis(lambda n: np.convolve(n, w[::step], mode="same"), -1, noise)
        noise *= data.std() / noise.std() / snr
        return dict(data=(data + noise).astype(np.float32), ilines=ils, xlines=xls, samples=samples,
                    X=X, Y=Y, top_t=top_t, base_t=base_t, truth=truth)

    # ---------------------------------------------------------- wells
    def well_plan(self):
        """(name, x0, y0, kop, inc, azi). One platform plus two vertical wells. Invented names."""
        px, py = X0 + 0.45 * self.L, Y0 + 0.40 * self.L
        plan = [("SYN-F01", 10, 70), ("SYN-F01A", 32, 75), ("SYN-F04", 28, 10), ("SYN-F05", 22, 200),
                ("SYN-F11", 35, 140), ("SYN-F12", 30, 320), ("SYN-F14", 15, 260), ("SYN-F15", 38, 30)]
        wells = [(n, px, py, 2_000.0, inc, azi) for n, inc, azi in plan]
        wells += [("SYN-E1", X0 + 0.20 * self.L, Y0 + 0.75 * self.L, 0.0, 0.0, 0.0),
                  ("SYN-E2", X0 + 0.80 * self.L, Y0 + 0.20 * self.L, 0.0, 0.0, 0.0)]
        return wells

    def survey(self, kop, inc_hold, azi, td_tvd=3_150.0, build=2.5):
        md = np.arange(0, 6_000, 30.0)
        inc = np.clip((md - kop) / 30 * build, 0, inc_hold) if inc_hold > 0 else np.zeros_like(md)
        n, e, tvd = minimum_curvature(md, inc, np.full_like(md, azi))
        k = np.searchsorted(tvd, td_tvd) + 1
        return pd.DataFrame({"md": md[:k], "inc": inc[:k], "azi": azi}), n[:k], e[:k], tvd[:k]

    def make_well(self, name, x0, y0, kop, inc, azi, log_top_tvd=2_500.0):
        r = self.rng
        sv, n, e, tvd = self.survey(kop, inc, azi)
        md_top = np.interp(log_top_tvd, tvd, sv["md"])
        md = np.arange(md_top, sv["md"].iloc[-1], 0.1524)
        x, y, z = x0 + np.interp(md, sv["md"], e), y0 + np.interp(md, sv["md"], n), np.interp(md, sv["md"], tvd)
        p = self.properties(x, y, z)
        phi, vsh, sw = p["phi"], p["vsh"], p["sw"]
        nz = lambda s: r.normal(0, s, md.size)  # noqa: E731
        gr = 25 + 110 * vsh + nz(4)
        rhob = p["rho"] + nz(0.015)
        nphi = p["phit"] + 0.15 * vsh + nz(0.012)
        dt = 1e6 / (p["vp"] * 3.28084) + nz(0.8)
        rt = np.where(p["in_hugin"], 0.07 / (np.clip(phi, 0.02, None) ** 2 * sw ** 2), 1.5 + 0.5 * (1 - vsh)) * np.exp(nz(0.08))
        cali = 8.5 + np.abs(nz(0.08))
        # washouts: one in the overburden shale, sometimes one in the reservoir
        for _ in range(int(r.integers(1, 3))):
            c = r.integers(0, md.size - 300)
            sl = slice(c, c + int(r.integers(80, 250)))
            cali[sl] += r.uniform(1.2, 2.5)
            rhob[sl] -= r.uniform(0.08, 0.2)
        # spikes and nulls
        for arr in (gr, rhob, dt):
            idx = r.choice(md.size, 15, replace=False)
            arr[idx] += r.normal(0, 8, 15) * np.std(arr)
        rhob[: int(r.integers(50, 400))] = -999.25
        logs = pd.DataFrame({"MD": md, "GR": gr, "RHOB": rhob, "NPHI": nphi, "DT": dt, "RT": rt,
                             "CALI": cali, "BS": 8.5, "PHI_TRUE": phi})
        # tops (MD where the path enters / leaves the Hugin)
        h = p["in_hugin"].astype(int)
        d = np.diff(h)
        tops = []
        if (d == 1).any():
            tops.append((name, TOP, float(md[np.argmax(d == 1) + 1])))
        if (d == -1).any():
            tops.append((name, BASE, float(md[np.argmax(d == -1) + 1])))
        # check-shots: true TWT at the well position + a per-well datum error
        static = r.uniform(-8, 8)
        cs_z = np.arange(500, z.max(), 50.0)
        cs = []
        for zz in cs_z:
            xx, yy = np.interp(zz, tvd, x0 + e), np.interp(zz, tvd, y0 + n)
            if zz <= Z_TOP:
                t = 2000 * zz / V_OVERBURDEN
            else:
                zg = np.arange(Z_TOP, zz + DZ, DZ)
                t = self.twt_of_depth(xx, yy, zg)[0][-1]
            cs.append((name, zz, t + static + r.normal(0, 0.7)))
        return logs, sv.assign(well=name), tops, cs, static


def generate(out_dir: str | Path, n_il: int = 100, n_xl: int = 100, seed: int = 42) -> dict:
    """Write the full synthetic data set in the same formats the pipeline reads."""
    out = Path(out_dir)
    (out / "las").mkdir(parents=True, exist_ok=True)
    (out / "horizons").mkdir(exist_ok=True)
    f = SyntheticField(n_il, n_xl, seed)

    s = f.seismic()
    io.write_segy(out / "seismic_synthetic_time.sgy", s["data"], s["ilines"], s["xlines"], s["samples"], s["X"], s["Y"])
    r = f.rng
    for name, key in (("top_hugin", "top_t"), ("base_hugin", "base_t")):
        # interpreter picks on every 2nd line, with picking noise
        sl = (slice(None, None, 2), slice(None, None, 2))
        pd.DataFrame({"x": s["X"][sl].ravel(), "y": s["Y"][sl].ravel(),
                      "twt": (s[key][sl] + r.normal(0, 1.0, s[key][sl].shape)).ravel()}).to_csv(out / "horizons" / f"{name}.csv", index=False)
    v = np.linspace(-0.1, 1.1, 30)
    pd.DataFrame({"x": X0 + f.fault_u(v) * f.L, "y": Y0 + v * f.L}).to_csv(out / "faults.csv", index=False)
    np.save(out / "truth_phi_map.npy", s["truth"])

    heads, surveys, tops, cs, statics = [], [], [], [], {}
    units = {"GR": "gAPI", "RHOB": "g/cm3", "NPHI": "v/v", "DT": "us/ft", "RT": "ohm.m", "CALI": "in", "BS": "in", "PHI_TRUE": "v/v"}
    for name, x0, y0, kop, inc, azi in f.well_plan():
        logs, sv, tp, c, st = f.make_well(name, x0, y0, kop, inc, azi)
        io.write_las(out / "las" / f"{name}.las", name, logs, units)
        heads.append((name, x0, y0, 0.0))
        surveys.append(sv)
        tops += tp
        cs += c
        statics[name] = st
    pd.DataFrame(heads, columns=["well", "x", "y", "kb"]).to_csv(out / "wellheads.csv", index=False)
    pd.concat(surveys)[["well", "md", "inc", "azi"]].to_csv(out / "deviation.csv", index=False)
    pd.DataFrame(tops, columns=["well", "top", "md"]).to_csv(out / "tops.csv", index=False)
    pd.DataFrame(cs, columns=["well", "tvdss", "twt_ms"]).to_csv(out / "checkshots.csv", index=False)
    pd.Series(statics, name="checkshot_static_ms").to_csv(out / "truth_checkshot_statics.csv")
    return {"out_dir": str(out), "wells": len(heads)}
