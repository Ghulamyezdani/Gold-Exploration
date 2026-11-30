"""Project-wide constants: paths, column names, facies labels and colours."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RAW_CSV = DATA_DIR / "raw" / "facies_vectors.csv"
REPORTS_DIR = ROOT / "reports"
FIG_DIR = REPORTS_DIR / "figures"
MODEL_DIR = ROOT / "models"

DATA_URL = "https://raw.githubusercontent.com/seg/2016-ml-contest/master/facies_vectors.csv"

RANDOM_STATE = 42

WELL_COL = "Well Name"
TARGET = "Facies"
DEPTH = "Depth"

# The five wireline logs and two geologic constraining variables of the dataset.
LOGS = ["GR", "ILD_log10", "DeltaPHI", "PHIND", "PE"]
GEO = ["NM_M", "RELPOS"]

# Recruit F9 is not a real well: it is a "pseudo-well" built from core
# observations of facies 9 (phylloid-algal bafflestone) to boost that class.
PSEUDO_WELL = "Recruit F9"

# Two wells kept completely out of training and tuning (blind test).
BLIND_WELLS = ["SHANKLE", "LUKE G U"]

FACIES = {
    1: ("SS", "Nonmarine sandstone"),
    2: ("CSiS", "Nonmarine coarse siltstone"),
    3: ("FSiS", "Nonmarine fine siltstone"),
    4: ("SiSh", "Marine siltstone and shale"),
    5: ("MS", "Mudstone (limestone)"),
    6: ("WS", "Wackestone (limestone)"),
    7: ("D", "Dolomite"),
    8: ("PS", "Packstone-grainstone (limestone)"),
    9: ("BS", "Phylloid-algal bafflestone (limestone)"),
}
FACIES_LABELS = [FACIES[k][0] for k in sorted(FACIES)]
FACIES_COLORS = ["#F4D03F", "#F5B041", "#DC7633", "#6E2C00", "#1B4F72",
                 "#2E86C1", "#AED6F1", "#A569BD", "#196F3D"]

# Facies that are geologically adjacent (a misclassification into one of
# these is a "near miss"). Taken from the SEG 2016 contest definition.
ADJACENT_FACIES = {
    1: [2], 2: [1, 3], 3: [2], 4: [5], 5: [4, 6],
    6: [5, 7], 7: [6, 8], 8: [6, 7, 9], 9: [7, 8],
}
