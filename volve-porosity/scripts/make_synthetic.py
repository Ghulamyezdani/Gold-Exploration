"""Generate the synthetic Volve-like data set in data/synthetic/ (about 1 minute)."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from volve.synthetic import generate  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(ROOT / "data" / "synthetic"))
ap.add_argument("--size", type=int, default=100, help="inlines = crosslines")
ap.add_argument("--seed", type=int, default=42)
a = ap.parse_args()
print(generate(a.out, a.size, a.size, a.seed))
