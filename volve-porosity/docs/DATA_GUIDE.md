# Getting the real Volve data into the pipeline (Phase 1)

The pipeline reads **simple, open formats**. Phase 1 is downloading only what you need and
converting it to these formats. Once that's done, `config/volve.yaml` points at the files and
`python scripts/run_pipeline.py --config config/volve.yaml` runs the same code that was tested on
the synthetic field.

## 1. Download (do not download everything: ~5 TB)

1. Open the Equinor *Volve field data village download* page, accept the licence and follow its
   instructions. You get an Azure Storage link with an access token (a "SAS URL").
2. Install **AzCopy** (or Azure Storage Explorer, which is easier for browsing).
3. **List first**, then copy only the folders you need:

```bash
azcopy list "<SAS-URL>" > volve_listing.txt
```

```bash
azcopy copy "<SAS-URL-to-one-folder>" "data/raw/" --recursive
```

Quote the URL: it contains `&` and `?`. Download details change, so check the Equinor page first.

What to look for in the listing (search `volve_listing.txt`):

| You need | Look for | Notes |
|---|---|---|
| Well logs | `Well_logs` folders, `*.LAS` / `*.DLIS` | Prefer LAS. Check which wells have GR, RHOB, NPHI and DT through the Hugin |
| Equinor's interpreted logs (CPI) | LAS with `PHIF`, `VSH`, `SW` curves | A check on your own PHIE, **not** your label |
| Deviation surveys, tops, check-shots | well technical data / `Well_technical_data` | Often Excel or ASCII |
| Post-stack 3D seismic (time) | `Seismic` folders; a file named like `ST10010ZC11_PZ_PSDM_KIRCH_FULL_T.MIG_FIN.POST_STACK.3D.JS-017536.segy` | `_T` = time, `_D` = depth. Use the time volume for this workflow |
| Hugin horizons | `Geophysical_Interpretations` / horizon exports | Or pick top/base Hugin yourself in OpendTect |
| End-of-well reports | `Reports` | Core porosity to check PHIE |

The SEG-Y file is a few GB. Check its geometry before cropping:

```bash
python scripts/inventory.py --segy data/raw/seismic/<file>.segy
```

## 2. Convert to the pipeline's formats

| File (config key) | Columns / format | How to make it |
|---|---|---|
| `las_dir` | one LAS per well | DLIS → LAS: `dlisio` in Python, or export from OpendTect / Techlog / Interactive Petrophysics. Run `scripts/inventory.py --las <folder>`; add unknown mnemonics to `aliases:` in the config |
| `wellheads` | `well, x, y, kb` | Surface location in the **same CRS as the seismic** (Volve uses ED50 / UTM 31N). `kb` = depth-datum elevation above MSL (m), so TVDSS = TVD − kb |
| `deviation` | `well, md, inc, azi` | From the survey files (metres, degrees, **grid** azimuth) |
| `tops` | `well, top, md` | Keep only the top and base Hugin; put their exact names in `tops:` in the config |
| `checkshots` | `well, tvdss, twt_ms` | **Two-way** time. If the file gives one-way time, multiply by 2 |
| `top_horizon`, `base_horizon` | `x, y, twt` | OpendTect: Export → Horizon → ASCII (x, y, z in ms) |
| `segy` + `segy_bytes` | SEG-Y | Inline/crossline header bytes are usually 189/193; confirm with the inventory |

Use the **same well names** in every file. The LAS `WELL` header is the key, e.g. `15/9-F-1 A`.

## 3. Set the crop (8 GB RAM)

Set `crop.il`, `crop.xl` to a box around the wells plus about 1 km, and `crop.t_ms` to about 150 ms
above top Hugin and 150 ms below base Hugin. `scripts/run_pipeline.py` prints the crop size
in MB. Keep it under about 1 GB: each attribute is another copy.

## 4. Sanity checks before you trust a run

* `well_inventory.csv`: 6–12 wells `usable = True`.
* `petrophysics_summary.csv`: Hugin PHIE in a sensible range (about 0.15–0.30). Compare with core
  porosity in the end-of-well reports and with Equinor's `PHIF` (`phie_vs_equinor_cpi_rmse_pu`).
* `well_ties.csv`: correlation ≥ 0.6, shifts of a few ms. A large shift = wrong datum, KB or one-way vs two-way time.
* `figures/ties/*.png`: the top Hugin reflector lines up.
