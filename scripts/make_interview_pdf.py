"""Generate the interview preparation pack PDF:  python scripts/make_interview_pdf.py docs/IGETS_Interview_Prep.pdf"""
import sys

from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle, XPreformatted)

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVM", FD + "DejaVuSansMono.ttf"))
for b in (0, 1):
    for i in (0, 1):
        addMapping("DV", b, i, "DVB" if b else "DV")

NAVY, GOLD, LIGHT, GRID = (colors.HexColor(c) for c in ("#1F2A44", "#B8892B", "#F3F1EC", "#C9C4B8"))
GREEN = colors.HexColor("#E8F3EA")
W = A4[0] - 36 * mm
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=23, leading=29, textColor=NAVY),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12, leading=17, textColor=colors.HexColor("#555")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15.5, leading=20, textColor=NAVY, spaceBefore=8, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=GOLD, spaceBefore=7, spaceAfter=3),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.6, leading=13.6, spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.6, leading=13.4, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.5, leading=11.2),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=9.6, leading=13, textColor=NAVY, spaceBefore=5, spaceAfter=1),
    "a": ParagraphStyle("a", fontName="DV", fontSize=9.3, leading=13, leftIndent=10, spaceAfter=3),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9, leading=12.6, backColor=LIGHT,
                           borderPadding=(6, 6, 6, 6), spaceBefore=6, spaceAfter=10),
    "say": ParagraphStyle("say", fontName="DV", fontSize=9.8, leading=14.2, backColor=GREEN,
                          borderPadding=(7, 7, 7, 7), spaceBefore=4, spaceAfter=10),
    "code": ParagraphStyle("cd", fontName="DVM", fontSize=8, leading=10.5, backColor=LIGHT,
                           borderPadding=(5, 5, 5, 5), spaceBefore=4, spaceAfter=8),
}


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def bullets(items):
    return [Paragraph(i, S["bul"], bulletText="•") for i in items]


def table(rows, widths):
    data = [[Paragraph(c, S["head" if r == 0 else "cell"]) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("BACKGROUND", (0, 0), (-1, 0), NAVY),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


def qa(pairs):
    out = []
    for q, a in pairs:
        out.append(KeepTogether([P("Q. " + q, "q"), P(a, "a")]))
    return out


def on_page(c, doc):
    c.saveState()
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, 10 * mm, "IGETS — Interview Preparation Pack")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.restoreState()


s = []
# ============================================================ COVER
s += [Spacer(1, 14 * mm), P("INTERVIEW PREPARATION PACK", ParagraphStyle("k", fontName="DVB", fontSize=10, textColor=GOLD)),
      P("Integrated Gold Exploration Targeting System", "title"),
      P("Sun Valley Investments · Project (a) · Interview 1 December 2026", "sub"), Spacer(1, 6 * mm)]
s.append(table([
    ["Section", "Use it for"],
    ["1. The golden rule (honest framing)", "Read first. How to describe what you built without over-claiming"],
    ["2. 60-second pitch", "'Tell me about your project' — learn it by heart"],
    ["3. 5-minute walkthrough + live demo script", "Screen-share of the Streamlit app, click by click"],
    ["4. Their slides → what you built", "Shows you understood their project exactly"],
    ["5. Numbers cheat sheet", "Every number you might quote, on one page"],
    ["6. Concepts in plain words", "Geology, geophysics, geochemistry, ML, validation, fuzzy, LLM, drilling, metallurgy"],
    ["7. Question bank (≈ 60 Q&amp;A)", "Model answers, grouped by topic"],
    ["8. Your CV stories", "Behavioural answers linked to the project"],
    ["9. Questions to ask them", "End the interview strongly"],
    ["10. Plan for today and tomorrow", "What to practise and when"],
], [70 * mm, W - 70 * mm]))
s.append(Spacer(1, 5 * mm))
s.append(P("<b>Your links:</b> live app on Streamlit Community Cloud (your *.streamlit.app link) · code: "
           "github.com/Ghulamyezdani/Gold-Exploration (branch claude/peaceful-planck-92xisz).", "note"))

# ============================================================ 1 GOLDEN RULE
s.append(P("1. The golden rule — honest framing", "h1"))
s.append(P("Interviewers at a mining-investment firm care about <b>defensibility</b>. Over-claiming is the fastest way to "
           "lose trust. Always describe the work exactly as it is:"))
s.append(P("“I built a working prototype of the full targeting workflow you described — from data cleaning to ranked "
           "drill targets — and tested it on a <b>synthetic</b> epithermal district that I generated with realistic geology "
           "and realistic data problems. Synthetic data let me check the method against a known ground truth, including "
           "blind deposits the system never saw. The numbers prove the workflow, not real-world accuracy; the next step is "
           "the real data room.”", "say"))
s += bullets([
    "Say <b>“I built it with AI-assisted coding and I understand every step”</b> if asked how you wrote so much so fast. "
    "This is normal practice now; what matters is that you can explain and defend each decision. This pack makes sure you can.",
    "Never say “my model is 94% accurate”. Say “spatial cross-validated ROC-AUC of 0.94 on synthetic data”.",
    "If you don’t know something: “I haven’t worked with that yet; here is how I would approach it…”. Never bluff.",
])

# ============================================================ 2 PITCH
s.append(P("2. The 60-second pitch", "h1"))
s.append(P("“Exploration companies spend most of their budget drilling holes that miss. Your slides describe a "
           "system that ranks targets transparently by combining geological knowledge, known deposits and machine "
           "learning — so I built a prototype of exactly that.<br/><br/>"
           "It takes a data room — magnetics, radiometrics, soil geochemistry, structures, historical workings — cleans it, "
           "puts it on a 250-metre grid and turns the geology into features: <b>pathway</b> (faults and intersections), "
           "<b>trap</b> (host rock), <b>alteration</b> (magnetic lows from magnetite destruction, high K/Th from sericite and "
           "adularia) and <b>leakage</b> (soil gold, arsenic, antimony).<br/><br/>"
           "Three independent approaches score every cell: a machine-learning model, a fuzzy-logic expert model, and similarity "
           "to deposit-type models from a library. I validate with <b>spatial block cross-validation</b> — random splits "
           "overstated AUC by 5 to 9 points — and with hide-and-rediscover. The scores are combined into prospectivity, with "
           "<b>confidence based on how much the three agree</b>, and every target gets a location, drill azimuth and dip, "
           "a depth window and a written explanation. On a synthetic epithermal district it found 9 of 10 blind deposits in "
           "the top 10% of the area. I’d love to take it from prototype to the real Nicaragua data.”", "say"))

# ============================================================ 3 WALKTHROUGH
s.append(P("3. Five-minute walkthrough with live demo", "h1"))
s.append(P("Open the app before the interview (free apps sleep). Share the browser tab. Follow this order:"))
s.append(table([
    ["Time", "Click", "What to say"],
    ["0:00", "Top of page (4 numbers)", "“This is the prototype on a synthetic epithermal district, 30 by 30 km, 250 m cells. "
     "Three headline checks: ML spatial-CV AUC 0.94, fuzzy model 0.92 without any training labels, 90% of blind deposits found.”"],
    ["0:40", "Map → layer <b>rtp</b>, then <b>k_th_ratio</b>, then <b>as_z</b>",
     "“These are the inputs. Magnetic lows mark magnetite destroyed by alteration. K/Th removes the lithology effect so "
     "high values mean potassic alteration — sericite or adularia. Soil arsenic is leakage to surface. Note the soil data only "
     "cover parts of the licence — sampling bias, which I handle with a coverage flag.”"],
    ["1:40", "Layer <b>rank_ml</b>, <b>rank_fuzzy</b>, <b>rank_analogue</b>",
     "“Three approaches side by side. ML learns from historical workings; fuzzy logic encodes geological rules; the analogue "
     "score measures similarity to deposit-type models. They broadly agree, and where they disagree confidence drops.”"],
    ["2:30", "Layer <b>prospectivity</b>, then <b>confidence</b>",
     "“Combined prospectivity is a weighted mean of the three ranks, weights from validation skill. Confidence is agreement "
     "plus the ML ensemble’s own certainty.”"],
    ["3:10", "Targets tab → open the best <b>greenfield</b> target with depth <b>150–400 m</b>",
     "“This is the interesting one: strong alteration, close to structure, but no soil gold. The system flags it as a "
     "blind target and recommends 150–400 m. Drill azimuth comes from the controlling structure: drill from the hanging wall, "
     "perpendicular to the vein, at −55°. The card lists the evidence, the analogues and red flags such as high arsenic, "
     "which matters for metallurgy.”"],
    ["4:10", "Validation tab → spatial vs random chart",
     "“Random k-fold gives 0.99 because neighbouring cells leak into the test set. Spatial blocks give 0.94 — the honest number. "
     "Hide-and-rediscover hides one district at a time; blind deposits were never used anywhere.”"],
    ["4:40", "Library tab", "“Deposit-type models and named analogues. In your system these come from 10,000+ reports via LLM "
     "extraction; I wrote that extraction step with a strict schema and page citations.”"],
], [14 * mm, 45 * mm, W - 59 * mm]))
s.append(P("If the app is asleep or the internet fails: show the figures in <b>outputs/demo/figures</b> (02 maps, 04 CV chart) "
           "from the zip, or the Colab notebook.", "note"))

# ============================================================ 4 SLIDES
s.append(PageBreak())
s.append(P("4. Their slides → what you built", "h1"))
s.append(table([
    ["Their slide says", "What you built / will say"],
    ["Goal: rank targets combining geological knowledge, known deposits and ML; transparent decision support",
     "Three approaches (fuzzy = knowledge, analogue = known deposits, ML) → prospectivity + confidence + explanation"],
    ["Reusable on any licence; Nicaragua and Chile are test cases",
     "Everything is driven by one YAML config (CRS, bounds, cell size, rules). Nicaragua = UTM 16N, Chile = UTM 19S"],
    ["Two databases: Library (reference) and Project data (searched)",
     "Library: deposit-type models + named deposits + LLM extraction schema. Project data: cleaned GeoTIFF/GeoPackage/CSV"],
    ["Output: prospectivity, confidence (agreement), explanation",
     "Exactly these three columns on every target, plus SHAP drivers, fuzzy component scores and analogues"],
    ["Drill-ready targets: location, depth, orientation, evidence",
     "Peak X/Y; depth window from deposit model + surface-leakage logic; azimuth/dip from controlling structure; evidence text"],
    ["Data: RTP, radiometrics K, soils Au/As/Sb, structures/veins, workings = labels, collars = validation only",
     "Same layers in the synthetic data room; workings are labels; collars used <b>only</b> for an independent check"],
    ["Geology becomes features: pathway, trap, alteration, leakage, analogues", "Same four feature groups (23 features) + analogue score"],
    ["Workflow: Ingest, Clean (GeoClean), Grid 250–500 m, Features, Model, Validate, Map, Rank + feedback loop",
     "One module per step; geoclean.py; 250 m grid; re-run the pipeline when new drilling arrives (feedback loop)"],
    ["Two models side by side: RF/GBM and fuzzy logic (AND, OR, gamma)", "RF, ExtraTrees, LightGBM + logistic baseline; fuzzy OR within components, gamma 0.85 across"],
    ["Python tools: pandas, geopandas, rasterio, pyproj, shapely, cKDTree, PyKrige, scikit-learn, LightGBM, scikit-fuzzy, WofE, GroupKFold, imbalanced-learn, SHAP, folium",
     "Used: pandas, geopandas, rasterio, pyproj, shapely, cKDTree, scikit-learn (GroupKFold, PCA, DBSCAN), LightGBM, SHAP, WofE (numpy), fuzzy (numpy). IDW instead of kriging (kriging is the next upgrade)"],
    ["Validate on Nicaragua (hide-and-rediscover), then transfer to Chile, Colombia, Canada",
     "Hide-and-rediscover implemented; transfer = new config file"],
    ["Skills: spatial thinking (why random splits fail)", "Your 0.99 vs 0.94 chart — your best single talking point"],
    ["Skills: LLMs extracting facts from long reports", "extract_llm.py: NI 43-101 Items 7, 8, 14 → Pydantic schema → page citations → 10% manual QC"],
], [W * 0.45, W * 0.55]))

# ============================================================ 5 NUMBERS
s.append(P("5. Numbers cheat sheet (synthetic district, seed 42)", "h1"))
s.append(P("The live app uses the same seed. If a target number in the app differs slightly, quote the app.", "note"))
s.append(table([
    ["Item", "Value"],
    ["Area / grid", "30 × 30 km, 250 m cells → 14,400 cells (13,920 valid; a magnetic-survey gap removes the rest)"],
    ["Synthetic truth", "30 deposits, of which 10 blind; 21 faults; 25 historical workings (incl. 2 random artisanal pits)"],
    ["Soil data (GeoClean)", "8,929 rows → 8,841 after removing 88 duplicates; 1,008 rows reprojected from lat/lon; 7,833 Au values converted ppb → ppm; 19% of Au below detection → half the detection limit, flagged"],
    ["Features", "23: pathway 4, trap 2 + rock-type columns, alteration 7, leakage 5"],
    ["Labels", "65 positive cells (within 250 m of workings); negatives sampled > 2 km away, 1:10"],
    ["ML spatial-CV ROC-AUC", "ExtraTrees 0.939 · LightGBM 0.933 · Random Forest 0.920 · Logistic 0.883"],
    ["Random k-fold ROC-AUC (leaky)", "0.993 · 0.992 · 0.990 · 0.972 → optimism 5–9 points"],
    ["PR-AUC (spatial, ExtraTrees)", "0.59 (baseline = prevalence ≈ 0.09)"],
    ["Fuzzy / analogue AUC", "0.924 / 0.924 (no training)"],
    ["Weights in combination", "ML 0.34 · fuzzy 0.33 · analogue 0.33 (from AUC − 0.5)"],
    ["Workings in top 10% area", "Combined 86% (ML 100% is in-sample, so optimistic; fuzzy/analogue 69%)"],
    ["Hide-and-rediscover", "15 districts: ML 67%, fuzzy 60%, analogue 60% (2 'districts' are random pits that should fail)"],
    ["Blind deposits in top 10%", "9 of 10 (all methods)"],
    ["Drill check (never used)", "55 holes, 23 good (≥ 1 g/t): good holes average 97th percentile vs 58th for poor; 91% of good holes in top 20%"],
    ["Weights of Evidence (contrast C)", "Soil Au 3.68 · soil As 3.63 · K/Th high 2.79 · near fault 2.76 · magnetic low 2.61 · near intersection 1.56 · host 0.27 (weak)"],
    ["Top SHAP drivers", "K residual, tilt, magnetic residual, soil Au, K, pathfinder PC1, K/Th, soil As"],
    ["PCA of soils", "PC1 loads Au 0.56, As 0.59, Sb 0.58 → one 'epithermal pathfinder' factor"],
    ["Targets", "15 (8 brownfield, 7 greenfield); top 3% of area; min 3 cells"],
    ["Run time", "≈ 40–60 s for the full pipeline; 8 unit tests"],
], [45 * mm, W - 45 * mm]))

# ============================================================ 6 CONCEPTS
s.append(PageBreak())
s.append(P("6. Concepts in plain words", "h1"))
s.append(P("Geology — the deposit you are targeting", "h2"))
s += bullets([
    "<b>Low-sulphidation (LS) epithermal gold</b>: forms at shallow depth (surface to ~1 km) above a magmatic heat source in "
    "volcanic arcs, from near-neutral, reduced, dilute hot water (like a geothermal system). Ore is in quartz veins with "
    "<b>adularia</b> (K-feldspar), sericite/illite, banded (colloform–crustiform) quartz and bladed calcite. Pathfinders: "
    "<b>Au, Ag, As, Sb, Hg, Se</b>. Examples: Hishikari (Japan), Midas and Sleeper (Nevada), El Limón and La Libertad (Nicaragua).",
    "<b>Boiling</b>: as fluid rises, pressure drops and it boils; H<sub>2</sub>S escapes into the steam, the gold–bisulphide "
    "complex Au(HS)<sub>2</sub><super>−</super> becomes unstable and gold precipitates. This creates the 'boiling level' where "
    "high-grade ore sits — which is why depth matters.",
    "<b>High-sulphidation (HS)</b>: acidic, oxidised magmatic fluids; advanced argillic alteration (alunite, kaolinite, pyrophyllite), "
    "vuggy silica, Cu–Au; closer to porphyry systems. <b>Porphyry Cu–Au</b>: large, deeper, magnetite-rich potassic core "
    "(magnetic HIGH). <b>Orogenic</b>: metamorphic fluids along shear zones. <b>Carlin</b>: sediment-hosted, invisible gold, As–Sb–Hg.",
    "<b>Alteration zoning</b>: core silicification/adularia–sericite → argillic (clays) → outer <b>propylitic halo</b> "
    "(chlorite–epidote–calcite). The footprint is much bigger than the orebody — that is why it is targetable.",
    "<b>Mineral-systems approach</b> (McCuaig et al. 2010): source → pathway → trap → preservation; map each with proxies.",
])
s.append(P("Geophysics — your strength, use it", "h2"))
s += bullets([
    "<b>RTP (reduction to pole)</b>: transforms the magnetic anomaly to what it would look like at the magnetic pole "
    "(vertical field), so anomalies sit over their sources. <b>Caveat</b>: at low magnetic latitudes (Central America) RTP "
    "can be unstable; analytic signal or tilt are more robust — a smart point to raise for Nicaragua.",
    "<b>Magnetite destruction</b>: hydrothermal fluids convert magnetite to pyrite/hematite → magnetic low over altered rock.",
    "<b>Tilt derivative</b> = arctan(vertical derivative / total horizontal derivative), between −90° and +90°. It normalises "
    "amplitude so weak and strong sources show equally; the zero contour approximates source edges. I computed the vertical "
    "derivative in the Fourier domain (multiply by |k|).",
    "<b>Upward continuation</b>: multiply the spectrum by exp(−|k|h) — suppresses short-wavelength noise before derivatives "
    "(I used 200 m). You did this in your Andaman project.",
    "<b>Radiometrics</b>: K, eTh, eU from airborne gamma-ray spectrometry. K is added by sericite/adularia alteration; Th is "
    "relatively immobile, so <b>K/Th</b> separates alteration from lithology. I also used K minus the median K of each rock unit (K residual).",
])
s.append(P("Geochemistry and data cleaning", "h2"))
s += bullets([
    "<b>Censored data</b>: '&lt;2 ppb' means below detection limit. Common practice: replace with half the detection limit "
    "and keep a flag. Better methods exist (e.g. regression on order statistics).",
    "<b>Units</b>: Au often in ppb, base metals in ppm; 1 ppm = 1000 ppb = 1 g/t.",
    "<b>Log transform</b>: geochemical data are right-skewed (lognormal). <b>Compositional data</b> → centred log-ratio (CLR) for multivariate work.",
    "<b>Robust z-score</b>: (x − median) / (1.4826 × MAD) — not distorted by the anomalies we are looking for.",
    "<b>IDW vs kriging</b>: IDW weights by 1/distance<super>p</super>; kriging uses the variogram (spatial correlation) and gives "
    "an error estimate. I used IDW for speed; kriging (PyKrige) is the upgrade.",
    "<b>Sampling bias</b>: soils were collected mostly around known workings. Unsampled ground is 'unknown', not 'barren' — "
    "I give it a neutral fuzzy value of 0.5 and a coverage flag in the ML model.",
])
s.append(P("Machine learning and validation", "h2"))
s += bullets([
    "<b>Random Forest</b>: many decision trees on bootstrap samples with random feature subsets; average the votes → low variance. "
    "<b>ExtraTrees</b>: even more random split thresholds → smoother, won here with few positives. <b>Gradient boosting (LightGBM)</b>: "
    "trees built sequentially, each correcting the previous errors; strong but easier to overfit.",
    "<b>Positive–unlabelled (PU) problem</b>: we know where gold was found, but not where it is truly absent. So negatives are "
    "sampled far (> 2 km) from known workings, and results are read as a ranking, not a calibrated probability.",
    "<b>Class imbalance</b>: 65 positives vs thousands of cells → class weights and a 1:10 negative ratio.",
    "<b>ROC-AUC</b>: probability that a random positive cell ranks above a random negative cell (0.5 = random). "
    "<b>PR-AUC</b> focuses on the positives; its baseline is the positive fraction — better under strong imbalance.",
    "<b>Spatial autocorrelation</b>: nearby cells are similar (Tobler). A random split puts near-copies in train and test → leakage → "
    "inflated scores. <b>Spatial block CV</b>: assign cells to 5 km blocks and use GroupKFold so whole blocks are held out. Block size "
    "should exceed the autocorrelation range (from a variogram). (Roberts et al. 2017; Valavi et al. 2019.)",
    "<b>Success-rate curve</b>: % of known deposits captured vs % of area, scanning from the highest score. "
    "<b>Prediction-rate</b>: the same with deposits not used in training.",
    "<b>SHAP</b>: Shapley values from game theory — how much each feature pushed this cell’s prediction up or down. Gives per-target explanations.",
    "<b>Bootstrap uncertainty</b>: train 20 models on resampled data; the spread of their predictions is the model uncertainty.",
])
s.append(P("Knowledge-driven models", "h2"))
s += bullets([
    "<b>Fuzzy membership</b>: converts evidence to 0–1 ('how much does this look ore-related?') with a logistic function. "
    "The geologist sets the direction and threshold; I put the inflection at a percentile so rules transfer between surveys "
    "(Yousefi &amp; Carranza 2015).",
    "<b>Fuzzy operators</b>: AND = minimum (strict), OR = maximum (lenient), algebraic product (decreasing), algebraic sum (increasing). "
    "<b>Gamma</b> = (sum)<super>γ</super> × (product)<super>1−γ</super>; γ between 0.8 and 0.95 balances them. I used 0.85.",
    "<b>Weights of Evidence</b>: Bayesian; for a binary map W+ and W−, contrast C = W+ − W−; studentised C &gt; ~2 is significant. "
    "Assumes conditional independence between layers — if violated it overestimates probabilities, so I use it as a diagnostic table.",
    "<b>Why both ML and knowledge?</b> ML finds patterns but needs examples and inherits label bias; fuzzy logic stays explainable "
    "and works with few deposits. Agreement between them = confidence.",
])
s.append(P("From map to drill hole", "h2"))
s += bullets([
    "<b>Drill hole data</b>: collar (X, Y, Z), survey (azimuth and dip down the hole), assays (from–to intervals). "
    "<b>Compositing</b>: combine assay intervals to equal lengths before resource work.",
    "<b>True width</b>: drill perpendicular to the vein to get intercept length ≈ true width. For a steep vein, collar on the "
    "hanging-wall side and drill towards it at −50° to −60°.",
    "<b>Resources</b>: tonnes × grade; <b>cut-off grade</b> = minimum grade that pays. NI 43-101 (Canada) / JORC (Australia) classify "
    "Inferred → Indicated → Measured, signed by a Qualified/Competent Person.",
    "<b>Metallurgy</b>: free-milling gold leaches easily with cyanide (&gt; 90% recovery). <b>Refractory</b> gold is locked in sulphides "
    "(arsenopyrite, pyrite) → needs roasting, pressure oxidation or bio-oxidation → costs more. As, Sb, Hg are deleterious "
    "(penalties, environment). That is why high As/Sb is a red flag on targets.",
])

# ============================================================ 7 Q&A
s.append(PageBreak())
s.append(P("7. Question bank with model answers", "h1"))
s.append(P("A. The project", "h2"))
s += qa([
    ("Walk me through your project.", "Use the 60-second pitch, then offer the live demo."),
    ("Why synthetic data?", "The Nicaragua data room is internal, and I had two days. Synthetic data let me build the full workflow "
     "and test it against a known truth — including 10 blind deposits that no real dataset could give me. I built in realistic "
     "problems: mixed units, censored values, a lat/lon campaign, duplicates, a survey gap and sampling bias. The code only reads "
     "standard files, so swapping in real data means a new config file."),
    ("Isn’t testing on your own synthetic data circular?", "Partly, yes — the generator encodes the same geological logic the "
     "fuzzy model uses, so fuzzy and analogue scores are flattered. The ML model and the validation code are not tied to it. "
     "The synthetic test proves the pipeline is correct and the validation is honest; it cannot prove real-world skill. The "
     "real test is hide-and-rediscover on the Nicaragua data."),
    ("What is the most important design decision?", "Validating with spatial blocks instead of random splits, and keeping drill "
     "collars out of the features. Both prevent fooling ourselves."),
    ("How is this a ‘decision-support framework’ and not just a model?", "Every target carries a score, a confidence and an "
     "explanation: SHAP drivers, the four mineral-system component scores, the matching deposit model, analogues and red flags. "
     "A geologist can challenge each part, and the rules are in a readable config file."),
    ("How long would it take to run on Nicaragua?", "Code changes are small: a config with UTM 16N and the licence bounds, "
     "readers for their exact file formats (e.g. Geosoft grids), and their lithology names mapped to host favourability. Most of "
     "the time would go into understanding and cleaning the data room with the geologists."),
    ("What would you improve first?", "Kriging for geochemistry with a variogram, a magnetic-latitude-safe filter instead of "
     "relying on RTP, positive-unlabelled learning methods, uncertainty-aware target ranking, and a real Library built by LLM extraction."),
])
s.append(P("B. Geology", "h2"))
s += qa([
    ("Describe a low-sulphidation epithermal deposit.", "Shallow (&lt; ~1 km), formed from near-neutral, reduced, dilute fluids in "
     "volcanic arcs; quartz–adularia–sericite veins with banded and bladed textures; Au–Ag with As, Sb, Hg, Se; controlled by faults; "
     "gold precipitates mainly through boiling."),
    ("Why does boiling matter?", "Boiling removes H<sub>2</sub>S into the vapour, destabilising gold–bisulphide complexes, so "
     "gold drops out over a narrow vertical interval. Finding the paleo-boiling level tells you where the high grade is — key for depth."),
    ("LS versus HS epithermal?", "LS: neutral, reduced fluids, adularia–sericite, little Cu. HS: acidic, oxidised magmatic fluids, "
     "advanced argillic alteration and vuggy silica, often Cu–Au, closer to a porphyry."),
    ("Why is a gold system’s footprint larger than the orebody?", "Fluids alter and geochemically mark a much larger volume — "
     "alteration halos, pathfinder dispersion, and the structural plumbing — so we target the footprint, then vector inwards."),
    ("Why are faults so important?", "They are the fluid pathways; dilational jogs, bends and intersections focus flow and create "
     "open space for veins. In the Weights of Evidence, ‘within 500 m of a fault’ had contrast 2.8."),
    ("Your host-rock evidence was weak (C = 0.27). Why?", "Andesite and tuff cover 57% of the area, so being in them is not very "
     "selective, and labels are biased. In real data I would refine units, use contacts and permeability, and check with the geologists."),
    ("What does Nicaragua’s geology look like?", "Tertiary volcanic arc rocks (andesites, tuffs) hosting epithermal vein systems — "
     "El Limón and La Libertad are examples. The HEMCO property at Bonanza is in the northeast. I’d read the public NI 43-101 to learn the controls."),
    ("What is propylitic alteration?", "The outer, low-temperature halo: chlorite, epidote, calcite. Widespread, so useful as a "
     "first-order footprint but not a vector on its own."),
])
s.append(P("C. Geophysics", "h2"))
s += qa([
    ("What does a magnetic low mean here?", "Hydrothermal alteration destroyed magnetite (to pyrite or hematite), lowering "
     "susceptibility. I used a residual — RTP minus a 2 km smoothed regional — so I don’t confuse it with weakly magnetic rock types."),
    ("Why RTP, and any problem in Nicaragua?", "RTP places anomalies over their sources. Near the magnetic equator it becomes "
     "unstable; Central America has a moderately low inclination, so I would compare RTP with the analytic signal and tilt, which "
     "are less sensitive to inclination."),
    ("Explain the tilt derivative.", "arctan of vertical derivative over horizontal gradient. It equalises amplitude so subtle "
     "sources show, and its zero contour tracks edges. Derivatives amplify noise, so I upward-continued 200 m first."),
    ("Why K/Th rather than K?", "K varies with rock type. Th is relatively immobile during alteration, so the ratio normalises "
     "lithology and highlights potassic alteration (sericite, adularia)."),
    ("Which geophysics would you add?", "Gravity for structure and intrusions; IP/resistivity, because silicified veins are "
     "resistive and sulphides chargeable; and magnetic inversion to estimate depth. My resistivity and gravity-inversion field "
     "and course work apply directly."),
    ("How would you get depth from geophysics?", "Spectral depth estimates or Euler deconvolution for source depth, and 3D "
     "magnetic or gravity inversion (e.g. SimPEG). I did spectral analysis and 2D compact gravity inversion in MATLAB."),
])
s.append(P("D. Data and geochemistry", "h2"))
s += qa([
    ("How did you handle below-detection values?", "Parsed ‘&lt;2’ as half the detection limit and kept a flag. 19% of gold was "
     "censored. More rigorous options are ROS or treating it as a censored model."),
    ("Why log-transform and robust z-scores?", "Geochemical data are lognormal and the anomalies are outliers; median and MAD "
     "are not pulled by the anomalies we are trying to find."),
    ("How did you handle different coordinate systems?", "Every row carries its EPSG code; GeoClean reprojects groups with pyproj "
     "into the licence CRS. 1,008 rows were in latitude/longitude."),
    ("What did PCA show?", "PC1 loaded Au, As and Sb almost equally (≈ 0.56–0.59) — one epithermal pathfinder association; I "
     "interpolated it as a feature."),
    ("How do you deal with uneven sampling?", "A coverage flag in ML, a neutral fuzzy value for unsampled ground, a floor on "
     "‘sampled but not anomalous’ because blind deposits leak little, and a ‘sample before drilling’ red flag on targets without coverage."),
    ("Why not use drill collars as a feature?", "Collars mark where people chose to drill — that encodes existing ideas and "
     "creates leakage. They are only an independent check: good holes averaged the 97th percentile."),
])
s.append(P("E. Machine learning", "h2"))
s += qa([
    ("Which models and why?", "Logistic regression as a transparent baseline; Random Forest, ExtraTrees and LightGBM because tree "
     "ensembles handle non-linear relationships and mixed features with little tuning. ExtraTrees won (0.939) — extra randomness "
     "helps with only 65 positives."),
    ("How did you choose negatives?", "Positive–unlabelled framing: random cells more than 2 km from any working, ten per positive. "
     "It is a known limitation — some ‘negatives’ may hide deposits."),
    ("How did you handle imbalance?", "Class weights plus a fixed negative ratio. SMOTE is possible but creates synthetic points "
     "that can be spatially unrealistic."),
    ("Why AUC and PR-AUC?", "ROC-AUC measures ranking; PR-AUC focuses on the rare positives. ExtraTrees PR-AUC 0.59 versus a baseline of ~0.09."),
    ("How do you explain predictions?", "SHAP values for each cell; top drivers were K residual, tilt, magnetic residual and soil "
     "Au — geologically sensible, which is itself a check."),
    ("How do you measure uncertainty?", "Bootstrap ensemble of 20 models; the spread is the ML uncertainty, used in the confidence score."),
    ("How do you avoid overfitting?", "Spatial CV, simple hyperparameters, minimum leaf size, comparison against a logistic baseline, "
     "and checking that SHAP drivers make geological sense."),
    ("Would deep learning help?", "With dozens of deposits, not much; CNNs on image patches need far more labels. Tree ensembles "
     "plus knowledge-driven models are more defensible here. With many projects, transfer learning or self-supervised pre-training could help — "
     "similar to my F3 seismic facies CNN work."),
])
s.append(P("F. Spatial validation", "h2"))
s += qa([
    ("Why do random train/test splits fail on maps?", "Neighbouring cells are nearly identical, so random splitting puts copies "
     "of training cells in the test set. In my results random k-fold gave 0.99, spatial blocks 0.94 — 5 to 9 points of false optimism."),
    ("How did you choose the block size?", "5 km — larger than the size of the alteration and geochemical halos (hundreds of metres "
     "to ~1 km). Properly, use the variogram range of the features or residuals, and test sensitivity."),
    ("What is hide-and-rediscover?", "Hide one whole district of known workings, retrain without it, and check whether it still ranks in "
     "the top 10% of area. ML recovered 67% of 15 districts; two of them are deliberately random pits that should not be found."),
    ("What is a success-rate curve?", "Percentage of known deposits captured versus percentage of area. A good map captures most "
     "deposits in a small area; the diagonal is random."),
    ("Can spatial CV be too pessimistic?", "Yes — if blocks are huge the model must extrapolate into unfamiliar geology. That is why "
     "block size should match the autocorrelation range, not be arbitrarily large."),
])
s.append(P("G. Fuzzy logic, WofE, analogues and integration", "h2"))
s += qa([
    ("Explain your fuzzy model.", "Each evidence layer → logistic membership. Within a component I use fuzzy OR (any strong "
     "evidence counts); across pathway, trap, alteration and leakage I use gamma 0.85, so all components matter but one weak "
     "component does not kill the score."),
    ("Why gamma 0.85?", "Gamma near 1 is lenient (sum-like), near 0 strict (product-like). Literature uses 0.8–0.95; I would tune it by "
     "success-rate on known deposits and run a sensitivity test."),
    ("What does Weights of Evidence tell you?", "Which layers are statistically associated with gold. Soil Au and As had the highest "
     "contrast (~3.7), K/Th, faults and magnetic lows about 2.6–2.8, host rock only 0.27."),
    ("How does the analogue score work?", "Each deposit type has an expected evidence profile; each cell’s profile is compared "
     "(1 − RMS difference). Score = similarity to LS epithermal, penalised if another type fits better. The real Library would "
     "derive these profiles from thousands of extracted reports."),
    ("How do you combine the three?", "Convert each to percentile ranks; weighted mean with weights proportional to AUC − 0.5. "
     "Confidence = 0.7 × agreement (1 − spread of the three ranks) + 0.3 × ML certainty."),
    ("What if the models disagree?", "Disagreement is information: high ML but low fuzzy may mean a pattern the rules miss — or a "
     "label artefact. Those targets get low confidence and go to a geologist for review before money is spent."),
])
s.append(P("H. Targets, drilling and economics", "h2"))
s += qa([
    ("How do you get from a map to a drill target?", "Take the top 3% of area, group connected cells, then attach location, "
     "orientation from the controlling structure, a depth window, evidence and red flags; rank by score, confidence and size."),
    ("How do you choose azimuth and dip?", "From the dominant nearby structure’s strike and dip: drill from the hanging wall, "
     "perpendicular to the vein, at about −55°, so the intercept approximates true width."),
    ("How do you choose depth?", "Deposit-model window (LS epithermal: upper few hundred metres), refined by surface leakage: "
     "strong soil gold → 0–150 m; alteration without leakage → blind, 150–400 m. Real depth needs drilling, boiling-level textures and inversion."),
    ("Brownfield vs greenfield?", "Brownfield targets sit on known workings — lower risk, extend known mineralisation. Greenfield "
     "targets are new ground — higher risk, higher reward. A balanced programme tests both."),
    ("What red flags matter to an investor?", "High As/Sb/Hg (refractory ore, penalties), no geochemical coverage, low confidence, "
     "and targets that depend on a single layer."),
    ("How would you prioritise with a limited budget?", "Expected value: probability × size of prize × economics, versus cost. "
     "First cheap steps (mapping, soils, IP) on high-score / low-confidence targets; drill the high-score, high-confidence ones."),
])
s.append(P("I. LLMs, databases and 3D", "h2"))
s += qa([
    ("How would you extract facts from 10,000 reports?", "NI 43-101 follows a fixed structure: Item 7 geology and mineralisation, "
     "Item 8 deposit types, Item 14 resources. Extract those sections, send them to an LLM with a strict JSON schema (structured "
     "outputs), require page citations, allow ‘unknown’, and spot-check about 10% to measure per-field precision."),
    ("How do you stop hallucinations?", "Schema-constrained output, ‘unknown’ allowed, citations checked against the page text, "
     "numeric cross-checks (e.g. tonnes × grade ≈ contained ounces), and human QC."),
    ("How would you group deposits by geology?", "Encode fingerprints (one-hot categories plus text embeddings), reduce with "
     "PCA/UMAP, cluster with HDBSCAN, and flag outliers — like their slide showing Carlin and MVT groups."),
    ("Describe a database design for this.", "Project tables: licence, samples, assays, collars, surveys, intervals, structures, "
     "workings, raster metadata, grid cells, features, predictions, targets. Library tables: deposits, documents, facts with "
     "citations. PostGIS for spatial queries, e.g. all samples within 500 m of a fault."),
    ("How would you show results in 3D?", "Terrain, drill traces coloured by grade, fault planes and target volumes in PyVista or "
     "Leapfrog; later, a 3D grid from inversion so targets have true depth."),
])
s.append(P("J. Limitations and next steps", "h2"))
s += qa([
    ("What are the weaknesses?", "Synthetic data; label bias towards outcropping deposits; sampling bias; a 2D model with "
     "rule-based depth; a hand-made library; IDW instead of kriging; fuzzy thresholds not yet tuned with geologists."),
    ("What would your first month look like?", "Week 1: data-room inventory and meetings with geologists. Week 2: GeoClean on real "
     "files, map QA in QGIS. Week 3: features and the fuzzy model with their rules. Week 4: ML with spatial CV, hide-and-rediscover "
     "on Nicaragua, first ranked targets reviewed with the team."),
])

# ============================================================ 8 CV
s.append(PageBreak())
s.append(P("8. Your CV stories (behavioural answers)", "h1"))
s.append(P("Use STAR: Situation, Task, Action, Result. Keep each one under 90 seconds."))
s.append(table([
    ["Question", "Story from your CV", "Link to this project"],
    ["Tell me about a data-science project.", "ML lithofacies classification: SEG 2016 dataset, 4,149 samples, 9 wells, 4 models, macro-F1 and confusion matrix.",
     "Wells are spatial groups too — leave-one-well-out is the borehole version of spatial CV."],
    ["Deep learning experience?", "F3 Netherlands seismic facies with CNNs: patch extraction, augmentation, benchmarking.",
     "Possible future: CNNs on geophysical image patches if enough labels exist."],
    ["Geophysical processing?", "Andaman–Nicobar: WGM2012 gravity, spectral depth (basement ~2.5 km, Moho ~25 km), upward continuation, HGM, tilt, shape index, 2D compact inversion.",
     "Same toolkit drives the magnetic features (tilt, upward continuation) and future depth estimates."],
    ["Magnetics?", "Payakaraopeta: IGRF correction, Hilbert transform, RTP maps, regional–residual separation with a 3rd-order polynomial.",
     "Magnetic residual = RTP minus regional — exactly what you did."],
    ["Fieldwork?", "Seismic refraction/MASW, GM-counter radiometrics, SP, resistivity/VES (ABEM); Odisha mapping with strike and dip.",
     "You know what radiometric and structural data mean on the ground, and their noise."],
    ["Building a product / teamwork?", "Smart India Hackathon: FastAPI backend, two AI models, LLM queries, multilingual speech.",
     "LLM integration and an app (Streamlit) for non-programmers."],
    ["Learning fast?", "This project: from slides to a working, tested, deployed prototype in two days.",
     "Shows curiosity across the geoscience–software boundary — their stated priority."],
], [38 * mm, 70 * mm, W - 108 * mm]))
s.append(P("If asked about grades: “My CGPA does not fully reflect my practical work — the projects on my CV, and this "
           "prototype, show what I can do. I’m focused on applied geophysics and data science, which is exactly this role.”", "note"))

# ============================================================ 9 ASK
s.append(P("9. Questions to ask them", "h1"))
s += bullets([
    "What does the Nicaragua data room contain in practice — how complete are the geophysics, soils and drilling?",
    "How do your geologists rank targets today, and how would they like to use the system’s confidence and explanations?",
    "How far has hide-and-rediscover on Nicaragua progressed, and what did you learn from it?",
    "How is the Library built — which fields are extracted, and how is extraction quality checked?",
    "What would success look like for an intern after three months?",
    "Which deposit types matter most across the portfolio — epithermal, orogenic, porphyry?",
])

# ============================================================ 10 PLAN
s.append(P("10. Plan for today and tomorrow", "h1"))
s.append(table([
    ["When", "Do this", "Done when"],
    ["Today (2 h)", "Read sections 1–5. Say the 60-second pitch out loud five times.", "Pitch without notes in about 60 s"],
    ["Today (1 h)", "Click through the live app following section 3, twice, with a timer.", "Demo in under 5 min, no hesitation"],
    ["Today (2 h)", "Section 6 concepts; then questions A, E and F.", "You can explain spatial CV and the 0.99 vs 0.94 chart to a non-expert"],
    ["Tonight (1 h)", "Mock interview with me: reply ‘mock interview’ in this chat.", "Comfortable with follow-up questions"],
    ["Tomorrow morning", "Questions B, C, D, G, H, I, J; section 8 stories.", "Two stories ready for each behavioural question"],
    ["1 hour before", "Wake the Streamlit app; open the figures as a backup; re-read sections 1, 2 and 5.", "App loaded, calm"],
], [30 * mm, W - 30 * mm - 55 * mm, 55 * mm]))
s.append(P("<b>Key papers to mention by name</b> (one line each is enough): McCuaig et al. 2010 (mineral systems); "
           "Hedenquist et al. 2000 (epithermal exploration); Rodriguez-Galiano et al. 2015 (Random Forest for epithermal Au "
           "prospectivity); Roberts et al. 2017 (spatial/blocked cross-validation); Porwal, Carranza &amp; Hale 2003 and "
           "Yousefi &amp; Carranza 2015 (fuzzy prospectivity); Bonham-Carter 1994 (Weights of Evidence); Lundberg &amp; Lee 2017 (SHAP).",
           "note"))

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="IGETS — Interview Preparation Pack", author="Gold Exploration project")
doc.build(s, onFirstPage=on_page, onLaterPages=on_page)
print("ok")
