"""Phase 1 helper for the REAL download: summarise every LAS file and the SEG-Y header.

    python scripts/inventory.py --las data/raw/well_logs_las --segy data/raw/seismic/<file>.segy

Prints/writes which curves each well has and the seismic geometry, before you build a config.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from volve import io  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--las", help="folder of LAS files")
ap.add_argument("--segy", help="post-stack SEG-Y file")
ap.add_argument("--iline", type=int, default=189)
ap.add_argument("--xline", type=int, default=193)
ap.add_argument("--out", default=str(ROOT / "data" / "processed"))
a = ap.parse_args()
Path(a.out).mkdir(parents=True, exist_ok=True)

if a.las:
    import lasio

    rows = []
    for p in sorted(Path(a.las).glob("*.[lL][aA][sS]")):
        las = lasio.read(str(p), ignore_data=False)
        name, df = io.read_las(p)
        rows.append({"file": p.name, "well": name, "md_min_m": df["MD"].min(), "md_max_m": df["MD"].max(),
                     "all_mnemonics": " ".join(c.mnemonic for c in las.curves),
                     **{c: (c in df and df[c].notna().mean() > 0.3) for c in ["GR", "RHOB", "NPHI", "DT", "DTS", "RT", "CALI", "PHIF_CPI"]}})
    inv = pd.DataFrame(rows)
    inv.to_csv(Path(a.out) / "well_inventory_raw.csv", index=False)
    print(inv.drop(columns="all_mnemonics").to_string(index=False))
    print("\nUnmapped mnemonics? Add them under `aliases:` in the config.")

if a.segy:
    s = io.segy_summary(a.segy, a.iline, a.xline)
    io.save_json(s, Path(a.out) / "seismic_header.json")
    for k, v in s.items():
        print(f"{k:16s} {v}")
