"""Simple-words interview guide built on the live app's exact outputs.
python scripts/make_simple_guide.py docs/IGETS_Simple_Interview_Guide.pdf"""
import sys

from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
for b in (0, 1):
    for i in (0, 1):
        addMapping("DV", b, i, "DVB" if b else "DV")

NAVY, GOLD, LIGHT, GRID = (colors.HexColor(c) for c in ("#1F2A44", "#B8892B", "#F3F1EC", "#C9C4B8"))
GREEN = colors.HexColor("#EEF6EF")
W = A4[0] - 36 * mm
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=23, leading=29, textColor=NAVY),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12, leading=17, textColor=colors.HexColor("#555")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=20, textColor=NAVY, spaceBefore=8, spaceAfter=4,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=GOLD, spaceBefore=6, spaceAfter=3,
                         keepWithNext=1),
    "time": ParagraphStyle("tm", fontName="DV", fontSize=8.8, leading=11, textColor=GOLD, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.8, leading=14, spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.8, leading=13.8, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "say": ParagraphStyle("say", fontName="DV", fontSize=11, leading=16.5, backColor=GREEN,
                          borderPadding=(8, 8, 8, 8), spaceBefore=12, spaceAfter=14),
    "cue": ParagraphStyle("cue", fontName="DVB", fontSize=8.8, leading=11.5, textColor=colors.HexColor("#8A5A00"),
                          spaceBefore=2, spaceAfter=4, keepWithNext=1),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=10, leading=13.5, textColor=NAVY, spaceBefore=6, spaceAfter=2,
                        keepWithNext=1),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.6, leading=11.3),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9.2, leading=12.8, backColor=LIGHT,
                           borderPadding=(6, 6, 6, 6), spaceBefore=8, spaceAfter=10),
}


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def SAY(t):
    return P(t.replace("//", "<font color='#B8892B'><b>/</b></font>"), "say")


def CUE(t):
    return P("▶ " + t, "cue")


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


def QA(q, a):
    return KeepTogether([P("“" + q + "”", "q"), SAY(a)])


def on_page(c, doc):
    c.saveState()
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, 10 * mm, "IGETS — Simple Interview Guide (gold-exploration.streamlit.app)")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.restoreState()


s = []
# ============================================================ COVER
s += [Spacer(1, 8 * mm), P("SIMPLE INTERVIEW GUIDE", ParagraphStyle("k", fontName="DVB", fontSize=10, textColor=GOLD)),
      P("Explain your project in simple words", "title"),
      P("Built on the exact results of your live app: gold-exploration.streamlit.app", "sub"), Spacer(1, 3 * mm)]
s.append(P("How to read this guide", "h1"))
s += bullets([
    "<b>Green boxes</b> = what you say. <font color='#B8892B'><b>/</b></font> = short pause. <b>▶</b> = action or tip (don’t read aloud).",
    "Every number here is from <b>your</b> app (the tables you exported: Library, Validation, Targets, and the fz_leakage / fz_alteration maps).",
    "Practise Parts 1–4 out loud. Read Parts 5–9 to understand, and pick the answers you need.",
])
s.append(table([
    ["Part", "What it covers"],
    ["1. The whole project in 30 seconds", "If you remember only one thing"],
    ["2. Introduce yourself", "“Tell us about yourself”"],
    ["3. The project, simply", "“Explain your project”"],
    ["4. Demo script for YOUR app", "Exact clicks and words, using your real targets"],
    ["5. What every column means", "Targets, Validation and Library tables, and the two fuzzy maps"],
    ["6. Ten words you must explain simply", "AUC, feature, fuzzy, spatial CV, …"],
    ["7. All likely questions — simple answers", "≈ 70 questions in 10 groups"],
    ["8. Questions about your own results", "“Why are all targets High?” and other tricky ones"],
    ["9. Difficult moments, your questions, closing", "Safe sentences"],
], [60 * mm, W - 60 * mm]))

# ============================================================ PART 1
s.append(P("Part 1 — The whole project in 30 seconds", "h1"))
s.append(SAY("I built a computer system that helps decide where to drill for gold. // It looks at many maps of the ground "
             "together — // magnetics, radiometrics, soil chemistry and faults — // and gives every small square of land a score. "
             "// It uses three different methods, // and when all three agree, // we are more confident. // At the end it gives a "
             "ranked list of drill targets, // with where to drill, in which direction, how deep, and why."))
s.append(P("Your app’s key numbers — learn these", "h2"))
s.append(table([
    ["Number", "Meaning in simple words"],
    ["<b>0.939</b>", "Machine-learning score (spatial AUC). 1.0 = perfect, 0.5 = guessing. Tested honestly on areas it did not see."],
    ["<b>0.993</b> vs <b>0.939</b>", "Same model tested the wrong way (random split) looks almost perfect. The honest way is lower. "
     "Difference = 5.4 points of false confidence."],
    ["<b>0.924</b>", "Fuzzy-logic score — uses geology rules only, no training at all."],
    ["<b>90%</b>", "9 of 10 hidden (blind) deposits were found in the best 10% of the area."],
    ["<b>15</b>", "Number of drill targets. 8 brownfield (old workings) and 7 greenfield (new ground)."],
    ["<b>23</b> / <b>250 m</b> / <b>30×30 km</b>", "23 features, 250-metre squares, a 30 by 30 km area (14,400 squares)."],
], [35 * mm, W - 35 * mm]))

# ============================================================ PART 2
s.append(PageBreak())
s.append(P("Part 2 — Introduce yourself (≈ 1 minute)", "h1"))
s.append(SAY("Good morning, // and thank you for having me. // My name is Ghulam Yezdani, // and I am in the fourth year of the "
             "five-year BS–MS dual degree in Exploration Geophysics at IIT Kharagpur. //<br/><br/>"
             "I enjoy working where geoscience meets data. // I have done field training in seismic, resistivity and radiometric "
             "surveys, // and in my projects I processed gravity and magnetic data — // things like RTP, tilt angle and upward "
             "continuation — // and I built a gravity inversion for the Andaman subduction zone. // I have also built machine-learning "
             "models on well logs and seismic data. //<br/><br/>"
             "Your gold targeting project combines exactly these two sides, // so to prepare, I built a working prototype of it. // "
             "I would be happy to show it."))
s.append(P("“Why do you want this internship?” (≈ 30 seconds)", "h2"))
s.append(SAY("Because it solves a real problem. // Most exploration money is spent on drill holes that find nothing. // Your system "
             "makes that decision clearer and easier to defend. // I also like that it is not a black box — // it explains every "
             "target. // And at an investment company, // I would learn how science turns into real decisions about money."))

# ============================================================ PART 3
s.append(P("Part 3 — The project, in simple words (≈ 2 minutes)", "h1"))
s.append(SAY("Let me explain it step by step. //<br/><br/>"
             "<b>The idea.</b> // A gold deposit leaves clues around it that are much bigger than the gold itself. // Hot water that "
             "carried the gold also changed the rocks, // and some gold, arsenic and antimony leaked up into the soil. // My system "
             "looks for these clues. //<br/><br/>"
             "<b>The data.</b> // Because your Nicaragua data is private, // I created a realistic practice area — // thirty by thirty "
             "kilometres, // with faults, volcanic rocks, magnetic and radiometric maps, soil samples, old mine workings and drill holes. "
             "// I even added real problems, like wrong units and missing values, // so the cleaning step is realistic. //<br/><br/>"
             "<b>The steps.</b> // First, clean the data. // Second, cut the area into two-hundred-fifty-metre squares. // Third, for "
             "each square, measure the clues: // how close it is to a fault, // what rock it is, // whether the rock looks altered, // "
             "and whether the soil shows gold or arsenic. //<br/><br/>"
             "<b>Three methods.</b> // Then three methods give each square a score. // One is machine learning, // which learns from "
             "the old workings. // One is fuzzy logic, // which follows a geologist’s rules. // And one compares each square with known "
             "types of gold deposits. //<br/><br/>"
             "<b>Testing.</b> // I test it honestly, // by hiding whole areas and checking if the system still finds them. //<br/><br/>"
             "<b>The result.</b> // The three scores are combined. // If they agree, confidence is high. // Finally the best areas become "
             "drill targets — // with location, drill direction, depth and the reasons."))

# ============================================================ PART 4
s.append(PageBreak())
s.append(P("Part 4 — Demo script for your app", "h1"))
s.append(P("≈ 5 minutes. Open gold-exploration.streamlit.app one hour before (free apps fall asleep).", "time"))
s.append(CUE("Share the browser tab. Map tab, layer = prospectivity."))
s.append(SAY("This is the prototype, running online. // At the top are the main checks: // the machine-learning score is 0.939, // "
             "the fuzzy-logic score is 0.924 without any training, // ninety percent of hidden deposits were found, // and there are "
             "fifteen drill targets."))
s.append(CUE("Layer → rtp"))
s.append(SAY("This is the magnetic map. // The blue lows near the old workings — the red marks — // are where hot water destroyed "
             "the magnetic mineral, magnetite. // So a magnetic low can mean altered rock."))
s.append(CUE("Layer → k_th_ratio"))
s.append(SAY("This is potassium divided by thorium, from radiometrics. // Altered rock gains potassium, // but thorium stays about the "
             "same. // So a high ratio points to alteration, // not just a different rock type."))
s.append(CUE("Layer → fz_alteration"))
s.append(SAY("This is the fuzzy alteration score, from zero to one. // It joins the magnetic clue and the potassium clue. // Yellow means "
             "both say: this rock looks altered."))
s.append(CUE("Layer → fz_leakage"))
s.append(SAY("And this is the fuzzy leakage score — gold, arsenic and antimony in the soil. // Notice the flat middle colour in most of the "
             "map: // that is where nobody took soil samples. // I give those areas 0.5, meaning ‘unknown’, // not zero, // because no "
             "samples does not mean no gold."))
s.append(CUE("Layer → rank_ml, then rank_fuzzy, then rank_analogue"))
s.append(SAY("These are the three methods: // machine learning, // fuzzy logic, // and similarity to deposit types. // They mostly "
             "agree, // and that agreement is what makes the confidence high."))
s.append(CUE("Targets tab → Target card 1"))
s.append(SAY("Now the targets. // Target 1 is in andesite, next to old workings, // so it is a brownfield target. // All three methods "
             "agree, at about 0.98, // and confidence is 0.92. // There is gold and arsenic in the soil, // so the system suggests "
             "shallow drilling, zero to 150 metres. // It also gives a red flag: // high arsenic and antimony, // which can make the "
             "gold harder and more expensive to recover."))
s.append(CUE("Target card 5"))
s.append(SAY("Target 5 is my favourite. // It is greenfield — // no old workings. // The rock is altered — high potassium — // and there "
             "is a fault, // but almost no gold in the soil. // So the system says: this may be a hidden, blind deposit, // drill 150 to "
             "400 metres deep. // The fault strikes 127 degrees and dips 64 degrees, // so it recommends drilling towards 37 degrees, at "
             "minus 55, // to cross the vein at a good angle."))
s.append(CUE("Validation tab"))
s.append(SAY("This table is the key lesson. // If I test the model the wrong way — with a random split — // it gets 0.993, almost perfect. "
             "// If I test it the honest way — hiding whole five-kilometre blocks — // it gets 0.939. // The difference comes from "
             "neighbouring squares being nearly the same, // so a random test is like seeing the exam answers. // I also checked that "
             "every tree model beats the simple logistic baseline."))
s.append(CUE("Library tab"))
s.append(SAY("Finally the Library. // Each row is a type of gold deposit, // and the numbers say how strongly we expect each clue. // For "
             "example, low-sulphidation epithermal — the type in Nicaragua — // expects faults, volcanic rock, a magnetic low and "
             "potassium alteration. // A porphyry is different: it expects a magnetic high. // In your real system, this comes from "
             "thousands of reports. //<br/><br/>"
             "That is the whole workflow. // Happy to go deeper into any part."))

# ============================================================ PART 5
s.append(PageBreak())
s.append(P("Part 5 — What every column means", "h1"))
s.append(P("Targets table (from your app)", "h2"))
s.append(table([
    ["Column", "Simple meaning", "Example (Target 5)"],
    ["rank", "Position in the final list (1 = best)", "5"],
    ["target_id", "Internal ID number of the patch before ranking — ignore it", "13"],
    ["x, y", "Location in metres (UTM zone 16N): x = east, y = north", "759625, 1539625"],
    ["area_km2", "Size of the target patch", "1.94 km²"],
    ["prospectivity_max / _mean", "Best and average combined score in the patch (0–1). All near 1 because targets are the top 3%", "0.987 / 0.974"],
    ["confidence", "How sure we are: mainly how much the 3 methods agree", "0.886"],
    ["confidence_class", "High ≥ 0.75, Medium 0.55–0.75, Low &lt; 0.55", "High"],
    ["ml_rank, fuzzy_rank, analogue_rank", "Each method’s score as a percentile (0.98 = better than 98% of the area)", "0.98, 0.98, 0.97"],
    ["status", "Brownfield = old workings inside; greenfield = new ground", "greenfield"],
    ["host", "Rock type at the best cell", "tuff"],
    ["structure_strike / _dip", "Direction and steepness of the nearest main fault (the likely vein)", "127°, 64°"],
    ["dip_direction", "Which way the fault leans = strike + 90°", "217°"],
    ["drill_azimuth / drill_dip", "Drill direction = opposite the dip direction, angled −55°, to cross the vein", "37°, −55°"],
    ["depth_window_m", "Suggested depth to test", "150–400 m"],
    ["depth_basis", "Why that depth: soil gold → shallow; no soil gold → maybe blind (deeper)", "blind target"],
    ["key_evidence", "Top 3 reasons from SHAP (machine-learning explanation)", "K above normal; K high; high K/Th"],
    ["pathway / trap / alteration / leakage", "Fuzzy score (0–1) of each geological clue group", "0.94 / 0.92 / 0.91 / 0.64"],
    ["best_deposit_model", "Which deposit type the patch looks most like", "LS_epithermal"],
    ["analogues", "Real deposits of that type from the Library", "Midas; Sleeper; Mule Canyon"],
    ["red_flags", "Warnings: high As/Sb (metallurgy) or no soil samples (sample first)", "none"],
    ["rank_score", "Final ranking number = 0.5 × prospectivity_max + 0.3 × confidence + 0.2 × size (capped at 1 km²)", "0.959"],
], [38 * mm, W - 38 * mm - 38 * mm, 38 * mm]))
s.append(P("Validation table", "h2"))
s.append(table([
    ["Column", "Simple meaning", "Your values"],
    ["model", "The machine-learning method", "ExtraTrees, LightGBM, Random Forest, Logistic"],
    ["spatial_auc", "Honest test score: whole 5 km blocks hidden during training", "0.939, 0.935, 0.920, 0.883"],
    ["spatial_auc_std", "How much the score changes between blocks (smaller = more stable)", "0.028, 0.038, 0.051, 0.066"],
    ["spatial_pr_auc", "Score focused on finding the rare gold cells; random guessing would be about 0.09", "0.59, 0.61, 0.59, 0.57"],
    ["random_auc", "Score with a random split — too optimistic", "0.993, 0.992, 0.990, 0.972"],
    ["optimism", "random − spatial = how much the wrong test fools you", "0.054, 0.057, 0.070, 0.088"],
], [32 * mm, W - 32 * mm - 55 * mm, 55 * mm]))
s.append(P("Library table — how to read a row", "h2"))
s.append(P("Each row = a deposit type. Each number = how strongly that clue is expected (0 = not expected, 1 = strongly expected)."))
s.append(table([
    ["Clue (column)", "LS epithermal", "HS epithermal", "Porphyry", "Orogenic", "Carlin", "Why it differs"],
    ["near_structure", "0.9", "0.7", "0.5", "0.9", "0.7", "Epithermal and orogenic gold follow faults closely"],
    ["volcanic_host", "0.9", "0.9", "0.4", "0.3", "0.05", "Carlin is in limestone, not volcanic rock"],
    ["mag_low", "0.8", "0.8", "0.2", "0.5", "0.4", "Epithermal fluids destroy magnetite"],
    ["mag_high", "0.1", "0.1", "0.8", "0.3", "0.1", "Porphyry core is rich in magnetite"],
    ["k_alteration", "0.8", "0.2", "0.8", "0.5", "0.2", "Adularia/sericite add K; HS acid fluids remove K"],
    ["au_leakage", "0.8", "0.6", "0.4", "0.6", "0.5", "Shallow epithermal leaks gold to surface"],
    ["as_sb_leakage", "0.7", "0.6", "0.3", "0.7", "0.9", "Carlin is famous for As–Sb–Hg"],
], [25 * mm, 15 * mm, 15 * mm, 15 * mm, 15 * mm, 13 * mm, W - 98 * mm]))
s.append(P("The two fuzzy maps you exported", "h2"))
s += bullets([
    "<b>fz_alteration</b> = average of two clues: (magnetic low OR tilt low) and (high K/Th OR K above normal for the rock). "
    "High (yellow) = the rock looks hydrothermally altered.",
    "<b>fz_leakage</b> = gold OR (arsenic + antimony) in soil. Where samples exist: 0.2 to 1. Where <b>no samples</b>: exactly 0.5 = "
    "“unknown”. That is why many targets show leakage 0.5 and a red flag “no soil coverage: sample before drilling”.",
    "The other two groups (not exported): <b>pathway</b> = close to a fault or fault crossing; <b>trap</b> = good host rock "
    "(andesite 1.0, tuff 0.9, rhyolite 0.5, sediments 0.15, intrusive 0.1).",
    "They are combined with the <b>fuzzy gamma</b> operator (γ = 0.85) into the fuzzy score.",
])

# ============================================================ PART 6
s.append(PageBreak())
s.append(P("Part 6 — Ten words you must explain simply", "h1"))
s.append(table([
    ["Word", "Say this"],
    ["Prospectivity", "How likely a piece of land is to contain a deposit."],
    ["Feature", "One measured clue for each square, like ‘distance to the nearest fault’."],
    ["Label", "The answer the model learns from — here, squares with old mine workings = 1."],
    ["AUC", "If I pick one gold square and one empty square, AUC is the chance the model scores the gold one higher. 0.5 = coin toss, 1 = perfect."],
    ["Spatial cross-validation", "Testing on whole areas the model never saw, instead of random squares, so neighbours can’t ‘leak’ the answer."],
    ["Overfitting", "When a model memorises the training data and fails on new data."],
    ["Fuzzy logic", "Instead of yes/no, each clue gets a value between 0 and 1 — ‘partly true’. Then the clues are combined with rules."],
    ["Fuzzy gamma", "A way to combine clues between strict AND and lenient OR. γ = 0.85: all clues matter, but one weak clue does not kill the score."],
    ["SHAP", "Shows which clues pushed a square’s score up or down — the reason behind each prediction."],
    ["Blind deposit", "A deposit with no sign at the surface, found only by indirect clues like alteration."],
    ["Brownfield / greenfield", "Brownfield = near known mineralisation (lower risk). Greenfield = new ground (higher risk, higher reward)."],
    ["Alteration", "Change in the rock caused by hot fluids — e.g. new potassium minerals, destroyed magnetite."],
    ["Pathfinder elements", "Elements that travel with gold, like arsenic, antimony and mercury — easier to detect."],
    ["NI 43-101", "Canadian rules for public technical reports on mineral projects, signed by a qualified person."],
], [38 * mm, W - 38 * mm]))

# ============================================================ PART 7
s.append(P("Part 7 — All likely questions, simple answers", "h1"))
s.append(P("A. About the project", "h2"))
s += [
    QA("What problem does your project solve?",
       "Exploration is expensive, // and most drill holes find nothing. // My system ranks the land so the company drills the best "
       "places first, // and it explains each choice so the decision can be defended."),
    QA("Why did you use synthetic data?",
       "Your Nicaragua data is private, // and I had only two days. // Synthetic data also has one big advantage: // I know where every "
       "deposit really is, // including ten hidden ones, // so I can test the system fairly. // To use real data, I only change the "
       "settings file and clean the real files."),
    QA("Isn’t it unfair to test on data you created yourself?",
       "It is a fair concern. // My fake geology follows the same rules as my fuzzy model, // so those scores look better than they "
       "would on real data. // So I say clearly: these numbers prove the workflow works, // not that it is accurate in Nicaragua. // "
       "The real test is hide-and-rediscover on your real data."),
    QA("What are the main steps of your system?",
       "Eight steps, like your slides: // load the data, // clean it, // cut the area into squares, // measure the clues, // score with "
       "three methods, // test honestly, // make the maps, // and rank the drill targets."),
    QA("How long does it take to run?",
       "About one minute for the whole area, // because the area is cut into fourteen thousand squares and the models are fast."),
    QA("Can it work on another country?",
       "Yes. // Everything is controlled by one settings file — // the map projection, the area, the square size and the geology "
       "rules. // For Chile I would change the projection to UTM zone 19 South and add the local rock names."),
    QA("What was the hardest part?",
       "Choosing the ‘no gold’ examples. // We know where gold was found, // but we never know for sure where it is absent. // I solved "
       "it by taking random squares far from any old working, // and I treat the output as a ranking, not a true probability."),
]
s.append(P("B. Geology (keep it simple)", "h2"))
s += [
    QA("What type of gold deposit are you targeting?",
       "Low-sulphidation epithermal gold. // It forms near the surface, above hot magma, in volcanic areas — like Nicaragua. // Hot "
       "water rises along faults, // boils, // and drops gold in quartz veins."),
    QA("Why does boiling matter?",
       "When the water boils, // a gas called hydrogen sulphide escapes. // That gas was holding the gold in the water, // so the gold "
       "falls out. // So the boiling level is where the best gold usually is."),
    QA("Why are faults important?",
       "Faults are the pipes that carry the hot water. // In my results, being within 500 metres of a fault was one of the strongest "
       "clues."),
    QA("What is alteration?",
       "Hot water changes the rock around the vein. // It adds potassium minerals like sericite and adularia, // and it destroys "
       "magnetite. // This altered zone is much bigger than the gold itself, // so it is easier to find."),
    QA("Why look at arsenic and antimony, not only gold?",
       "Because they travel with gold and spread further, // so they show up in soil even when gold is very low. // They are called "
       "pathfinder elements."),
    QA("What is the difference between brownfield and greenfield?",
       "Brownfield is near known gold, like old workings — // lower risk. // Greenfield is new ground — // higher risk, but bigger "
       "discoveries."),
    QA("What other gold deposit types do you know?",
       "High-sulphidation epithermal, which forms from acid water; // porphyry, which is big, deeper and magnetic; // orogenic, along "
       "deep shear zones; // and Carlin-type, in limestone. // They are the rows in my Library table."),
]
s.append(P("C. Geophysics (your strength)", "h2"))
s += [
    QA("Why is a magnetic low a good sign?",
       "Hot water turns magnetite into pyrite or hematite, // which are much less magnetic. // So altered rock often shows as a magnetic "
       "low."),
    QA("What is RTP?",
       "Reduction to the pole. // It moves each magnetic anomaly so it sits directly above its source, // as if we were at the magnetic "
       "pole. // In Nicaragua, close to the magnetic equator, RTP can be unstable, // so I would also check the analytic signal and the "
       "tilt."),
    QA("What is the tilt derivative?",
       "It is an angle made from the vertical and horizontal changes of the magnetic field. // It makes weak and strong anomalies look "
       "equal, // and its zero line follows the edges of bodies. // I smoothed the data first with upward continuation, // because "
       "derivatives make noise worse."),
    QA("Why use K divided by Th?",
       "Potassium changes with rock type and with alteration. // Thorium stays almost the same during alteration. // So dividing removes "
       "the rock-type effect, // and a high value means alteration."),
    QA("What other geophysics would help?",
       "Gravity for big structures, // IP and resistivity because quartz veins are resistive and sulphides are chargeable, // and "
       "magnetic inversion to estimate depth. // I have done resistivity fieldwork and gravity inversion, so I could help there."),
]
s.append(P("D. Data cleaning", "h2"))
s += [
    QA("What problems did you find in the data?",
       "Duplicate samples, // gold reported in two different units, // values like ‘less than two’, // and one campaign recorded in "
       "latitude and longitude instead of metres. // I removed 88 duplicates, converted all gold to ppm, and reprojected 1,008 samples."),
    QA("What does ‘less than 2 ppb’ mean and how did you handle it?",
       "It means the lab could not detect it — the value is below two. // I used half of that, one ppb, // and kept a flag that it was "
       "below detection."),
    QA("How did you turn soil points into a map?",
       "With inverse-distance weighting: // nearby samples count more than far ones. // A better method is kriging, // which also "
       "gives an error estimate. // That is my next improvement."),
    QA("What is sampling bias here?",
       "Soil was mostly collected around old workings. // So empty areas are ‘unknown’, not ‘no gold’. // I gave them a neutral 0.5 in "
       "fuzzy logic, // and the targets there get a red flag: ‘sample before drilling’."),
]
s.append(P("E. Machine learning", "h2"))
s += [
    QA("Which models did you try and which was best?",
       "Four: // logistic regression as a simple baseline, // Random Forest, ExtraTrees and LightGBM. // ExtraTrees was best, at 0.939. // "
       "The simple baseline got 0.883, // so the tree models really help."),
    QA("What is Random Forest, in simple words?",
       "Many decision trees, each trained on a slightly different sample, // and then they vote. // The vote is more stable than one tree."),
    QA("Why did ExtraTrees win?",
       "It adds even more randomness when building the trees, // and with only sixty-five gold squares, // that extra randomness helps "
       "avoid memorising."),
    QA("What is the difference between Random Forest and gradient boosting?",
       "Random Forest builds trees independently and averages them. // Boosting builds trees one after another, // each one fixing the "
       "mistakes of the previous one. // Boosting is powerful but can overfit more easily."),
    QA("How many gold examples did you have?",
       "Sixty-five squares near twenty-five old workings, // and for each one, ten ‘no gold’ squares taken more than two kilometres "
       "away."),
    QA("How did you handle so few gold examples?",
       "Class weights, so the model pays more attention to the rare gold squares, // and a fixed ratio of one gold to ten ‘no gold’."),
    QA("What is AUC?",
       "If I pick one gold square and one empty square, // AUC is the chance the model gives the gold square a higher score. // 0.5 is a "
       "coin toss, 1 is perfect. // Mine is 0.939."),
    QA("What is PR-AUC and why is yours 0.59?",
       "It focuses only on how well we find the rare gold squares. // A random guess would get about 0.09, // so 0.59 is much better than "
       "random."),
    QA("How do you know why the model chose a square?",
       "I use SHAP. // It shows which clues pushed the score up. // The top clues were potassium above normal, // the tilt derivative, "
       "// the magnetic low, // and soil gold — // which makes geological sense."),
    QA("How do you measure the model’s uncertainty?",
       "I train twenty slightly different models. // If they give similar scores, we are confident; // if they disagree, uncertainty is "
       "high."),
    QA("Why not deep learning?",
       "Deep learning needs thousands of examples. // Here we have only a few dozen deposits, // so simpler tree models are more reliable "
       "and easier to explain."),
]
s.append(P("F. Honest testing", "h2"))
s += [
    QA("Why do random train/test splits fail on maps?",
       "Because neighbouring squares are almost the same. // A random split puts one neighbour in training and the other in testing, // "
       "so the model has basically seen the answer. // That is why random testing gave 0.993, but honest testing gave 0.939."),
    QA("What is spatial block cross-validation?",
       "I divide the map into five-kilometre blocks. // Each time, I hide some whole blocks, train on the rest, and test on the hidden "
       "blocks. // That is like predicting a new area, which is the real job."),
    QA("Why five kilometres?",
       "Because the clues around a deposit spread hundreds of metres to about one kilometre. // Blocks must be bigger than that. // "
       "Properly, I would measure that distance with a variogram."),
    QA("What is hide-and-rediscover?",
       "I hide one whole district of old workings, // retrain without it, // and check if the system still ranks it in the top ten "
       "percent. // Machine learning found two out of three districts again."),
    QA("How did you use the drill holes?",
       "Only for checking, never for training — // because drill holes show where people already chose to drill. // Good holes scored "
       "around the 97th percentile, poor holes around the 58th."),
    QA("What is a success-rate curve?",
       "It shows what percentage of known deposits you capture // if you search only the best X percent of the area. // A good map "
       "captures most deposits in a small area."),
]
s.append(P("G. Fuzzy logic, Weights of Evidence, Library", "h2"))
s += [
    QA("Explain fuzzy logic simply.",
       "Instead of saying ‘near a fault: yes or no’, // fuzzy logic says ‘how near, from zero to one’. // Each clue gets a value, // and "
       "then I combine them with rules, like a geologist would."),
    QA("Why use fuzzy logic if you have machine learning?",
       "Machine learning needs examples, // and it copies the bias of old workings. // Fuzzy logic follows geology rules, // works even "
       "with no deposits, // and is easy to explain. // When both agree, we are more confident."),
    QA("What is Weights of Evidence?",
       "A simple statistical test of each clue: // is gold found more often where this clue is present? // Soil gold and arsenic were "
       "the strongest clues; // host rock was weak, // because good host rock covers more than half the area."),
    QA("What is the Library?",
       "It is the reference part. // It describes what each type of gold deposit looks like, // and lists real examples. // Each square "
       "is compared with these descriptions. // In your company, it is built from more than ten thousand reports."),
    QA("How would you build the Library from reports with an LLM?",
       "Each NI 43-101 report has the same sections: // geology, deposit type, resources. // I would send those sections to an LLM, // ask "
       "it to fill a fixed form, // with the page number for every fact, // and let it say ‘unknown’ instead of guessing. // Then I would "
       "check about ten percent by hand."),
    QA("How do you stop the LLM from making things up?",
       "A fixed form, // permission to say ‘unknown’, // page numbers I can check, // simple maths checks, // and human checking."),
]
s.append(P("H. Targets and drilling", "h2"))
s += [
    QA("How do you turn the map into targets?",
       "I take the best three percent of the area, // join neighbouring squares into patches, // and each patch becomes a target. // "
       "Then I add the drilling details and the reasons."),
    QA("How do you decide where to drill and in which direction?",
       "The location is the best square. // The direction comes from the nearest main fault: // we drill from the side the fault leans "
       "over, // at minus fifty-five degrees, // so the hole crosses the vein almost at right angles."),
    QA("Why cross the vein at right angles?",
       "So the length of gold in the hole is close to the real thickness of the vein. // If you drill along the vein, you get a "
       "misleading long intercept."),
    QA("How do you decide the depth?",
       "If there is gold in the soil, the deposit is probably near the surface, // so zero to 150 metres. // If there is alteration but "
       "no gold in the soil, it may be hidden, // so 150 to 400 metres. // Real depth needs drilling and geophysical inversion."),
    QA("What does the arsenic red flag mean?",
       "High arsenic or antimony can mean the gold is locked inside sulphide minerals. // That gold is called refractory — // it is "
       "harder and more expensive to recover, // and arsenic is an environmental issue."),
    QA("If you had money for only one hole, which target?",
       "I would drill Target 1: // all three methods agree, confidence is 0.92, // and it is next to known workings, so the risk is lower. "
       "// But I would also send a team to take soil samples on Target 5, // because a blind discovery would be much more valuable."),
]
s.append(P("I. Tools and data", "h2"))
s += [
    QA("Which tools did you use?",
       "Python: // pandas and NumPy for tables, // geopandas and rasterio for maps, // pyproj for coordinates, // scikit-learn and "
       "LightGBM for machine learning, // SHAP for explanations, // and Streamlit for the app."),
    QA("Have you used QGIS?",
       "My map work so far has been mainly in Python and MATLAB. // QGIS uses the same files — shapefiles and GeoTIFFs — // so I can "
       "open and check all my outputs there. // I would like to use it more with your team."),
    QA("How would you store the data?",
       "In a database with tables for samples, assays, drill holes, faults, workings, grid squares and targets. // PostGIS adds map "
       "searches, // like ‘all samples within 500 metres of a fault’."),
    QA("Have you used Leapfrog or 3D tools?",
       "Not Leapfrog yet. // In Python, PyVista can show drill holes, faults and targets in 3D. // I am keen to learn Leapfrog."),
]
s.append(P("J. Limitations and next steps", "h2"))
s += [
    QA("What are the weaknesses of your system?",
       "The data is synthetic. // The training examples are only old workings, which are biased to easy, surface deposits. // Soil "
       "sampling is uneven. // The model is two-dimensional, so depth is estimated by rules. // And the Library is small."),
    QA("What would you improve first?",
       "Use kriging for the soil maps, // check the magnetic filters for low latitude, // tune the fuzzy rules with real geologists, // and "
       "build a real Library with the LLM."),
    QA("What would you do in your first month?",
       "Week one, understand the data and meet the geologists. // Week two, clean the real files and check every map. // Week three, "
       "build the clues and fuzzy rules with the geologists. // Week four, train and test the models on Nicaragua, // and review the "
       "first targets with the team."),
]

# ============================================================ PART 8
s.append(PageBreak())
s.append(P("Part 8 — Tricky questions about YOUR results", "h1"))
s.append(P("These come from looking at your exported tables. A sharp interviewer may notice them.", "note"))
s += [
    QA("All fifteen targets are ‘High’ confidence. Isn’t that suspicious?",
       "Good observation. // The targets are the top three percent of the area, // and there the three methods agree strongly, // so "
       "confidence is high. // But it means my confidence classes are too generous. // I would use stricter thresholds, // or rank "
       "confidence only among the targets, // so the team can see which ones are really the safest."),
    QA("Why are all prospectivity values about 0.99?",
       "Because they are percentile ranks. // 0.99 means better than ninety-nine percent of the area. // All targets come from the top "
       "three percent, // so they are all close to one. // That is why the final ranking also uses confidence and size."),
    QA("Why are the analogues always Midas, Sleeper and Mule Canyon?",
       "Because my Library is small. // All targets match the low-sulphidation epithermal type, // and the program simply takes the first "
       "three of that type. // A better version would rank analogues by similarity, // and then Nicaraguan deposits like El Limón would "
       "appear. // That is a real improvement I would make."),
    QA("Why is the drill dip always minus 55 degrees?",
       "It is a standard starting angle. // A better version would calculate the angle from the vein dip, // so the hole always crosses the "
       "vein at close to ninety degrees."),
    QA("Why do some targets show leakage exactly 0.5?",
       "Because there are no soil samples there. // 0.5 means ‘unknown’. // Those targets get the red flag ‘sample before drilling’, // "
       "because soil sampling is much cheaper than drilling."),
    QA("Why does Target 1 rank above Target 5 although both are strong?",
       "The ranking uses three things: // the best score, // the confidence, // and the size. // Target 1 is bigger and slightly more "
       "confident. // Target 5 is smaller but more interesting, because it may be a blind deposit."),
    QA("Targets 3 and 6 have the same fault, 33 and 63. Why?",
       "Because both are close to the same main fault, // and the drill direction comes from the nearest main fault. // On real data I "
       "would also use mapped vein orientations, which are more local."),
    QA("Your Weights of Evidence says host rock is weak. Doesn’t that contradict geology?",
       "Not really. // Good host rock covers more than half of the area, // so being in it does not narrow the search much. // Faults and "
       "alteration are much more selective clues."),
]

# ============================================================ PART 9
s.append(P("Part 9 — Difficult moments, your questions, closing", "h1"))
s += [
    QA("(When you don’t know)", "That is a good question. // I haven’t worked on that directly yet. // My understanding is … // and I would "
       "check it by …"),
    QA("(When you need time)", "Let me think about that for a moment."),
    QA("(When they find a weakness)", "You are right, that is a limitation. // The way I would fix it is …"),
    QA("Did you write all this code yourself?",
       "I built it with AI-assisted coding, // which let me build a full working prototype in two days. // But I designed the steps, "
       "checked every result, // and I can explain every part — // which is what matters when the results decide where money is spent."),
    QA("Your CGPA is not very high. Why?",
       "My CGPA does not fully show my practical skills. // I have focused on applied projects — // gravity and magnetic processing, "
       "inversion, and machine learning — // and this prototype shows what I can build."),
    QA("What is your weakness?",
       "I am stronger in geophysics and data than in ore-deposit geology. // For this project I studied epithermal deposits and "
       "alteration, // and I want to learn more from your geologists."),
    QA("Do you have any questions for us?",
       "Yes. // How complete is the Nicaragua data in practice? // How do your geologists rank targets today? // And what would success "
       "look like for an intern after three months?"),
    QA("(Closing)", "Thank you for your time. // Building this prototype taught me a lot, // especially about honest testing on maps. // "
       "I would be excited to apply it to your real data."),
]
s.append(P("Last check before the interview: open gold-exploration.streamlit.app and wait until it loads · have the zip figures "
           "open as a backup · remember three numbers: <b>0.939</b> honest score, <b>0.993</b> random-split score, <b>9 of 10</b> blind "
           "deposits found.", "note"))

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="IGETS — Simple Interview Guide", author="Gold Exploration project")
doc.build(s, onFirstPage=on_page, onLaterPages=on_page)
print("ok")
