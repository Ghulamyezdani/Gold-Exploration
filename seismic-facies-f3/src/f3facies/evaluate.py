"""Evaluate a checkpoint on the F3 test sets (test1, test2) and export figures and the app's demo bundle.

    python -m f3facies.evaluate --ckpt models/final.pt --data-dir ../f3data/data --out reports

Two protocols are reported:
* ``single``   - every inline AND crossline section predicted independently, no test-time augmentation
                 (the protocol of the Alaudah et al. 2019 benchmark; each voxel is scored twice).
* ``ensemble`` - per voxel, softmax averaged over its inline section, its crossline section and their
                 left-right flips (4 views), then argmax; scored once per voxel.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from .data import N_CLASSES, load_volume
from .inference import load_checkpoint, predict_volume
from .metrics import RunningConfusion
from .viz import confusion_figure, per_class_figure, section_panel

# Sections exported for the live app (orientation, index); chosen to cover both test blocks.
DEMO_SECTIONS = {
    "test1": [("inline", 20), ("inline", 100), ("inline", 180), ("crossline", 150), ("crossline", 400),
              ("crossline", 650)],
    "test2": [("inline", 100), ("inline", 300), ("inline", 550), ("crossline", 50), ("crossline", 150)],
}


def evaluate(ckpt: str, data_dir: str, out: str, demo_dir: str | None = None, threads: int = 4) -> dict:
    torch.set_num_threads(threads)
    out = Path(out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    model, norm, ck = load_checkpoint(ckpt)
    results, totals = {}, {"single": RunningConfusion(N_CLASSES), "ensemble": RunningConfusion(N_CLASSES)}
    demo = {}
    for split in ("test1", "test2"):
        t0 = time.time()
        seis, labels = load_volume(data_dir, split)
        vn = norm(seis)
        p_il = predict_volume(model, vn, ("inline",), tta=False)
        p_xl = predict_volume(model, vn, ("crossline",), tta=False)
        single = RunningConfusion(N_CLASSES)
        for p in (p_il, p_xl):
            single.update(labels, p.argmax(-1))
        p_il_f = predict_volume(model, vn, ("inline",), tta=True)
        p_xl_f = predict_volume(model, vn, ("crossline",), tta=True)
        del p_il, p_xl
        prob = (p_il_f.astype(np.float32) + p_xl_f.astype(np.float32)) / 2
        del p_il_f, p_xl_f
        pred = prob.argmax(-1).astype(np.uint8)
        conf = prob.max(-1)
        del prob
        ens = RunningConfusion(N_CLASSES)
        ens.update(labels, pred)
        totals["single"].cm += single.cm
        totals["ensemble"].cm += ens.cm
        results[split] = {"single": single.scores(), "ensemble": ens.scores(), "shape": list(labels.shape),
                          "minutes": (time.time() - t0) / 60}
        print(split, {k: round(results[split][k]["mean_iou"], 4) for k in ("single", "ensemble")},
              f"{results[split]['minutes']:.1f} min", flush=True)

        for orient, idx in DEMO_SECTIONS[split][:2]:
            sl = (idx, slice(None)) if orient == "inline" else (slice(None), idx)
            fig = section_panel(vn[sl].T, labels[sl].T, pred[sl].T, f"{split} {orient} {idx}", conf[sl].T)
            fig.savefig(out / f"figures/section_{split}_{orient}_{idx}.png", dpi=130, bbox_inches="tight")
        demo[split] = {"pred": pred, "labels": labels, "conf": (np.clip(conf, 0, 1) * 255).astype(np.uint8),
                       "sections": {f"{o}_{i}": (seis[i] if o == "inline" else seis[:, i]).T.astype(np.float16)
                                    for o, i in DEMO_SECTIONS[split]}}
        del seis, vn

    results["combined"] = {k: v.scores() for k, v in totals.items()}
    results["checkpoint"] = {"arch": ck["arch"], "model_kw": ck["model_kw"], "epoch": ck["epoch"], "val": ck["val"]}
    (out / "test_metrics.json").write_text(json.dumps(results, indent=1))

    comb = results["combined"]
    confusion_figure(comb["ensemble"]["confusion"], "Test1 + Test2 confusion (row-normalised)").savefig(
        out / "figures/confusion_test.png", dpi=130, bbox_inches="tight")
    per_class_figure({"Test 1": results["test1"]["ensemble"], "Test 2": results["test2"]["ensemble"],
                      "Combined": comb["ensemble"]}).savefig(out / "figures/per_class_iou.png", dpi=130,
                                                              bbox_inches="tight")
    if demo_dir:
        export_demo(demo, Path(demo_dir))
    return results


def export_demo(demo: dict, demo_dir: Path) -> None:
    """Small files the Streamlit app ships with (raw amplitudes for a few sections; labels, predictions and
    confidence for the full test volumes as compressed uint8)."""
    demo_dir.mkdir(parents=True, exist_ok=True)
    for split, d in demo.items():
        np.savez_compressed(demo_dir / f"{split}_sections.npz", **d["sections"],
                            **{f"label_{k}": (d["labels"][int(k.split('_')[1])] if k.startswith("inline")
                                              else d["labels"][:, int(k.split('_')[1])]).T
                               for k in d["sections"]})
        np.savez_compressed(demo_dir / f"{split}_volume_pred.npz", pred=d["pred"], labels=d["labels"],
                            conf=d["conf"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", default="reports")
    ap.add_argument("--demo-dir", default=None)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    r = evaluate(a.ckpt, a.data_dir, a.out, a.demo_dir, a.threads)
    for k in ("single", "ensemble"):
        s = r["combined"][k]
        print(f"combined {k}: PA {s['pixel_acc']:.4f} MCA {s['mean_class_acc']:.4f} "
              f"FWIU {s['fw_iou']:.4f} mIoU {s['mean_iou']:.4f}")


if __name__ == "__main__":
    main()
