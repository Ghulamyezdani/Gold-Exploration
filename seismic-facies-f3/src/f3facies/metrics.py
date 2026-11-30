"""Benchmark metrics of Alaudah et al. (2019): PA, class accuracy, MCA, FWIU, mIoU."""
from __future__ import annotations

import numpy as np


class RunningConfusion:
    def __init__(self, n_classes: int):
        self.n = n_classes
        self.cm = np.zeros((n_classes, n_classes), dtype=np.int64)

    def update(self, gt: np.ndarray, pred: np.ndarray) -> None:
        gt, pred = np.asarray(gt).ravel(), np.asarray(pred).ravel()
        m = (gt >= 0) & (gt < self.n)
        self.cm += np.bincount(self.n * gt[m].astype(np.int64) + pred[m], minlength=self.n ** 2).reshape(self.n, self.n)

    def scores(self) -> dict:
        return scores_from_confusion(self.cm)


def scores_from_confusion(cm: np.ndarray) -> dict:
    cm = cm.astype(np.float64)
    tp = np.diag(cm)
    gt_count, pred_count = cm.sum(1), cm.sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        class_acc = tp / gt_count
        iou = tp / (gt_count + pred_count - tp)
    freq = gt_count / cm.sum()
    valid = gt_count > 0
    return {
        "pixel_acc": float(tp.sum() / cm.sum()),
        "class_acc": [float(v) for v in class_acc],
        "mean_class_acc": float(np.nanmean(class_acc[valid])),
        "iou": [float(v) for v in iou],
        "mean_iou": float(np.nanmean(iou[valid])),
        "fw_iou": float(np.nansum(freq[valid] * iou[valid])),
        "confusion": cm.astype(np.int64).tolist(),
    }
