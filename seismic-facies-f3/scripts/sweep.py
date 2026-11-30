"""Run the sweep in configs/sweep.yaml and write reports/sweep_results.json.

    python scripts/sweep.py --data-dir /path/to/data --runs-dir runs
"""
import argparse, json, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from f3facies.train import train  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data-dir", required=True)
ap.add_argument("--runs-dir", default=str(ROOT / "runs"))
ap.add_argument("--only", nargs="*")
a = ap.parse_args()

base = yaml.safe_load((ROOT / "configs/base.yaml").read_text())
sweep = yaml.safe_load((ROOT / "configs/sweep.yaml").read_text())
out_json = ROOT / "reports/sweep_results.json"
results = json.loads(out_json.read_text()) if out_json.exists() else {}
for name, over in sweep["runs"].items():
    if a.only and name not in a.only:
        continue
    cfg = {**base, "epochs": sweep["epochs"], "val_every": sweep["val_every"], **over}
    print(f"\n=== {name}: {over}", flush=True)
    s = train(cfg, a.data_dir, f"{a.runs_dir}/{name}")
    hist = json.loads(Path(f"{a.runs_dir}/{name}/history.json").read_text())
    best = max((h for h in hist if "val_miou" in h), key=lambda h: h["val_miou"])
    results[name] = {"overrides": over, "params": s["params"], "minutes": round(s["train_minutes"], 1),
                     **{k: best[k] for k in ("epoch", "val_pa", "val_mca", "val_fwiu", "val_miou", "val_class_acc")}}
    out_json.write_text(json.dumps(results, indent=1))
print(json.dumps({k: round(v["val_miou"], 4) for k, v in results.items()}, indent=1))
