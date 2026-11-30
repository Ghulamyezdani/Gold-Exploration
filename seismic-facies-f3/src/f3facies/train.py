"""Train a facies segmentation CNN on the F3 training volume.

    python -m f3facies.train --config configs/unet.yaml --data-dir ../f3data/data --out runs/unet
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import torch
import yaml
from torch.utils.data import DataLoader

from .data import N_CLASSES, Normalizer, SectionPatchDataset, load_volume, spatial_split
from .inference import predict_sections
from .losses import FaciesLoss, class_weights
from .metrics import RunningConfusion
from .models import build_model, count_params

DEFAULTS = dict(
    arch="unet", base=16, depth=4, dropout=0.1,
    epochs=30, steps_per_epoch=60, batch_size=16, patch_width=256,
    lr=1e-3, weight_decay=1e-4, warmup_epochs=1,
    class_weight_power=0.5, dice=0.5, label_smoothing=0.0, augment=True,
    val_frac=0.15, val_gap=10, val_every=2, seed=42, threads=4,
)


def lr_at(epoch_float: float, cfg: dict) -> float:
    """Linear warm-up, then cosine decay to 2% of the peak learning rate."""
    if epoch_float < cfg["warmup_epochs"]:
        return cfg["lr"] * max(epoch_float / cfg["warmup_epochs"], 0.05)
    t = (epoch_float - cfg["warmup_epochs"]) / max(cfg["epochs"] - cfg["warmup_epochs"], 1e-9)
    return cfg["lr"] * (0.02 + 0.98 * 0.5 * (1 + math.cos(math.pi * min(t, 1.0))))


def evaluate_sections(model, seis_n, labels, orient="inline", stride=2, tta=False) -> dict:
    model.eval()
    cm = RunningConfusion(N_CLASSES)
    n = seis_n.shape[0] if orient == "inline" else seis_n.shape[1]
    idx = list(range(0, n, stride))
    for s in range(0, len(idx), 8):
        ii = idx[s:s + 8]
        if orient == "inline":
            x, y = np.stack([seis_n[i].T for i in ii]), np.stack([labels[i].T for i in ii])
        else:
            x, y = np.stack([seis_n[:, i].T for i in ii]), np.stack([labels[:, i].T for i in ii])
        p = predict_sections(model, x, tta=tta)
        cm.update(y, p.argmax(1))
    return cm.scores()


def train(cfg: dict, data_dir: str, out: str) -> dict:
    cfg = {**DEFAULTS, **cfg}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(cfg["seed"])
    np.random.seed(cfg["seed"])
    torch.set_num_threads(cfg["threads"])

    seis, labels = load_volume(data_dir, "train")
    tr, va = spatial_split(seis.shape[0], cfg["val_frac"], cfg["val_gap"])
    norm = Normalizer.fit(seis[tr])
    seis_n = norm(seis)
    del seis
    print(f"train inlines {tr.start}-{tr.stop - 1}, val inlines {va.start}-{va.stop - 1} "
          f"(gap {cfg['val_gap']}); normaliser mean={norm.mean:.4f} std={norm.std:.4f}", flush=True)

    ds = SectionPatchDataset(seis_n[tr], labels[tr], cfg["steps_per_epoch"] * cfg["batch_size"],
                             cfg["patch_width"], cfg["augment"], cfg["seed"])
    dl = DataLoader(ds, batch_size=cfg["batch_size"], num_workers=0)

    model_kw = dict(n_classes=N_CLASSES, base=cfg["base"], depth=cfg["depth"], dropout=cfg["dropout"])
    model = build_model(cfg["arch"], **model_kw)
    w = class_weights(labels[tr], N_CLASSES, cfg["class_weight_power"]) if cfg["class_weight_power"] else None
    crit = FaciesLoss(w, cfg["dice"], cfg["label_smoothing"])
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    print(f"{cfg['arch']}: {count_params(model):,} parameters; class weights "
          f"{None if w is None else [round(v, 2) for v in w.tolist()]}", flush=True)

    history, best, t0 = [], -1.0, time.time()
    for ep in range(cfg["epochs"]):
        model.train()
        losses = []
        for k, (x, y) in enumerate(dl):
            for g in opt.param_groups:
                g["lr"] = lr_at(ep + k / cfg["steps_per_epoch"], cfg)
            opt.zero_grad(set_to_none=True)
            loss = crit(model(x), y)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            losses.append(loss.item())
        rec = {"epoch": ep + 1, "loss": float(np.mean(losses)), "lr": opt.param_groups[0]["lr"],
               "minutes": (time.time() - t0) / 60}
        if (ep + 1) % cfg["val_every"] == 0 or ep + 1 == cfg["epochs"]:
            sc = evaluate_sections(model, seis_n[va], labels[va])
            rec.update(val_pa=sc["pixel_acc"], val_mca=sc["mean_class_acc"], val_miou=sc["mean_iou"],
                       val_fwiu=sc["fw_iou"], val_class_acc=sc["class_acc"])
            if sc["mean_iou"] > best:
                best = sc["mean_iou"]
                torch.save({"arch": cfg["arch"], "model_kw": model_kw, "state_dict": model.state_dict(),
                            "normalizer": norm.to_dict(), "config": cfg, "epoch": ep + 1,
                            "val": {k: v for k, v in sc.items() if k != "confusion"}}, out / "best.pt")
        history.append(rec)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rec.items()
                          if k != "val_class_acc"}), flush=True)
        (out / "history.json").write_text(json.dumps(history, indent=1))

    summary = {"config": cfg, "best_val_miou": best, "params": count_params(model),
               "train_minutes": (time.time() - t0) / 60}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", nargs="*", default=[], help="overrides, e.g. lr=0.003 epochs=10")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text()) or {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        cfg[k] = yaml.safe_load(v)
    train(cfg, a.data_dir, a.out)


if __name__ == "__main__":
    main()
