"""Run phases 1-6:  python scripts/run_pipeline.py --config config/synthetic.yaml"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from volve.pipeline import run  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--config", default=str(ROOT / "config" / "synthetic.yaml"))
run(ap.parse_args().config)
