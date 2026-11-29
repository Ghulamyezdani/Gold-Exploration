"""Generate the IGETS execution plan PDF."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVM", FD + "DejaVuSansMono.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB")
addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")

NAVY = colors.HexColor("#1F2A44")
GOLD = colors.HexColor("#B8892B")
LIGHT = colors.HexColor("#F3F1EC")
GRID = colors.HexColor("#C9C4B8")
LINK = "#1A5FB4"

ss = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=24, leading=30, textColor=NAVY, spaceAfter=6),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12.5, leading=17, textColor=colors.HexColor("#555555")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=16, leading=21, textColor=NAVY, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=12, leading=16, textColor=GOLD, spaceBefore=8, spaceAfter=4),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.6, leading=13.6, spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.6, leading=13.4, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.4, leading=11),
    "cellb": ParagraphStyle("cb", fontName="DVB", fontSize=8.4, leading=11),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.6, leading=11, textColor=colors.white),
    "note": ParagraphStyle("n", fontName="DV", fontSize=8.8, leading=12.4, textColor=colors.HexColor("#333333"),
                           backColor=LIGHT, borderPadding=(6, 6, 6, 6), spaceBefore=6, spaceAfter=10),
    "code": ParagraphStyle("cd", fontName="DVM", fontSize=8, leading=10.5, backColor=LIGHT,
                           borderPadding=(5, 5, 5, 5), spaceBefore=4, spaceAfter=8),
}


def a(url, text=None):
    return f'<a href="{url}" color="{LINK}">{text or url}</a>'


from reportlab.platypus import XPreformatted

def CODE(t):
    return XPreformatted(t.replace('<br/>', '\n'), S['code'])


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def bullets(items):
    return [Paragraph(i, S["bul"], bulletText="•") for i in items]


def table(rows, widths, header=True, zebra=True):
    data = []
    for r_i, row in enumerate(rows):
        st = "head" if (header and r_i == 0) else "cell"
        data.append([c if not isinstance(c, str) else Paragraph(c, S[st]) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return t


W = A4[0] - 36 * mm  # usable width


def phase(num, title, weeks, goal, why, steps, outputs, done, links=None):
    """A phase block: header bar + goal + steps table + outputs/done."""
    out = []
    bar = Table([[Paragraph(f"PHASE {num}", ParagraphStyle("pn", fontName="DVB", fontSize=9, textColor=GOLD)),
                  Paragraph(title, ParagraphStyle("pt", fontName="DVB", fontSize=12.5, leading=15, textColor=colors.white)),
                  Paragraph(weeks, ParagraphStyle("pw", fontName="DV", fontSize=8.5, textColor=colors.white, alignment=2))]],
                colWidths=[20 * mm, W - 52 * mm, 32 * mm])
    bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                             ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    out.append(Spacer(1, 6))
    out.append(bar)
    out.append(Spacer(1, 4))
    out.append(P(f"<b>Goal:</b> {goal}"))
    if why:
        out.append(P(f"<b>Why it matters:</b> {why}"))
    rows = [["#", "Step — what exactly to do", "Tools / how"]]
    for i, (s, tool) in enumerate(steps, 1):
        rows.append([f"{num}.{i}", s, tool])
    out.append(table(rows, [11 * mm, W * 0.60, W - 11 * mm - W * 0.60]))
    out.append(Spacer(1, 3))
    out.append(P(f"<b>Outputs:</b> {outputs}"))
    out.append(P(f"<b>Done when:</b> {done}"))
    if links:
        out.append(P("<b>Links:</b> " + " · ".join(links)))
    return out


def on_page(c, doc):
    c.saveState()
    c.setFont("DV", 7.5)
    c.setFillColor(colors.HexColor("#777777"))
    c.drawString(18 * mm, 10 * mm, "Integrated Gold Exploration Targeting System — Execution Plan")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.restoreState()


story = []

# ---------------- Title ----------------
story += [Spacer(1, 18 * mm),
          P("EXECUTION PLAN", ParagraphStyle("k", fontName="DVB", fontSize=10, textColor=GOLD)),
          P("Integrated Gold Exploration Targeting System", "title"),
          P("Step-by-step plan to build a transparent Mineral Prospectivity Modelling (MPM) "
            "decision-support system from scratch, then prepare for the interview.", "sub"),
          Spacer(1, 8 * mm)]

story.append(table([
    ["Item", "Detail"],
    ["Project", "Sun Valley Investments — Project (a): Integrated Gold Exploration Targeting System"],
    ["Ultimate deliverable", "Ranked, drill-ready targets: <b>location, depth, orientation, supporting evidence</b> — each with "
                             "a <b>prospectivity</b> score, a <b>confidence</b> level and an <b>explanation</b>"],
    ["Approach", "Three methods side by side: <b>machine learning</b> (RF / gradient boosting), <b>knowledge-driven fuzzy logic</b> "
                 "(+ Weights of Evidence), and <b>analogue similarity</b> to a Global Deposit Library built from NI 43-101 reports"],
    ["Build order", "Part A: build the project end to end (Phases 0–12) → Part B: interview preparation (Phase 13)"],
    ["Duration", "Full build ≈ 12 weeks part-time · Fast-track ≈ 3 weeks if your interview is sooner (see Section 5)"],
    ["Code home", "GitHub repo <b>ghulamyezdani/gold-exploration</b>, Python package <b>igets</b>"],
    ["Date", "29 November 2026 · Version 1.0"],
], [38 * mm, W - 38 * mm]))

story.append(Spacer(1, 8 * mm))
story.append(P("Contents", "h2"))
story += bullets([
    "1. What I understood from your project document",
    "2. Key decisions (and why)",
    "3. How we will work together",
    "4. The system at a glance (architecture + 8-step workflow)",
    "5. Timeline — full plan and fast-track plan",
    "6. Phase-by-phase execution plan (Phases 0–12)",
    "7. Phase 13 — Interview preparation (after the build)",
    "8. Data sources with links",
    "9. Software and tools with links",
    "10. Research papers and reading list with links",
    "11. Risks and how we handle them",
    "12. What I need from you to start",
])
story.append(PageBreak())

# ---------------- 1. Understanding ----------------
story.append(P("1. What I understood from your project document", "h1"))
story.append(P("Your 15-page document combines the company description, the project slides and the "
               "skills/preparation slides. My reading of it:"))
story += bullets([
    "<b>Goal:</b> build an MPM system that <b>ranks exploration targets</b> by combining geological knowledge, comparison to known "
    "deposits, and machine learning — not just an ML model but a <b>transparent, defensible decision-support framework</b>.",
    "<b>Reusable on any licence, any location.</b> Nicaragua and Chile are <i>test cases</i>, not the objective.",
    "<b>Two databases:</b> (1) <b>The Library</b> — a Global Deposit Database built from 10,000+ public reports, giving a "
    "<i>fingerprint of every deposit</i> and an <i>empirical model per deposit type</i>; it is reference data, never searched for "
    "targets. (2) <b>The Project Data</b> — the exploration project's maps, geochemistry, geophysics and drilling; this is what we search.",
    "<b>Six layers</b> from the Nicaragua (HEMCO) data room: aeromagnetics RTP (magnetite destroyed by alteration), radiometrics K "
    "(clay–sericite alteration), soil geochemistry (Au, As, Sb leaking to surface), structures and veins (fluid pathways), historical "
    "workings (<b>positive training labels</b>), drill collars (<b>validation only, never a feature</b>).",
    "<b>Geology becomes features:</b> Pathway (distance to faults, fault density, intersections), Trap (vein orientation, favourable "
    "host rock), Alteration (K and Th/K highs, magnetic lows), Leakage (soil/rock Au, As, Sb, Hg), Analogues (NI 43-101 library).",
    "<b>8-step workflow:</b> Ingest → Clean (GeoClean) → Grid (250–500 m) → Engineer features → Model (RF/GBM + fuzzy) → "
    "Validate (spatial block CV, success-rate curves, uncertainty) → Map (probability + agreement) → Rank targets. "
    "Plus a <b>feedback loop</b>: new drilling updates labels and models are retrained.",
    "<b>Output per target:</b> Prospectivity (score), Confidence (higher when the three approaches agree), Explanation (features, "
    "deposit models, analogues and method that drove the ranking).",
    "<b>Progress already shown by the company:</b> a pipeline grouping deposits by geology alone, an app to explore groups and outliers, "
    "and an early 'find the most similar known deposits' (analogue) search. <b>Next phase:</b> targeting on real project data, "
    "combining the three into one ranked list, validating on Nicaragua (hide-and-rediscover), then transfer to Chile, Colombia, Canada.",
    "<b>Skills they look for:</b> Python (pandas, NumPy, clean tested code), geospatial Python (geopandas, rasterio), ML (RF, GBM, "
    "validation), spatial thinking (why random splits fail on maps), LLMs/NLP (extracting facts from long technical reports), "
    "databases and 3D (SQL, data models, 3D visualisation), plus deposit models, structural geology, QGIS, Leapfrog/3D viewer.",
])
story.append(P("<b>Important finding:</b> the slide footnote says the Nicaragua data room is <i>“Sun Valley internal data, no "
               "public link”</i>. The data room is HEMCO — the Bonanza property of Mineros S.A. in Nicaragua — whose NI 43-101 "
               "technical report (SLR, 2023) <i>is</i> public. That shapes Decision 1 below.", "note"))

# ---------------- 2. Decisions ----------------
story.append(P("2. Key decisions (and why)", "h1"))
story.append(table([
    ["#", "Decision", "Reason / interview value"],
    ["D1", "Build and demonstrate on a <b>public stand-in area</b>: the <b>northern Nevada Rift, USA</b> (low-sulphidation "
           "epithermal Au-Ag: Midas, Mule Canyon, Ivanhoe, Sleeper), using only free USGS data.",
     "Same deposit style as Nicaragua's Tertiary volcanic-arc epithermal veins; every layer the slides list exists publicly "
     "(magnetics, K/Th/U radiometrics, geochemistry, geology, faults, deposits). You can show real maps in the interview "
     "without touching confidential data."],
    ["D2", "Write the code <b>location-agnostic</b>: one YAML config per licence (bounding box, CRS, cell size, layer paths).",
     "Directly proves the slide's 'reusable on any licence' requirement. Nicaragua (UTM 16N, EPSG:32616) and Chile "
     "(UTM 19S, EPSG:32719) are just new config files."],
    ["D3", "Use the <b>public Nicaraguan NI 43-101 reports</b> (HEMCO, El Limón, La Libertad, La India) to seed the Library "
           "and test the LLM extraction step.", "Lets you talk credibly about the company's real test area and deposit styles."],
    ["D4", "Three scoring approaches (ML, fuzzy/WofE, analogue) → rank-normalise → combine; confidence = agreement.",
     "Matches the slides' 'Two models side by side' plus the Library, and the Output slide's 'Confidence: higher when the "
     "three approaches agree'."],
    ["D5", "Honest validation first: <b>spatial block cross-validation</b>, success-rate curves, hide-and-rediscover; drill collars held out.",
     "This is the 'Spatial thinking' skill on the slides — a favourite interview question."],
    ["D6", "Python only, open-source stack exactly as on the slide 'Python models and algorithms', plus QGIS for checking maps.",
     "Shows you know the company's toolset."],
], [10 * mm, W * 0.47, W - 10 * mm - W * 0.47]))

# ---------------- 3. Working together ----------------
story.append(P("3. How we will work together", "h1"))
story.append(P("Every phase follows the same loop, so you understand everything you will have to defend in the interview:"))
story.append(table([
    ["Step", "Who", "What happens"],
    ["1. Explain", "Me", "Short explanation of the geology + data science concept behind the phase (in plain language)."],
    ["2. Build", "Me (you review)", "I write the code, tests and a notebook in the repo, on branch claude/peaceful-planck-92xisz, and push."],
    ["3. Run", "You", "You pull the code and run it on your laptop with the downloaded data (the data portals are blocked from my "
                      "cloud container, so real data runs on your machine; I test with small synthetic data)."],
    ["4. Check", "Both", "You send me screenshots / outputs; we check maps in QGIS and fix problems."],
    ["5. Commit + notes", "Me", "Commit, and add an <b>interview-notes</b> page for that phase (what we did, why, likely questions)."],
], [26 * mm, 28 * mm, W - 54 * mm]))
story.append(P("<b>Rule of thumb:</b> one phase = one working, tested, committed result. Nothing is skipped silently.", "note"))

# ---------------- 4. Architecture ----------------
story.append(P("4. The system at a glance", "h1"))
story.append(P("<b>Architecture</b>", "h2"))
story.append(CODE(
    "THE LIBRARY (reference)                    THE PROJECT DATA (searched)<br/>"
    "NI 43-101 PDFs ─► LLM extraction           Shapefiles, grids, assays, drill tables<br/>"
    "     │            (Claude API, JSON)               │  Ingest + GeoClean<br/>"
    "     ▼                                             ▼<br/>"
    "Deposit fingerprints + type models         Grid (250–500 m cells) ─► Features<br/>"
    "     │   clustering · analogue search            │  (pathway, trap, alteration, leakage)<br/>"
    "     │                                ┌──────────┼──────────────┐<br/>"
    "     └──── informs features/labels ──►│  ML      │ Fuzzy + WofE │ Analogue similarity<br/>"
    "                                      └──────────┴──────┬───────┘<br/>"
    "                     Validate (spatial block CV, success-rate, hide-and-rediscover)<br/>"
    "                                                        ▼<br/>"
    "     Prospectivity + Confidence (agreement) + Explanation (SHAP, memberships, analogues)<br/>"
    "                                                        ▼<br/>"
    "       Ranked drill-ready targets: location · depth · orientation · evidence<br/>"
    "                                                        ▼<br/>"
    "     Streamlit app + 3D view  ◄── feedback loop: new drilling → labels → retrain",
    ))
story.append(P("<b>Repository layout we will build</b>", "h2"))
story.append(CODE(
    "gold-exploration/<br/>"
    "├─ config/            nevada_rift.yaml, nicaragua_hemco.yaml, chile.yaml (one per licence)<br/>"
    "├─ data/              raw/ · interim/ · processed/   (never committed — .gitignore)<br/>"
    "├─ src/igets/<br/>"
    "│  ├─ ingest.py · geoclean.py · grid.py · features/ (structure, geophysics, geochem)<br/>"
    "│  ├─ library/ (extract_llm.py, schema.py, cluster.py, analogues.py)<br/>"
    "│  ├─ models/ (ml.py, fuzzy.py, wofe.py, analogue_score.py)<br/>"
    "│  ├─ validate.py · integrate.py · targets.py · viz3d.py<br/>"
    "├─ app/streamlit_app.py      ├─ notebooks/ (one per phase)      ├─ tests/<br/>"
    "├─ docs/ (proposal, roadmap, interview notes, report)<br/>"
    "└─ environment.yml · pyproject.toml · Makefile  (make data / features / train / targets / app)",
    ))

# ---------------- 5. Timeline ----------------
story.append(P("5. Timeline", "h1"))
story.append(P("Pick the column that fits your interview date. The fast-track builds a complete, honest end-to-end demo; "
               "the full plan adds the LLM library at scale, transfer testing, 3D and the polished app."))
story.append(table([
    ["Phase", "Work", "Full plan", "Fast-track"],
    ["0", "Foundations, setup, background reading", "Week 1", "Days 1–2"],
    ["1", "Study area, data download, data inventory", "Week 1–2", "Days 2–3"],
    ["2", "Project database + GeoClean", "Week 2", "Days 4–5"],
    ["3", "Grid + labels", "Week 3", "Day 6"],
    ["4", "Feature engineering", "Week 3–4", "Days 7–9"],
    ["5", "Unsupervised analysis", "Week 4", "Day 10 (light)"],
    ["6", "Global Deposit Library (LLM extraction, clusters, analogue search)", "Week 5–6", "Days 10–12 (10–20 reports)"],
    ["7", "Supervised ML + spatial CV + SHAP", "Week 7", "Days 13–14"],
    ["8", "Knowledge-driven: fuzzy logic + Weights of Evidence + analogue score", "Week 8", "Days 15–16"],
    ["9", "Validation suite", "Week 8–9", "Day 17"],
    ["10", "Integration + drill-ready targets", "Week 9–10", "Days 18–19"],
    ["11", "App, 3D view, feedback loop", "Week 10–11", "Day 20 (app only)"],
    ["12", "Transfer test + report + deck", "Week 11–12", "Day 21 (report + deck)"],
    ["13", "Interview preparation", "Week 12+", "Days 21–23"],
], [14 * mm, W - 14 * mm - 60 * mm, 28 * mm, 32 * mm]))

# ---------------- 6. Phases ----------------
story.append(PageBreak())
story.append(P("6. Phase-by-phase execution plan", "h1"))
story.append(P("Each phase lists the goal, the exact steps, the tools, the outputs and a 'done when' check. "
               "Links to every dataset, tool and paper are collected in Sections 8–10."))

story += phase(0, "Foundations and setup", "Full: wk 1 · Fast: d1–2",
    "A working development environment and the minimum background to understand every later step.",
    "Interviewers test whether you understand <i>why</i> each layer matters, not only the code.",
    [
        ("Install <b>Miniforge</b> (conda), <b>Git</b>, <b>VS Code</b>, <b>QGIS LTR</b>.", "Links in Section 9"),
        ("Clone the repo; create the environment <font face='DVM'>conda env create -f environment.yml</font>; "
         "activate <font face='DVM'>igets</font>.", "Git, conda"),
        ("Create the repo skeleton (folders above), <font face='DVM'>.gitignore</font> for data/, a smoke test; run "
         "<font face='DVM'>pytest</font>.", "pytest"),
        ("Background reading (≈ 6–8 h): epithermal low- vs high-sulphidation, orogenic, porphyry models; the mineral-systems "
         "approach (source–pathway–trap–alteration–leakage); MPM basics; spatial cross-validation.",
         "Papers 1–5, 9–10 in Section 10"),
        ("QGIS practice: load a shapefile and a GeoTIFF, reproject to UTM, clip to a polygon, sample raster values to points.",
         "QGIS"),
        ("Learn the coordinate basics: geographic (EPSG:4326) vs projected UTM (metres); why distances need a projected CRS.",
         "pyproj docs"),
    ],
    "Working <font face='DVM'>igets</font> environment; repo skeleton; one-page geology notes.",
    "<font face='DVM'>pytest</font> passes and QGIS opens a raster and a shapefile in the same projection.")

story += phase(1, "Study area and data acquisition", "Full: wk 1–2 · Fast: d2–3",
    "Download every public layer for the Nevada Rift stand-in area and record it in a data inventory.",
    "Mirrors the company's 'full data inventory' milestone; the inventory table is itself a deliverable.",
    [
        ("Define the area of interest in <font face='DVM'>config/nevada_rift.yaml</font>: approx. lon −118.3 to −116.5, "
         "lat 40.4 to 41.8; working CRS UTM 11N (EPSG:32611); cell size 250 m.", "YAML"),
        ("Geology polygons + structure lines: USGS State Geologic Map Compilation (Nevada subset).", "SGMC (D1)"),
        ("Aeromagnetics: USGS DS 234 Nevada magnetic grid (Geosoft format → convert with Harmonica / GDAL).", "DS 234 (D2)"),
        ("Radiometrics K, eTh, eU grids: USGS NURE Bayesian radiometric grids.", "D3"),
        ("Geochemistry (Au, As, Sb, Hg, Ag): NURE-HSSR stream sediments / National Geochemical Database.", "D4, D5"),
        ("Faults: SGMC structures + USGS Quaternary Fault and Fold Database.", "D6"),
        ("Known deposits / workings (labels): USGS MRDS, filtered to Au deposits inside the AOI.", "D7"),
        ("Download 10–20 NI 43-101 reports (Nicaragua + Nevada epithermal) as PDFs for the Library.", "D9–D13"),
        ("Fill <font face='DVM'>docs/data_inventory.csv</font>: layer, source URL, format, CRS, resolution, date, licence, notes.",
         "pandas / Excel"),
        ("Open everything in QGIS on the same footprint; screenshot a 6-panel figure like the company's slide.", "QGIS"),
    ],
    "<font face='DVM'>data/raw/</font> populated; data inventory; 6-panel overview figure.",
    "Every layer opens in QGIS, overlaps the AOI, and is listed in the inventory.")

story += phase(2, "Project database and GeoClean", "Full: wk 2 · Fast: d4–5",
    "One command turns messy raw files into a clean, standardised project database.",
    "The slides name 'GeoClean': standardising codes, units, detection limits and coordinates is most of the real work.",
    [
        ("Readers for vectors (shapefile/GeoPackage), rasters (GeoTIFF, Geosoft grids), CSV assays, drill tables "
         "(collar, survey, assay).", "geopandas, rasterio, harmonica"),
        ("Reproject everything to the config CRS; clip to the licence boundary + 2 km buffer (avoids edge effects).",
         "pyproj, shapely"),
        ("Geochem cleaning: unify units (ppb → ppm), parse '&lt;0.005' below-detection values to half the detection limit "
         "and flag them, remove duplicates, standardise element names (Au_ppb → Au_ppm).", "pandas, custom geoclean"),
        ("Transform geochemistry: log10 and centred log-ratio (CLR) for compositional data.", "numpy"),
        ("Store in a <b>GeoPackage</b> (simple) with tables: licence, geology, structures, samples, workings, collars, "
         "surveys, assays, rasters_meta. Optional: DuckDB-spatial or PostGIS for SQL practice.", "SQL, DuckDB/PostGIS"),
        ("Unit tests for every cleaning rule (e.g. '&lt;5 ppb' → 0.0025 ppm, flag = censored).", "pytest"),
    ],
    "<font face='DVM'>data/processed/project.gpkg</font>; <font face='DVM'>src/igets/geoclean.py</font> with tests; data-model diagram.",
    "<font face='DVM'>make data</font> rebuilds the database from raw files with no manual steps; tests pass.")

story += phase(3, "Grid and labels", "Full: wk 3 · Fast: d6",
    "Split the licence into regular cells and attach training labels.",
    "Every model works on the same cell table — the backbone of the system.",
    [
        ("Build a 250 m fishnet over the licence (and 500 m for a sensitivity test); cell_id, centroid X/Y, licence mask.",
         "numpy, geopandas"),
        ("Positive labels = cells containing or within one cell of historical workings / Au occurrences (filtered by deposit "
         "type so Carlin-type points do not pollute an epithermal model).", "geopandas sjoin"),
        ("Keep drill collars in a separate validation table — <b>never</b> a feature (they are where people already looked).",
         "—"),
        ("Assign each cell to a spatial block (e.g. 5–10 km squares) for later spatial cross-validation.", "numpy"),
    ],
    "<font face='DVM'>grid.parquet</font> (cells, labels, block_id); map of positives.",
    "Cell count and positive count make sense (e.g. ~400k cells, tens to low hundreds of positives).")

story += phase(4, "Feature engineering — geology becomes features", "Full: wk 3–4 · Fast: d7–9",
    "Compute every mineral-system proxy for every cell.",
    "This is where geological knowledge enters the model; each feature must have a geological reason.",
    [
        ("<b>Pathway:</b> distance to nearest fault (scipy cKDTree on densified fault vertices); fault density (length per km² in a "
         "moving window); fault-intersection density; distance to faults of a given strike (NE vs NW).", "scipy, shapely"),
        ("<b>Trap:</b> host-rock class (andesite/tuff/rhyolite = favourable) one-hot; distance to lithological contacts; "
         "local vein/fault orientation.", "geopandas"),
        ("<b>Alteration — magnetics:</b> RTP value, analytic signal, tilt derivative, local magnetic low (RTP minus smoothed "
         "regional); edge/lineament filters.", "harmonica, scikit-image"),
        ("<b>Alteration — radiometrics:</b> K, eTh, K/Th ratio, Th/K, K anomaly (residual vs lithology mean).", "rasterio, numpy"),
        ("<b>Leakage — geochemistry:</b> interpolate Au, As, Sb, Hg, Ag (ordinary kriging or IDW) after a variogram; "
         "z-scores; a 'pathfinder factor' from PCA of CLR data; a sample-coverage mask so empty areas are not treated as barren.",
         "PyKrige, gstools, scikit-learn"),
        ("Sample all rasters to cell centroids; build the feature table; check correlation, remove near-duplicates.",
         "rasterio.sample, pandas"),
        ("Plot every feature as a map (notebook) and sanity-check against known deposits.", "matplotlib"),
    ],
    "<font face='DVM'>features.parquet</font> (≈ 20–40 features) + feature dictionary (name, formula, geological meaning).",
    "Every feature has a map, a definition and a geological justification.")

story += phase(5, "Unsupervised analysis", "Full: wk 4 · Fast: d10 (light)",
    "Understand the data before supervised modelling: element associations, domains and anomalies.",
    "Matches slide step 3 ('Unsupervised analysis') and catches data problems early.",
    [
        ("PCA on CLR-transformed geochemistry → element associations (e.g. Au-As-Sb-Hg epithermal factor).", "scikit-learn PCA"),
        ("k-means and HDBSCAN on features → geochemical/geophysical domains.", "scikit-learn"),
        ("IsolationForest → multivariate outlier anomalies (a label-free prospectivity indicator).", "scikit-learn"),
    ],
    "Factor maps, domain map, anomaly map; short interpretation notes.",
    "You can explain each factor and domain in geological terms.")

story += phase(6, "The Library — Global Deposit Database", "Full: wk 5–6 · Fast: d10–12",
    "Build deposit fingerprints from public reports, cluster them by geology, and enable 'find the most similar deposits'.",
    "Recreates the company's existing progress (grouping deposits, outliers, analogue search) and covers the 'LLMs and NLP' skill.",
    [
        ("Collect reports from SEDAR+ and company sites; use USGS MRDS as a location skeleton.", "SEDAR+, MRDS"),
        ("Define the fingerprint schema (Pydantic): name, country, coordinates, deposit type, host rocks, age, alteration, "
         "structural control, vein strike/dip, pathfinder elements, grade, tonnage, depth extent, geometry, page citations.",
         "pydantic"),
        ("Extract text with page numbers (pdfplumber); split long reports into sections (Geology, Mineralisation, Deposit type).",
         "pdfplumber"),
        ("LLM extraction with the Claude API using <b>structured outputs</b> (<font face='DVM'>client.messages.parse</font> with the "
         "Pydantic schema, model <font face='DVM'>claude-opus-5-5</font>); store source page for every fact; 'unknown' instead of guessing.",
         "anthropic SDK"),
        ("Quality control: manually check 10% of extractions against the PDF; record precision per field.", "spreadsheet"),
        ("Store in <font face='DVM'>library.duckdb</font> / SQLite (tables: deposits, documents, facts, citations).", "SQL"),
        ("Cluster deposits by geology only (one-hot + text embedding → UMAP/PCA → HDBSCAN); label clusters "
         "(epithermal, Carlin, porphyry, orogenic, MVT...); flag outliers.", "scikit-learn, umap-learn"),
        ("Empirical model per deposit type: typical host, alteration, pathfinders, depth window, vein orientation.", "pandas"),
        ("Analogue search: nearest neighbours (cosine similarity) — 'which known deposits does this target look like?'.",
         "scikit-learn NearestNeighbors"),
    ],
    "<font face='DVM'>library.duckdb</font>, cluster plot, deposit-type models, analogue-search function + notebook.",
    "Given a deposit (e.g. HEMCO/Bonanza) the tool returns sensible analogues with cited evidence.")

story += phase(7, "Data-driven model — machine learning", "Full: wk 7 · Fast: d13–14",
    "Predict the probability of gold for every cell, honestly validated.",
    "The core ML skill on the slides: RF, gradient boosting, validation.",
    [
        ("Training set: positives + negatives sampled far from known mineralisation (e.g. > 2 km; 'positive-unlabelled' framing); "
         "ratio around 1:5–1:10 with class weights.", "numpy, imbalanced-learn"),
        ("Baseline: logistic regression (scaled features).", "scikit-learn"),
        ("Models: Random Forest, ExtraTrees, LightGBM, XGBoost.", "scikit-learn, lightgbm, xgboost"),
        ("<b>Spatial block cross-validation</b>: GroupKFold on block_id (block size ≥ variogram range); compare with random "
         "k-fold to <i>show</i> the inflated scores — a great interview slide.", "GroupKFold"),
        ("Tune hyperparameters inside the spatial CV only.", "scikit-learn"),
        ("Predict on all cells; bootstrap ensemble (e.g. 20 models) → mean probability + uncertainty (std).", "numpy"),
        ("Explain: SHAP global importance and per-cell explanations.", "shap"),
    ],
    "ML probability raster, uncertainty raster, CV results table, SHAP plots.",
    "Spatial-CV AUC reported (target ≥ 0.80) and the random-vs-spatial gap is explained.")

story += phase(8, "Knowledge-driven models — fuzzy logic, Weights of Evidence, analogue score", "Full: wk 8 · Fast: d15–16",
    "Encode the geologist's rules so the system works even where known deposits are few.",
    "Slide: 'Why both? ML finds patterns people miss but needs examples; fuzzy logic stays explainable where deposits are few.'",
    [
        ("Write the expert rules per mineral-system component (pathway, trap, alteration, leakage) with thresholds from "
         "the Library deposit-type model and literature.", "docs"),
        ("Membership functions 0–1: decreasing sigmoid for distance to fault, increasing sigmoid for As z-score and K/Th, "
         "decreasing for magnetic residual.", "scikit-fuzzy / numpy"),
        ("Combine: fuzzy AND (min) or OR (max) within a component; fuzzy <b>γ operator</b> (γ ≈ 0.8–0.9) across components.",
         "numpy"),
        ("Weights of Evidence on binarised layers: W+, W−, contrast C, studentised C; conditional-independence check.",
         "numpy"),
        ("Analogue score per cell: similarity of the cell's features to the Library's empirical model for the target deposit type.",
         "scikit-learn"),
    ],
    "Fuzzy prospectivity raster, WofE posterior raster, analogue-score raster, rule documentation.",
    "Each score map is explainable layer by layer and validated with the same success-rate curve.")

story += phase(9, "Validation suite", "Full: wk 8–9 · Fast: d17",
    "Measure how well each approach finds gold it has not seen.",
    "Defensibility is the stated objective; validation is what makes the targets credible to investors.",
    [
        ("ROC-AUC and PR-AUC on spatial folds for every model.", "scikit-learn"),
        ("Success-rate (training) and prediction-rate (hold-out) curves: % deposits captured vs % area.", "numpy, matplotlib"),
        ("<b>Hide-and-rediscover:</b> hide 20–30% of known deposits (a whole district at a time), retrain, check how many fall in "
         "the top 10% area.", "custom"),
        ("Drill collars as independent check: hit-rate of high-grade intercepts inside high-prospectivity cells.", "pandas"),
        ("Sensitivity: cell size 250 vs 500 m, negative-sampling distance, block size, feature subsets; importance stability.",
         "custom"),
    ],
    "Validation report with curves and tables for all approaches.",
    "Clear statement of how good each model is, where it fails, and why.")

story += phase(10, "Integration and drill-ready targets", "Full: wk 9–10 · Fast: d18–19",
    "Combine the three approaches into one ranked list of drill-ready targets.",
    "This is the ultimate deliverable on slide 2.",
    [
        ("Rank-normalise the ML, fuzzy and analogue scores to 0–1.", "numpy"),
        ("Prospectivity = weighted mean (weights from validation skill).", "numpy"),
        ("Confidence = agreement between approaches (1 − normalised std) combined with ML bootstrap uncertainty.", "numpy"),
        ("Targets: threshold top x% → connected components → polygons; drop tiny ones; rank by score × size × geology.",
         "scikit-image, shapely"),
        ("Drill-ready attributes: <b>location</b> (peak/centroid X,Y), <b>orientation</b> (dominant fault/vein strike and dip in "
         "the polygon → suggested hole azimuth/dip perpendicular to veins), <b>depth window</b> (deposit-type model, e.g. "
         "epithermal ore near the paleo-boiling level ≈ 0–500 m, refined by drill intercepts), <b>evidence</b> (top SHAP "
         "features, fuzzy memberships, top-3 analogues).", "custom"),
        ("Metallurgy red flags: high As/Sb/Hg → possible refractory ore / deleterious elements.", "rules"),
        ("Target cards: one row/page per target with map snippet, scores, evidence, risks.", "pandas, matplotlib"),
    ],
    "<font face='DVM'>targets.gpkg</font>, <font face='DVM'>targets.csv</font>, prospectivity + confidence GeoTIFFs, target cards.",
    "Top targets coincide with known districts in validation and each target has a written explanation.")

story += phase(11, "App, 3D view and feedback loop", "Full: wk 10–11 · Fast: d20",
    "Make the system usable by geologists and investors.",
    "Covers the 'Databases and 3D' skill and the company's 'app to explore' progress.",
    [
        ("Streamlit app: layer map (folium), target table with filters, target card, library explorer, analogue search.",
         "streamlit, folium"),
        ("3D scene: terrain + drillholes + target volumes + structure planes.", "PyVista (or Leapfrog Viewer)"),
        ("Feedback loop: add new drill results → update labels → <font face='DVM'>make train targets</font> retrains everything.",
         "Makefile"),
    ],
    "Running app; 3D screenshots; documented feedback loop.",
    "A non-programmer can open the app and understand why target #1 ranks first.")

story += phase(12, "Transfer test, report and deck", "Full: wk 11–12 · Fast: d21",
    "Prove reusability and package the work.",
    "Slide 15: 'test transfer to projects in Chile, Colombia, Canada'.",
    [
        ("Write a second config (another public area, e.g. a Canadian or Chilean district) and run the full pipeline unchanged.",
         "YAML"),
        ("Compare performance and discuss what transferred and what did not.", "notebook"),
        ("Technical report (≈ 15–20 pages), 10–12 slide deck, clean README, 3-minute demo video.", "docs"),
    ],
    "Report, deck, demo, tagged release v1.0.",
    "Everything reproduces from a fresh clone with the documented commands.")

# ---------------- 7. Interview ----------------
story.append(PageBreak())
story.append(P("7. Phase 13 — Interview preparation (after the build)", "h1"))
story.append(P("Interview prep starts after the build, but every phase leaves interview notes behind, so most of the "
               "material will already exist."))
story.append(table([
    ["#", "Step", "Output"],
    ["13.1", "Project story: 60-second pitch, 5-minute walkthrough, 15-minute deep dive (problem → data → method → results → limits).",
     "Scripts you can say out loud"],
    ["13.2", "Map every company slide to what you built (e.g. 'Two models side by side' → Phases 7–8, with your own results).",
     "Slide-to-work table"],
    ["13.3", "Question bank with model answers (≈ 80 questions): geology (epithermal model, boiling, alteration halos, "
             "magnetite destruction, K/Th), ML (RF vs GBM, imbalance, PU learning, SHAP), spatial CV, fuzzy γ, WofE, "
             "LLM extraction and hallucination control, SQL data model, 3D, drilling, metallurgy, exploration economics.",
     "Q&amp;A document"],
    ["13.4", "Your results in numbers: AUC (spatial vs random), success-rate %, hide-and-rediscover %, top targets.",
     "One-page cheat sheet"],
    ["13.5", "Limitations and next steps (sampling bias, label scarcity, 2D → 3D, inversion, active learning).",
     "Honest 'what I would do next'"],
    ["13.6", "Mock interviews with me (technical + behavioural), then fix weak answers.", "Two or three rounds"],
], [12 * mm, W - 12 * mm - 42 * mm, 42 * mm]))

# ---------------- 8. Data ----------------
story.append(P("8. Data sources with links", "h1"))
story.append(table([
    ["ID", "Dataset", "Use", "Link"],
    ["D1", "USGS State Geologic Map Compilation (SGMC), Horton et al. 2017", "Geology, contacts, structures",
     a("https://doi.org/10.5066/F7WH2N65") + "<br/>" + a("https://pubs.usgs.gov/publication/ds1052", "Report DS 1052")],
    ["D2", "USGS DS 234 — Nevada magnetic and gravity maps and data", "Aeromagnetics (RTP)",
     a("https://pubs.usgs.gov/ds/2006/234/")],
    ["D3", "Bayesian modelling of NURE airborne radiometric data — K, eU, eTh grids (Goldman &amp; Ellefsen 2020)",
     "Radiometrics", a("https://doi.org/10.5066/P9YEAFHI")],
    ["D4", "NURE-HSSR reformatted geochemical data (OFR 97-492, S.M. Smith)", "Stream-sediment geochemistry",
     a("https://pubs.usgs.gov/of/1997/492")],
    ["D5", "USGS National Geochemical Database", "Rock/soil/sediment geochemistry",
     a("https://www.usgs.gov/energy-and-minerals/mineral-resources-program/science/national-geochemical-database", "usgs.gov — NGDB")],
    ["D6", "USGS Quaternary Fault and Fold Database", "Young faults", a("https://www.usgs.gov/programs/earthquake-hazards/faults")],
    ["D7", "USGS Mineral Resources Data System (MRDS)", "Deposits / workings (labels), Library skeleton",
     a("https://mrdata.usgs.gov/mrds/")],
    ["D8", "Mineral Resources Online Spatial Data (portal for D3–D7)", "Browse and download", a("https://mrdata.usgs.gov/")],
    ["D9", "SEDAR+ (Canadian filings — NI 43-101 technical reports)", "Library reports", a("https://www.sedarplus.ca")],
    ["D10", "El Limón Complex technical report, Nicaragua (2021)", "Library / Nicaragua geology",
     a("https://www.equinoxgold.com/wp-content/uploads/2025/06/2021-El-Limon.pdf", "equinoxgold.com — 2021 El Limón")],
    ["D11", "La Libertad Complex technical report, Nicaragua (2022)", "Library / Nicaragua geology",
     a("https://www.equinoxgold.com/wp-content/uploads/2025/06/2022-La-Libertad.pdf", "equinoxgold.com — 2022 La Libertad")],
    ["D12", "Calibre Mining technical-report index (El Limón, Pavón, La Libertad, Nevada assets)", "Library",
     a("https://calibremining.com/assets/technical-reports")],
    ["D13", "HEMCO property NI 43-101 (Mineros S.A., SLR, eff. 31 Dec 2022) and La India FS (Condor Gold, SRK 2022)",
     "The company's test area + analogue", "Search SEDAR+ for 'Mineros' / 'Condor Gold'"],
    ["D14", "USGS Descriptive mineral-deposit models (Cox &amp; Singer 1986, Bulletin 1693)", "Deposit-type models",
     a("https://pubs.usgs.gov/bul/b1693/")],
], [11 * mm, W * 0.37, W * 0.2, W - 11 * mm - W * 0.57]))
story.append(P("Note: the USGS portals and SEDAR+ were not reachable from my cloud container, so you will download data on "
               "your own computer; I verified that each source exists via web search. Data portals sometimes move — if a link has "
               "changed, search the dataset title or DOI.", "note"))

# ---------------- 9. Tools ----------------
story.append(P("9. Software and tools with links", "h1"))
story.append(table([
    ["Purpose", "Tool", "Link"],
    ["Python distribution", "Miniforge (conda / mamba), Python 3.11+", a("https://github.com/conda-forge/miniforge")],
    ["Editor / version control", "VS Code, Git, GitHub", a("https://code.visualstudio.com") + " · " + a("https://git-scm.com")],
    ["GIS desktop", "QGIS (LTR)", a("https://qgis.org")],
    ["Tables / arrays", "pandas, NumPy", a("https://pandas.pydata.org") + " · " + a("https://numpy.org")],
    ["Vector / raster / CRS", "geopandas, rasterio, pyproj, shapely",
     a("https://geopandas.org") + " · " + a("https://rasterio.readthedocs.io") + " · " +
     a("https://pyproj4.github.io/pyproj/") + " · " + a("https://shapely.readthedocs.io")],
    ["Geophysics grids + filters", "Harmonica (Fatiando a Terra) — reads Oasis montaj grids, RTP, derivatives",
     a("https://www.fatiando.org/harmonica/")],
    ["Distances, interpolation, images", "SciPy (cKDTree), PyKrige, GSTools, scikit-image",
     a("https://scipy.org") + " · " + a("https://geostat-framework.readthedocs.io/projects/pykrige/", "PyKrige") + " · " +
     a("https://geostat-framework.org", "GSTools") + " · " + a("https://scikit-image.org")],
    ["Machine learning", "scikit-learn (RF, ExtraTrees, PCA, k-means, HDBSCAN, IsolationForest, GroupKFold)",
     a("https://scikit-learn.org")],
    ["Gradient boosting", "LightGBM, XGBoost", a("https://lightgbm.readthedocs.io") + " · " + a("https://xgboost.readthedocs.io")],
    ["Fuzzy logic", "scikit-fuzzy", a("https://github.com/scikit-fuzzy/scikit-fuzzy")],
    ["Imbalance / explanation", "imbalanced-learn, SHAP", a("https://imbalanced-learn.org") + " · " + a("https://shap.readthedocs.io")],
    ["Maps / app", "folium, Streamlit", a("https://python-visualization.github.io/folium/") + " · " + a("https://streamlit.io")],
    ["3D", "PyVista (Leapfrog is the commercial industry tool)", a("https://pyvista.org")],
    ["Databases / SQL", "GeoPackage, DuckDB (spatial), PostgreSQL + PostGIS", a("https://duckdb.org") + " · " + a("https://postgis.net")],
    ["Optional geophysical inversion", "SimPEG (depth from magnetics)", a("https://simpeg.xyz")],
    ["PDF text + LLM extraction", "pdfplumber, Pydantic, Anthropic Python SDK (Claude API, structured outputs)",
     a("https://github.com/jsvine/pdfplumber", "pdfplumber") + " · " + a("https://docs.pydantic.dev", "Pydantic") + " · " +
     a("https://platform.claude.com/docs", "Claude API docs")],
    ["Testing", "pytest", a("https://docs.pytest.org")],
], [32 * mm, W * 0.38, W - 32 * mm - W * 0.38]))
story.append(P("I installed and imported this whole stack together on Python 3.13 (scikit-learn 1.9, geopandas 1.2, "
               "rasterio 1.5): it works together.", "note"))

# ---------------- 10. Papers ----------------
story.append(P("10. Research papers and reading list with links", "h1"))
story.append(table([
    ["#", "Reference", "Why read it", "Link"],
    ["1", "McCuaig, Beresford &amp; Hronsky (2010) Translating the mineral systems approach into an effective exploration "
          "targeting system. <i>Ore Geology Reviews</i> 38: 128–138.", "The source–pathway–trap logic behind our features",
     a("https://researchers.mq.edu.au/en/publications/translating-the-mineral-systems-approach-into-an-effective-explor/", "MQ record")],
    ["2", "Hedenquist, Arribas &amp; Gonzalez-Urien (2000) Exploration for epithermal gold deposits. <i>SEG Reviews</i> 13: 245–277.",
     "Epithermal model, boiling, alteration — Nicaragua's style", a("https://pyrite.utah.edu/fieldtrips/SEGF11USA-2013/Readings/2013Hedenquist.pdf", "Related Hedenquist 2013 PDF")],
    ["3", "John (2001) Miocene and early Pliocene epithermal gold-silver deposits in the northern Great Basin. <i>Economic Geology</i>.",
     "Geology of our Nevada stand-in area", a("https://www.usgs.gov/publications/miocene-and-early-pliocene-epithermal-gold-silver-deposits-northern-great-basin", "USGS record")],
    ["4", "Rodriguez-Galiano et al. (2015) Machine learning predictive models for mineral prospectivity: neural networks, random "
          "forest, regression trees and SVM. <i>Ore Geology Reviews</i> 71: 804–818.", "RF for epithermal Au MPM (Rodalquilar, Spain)",
     a("https://doi.org/10.1016/j.oregeorev.2015.01.001")],
    ["5", "Roberts et al. (2017) Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic "
          "structure. <i>Ecography</i> 40: 913–929.", "Why random splits fail on maps", a("https://doi.org/10.1111/ecog.02881")],
    ["6", "Valavi et al. (2019) blockCV: spatially separated folds for k-fold cross-validation. <i>Methods in Ecology and Evolution</i> 10: 225–232.",
     "How to choose block size", a("https://doi.org/10.1111/2041-210X.13107")],
    ["7", "Porwal, Carranza &amp; Hale (2003) Knowledge-driven and data-driven fuzzy models for predictive mineral potential "
          "mapping. <i>Natural Resources Research</i> 12: 1–25.", "Fuzzy membership + operators", a("https://doi.org/10.1023/A:1022693220894")],
    ["8", "Yousefi &amp; Carranza (2015) Fuzzification of continuous-value spatial evidence for mineral prospectivity mapping. "
          "<i>Computers &amp; Geosciences</i> 74: 97–109.", "Logistic memberships for continuous layers",
     a("https://researchonline.jcu.edu.au/37199/", "JCU record")],
    ["9", "Agterberg &amp; Bonham-Carter (2005) Measuring the performance of mineral-potential maps. <i>Natural Resources "
          "Research</i> 14: 1–17.", "Success-rate / prediction-rate curves",
     a("https://scholar.google.com/scholar?q=Measuring+the+performance+of+mineral-potential+maps", "Google Scholar")],
    ["10", "Lawley et al. (2022) Data-driven prospectivity modelling of sediment-hosted Zn-Pb mineral systems and their critical "
           "raw materials. <i>Ore Geology Reviews</i> 141: 104635 (open access).", "Modern continental-scale GBM workflow",
     a("https://doi.org/10.1016/j.oregeorev.2021.104635")],
    ["11", "Lundberg &amp; Lee (2017) A unified approach to interpreting model predictions (SHAP). NeurIPS.", "Explanations",
     a("https://arxiv.org/abs/1705.07874")],
    ["12", "Cox &amp; Singer (1986) Mineral deposit models. USGS Bulletin 1693.", "Deposit-type descriptions",
     a("https://pubs.usgs.gov/bul/b1693/")],
    ["13", "Bonham-Carter (1994) <i>Geographic Information Systems for Geoscientists: Modelling with GIS</i>. Pergamon.",
     "Classic text: WofE, fuzzy, GIS modelling", "Library / book"],
    ["14", "Carranza (2008) <i>Geochemical Anomaly and Mineral Prospectivity Mapping in GIS</i>. Elsevier.",
     "Geochem anomalies + MPM", "Library / book"],
], [8 * mm, W * 0.47, W * 0.22, W - 8 * mm - W * 0.69]))

# ---------------- 11. Risks ----------------
story.append(P("11. Risks and how we handle them", "h1"))
story.append(table([
    ["Risk", "Mitigation"],
    ["Few known deposits (labels)", "Fuzzy and analogue approaches need no labels; positive-unlabelled negative sampling; class weights"],
    ["Sampling bias (soils only around known prospects)", "Sample-coverage mask; drill collars never used as features"],
    ["Spatial overfitting / leakage", "Spatial block CV; simple baseline first; feature-importance stability checks"],
    ["Mixed deposit types in labels (e.g. Carlin vs epithermal)", "Filter labels by deposit type using the Library"],
    ["LLM hallucination in extraction", "Structured JSON schema, page citations, 'unknown' allowed, 10% manual check"],
    ["Data download problems / changed links", "Data inventory, DOI-based search, synthetic data for code tests"],
    ["Interview sooner than planned", "Fast-track column in Section 5; interview notes written after every phase"],
    ["Confidential data", "Company data never committed (.gitignore); only public data in the repo"],
], [W * 0.38, W * 0.62]))

# ---------------- 12. Needs ----------------
story.append(P("12. What I need from you to start", "h1"))
story += bullets([
    "<b>Your interview date</b> — so we choose the full 12-week plan or the fast-track.",
    "<b>Your background</b> (geology/geophysics or computing) — so I pitch the explanations at the right level.",
    "<b>Your computer</b> (Windows / macOS / Linux, RAM) — data download and runs happen there.",
    "<b>Do you have access to the HEMCO data room?</b> (Probably not — then Nevada public data is our main case.)",
    "<b>Claude API key</b> for Phase 6 (LLM extraction) — or we use a small manual extraction set instead.",
    "<b>Your go-ahead on this plan</b> — then we start Phase 0 (environment + repo skeleton) immediately.",
])

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=17 * mm, bottomMargin=17 * mm,
                        title="IGETS — Execution Plan", author="Gold Exploration project")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("ok")
