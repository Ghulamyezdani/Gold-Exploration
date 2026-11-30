"""Netherlands F3 facies data: loading, normalisation, spatial split, patch sampling and augmentation.

Volumes from Alaudah et al. (2019) are stored as (inline, crossline, depth) arrays.
A 2D *section* is either an inline slice  vol[i, :, :]  -> (crossline, depth)
or a crossline slice                       vol[:, x, :]  -> (inline, depth).
Internally every section is transposed to (depth, width) so depth is the image "height".
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import Dataset

CLASS_NAMES = [
    "Upper North Sea",
    "Middle North Sea",
    "Lower North Sea",
    "Rijnland / Chalk",
    "Scruff",
    "Zechstein",
]
N_CLASSES = len(CLASS_NAMES)
# Colour per facies (top -> bottom of the stratigraphy). Validated categorical order: adjacent facies
# pairs pass colour-vision-deficiency separation checks; figures always carry a legend as well.
CLASS_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]

DEPTH_PAD = 256  # 255 samples padded to 256 so the U-Net can downsample 4x cleanly.


def load_volume(data_dir: str | Path, split: str) -> tuple[np.ndarray, np.ndarray]:
    """split in {"train", "test1", "test2"}. Returns float32 seismic and uint8 labels."""
    data_dir = Path(data_dir)
    if split == "train":
        s, l = data_dir / "train/train_seismic.npy", data_dir / "train/train_labels.npy"
    else:
        s, l = data_dir / f"test_once/{split}_seismic.npy", data_dir / f"test_once/{split}_labels.npy"
    return np.load(s).astype(np.float32), np.load(l).astype(np.uint8)


@dataclass
class Normalizer:
    """Zero-mean / unit-std scaling using *training* statistics only, then clipping outliers."""

    mean: float
    std: float
    clip: float = 4.0

    @classmethod
    def fit(cls, vol: np.ndarray) -> "Normalizer":
        sample = vol[::3, ::3, :]
        return cls(float(sample.mean()), float(sample.std()))

    def __call__(self, x: np.ndarray) -> np.ndarray:
        return np.clip((x - self.mean) / self.std, -self.clip, self.clip).astype(np.float32)

    def to_dict(self) -> dict:
        return {"mean": self.mean, "std": self.std, "clip": self.clip}


def spatial_split(n_inlines: int, val_frac: float = 0.15, gap: int = 10) -> tuple[slice, slice]:
    """Hold out a contiguous block of inlines at the end of the survey for validation.

    A gap of `gap` inlines between the blocks stops neighbouring, near-identical sections from leaking
    information (random section splits score unrealistically high in seismic because adjacent slices
    are almost copies of each other).
    """
    n_val = int(round(n_inlines * val_frac))
    val = slice(n_inlines - n_val, n_inlines)
    train = slice(0, n_inlines - n_val - gap)
    return train, val


def get_section(vol: np.ndarray, orient: str, idx: int) -> np.ndarray:
    """Return a (depth, width) section."""
    sec = vol[idx, :, :] if orient == "inline" else vol[:, idx, :]
    return np.ascontiguousarray(sec.T)


def pad_depth(x: np.ndarray, target: int = DEPTH_PAD, value=0) -> np.ndarray:
    pad = target - x.shape[0]
    if pad <= 0:
        return x
    mode = "reflect" if value is None else "constant"
    kw = {} if value is None else {"constant_values": value}
    return np.pad(x, ((0, pad), (0, 0)), mode=mode, **kw)


class SectionPatchDataset(Dataset):
    """Random full-depth patches cut from inline and crossline sections of a (sub)volume.

    Patch extraction: each item picks an orientation (weighted by the number of sections), a section,
    and a random horizontal window of `width` traces. Full depth is always kept because facies are
    strongly depth-ordered and the model needs that vertical context.
    """

    def __init__(self, seis: np.ndarray, labels: np.ndarray, n_items: int, width: int = 256,
                 augment: bool = True, seed: int = 0):
        self.seis, self.labels = seis, labels
        self.n_items, self.width, self.augment = n_items, width, augment
        self.rng = np.random.default_rng(seed)
        n_il, n_xl, _ = seis.shape
        self.choices = [("inline", i) for i in range(n_il) if n_xl >= width]
        self.choices += [("crossline", x) for x in range(n_xl) if n_il >= width]
        if not self.choices:
            raise ValueError("Volume is narrower than the patch width in both directions")

    def __len__(self) -> int:
        return self.n_items

    def __getitem__(self, _):
        rng = self.rng
        orient, idx = self.choices[rng.integers(len(self.choices))]
        x, y = get_section(self.seis, orient, idx), get_section(self.labels, orient, idx)
        w0 = rng.integers(0, x.shape[1] - self.width + 1)
        x, y = x[:, w0:w0 + self.width], y[:, w0:w0 + self.width]
        if self.augment:
            x, y = augment_pair(x, y, rng)
        x = pad_depth(x, value=0.0)
        y = pad_depth(y, value=255)  # 255 = ignore index in the loss
        return torch.from_numpy(x[None].copy()), torch.from_numpy(y.astype(np.int64))


def augment_pair(x: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Geologically plausible augmentation only.

    * left-right flip (layers dip either way; a vertical flip would break the stratigraphic order)
    * amplitude gain (acquisition / processing differences)
    * additive Gaussian noise
    * small horizontal stretch (changes apparent dip and feature width)
    """
    if rng.random() < 0.5:
        x, y = x[:, ::-1], y[:, ::-1]
    x = x * rng.uniform(0.8, 1.2)
    if rng.random() < 0.5:
        x = x + rng.normal(0, rng.uniform(0.02, 0.15), x.shape).astype(np.float32)
    if rng.random() < 0.3:
        w = x.shape[1]
        f = rng.uniform(0.8, 1.0)  # zoom in: sample a narrower window and stretch it to full width
        n = max(8, int(w * f))
        s = rng.integers(0, w - n + 1)
        cols = np.clip(np.round(np.linspace(s, s + n - 1, w)).astype(int), 0, w - 1)
        lin = np.linspace(s, s + n - 1, w)
        lo = np.floor(lin).astype(int)
        hi = np.clip(lo + 1, 0, w - 1)
        t = (lin - lo).astype(np.float32)
        x = x[:, lo] * (1 - t) + x[:, hi] * t
        y = y[:, cols]
    return np.ascontiguousarray(x, dtype=np.float32), np.ascontiguousarray(y)
