#!/usr/bin/env bash
# Download the F3 facies benchmark (Alaudah et al., 2019) from Zenodo record 3755060 (~1 GB zip, 2.2 GB unpacked).
# Usage: bash scripts/download_data.sh [target_dir]   -> target_dir/data/{train,test_once}/*.npy
set -euo pipefail
TARGET="${1:-data_f3}"
mkdir -p "$TARGET"
curl -L --retry 5 -C - -o "$TARGET/data.zip" "https://zenodo.org/api/records/3755060/files/data.zip/content"
unzip -o -q "$TARGET/data.zip" -d "$TARGET"
rm "$TARGET/data.zip"
find "$TARGET/data" -name "*.npy" -exec ls -lh {} \;
