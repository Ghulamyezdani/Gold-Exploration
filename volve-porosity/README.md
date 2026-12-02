# Porosity from 3D seismic, Volve field (North Sea)

**Question.** Porosity is measured in only a handful of wells. Can we predict it everywhere in the
Hugin reservoir from 3D seismic, and say how confident we are at each location?

**Approach.** Compute porosity from well logs (labels) → tie the wells to the seismic → compute seismic
attributes along each well path (features) → train ML models and test them on **wells they have
never seen** (leave-one-well-out) → predict across the reservoir with a porosity map and an
uncertainty map.

> **Status.** The full workflow is built and tested on a **synthetic, Volve-like field**
> (`src/volve/synthetic.py`) written in the same file formats as the real data (LAS, SEG-Y, CSV
> tops, check-shots and horizons). Because the true porosity is known, every step can be checked.
> **None of the numbers below are real Volve results.** Next step: download the real data
> ([docs/DATA_GUIDE.md](docs/DATA_GUIDE.md)) and run `config/volve.yaml`.

## Workflow

| Phase | Module | What it does |
|---|---|---|
| 1 Inventory | `io.py`, `scripts/inventory.py` | Read LAS (mnemonic aliases, unit fixes, −999.25 nulls), SEG-Y header and geometry, cropped cube loading inline by inline (8 GB RAM) |
| 2 Petrophysics | `petrophysics.py` | Despike, caliper bad-hole flag, minimum-curvature MD → TVDSS/x/y, Vsh from GR (linear / Larionov), density porosity, shale-corrected **PHIE**, Archie Sw, iterative **hydrocarbon correction** |
| 3 Well tie | `welltie.py` | Sonic integrated and drift-corrected to check-shots, AI = Vp·ρ, reflectivity, statistical or Ricker wavelet, synthetic along the deviated path, best bulk shift + correlation |
| 4 Attributes | `attributes.py`, `training.py` | Envelope, cos(phase), instantaneous frequency, RMS, sweetness, **relative AI** (integrated trace), coherence (semblance), position in reservoir; logs upscaled to seismic samples; near-duplicate check |
| 5 Modelling | `modelling.py` | Baseline (linear on relative AI), Ridge, Random Forest, XGBoost; **LeaveOneGroupOut by well**; optional nested grouped-CV tuning; per-well RMSE / R² / r, mean **and worst** well; permutation importance; SHAP; the leaky random split shown for comparison |
| 6 Maps | `predict.py` | 20-model bootstrap-**by-well** ensemble, chunked prediction between top/base Hugin, P10/P90, calibrated total uncertainty, extrapolation and distance-to-well flags, ranked sweet spots |
| 7 Present | `app/streamlit_app.py` | Pick a blind well → predicted vs actual; maps; scores |

## Results on the synthetic field (10 wells, 143 training samples)

| Check | Result |
|---|---|
| Log PHIE vs true porosity (Hugin) | RMSE **1.1 p.u.**, bias ≈ 0. Without the hydrocarbon correction, oil-leg porosity read **+2 p.u.** too high |
| Well tie | mean r = **0.92** after shift (0.60 before); the found shifts match the hidden check-shot errors within ~1 ms |
| Blind-well RMSE, mean / worst well | Random Forest **1.15 / 1.70 p.u.** · XGBoost 1.19 / 1.75 · baseline (rel. AI only) 1.55 / 2.04 · Ridge 1.56 / 2.01 |
| Pooled blind-well R² | Random Forest **0.51** vs baseline 0.18 |
| Most important feature | relative AI, then position in reservoir and envelope: impedance dominates, as rock physics predicts |
| Map vs true porosity map | r = 0.70, RMSE 1.6 p.u. |
| P10–P90 coverage on blind wells | ensemble spread only: **24 %** (overconfident) → ensemble + blind-well error: **86 %** (target 80 %) |

![Predicted porosity](outputs/synthetic/figures/map_porosity.png) ![True porosity](outputs/synthetic/figures/map_truth.png)

![Blind wells](outputs/synthetic/figures/blind_wells.png)

### What the synthetic run taught (and what to say in an interview)

* **R² inside one well is harsh.** Porosity varies only ~1.5–2 p.u. within a well, so a small offset
  makes R² negative. I report RMSE in porosity units, the worst well, and a pooled R².
* **Bootstrap ensembles are overconfident.** They capture model uncertainty only. Adding the scatter
  left on blind wells brings the P10–P90 band to 86 % coverage. The ensemble spread also barely grows
  away from wells (0.59 → 0.64 p.u.), so distance and extrapolation are mapped separately, and the
  fault shows up as out-of-range (coherence).
* **Random vs blind-well split.** On this synthetic set the leaky random split is only slightly
  optimistic, because seismic samples are 4 ms apart and labels are averaged over 8 ms. On real data
  with denser sampling, the gap is usually much larger. Check it again with real data.
* **The hydrocarbon effect is real.** Light oil lowers bulk density, so uncorrected density porosity
  reads high in the oil leg.

## Run it

```bash
pip install -r requirements.txt
```

```bash
python scripts/make_synthetic.py
```

```bash
python scripts/run_pipeline.py --config config/synthetic.yaml
```

```bash
python -m pytest -q tests
```

```bash
streamlit run app/streamlit_app.py
```

The synthetic set takes about 10 s to generate and the pipeline about 1 min. Outputs go to
`outputs/synthetic/`: CSV tables, `results.json`, `maps.npz` and `figures/`.

## Layout

```
volve-porosity/
├── config/        synthetic.yaml, volve.yaml (template for the real data)
├── data/raw/      real downloads (git-ignored, never edited)
├── data/synthetic generated test field (git-ignored)
├── docs/          DATA_GUIDE.md: downloading and converting the Volve files
├── src/volve/     io, petrophysics, welltie, attributes, training, modelling, predict, plots, pipeline, synthetic
├── scripts/       make_synthetic.py, run_pipeline.py, inventory.py
├── app/           Streamlit demo
├── tests/         unit tests (well paths, porosity, attributes, tie shift, no CV leakage, SEG-Y/LAS round trips)
└── outputs/       results per run
```

## Data and licence

Real data: Equinor *Volve Data Village*, released under the Equinor Open Data Licence. Credit Equinor
and the former Volve licence partners when sharing results. The synthetic field is generated by this
code and contains no Volve data.

## References

Pelemo-Daniels & Stewart (2024), *Applied Sciences* 14(4):1345 · Sandunil et al. (2024), *Energy Advances* ·
Alfarraj & AlRegib (2019), arXiv:1901.08623 · Han (1986) Vp–porosity–clay relation.
