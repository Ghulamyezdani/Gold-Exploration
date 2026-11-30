"""Build comparison tables and curve figures from runs/ and reports/ (run after the sweep, training and evaluation).

    python scripts/make_report.py --runs-dir runs
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from f3facies.data import CLASS_NAMES  # noqa: E402
from f3facies.viz import curves_figure  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--runs-dir", default=str(ROOT / "runs"))
ap.add_argument("--final-run", default="final")
a = ap.parse_args()
runs, rep = Path(a.runs_dir), ROOT / "reports"
(rep / "figures").mkdir(parents=True, exist_ok=True)

sweep = json.loads((rep / "sweep_results.json").read_text())
hists = {k: json.loads((runs / k / "history.json").read_text()) for k in sweep if (runs / k / "history.json").exists()}
if hists:
    curves_figure(hists, title="Sweep: validation mIoU (equal 8-epoch budget)").savefig(
        rep / "figures/sweep_curves.png", dpi=130, bbox_inches="tight")
    for k, h in hists.items():  # keep the histories in the repo (runs/ is not committed)
        (rep / "histories").mkdir(exist_ok=True)
        (rep / f"histories/{k}.json").write_text(json.dumps(h, indent=1))
fh = runs / a.final_run / "history.json"
if fh.exists():
    h = json.loads(fh.read_text())
    (rep / "histories").mkdir(exist_ok=True)
    (rep / "histories/final.json").write_text(json.dumps(h, indent=1))
    curves_figure({"final model": h}, title="Final model: validation mIoU").savefig(
        rep / "figures/final_training_curve.png", dpi=130, bbox_inches="tight")

tm = json.loads((rep / "test_metrics.json").read_text())
bench = json.loads((rep / "benchmark_reference.json").read_text())
bench["rows"] = [r for r in bench["rows"] if "published" in r["Model"]]
arch = tm["checkpoint"]["arch"]
for proto, label in [("single", "single section, no TTA"), ("ensemble", "3D ensemble + flip TTA")]:
    s = tm["combined"][proto]
    bench["rows"].append({"Model": f"This project - {arch} ({label})", "PA": round(s["pixel_acc"], 3),
                          "MCA": round(s["mean_class_acc"], 3), "FWIU": round(s["fw_iou"], 3),
                          "mIoU": round(s["mean_iou"], 3)})
(rep / "benchmark_reference.json").write_text(json.dumps(bench, indent=1))

lines = ["| Test set | Protocol | PA | MCA | FWIU | mIoU | " + " | ".join(CLASS_NAMES) + " |",
         "|---" * (6 + len(CLASS_NAMES)) + "|"]
for split in ("test1", "test2", "combined"):
    for proto in ("single", "ensemble"):
        s = tm[split][proto]
        lines.append(f"| {split} | {proto} | {s['pixel_acc']:.3f} | {s['mean_class_acc']:.3f} | {s['fw_iou']:.3f} | "
                     f"{s['mean_iou']:.3f} | " + " | ".join(f"{v:.3f}" for v in s["class_acc"]) + " |")
lines += ["", "| Sweep run | Changes vs default | Params | Val PA | Val MCA | Val mIoU |", "|---|---|---|---|---|---|"]
for k, v in sorted(sweep.items(), key=lambda kv: -kv[1]["val_miou"]):
    lines.append(f"| {k} | `{json.dumps(v['overrides'])}` | {v['params']:,} | {v['val_pa']:.3f} | "
                 f"{v['val_mca']:.3f} | {v['val_miou']:.3f} |")
(rep / "results_tables.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
