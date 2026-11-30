"""Predict facies for a new well with a trained model.

    python scripts/predict.py path/to/new_well.csv --model models/RandomForest.joblib

The CSV needs: Well Name, Depth, Formation, GR, ILD_log10, DeltaPHI, PHIND, PE
(PE may be empty - it is imputed), NM_M, RELPOS. Writes <input>_predicted.csv.
"""
import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lithofacies import config as C  # noqa: E402


def main(csv, model):
    df = pd.read_csv(csv).sort_values([C.WELL_COL, C.DEPTH], kind="stable").reset_index(drop=True)
    pipe = joblib.load(model)
    df["Predicted_Facies"] = pipe.predict(df)
    df["Predicted_Label"] = df["Predicted_Facies"].map(lambda k: C.FACIES[k][0])
    out = Path(csv).with_name(Path(csv).stem + "_predicted.csv")
    df.to_csv(out, index=False)
    print(f"Wrote {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--model", default=str(C.MODEL_DIR / "RandomForest.joblib"))
    main(**vars(ap.parse_args()))
