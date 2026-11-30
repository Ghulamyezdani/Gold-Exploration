"""Section and volume prediction with flip test-time augmentation and inline/crossline ensembling."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from .data import DEPTH_PAD, N_CLASSES, Normalizer
from .models import build_model


def load_checkpoint(path: str | Path, device: str = "cpu"):
    ck = torch.load(path, map_location=device, weights_only=False)
    model = build_model(ck["arch"], **ck["model_kw"])
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, Normalizer(**ck["normalizer"]), ck


def _pad_batch(x: torch.Tensor, multiple: int) -> tuple[torch.Tensor, int, int]:
    """x: (B, 1, D, W) -> padded to DEPTH_PAD rows and a width that is a multiple of `multiple`."""
    d, w = x.shape[-2:]
    pd = max(DEPTH_PAD, int(np.ceil(d / multiple) * multiple)) - d
    pw = int(np.ceil(w / multiple) * multiple) - w
    x = F.pad(x, (0, 0, 0, pd), value=0.0)  # depth: zeros, as in training
    if pw:
        mode = "reflect" if pw < w else "replicate"
        x = F.pad(x, (0, pw, 0, 0), mode=mode)
    return x, d, w


@torch.no_grad()
def predict_sections(model, sections: np.ndarray, tta: bool = True, batch: int = 8) -> np.ndarray:
    """sections: (N, depth, width) *normalised* amplitudes -> softmax probabilities (N, C, depth, width)."""
    multiple = getattr(model, "multiple", 16)
    out = np.empty((sections.shape[0], N_CLASSES) + sections.shape[1:], dtype=np.float32)
    for s in range(0, len(sections), batch):
        x = torch.from_numpy(np.ascontiguousarray(sections[s:s + batch]))[:, None]
        xp, d, w = _pad_batch(x, multiple)
        p = model(xp).softmax(1)
        if tta:
            p = 0.5 * (p + model(xp.flip(-1)).softmax(1).flip(-1))
        out[s:s + batch] = p[..., :d, :w].numpy()
    return out


def predict_volume(model, vol_norm: np.ndarray, orientations=("inline", "crossline"), tta: bool = True,
                   batch: int = 8, progress=None) -> np.ndarray:
    """Average class probabilities over inline and crossline section predictions.

    vol_norm: (n_il, n_xl, depth). Returns probabilities (n_il, n_xl, depth, C) as float16.
    Each voxel is seen in two perpendicular sections; averaging them is a cheap 3D ensemble that
    removes section-to-section flicker.
    """
    n_il, n_xl, nd = vol_norm.shape
    acc = np.zeros((n_il, n_xl, nd, N_CLASSES), dtype=np.float32)
    for orient in orientations:
        n = n_il if orient == "inline" else n_xl
        for s in range(0, n, batch):
            idx = range(s, min(n, s + batch))
            secs = (np.stack([vol_norm[i].T for i in idx]) if orient == "inline"
                    else np.stack([vol_norm[:, i].T for i in idx]))
            p = predict_sections(model, secs, tta=tta, batch=batch)  # (b, C, depth, width)
            p = p.transpose(0, 3, 2, 1)  # (b, width, depth, C)
            if orient == "inline":
                acc[s:s + len(idx)] += p
            else:
                acc[:, s:s + len(idx)] += p.transpose(1, 0, 2, 3)
            if progress:
                progress(orient, s + len(idx), n)
    return (acc / len(orientations)).astype(np.float16)
