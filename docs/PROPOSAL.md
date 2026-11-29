# Project Proposal — Integrated Gold Exploration Targeting System (IGETS)

*A transparent Mineral Prospectivity Modelling (MPM) decision-support system that ranks gold exploration targets by combining geological knowledge, comparison to known deposits, and machine learning.*

Prepared for: Sun Valley Investments — internship / placement project (a)
Version 1.0 · November 2026

---

## 1. Executive summary

Exploration companies spend most of their budget drilling holes that miss. This project builds a **reusable, auditable targeting system** that turns an exploration data room (maps, geophysics, geochemistry, drilling) into a **ranked list of drill-ready targets**. Each target comes with:

| Output | Meaning |
|---|---|
| **Prospectivity** | Score (0–1) for how likely the ground is to host gold mineralisation |
| **Confidence** | High when the three independent approaches agree, low when they conflict |
| **Explanation** | Which features, deposit models, analogues and method drove the score |
| **Drill-readiness** | Location (X, Y), indicative depth window, orientation (azimuth/dip), supporting evidence |

The system runs **three approaches side by side**:

1. **Data-driven** — Random Forest / Gradient Boosting (LightGBM / XGBoost) trained on labelled grid cells. Logistic regression is the baseline.
2. **Knowledge-driven** — fuzzy-logic model (fuzzy AND / OR / γ-operator) and Weights of Evidence. These encode the geologist's mineral-systems rules, and they still work where there are few known deposits.
3. **Analogue-driven** — similarity to a **Global Deposit Library**: a fingerprint of every known deposit plus an empirical model per deposit type, extracted from public NI 43-101 / JORC reports with an LLM.

Validation uses **spatial block cross-validation**, success-rate and prediction-rate curves, and a **hide-and-rediscover** test (known deposits are removed and the model must find them again). The design is **location-agnostic**. The development test case is a public analogue (northern Nevada, low-sulphidation epithermal Au). The system then runs on the company's Nicaragua (HEMCO) data room, and transfer is tested on Chile, Colombia and Canada.

---

## 2. Background and problem statement

* A gold system leaves a footprint much larger than the orebody: alteration halos, geochemical leakage to surface, and structural plumbing. Each of these is captured in a different dataset (magnetics, radiometrics, soils, structural maps).
* Geologists integrate these layers by eye. That approach is subjective, hard to reproduce, and does not scale across a portfolio of licences.
* Pure ML models are brittle. They need many known deposits (labels), they overfit when validated with random splits, and they are black boxes, which investors and Qualified Persons cannot defend.
* **Gap:** a system that is *quantitative and explainable*, works where data are thin, and can be reused on any licence.

### The mineral-systems logic (what the AI looks for)

For an epithermal / orogenic gold system, the critical ingredients map to measurable proxies:

| Mineral-system component | Geological meaning | Data proxy → feature |
|---|---|---|
| **Source / Pathway** | Faults channel hot fluids upward | Distance to fault, fault density, fault intersections, lineament orientation |
| **Trap** | Where gold drops out (boiling level, dilational jogs, favourable host) | Vein orientation vs. stress, host-rock lithology (andesite/tuff/rhyolite), contacts |
| **Alteration** | Fluids change the rocks | Magnetic lows (magnetite destroyed), high K and K/Th (sericite, adularia), RTP edge filters |
| **Leakage / Outflow** | Pathfinder elements reach surface | Soil/rock Au, As, Sb, Hg, Ag anomalies (z-scores, kriged surfaces) |
| **Analogues** | What "good" looks like elsewhere | Similarity to the NI 43-101 deposit library |

---

## 3. Objectives

1. **O1 — Library.** Build a Global Deposit Database: per-deposit fingerprints (type, host, alteration, structure, geochemistry, grade, tonnage, depth, geometry) extracted from public technical reports, plus an empirical model for each deposit type.
2. **O2 — Project database.** Build a clean, standardised Exploration Project Database (a `GeoClean` module) for any licence: shapefiles, grids, assays and drill tables, all in one coordinate system.
3. **O3 — Features.** Turn geology into gridded features (250–500 m cells): pathway, trap, alteration and leakage.
4. **O4 — Models.** Run three approaches side by side: ML (RF/GBM), knowledge-driven (fuzzy / WofE) and analogue similarity.
5. **O5 — Validation.** Measure spatial generalisation honestly: spatial block CV, success-rate curves, hide-and-rediscover, uncertainty.
6. **O6 — Targets.** Combine the three approaches into one ranked list of drill-ready targets with confidence and explanations (SHAP, fuzzy membership breakdown, nearest analogues).
7. **O7 — Delivery.** Ship an interactive app (maps, target cards, library explorer) and a 3D view. Include a feedback loop so new drilling updates the labels and the models are retrained.
8. **O8 — Transfer.** Show that the same code runs on a second region with only a config change.

---

## 4. Data

### 4.1 Company data (internal, not public)
The HEMCO / Nicaragua data room. Folders: `2. GEOLOGY`, `3. GEOPHYSICS (GRD/RP, K/DTW grids)`, `4. SAMPLING`, `5. DRILLING`, `6. MINING`.

| Layer | Role in model |
|---|---|
| Aeromagnetics (RTP) | Feature: magnetite destruction by alteration |
| Radiometrics (K, Th, U) | Feature: clay–sericite / adularia alteration (K, K/Th) |
| Soil geochemistry (Au, As, Sb, Hg) | Feature: leakage to surface |
| Structures and veins | Feature: fluid pathways, trap geometry |
| Historical workings | **Positive training labels** |
| Drill collars and assays | **Validation only, never a feature** (avoids leakage and sampling bias) |

### 4.2 Public development dataset (so the project can be built and shown openly)
Study area: **northern Nevada Rift**, USA. It has low-sulphidation epithermal Au-Ag deposits (Midas, Mule Canyon, Ivanhoe, Sleeper) in Miocene volcanic rocks, a close geological analogue for Nicaragua's Tertiary volcanic-arc epithermal veins.

| Layer | Public source |
|---|---|
| Geology / lithology | USGS State Geologic Map Compilation (SGMC) — https://doi.org/10.5066/F7WH2N65 |
| Aeromagnetics | USGS DS 234 Nevada magnetic & gravity grids — https://pubs.usgs.gov/ds/2006/234/ |
| Radiometrics (K, eTh, eU) | USGS NURE Bayesian radiometric grids — https://doi.org/10.5066/P9YEAFHI |
| Stream-sediment / soil geochemistry | USGS NURE-HSSR (OFR 97-492) — https://pubs.usgs.gov/of/1997/492 ; National Geochemical Database — https://www.usgs.gov/energy-and-minerals/mineral-resources-program/science/national-geochemical-database |
| Faults | SGMC structure lines + USGS Quaternary Fault & Fold DB — https://www.usgs.gov/programs/earthquake-hazards/faults |
| Known deposits / workings (labels) | USGS MRDS — https://mrdata.usgs.gov/mrds/ |

### 4.3 Library data (Global Deposit Database)
* NI 43-101 technical reports, which are public on SEDAR+ (https://www.sedarplus.ca). Nicaraguan examples: El Limón and La Libertad (Calibre, now Equinox Gold), La India (Condor Gold), and the HEMCO property (Mineros, SLR 2023).
* USGS MRDS (global) as a deposit-location skeleton.
* Published deposit-model compilations (USGS descriptive deposit models, Cox & Singer 1986 — https://pubs.usgs.gov/bul/b1693/).

---

## 5. Methodology (8-step workflow)

```
 1 Ingest  →  2 Clean (GeoClean)  →  3 Grid (250–500 m cells)  →  4 Engineer features
                                                                         │
                     NI 43-101 analogue library informs features & labels ┘
                                                                         ▼
 8 Rank targets  ←  7 Map (prob. + agreement)  ←  6 Validate (spatial CV)  ←  5 Model (RF/GBM + fuzzy)
        ▲                                                                                │
        └──────── Feedback loop: new drilling / field checks update labels → retrain ────┘
```

| Step | Methods | Python tools |
|---|---|---|
| 1 Ingest | Read shapefiles, GeoTIFF/Geosoft grids, CSV assays, drill tables | pandas, geopandas, rasterio, pyproj, shapely |
| 2 Clean | Standardise CRS, units (ppb/ppm/%), below-detection values (½·DL), duplicates, element codes | pandas, pyproj, custom `geoclean` |
| 3 Grid | Regular fishnet over the licence; cell IDs; mask | numpy, geopandas, rasterio |
| 4 Features | Distance to fault (cKDTree), fault density, intersections, kriged pathfinders, K/Th, RTP + edge filters, host-rock one-hot | scipy, PyKrige, gstools, scikit-image |
| 4b Unsupervised | PCA / CLR of geochemistry, k-means / HDBSCAN domains, IsolationForest anomalies | scikit-learn |
| 5 Model | RF, ExtraTrees, LightGBM, XGBoost; logistic baseline; fuzzy γ; Weights of Evidence | scikit-learn, lightgbm, xgboost, scikit-fuzzy, numpy |
| 6 Validate | Spatial block CV (GroupKFold on blocks), AUC/PR-AUC, success-rate curves, hide-and-rediscover, bootstrap uncertainty | scikit-learn, imbalanced-learn |
| 7 Map | Probability, uncertainty and agreement rasters | rasterio, matplotlib, folium |
| 8 Rank | Threshold → connected components → target polygons → score × size × geology → depth/orientation → target cards | scikit-image, shapely, SHAP |

**Class imbalance and labels.** There are very few positive cells. Negatives are sampled from areas far from known mineralisation (buffer > 2 km, positive-unlabelled framing), with class weights and SMOTE as an alternative. Positives are buffered to cell size.

**Why spatial CV.** Neighbouring cells are autocorrelated. A random split leaks information from training into testing and inflates AUC. Spatial blocks larger than the autocorrelation range give an honest estimate (Roberts et al. 2017).

**Combining the three approaches.** Each score is rank-normalised to 0–1. Final prospectivity = weighted mean of the three, with weights set by validation skill. Confidence = 1 − normalised spread (standard deviation) across the three. Explanations come from SHAP (ML), per-layer memberships (fuzzy) and the top-k analogues (library).

**Depth and orientation.** Orientation comes from local vein/fault strike and dip, or the dominant structural trend within the target. The depth window comes from the deposit-type model in the library (e.g. low-sulphidation epithermal: ore typically within ~0–500 m of the paleosurface, near the boiling level) and is refined by drill intercepts and optional magnetic inversion (SimPEG).

---

## 6. Deliverables

1. Python package `igets` (tested and documented) and a reproducible pipeline (`make all`).
2. Global Deposit Library: database, LLM extraction pipeline, clustering explorer and analogue search.
3. Prospectivity, confidence and uncertainty rasters (GeoTIFF), plus target polygons (GeoPackage).
4. Ranked target table with drill-ready attributes and explanation cards.
5. Streamlit app (maps, targets, library) and a 3D viewer (PyVista).
6. Technical report and slide deck.

## 7. Success criteria

* Spatial-CV ROC-AUC ≥ 0.80 on hold-out blocks. Success-rate curve: ≥ 70 % of known occurrences in the top 10–15 % of the area.
* Hide-and-rediscover: ≥ 60 % of hidden deposits fall in top-decile cells.
* ML, fuzzy and analogue maps correlate positively (Spearman ρ > 0.4), with disagreements explained.
* The whole pipeline reruns on a new area by editing one YAML config.

## 8. Timeline (12 weeks)

| Week | Work |
|---|---|
| 1 | Setup, literature, deposit models, data download |
| 2 | Project DB + GeoClean, CRS, licence clip |
| 3 | Grid + feature engineering (geophysics, structure) |
| 4 | Geochem features, unsupervised analysis |
| 5–6 | Library: report collection, LLM extraction, clustering, analogue search |
| 7 | Supervised models + spatial CV |
| 8 | Fuzzy + WofE knowledge-driven models |
| 9 | Integration: prospectivity, confidence, explanations |
| 10 | Target generation, depth/orientation, 3D |
| 11 | App, transfer test on second region |
| 12 | Report, deck, interview/defence |

## 9. Risks and mitigation

| Risk | Mitigation |
|---|---|
| Few labels | Fuzzy and analogue models need no labels; PU-learning negatives |
| Sampling bias (soils only around known prospects) | Coverage mask as a feature/flag; drill collars kept out of features |
| Spatial overfitting | Block CV, simple models first, feature-importance stability checks |
| Mixed deposit types in labels | Filter labels by deposit type from the library |
| LLM hallucination in extraction | Structured JSON schema, page citations, human spot-check of 5–10 % |
| Data licensing | Public USGS data are public domain; company data stay private (never committed) |

## 10. Key references
See `docs/ROADMAP.md` § References for the full list with links.
