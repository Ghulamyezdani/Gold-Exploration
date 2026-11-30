"""Losses for the imbalanced facies problem (Scruff ~3%, Zechstein ~1.5% of training pixels)."""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

IGNORE = 255


def class_weights(labels: np.ndarray, n_classes: int, power: float = 0.5) -> torch.Tensor:
    """Inverse-frequency weights softened by `power` (0.5 = inverse square root), mean-normalised to 1."""
    freq = np.bincount(labels.ravel(), minlength=n_classes).astype(np.float64)
    freq = freq / freq.sum()
    w = (1.0 / np.maximum(freq, 1e-6)) ** power
    return torch.tensor(w / w.mean(), dtype=torch.float32)


def soft_dice_loss(logits: torch.Tensor, target: torch.Tensor, eps: float = 1.0) -> torch.Tensor:
    n = logits.shape[1]
    valid = (target != IGNORE).unsqueeze(1).float()
    prob = logits.softmax(1) * valid
    onehot = F.one_hot(target.clamp(max=n - 1), n).permute(0, 3, 1, 2).float() * valid
    inter = (prob * onehot).sum((0, 2, 3))
    denom = prob.sum((0, 2, 3)) + onehot.sum((0, 2, 3))
    return 1 - ((2 * inter + eps) / (denom + eps)).mean()


class FaciesLoss(nn.Module):
    """Cross-entropy (optionally class-weighted, label-smoothed) + optional soft Dice."""

    def __init__(self, weights: torch.Tensor | None = None, dice: float = 0.0, smoothing: float = 0.0):
        super().__init__()
        self.ce = nn.CrossEntropyLoss(weight=weights, ignore_index=IGNORE, label_smoothing=smoothing)
        self.dice = dice

    def forward(self, logits, target):
        loss = self.ce(logits, target)
        if self.dice:
            loss = loss + self.dice * soft_dice_loss(logits, target)
        return loss
