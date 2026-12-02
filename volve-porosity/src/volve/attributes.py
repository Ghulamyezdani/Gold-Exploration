"""Phase 4a: seismic attributes. All functions work along the last (time) axis of any array."""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter, uniform_filter1d
from scipy.signal import hilbert


def analytic(x):
    return hilbert(np.asarray(x, np.float64), axis=-1)


def envelope(x):
    return np.abs(analytic(x))


def inst_phase(x):
    return np.angle(analytic(x))


def inst_freq(x, dt_ms, smooth_samples: int = 5):
    """Envelope-weighted instantaneous frequency in Hz (stable on low-amplitude samples)."""
    z = analytic(x)
    # Phase change between neighbours, exact for a sinusoid (a finite-difference derivative
    # of the real/imaginary parts under-reads by sin(w dt)/(w dt)).
    dphi = np.angle(z[..., 2:] * np.conj(z[..., :-2])) / 2
    dphi = np.concatenate([dphi[..., :1], dphi, dphi[..., -1:]], axis=-1)
    e2 = np.abs(z) ** 2
    # energy-weighted smoothing keeps low-amplitude samples from producing wild values
    num = uniform_filter1d(dphi * e2, smooth_samples, axis=-1)
    den = uniform_filter1d(e2, smooth_samples, axis=-1)
    fw = num / (2 * np.pi * (dt_ms / 1000.0) * np.maximum(den, 1e-12))
    nyq = 500.0 / dt_ms
    return np.clip(fw, 0, nyq)


def rms(x, win_samples: int = 7):
    return np.sqrt(uniform_filter1d(np.asarray(x, np.float64) ** 2, win_samples, axis=-1))


def sweetness(x, dt_ms):
    return envelope(x) / np.sqrt(np.maximum(inst_freq(x, dt_ms), 1.0))


def relative_ai(x, dt_ms, lowcut_ms: float = 60.0):
    """Integrated-trace relative impedance (a simple coloured-inversion proxy).

    For small reflection coefficients r ~ 0.5 d ln(AI), so the running sum of a
    zero-phase trace approximates band-limited ln(AI). The slow trend is removed with
    a Gaussian high-pass, as absolute impedance needs a low-frequency model.
    """
    c = np.cumsum(np.asarray(x, np.float64), axis=-1)
    return c - gaussian_filter1d(c, lowcut_ms / dt_ms, axis=-1)


def coherence(cube, win_t: int = 7):
    """Semblance over a 3x3 trace neighbourhood and a win_t-sample window (needs a 3D cube)."""
    c = np.asarray(cube, np.float64)
    m = uniform_filter(c, size=(3, 3, 1), mode="nearest")
    m2 = uniform_filter(c ** 2, size=(3, 3, 1), mode="nearest")
    num = uniform_filter1d(m ** 2, win_t, axis=-1)
    den = uniform_filter1d(m2, win_t, axis=-1)
    return np.clip(num / np.maximum(den, 1e-12), 0, 1)


ATTRIBUTES = ["amplitude", "envelope", "inst_phase", "cos_phase", "inst_freq", "rms", "sweetness", "rel_ai", "coherence"]


def compute_all(data: np.ndarray, dt_ms: float) -> dict[str, np.ndarray]:
    """All attributes for a cube [il, xl, t] (or a single trace if 1D: coherence is skipped)."""
    out = {
        "amplitude": np.asarray(data, np.float32),
        "envelope": envelope(data).astype(np.float32),
        "inst_phase": inst_phase(data).astype(np.float32),
        # phase is circular (-pi == +pi); its cosine is the ML-friendly version
        "cos_phase": np.cos(inst_phase(data)).astype(np.float32),
        "inst_freq": inst_freq(data, dt_ms).astype(np.float32),
        "rms": rms(data).astype(np.float32),
        "sweetness": sweetness(data, dt_ms).astype(np.float32),
        "rel_ai": relative_ai(data, dt_ms).astype(np.float32),
    }
    if np.ndim(data) == 3:
        out["coherence"] = coherence(data).astype(np.float32)
    return out
