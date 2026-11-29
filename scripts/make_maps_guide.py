"""Map & figure guide + project plan.  python scripts/make_maps_guide.py docs/IGETS_Maps_and_Plan_Guide.pdf"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
for b in (0, 1):
    for i in (0, 1):
        addMapping("DV", b, i, "DVB" if b else "DV")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "app_figures")
NAVY, GOLD, LIGHT, GRID = (colors.HexColor(c) for c in ("#1B2A4A", "#C2912E", "#F5F2EA", "#CFC8B8"))
W = A4[0] - 36 * mm
S = {
    "part": ParagraphStyle("part", fontName="DVB", fontSize=9, leading=11, textColor=GOLD, spaceAfter=2, keepWithNext=1),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=17, leading=22, textColor=NAVY, spaceAfter=6, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=12, leading=16, textColor=NAVY, spaceBefore=10, spaceAfter=3, keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.8, leading=14, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName="DV", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#555"), spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.8, leading=13.8, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "say": ParagraphStyle("say", fontName="DV", fontSize=10.6, leading=15.8, backColor=colors.HexColor("#EAF5EC"),
                          borderPadding=(7, 8, 7, 8), spaceBefore=10, spaceAfter=12),
    "learn": ParagraphStyle("learn", fontName="DV", fontSize=9.7, leading=14, backColor=colors.HexColor("#F1F3F7"),
                            borderPadding=(5, 8, 5, 8), spaceBefore=4, spaceAfter=6),
    "lbl": ParagraphStyle("lbl", fontName="DVB", fontSize=8.2, leading=10, textColor=colors.HexColor("#44506A"), spaceBefore=8,
                          spaceAfter=4, keepWithNext=1),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=10.2, leading=13.6, textColor=NAVY, spaceBefore=7, spaceAfter=1, keepWithNext=1),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.6, leading=11.3),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9.3, leading=13, backColor=colors.HexColor("#FFF3D1"),
                           borderPadding=(6, 8, 6, 8), spaceBefore=8, spaceAfter=10),
}


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def SAY(t):
    return P(t.replace("//", "<font color='#C2912E'><b>/</b></font>"), "say")


def Q(q, a):
    return KeepTogether([P("“" + q + "”", "q"), SAY(a)])


def LEARN(title, paras):
    return [P("<font color='#44506A'>■</font> " + title.upper(), "lbl")] + [P(x, "learn") for x in paras]


def bullets(items):
    return [Paragraph(i, S["bul"], bulletText="•") for i in items]


def table(rows, widths):
    data = [[Paragraph(c, S["head" if r == 0 else "cell"]) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 0), NAVY),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


def IMG(name, width=W * 0.78):
    path = os.path.join(FIG, name)
    from PIL import Image as PImage
    w, h = PImage.open(path).size
    im = Image(path, width=width, height=width * h / w)
    im.hAlign = "CENTER"
    return im


PARTS = []
_JUST_PART = [False]


def part(title, sub=None):
    PARTS.append(title)
    _JUST_PART[0] = True
    out = [PageBreak(), P(f"PART {len(PARTS)}", "part"), P(title, "h1")]
    if sub:
        out.append(P(sub, "small"))
    return out


def MAP(title, img, glance, learn, qs, say=None):
    """One map: image, at-a-glance table, explanation, what to say, questions."""
    brk = [] if _JUST_PART[0] else [PageBreak()]
    _JUST_PART[0] = False
    out = brk + [P(title, "h2" if not brk else "h1"), IMG(img), Spacer(1, 3 * mm), table([["Item", "Detail"]] + glance, [34 * mm, W - 34 * mm])]
    out += LEARN("How to read it", learn)
    if say:
        out += [P("If they point at this map, say:", "h2"), SAY(say)]
    out += [P("Questions on this map", "h2")] + [Q(a, b) for a, b in qs]
    return out


def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, A4[1] - 110 * mm, A4[0], 110 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.rect(0, A4[1] - 112 * mm, A4[0], 2 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.setFont("DVB", 11)
    c.drawString(20 * mm, A4[1] - 32 * mm, "SUN VALLEY INVESTMENTS · INTERVIEW · 1 DECEMBER 2026")
    c.setFillColor(colors.white); c.setFont("DVB", 28)
    c.drawString(20 * mm, A4[1] - 52 * mm, "Every Map Explained")
    c.drawString(20 * mm, A4[1] - 65 * mm, "+ Your Project Plan")
    c.setFont("DV", 12.5)
    c.drawString(20 * mm, A4[1] - 79 * mm, "Integrated Gold Exploration Targeting System — prototype app")
    c.setFont("DV", 10.5); c.setFillColor(colors.HexColor("#C9D3E6"))
    c.drawString(20 * mm, A4[1] - 90 * mm, "15 maps · 3 validation figures · 3 tables · plan, contribution and next steps")
    c.restoreState()


def later(c, doc):
    c.saveState()
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, A4[1] - 10 * mm, "Every Map Explained + Project Plan · gold-exploration.streamlit.app")
    c.drawString(18 * mm, 10 * mm, "Green = say it · Grey = understand it")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.restoreState()


s = [Spacer(1, 100 * mm)]
s.append(P("Read this first", "h2"))
s.append(P("Every map in your app is labelled <b>“SYNTHETIC demo district — prototype of the workflow. Not real data.”</b> The prototype "
           "runs on a realistic synthetic district, not on real survey data. Always say so in the interview; if asked, moving to real "
           "data is the first step of your plan (Part 9).", "note"))
s += bullets([
    "<b>Green</b> = what you say. Gold <font color='#C2912E'><b>/</b></font> = pause.",
    "<b>Grey</b> = how to read the map, in simple words.",
    "Each map has: the image, an <b>at-a-glance</b> table, <b>how to read it</b>, <b>what to say</b>, and <b>questions with answers</b>.",
])
TOC_POS = len(s)

# ======================================================================================= PART 1 — common elements
s += part("How to read every map in the app", "Learn these once — they are on every map.")
s.append(table([
    ["Element on the map", "What it means"],
    ["Axes (Easting / Northing, km)", "UTM zone 16 North coordinates (the Nicaragua projection). The licence is 30 × 30 km: Easting 740–770 km, "
     "Northing 1535–1565 km. Each pixel is one 250 m cell (120 × 120 = 14,400 cells)."],
    ["Colour bar on the right", "The value of the layer. Yellow/bright = high, dark purple = low (inferno colours on the prospectivity map)."],
    ["Red dots — “labelled cells (workings)”", "Cells within 250 m of a historical working = the <b>positive training labels</b> of the ML model "
     "(65 usable cells from 25 workings)."],
    ["Cyan circles with numbers", "The <b>15 ranked drill targets</b> (number = rank). Circle at the best cell of each target patch."],
    ["White rectangle, bottom-right", "A <b>gap in the magnetic survey</b> (≈ 6 × 5 km). No magnetic data → those cells are marked unusable "
     "and left blank instead of being filled with invented values. One working lies inside it and is not used."],
    ["Square / rectangular patches", "The footprints of the <b>10 soil-sampling campaigns</b> (7 around known workings, 3 grassroots). Soil "
     "data cover only about <b>27%</b> of the licence."],
], [48 * mm, W - 48 * mm]))
s.append(P("The four groups of maps", "h2"))
s.append(table([
    ["Group", "Maps", "Question they answer"],
    ["Input layers", "rtp, tilt, k_th_ratio, au_z, as_z, dist_fault", "What do the data show?"],
    ["Fuzzy clue maps", "fz_pathway, fz_trap, fz_alteration, fz_leakage", "How strongly does each part of the mineral system appear (0–1)?"],
    ["Engine maps", "rank_ml, rank_fuzzy, rank_analogue", "How does each of the three engines rank every cell (0–1)?"],
    ["Final maps", "Prospectivity, confidence", "Where should we look first, and how sure are we?"],
], [28 * mm, 62 * mm, W - 90 * mm]))
s.append(P("A one-line story that connects all the maps", "h2"))
s.append(SAY("The input maps show the clues — magnetic lows, potassium highs, soil anomalies and faults. // The fuzzy maps turn those "
             "clues into four parts of the mineral system — pathway, trap, alteration and leakage. // The three engine maps rank the "
             "licence in three independent ways, // and the prospectivity and confidence maps combine them into where to drill and how "
             "sure we are."))

# ======================================================================================= PART 2 — input maps
s += part("Input layers — what the data show", "Six maps: magnetics, tilt, radiometrics, soil gold, soil arsenic, faults.")
s += MAP("Map: rtp — aeromagnetics, reduced to the pole", "crop_rtp.png",
         [["Layer", "RTP magnetic anomaly, in nanotesla (nT)"],
          ["Range", "About −333 to +406 nT (median ≈ 28 nT)"],
          ["Source", "Magnetic survey grid (100 m), averaged into 250 m cells"],
          ["Key fact", "Cells with workings average a magnetic residual of about <b>−102 nT</b>, against about 0 for the whole map"]],
         ["<b>Dark blue/purple spots</b> = magnetic lows. Many sit right on the red dots (workings): around deposits, hot fluids "
          "destroyed the magnetite, so the rock became less magnetic.",
          "<b>Yellow areas</b> (for example in the south-centre) = strongly magnetic rock, such as intrusive rocks — not alteration.",
          "Broad colour changes follow the <b>rock units</b>; small round lows are the alteration signals. That is why the model also uses "
          "the <b>magnetic residual</b> (RTP minus a smooth regional field), which keeps only the local lows.",
          "The <b>white box</b> is the survey gap."],
         [("Why are there magnetic lows around the workings?",
           "Hot hydrothermal fluids convert magnetite into pyrite or hematite, which are much less magnetic. // So the altered rock around a "
           "deposit shows as a local magnetic low — about 100 nT lower on average at our workings."),
          ("Does every magnetic low mean gold?",
           "No. // Some rocks, like rhyolite or tuff, are naturally weakly magnetic. // That is why I use the residual — RTP minus the "
           "smooth regional field — and combine it with potassium, soil chemistry and faults."),
          ("What is the yellow high in the south?",
           "Strongly magnetic rock — in this district, intrusive rock with a lot of magnetite. // It is a rock-type effect, not "
           "alteration, so the model does not treat it as a target."),
          ("Why is RTP used and not the raw total field?",
           "RTP moves each anomaly so it sits directly over its source. // Without it, anomalies are shifted and have a high and a low "
           "side, which makes matching them to geology harder."),
          ("What is the white rectangle?",
           "A gap in the magnetic survey. // I left those cells out instead of inventing values. // In a real project the map would say "
           "‘no data’ there.")],
         say="This is the RTP magnetic map. // The dark spots on the old workings are magnetic lows — magnetite destroyed by "
             "alteration. // The yellow area in the south is magnetic intrusive rock, // and the white box is a gap in the survey, "
             "which I left as no data.")

s += MAP("Map: tilt — tilt derivative of the magnetic field", "crop_tilt.png",
         [["Layer", "Tilt angle, in degrees"], ["Range", "−90° to +90°"],
          ["How it was made", "From the RTP grid, after 200 m upward continuation to reduce noise"],
          ["Importance", "2nd most important feature in the ML model (SHAP)"]],
         ["The tilt angle balances strong and weak anomalies, so even small magnetic features are visible.",
          "<b>Positive (yellow)</b> ≈ over a magnetic source; <b>negative (dark)</b> ≈ away from it; the <b>zero line</b> (between) "
          "roughly traces the <b>edges</b> of magnetic bodies and contacts.",
          "The worm-like patterns show boundaries and structures. Dark ring-shaped lows around some workings come from the alteration lows."],
         [("What is the tilt angle?",
           "The angle made from the vertical change and the horizontal change of the magnetic field. // It goes from minus 90 to plus 90 "
           "degrees, // and its zero line follows the edges of magnetic bodies."),
          ("Why did you upward-continue before computing the tilt?",
           "Derivatives make noise worse. // Upward continuation by 200 metres removes the shortest, noisiest wavelengths first, // while "
           "keeping features of a few hundred metres — the size of alteration halos."),
          ("Why is tilt useful for gold targeting?",
           "It maps contacts and structures, which can be fluid pathways, // and it shows subtle lows from alteration. // It was the second "
           "most important feature in the ML model."),
          ("Where did you learn this?",
           "In my Andaman–Nicobar gravity project I used tilt angle, horizontal gradient and upward continuation — // the same tools, "
           "applied here to magnetic data.")],
         say="This is the tilt derivative. // It shows edges and subtle anomalies equally, // so contacts and structures stand out — "
             "and the lows around the workings come from alteration.")

s += MAP("Map: k_th_ratio — radiometric potassium / thorium", "crop_k_th_ratio.png",
         [["Layer", "Ratio of potassium (%) to thorium (ppm)"], ["Range", "About 0.07 to 1.06 (median ≈ 0.27)"],
          ["Key fact", "At workings the ratio averages ≈ <b>0.46</b>, against ≈ 0.28 for the whole licence"],
          ["Weights of Evidence", "‘K/Th high’ covers 20% of the area but 80% of the positive cells (contrast 2.79)"]],
         ["Most of the map is dark (normal values). <b>Small bright spots</b> are places with extra potassium — alteration by sericite "
          "and adularia.",
          "Many bright spots sit on red dots (workings). <b>Some bright spots have no red dot</b> — those are possible <b>unknown or blind "
          "deposits</b>, and that is where greenfield targets such as Target 5 come from.",
          "Dividing by thorium removes most of the rock-type effect, because thorium hardly moves during alteration."],
         [("Why potassium divided by thorium and not just potassium?",
           "Potassium changes with rock type and with alteration. // Thorium hardly changes during alteration. // So the ratio removes the rock "
           "effect and leaves the alteration signal."),
          ("Why are some bright spots without workings?",
           "Those are altered areas where nobody found gold at the surface. // In our district some of them are blind deposits — deep, with "
           "little gold in the soil. // They are exactly what the system should find."),
          ("How does your field work relate?",
           "I did radiometric profiling with a GM counter. // A GM counter gives total counts; the K and Th here come from spectrometer "
           "data, which separates the elements.")],
         say="This is potassium over thorium. // Bright spots mean added potassium — sericite and adularia alteration. // Most sit on "
             "workings, but some don’t — and those are where my greenfield, possibly blind targets come from.")

s += MAP("Map: au_z — soil gold anomaly", "crop_au_z.png",
         [["Layer", "Robust z-score of log gold in soil, interpolated (IDW)"], ["Range", "About −1.8 to +5.8"],
          ["Coverage", "Only inside the soil-campaign patches (≈ 27% of the licence)"],
          ["Weights of Evidence", "‘Au z > 2’ covers only 2.2% of the area but 45% of the positive cells (contrast 3.68 — strongest clue)"]],
         ["The map is one flat colour (value 0 = background) <b>outside</b> the patches — there is simply no sample there.",
          "<b>Inside</b> each patch, bright spots are gold anomalies; they cluster on the workings, because most campaigns were done "
          "around known workings (<b>sampling bias</b>).",
          "A z-score of 2 means the value is well above normal background. Gold halos are narrow (a few hundred metres)."],
         [("Why are there square patches?",
           "Each patch is one soil-sampling campaign — ten in total. // Seven were done around known workings and three as grassroots "
           "sampling. // Outside them there are no samples."),
          ("What does the value outside the patches mean?",
           "Nothing is known there — I filled it with the background value and gave the model a coverage flag, // and in the fuzzy model "
           "unsampled ground counts as unknown, not as barren."),
          ("What is a robust z-score?",
           "How far a value is above normal, measured with the median and a robust spread, // so the anomalies themselves do not distort "
           "the background."),
          ("Why log-transform gold first?",
           "Gold values are very skewed — most are tiny, a few are huge. // The log makes the distribution more normal so anomalies are "
           "measured fairly."),
          ("What is sampling bias and how does it show here?",
           "Samples were taken mostly near known workings, // so anomalies appear where people already looked. // I handle it with the "
           "coverage flag, the ‘unknown’ value in fuzzy logic, and a red flag on unsampled targets.")],
         say="This is soil gold. // The square patches are the ten sampling campaigns — outside them we have no data. // Inside, "
             "the anomalies sit on the old workings, because most sampling was done there — a sampling bias I handle explicitly.")

s += MAP("Map: as_z — soil arsenic anomaly", "crop_as_z.png",
         [["Layer", "Robust z-score of log arsenic in soil (IDW)"], ["Range", "About −1.9 to +3.9"],
          ["Weights of Evidence", "‘As z > 2’ covers 2.2% of the area but 43% of the positive cells (contrast 3.63)"],
          ["Also used for", "Red flag on targets: high As/Sb → check refractory ore"]],
         ["Same patches as gold. Arsenic anomalies are <b>wider and smoother</b> than gold anomalies, because arsenic spreads further — "
          "it is a <b>pathfinder</b>.",
          "Where arsenic is high but gold is weak, the system may still be there (pathfinder halo)."],
         [("Why use arsenic if we are looking for gold?",
           "Arsenic travels with gold and spreads wider, // so it shows the system even where gold in soil is too low to detect."),
          ("Why do arsenic anomalies look wider than gold ones?",
           "Arsenic is more mobile, so its halo around a deposit is bigger — // in our district a few hundred metres more than gold."),
          ("What does high arsenic mean for an investor?",
           "It can mean refractory gold — locked in arsenic-bearing sulphides — // which is more expensive to process. // That is why targets "
           "with high arsenic or antimony get a red flag.")],
         say="This is soil arsenic — a pathfinder. // Its halos are wider than gold’s, so it shows the system even where gold is weak, // "
             "and high arsenic also triggers a metallurgy red flag on the target.")

s += MAP("Map: dist_fault — distance to the nearest fault", "crop_dist_fault.png",
         [["Layer", "Distance from each cell to the nearest mapped fault, in metres"], ["Range", "0 to about 6,200 m (median ≈ 1,200 m)"],
          ["Faults", "21 faults: 3 long NE ‘feeder’ faults plus NE and NW secondary faults"],
          ["Key fact", "Workings are a median of ≈ <b>250 m</b> from a fault, against ≈ 1,200 m for the whole licence; "
           "‘within 500 m of a fault’ covers 22% of the area but 82% of positive cells"]],
         ["<b>Dark lines</b> = the faults themselves (distance ≈ 0). Two directions: <b>north-east</b> and <b>north-west</b>; the three "
          "longest NE lines are the regional ‘feeder’ faults.",
          "Colours get lighter away from faults. Where lines cross are the <b>fault intersections</b> — favourable places for gold.",
          "Almost all red dots sit on or very near a dark line."],
         [("Why is distance to fault so important?",
           "Faults are the pathways that carried the hot fluids. // In our district, workings are on average about 250 metres from a fault, // "
           "and the zone within 500 metres of faults holds 82 percent of the positive cells while covering only 22 percent of the area."),
          ("How did you calculate it?",
           "I placed points every 25 metres along each fault and used a fast nearest-neighbour search to find the closest one for each "
           "cell."),
          ("Why two fault directions?",
           "They represent two structural sets — north-east and north-west. // Where they cross, rock is more broken, so fluids flow more "
           "easily — // that is why intersections are a separate feature."),
          ("How does your fieldwork relate?",
           "In Odisha I measured strike and dip of faults with a clinocompass. // Mapped faults like those become exactly this layer.")],
         say="This is distance to the nearest fault. // The dark lines are the faults — two sets, north-east and north-west. // The workings "
             "sit very close to them, about 250 metres on average — faults are the fluid pathways.")

# ======================================================================================= PART 3 — fuzzy maps
s += part("Fuzzy clue maps — the four parts of the mineral system",
          "Each map is 0 to 1: how strongly that part of a gold system appears in each cell. They feed the fuzzy-logic engine.")
s += MAP("Map: fz_pathway — fluid pathways", "crop_fz_pathway.png",
         [["Layer", "Pathway membership (0–1)"], ["Built from", "Closeness to faults OR closeness to fault intersections (the stronger counts)"],
          ["Range", "0 to ≈ 0.98"]],
         ["<b>Bright bands</b> follow the faults; <b>bright star shapes</b> appear where faults cross.",
          "Dark areas are far from any structure — fluids had no easy path there."],
         [("How is this different from the distance-to-fault map?",
           "Distance is in metres. // This map turns it into a score from 0 to 1 — close to a fault or an intersection is high — // so it can "
           "be combined with the other clue maps."),
          ("Why the star shapes?",
           "Those are fault intersections. // Being close to an intersection also counts as a strong pathway, // so the score is high in all "
           "directions around a crossing.")],
         say="This is the pathway clue — high along faults and especially at intersections, where fluids could flow.")

s += MAP("Map: fz_trap — favourable host rock", "crop_fz_trap.png",
         [["Layer", "Trap membership: favourability of the rock unit"],
          ["Values", "Andesite 1.0 (35% of area) · tuff 0.9 (23%) · rhyolite 0.5 (15%) · sediments 0.15 (15%) · intrusive 0.1 (12%)"],
          ["Weights of Evidence", "Weak clue: favourable host covers 57% of the area (contrast 0.27)"]],
         ["Only a few colours, because each rock unit has one fixed value: <b>yellow</b> = andesite/tuff (favourable), <b>teal</b> = rhyolite, "
          "<b>dark</b> = sediments and intrusive rocks.",
          "The values come from the settings file — geological knowledge, not training."],
         [("Why does the map have only a few colours?",
           "Because favourability is set per rock type — // andesite 1.0, tuff 0.9, rhyolite 0.5, sediments 0.15, intrusive 0.1."),
          ("Why are andesite and tuff favourable?",
           "In low-sulphidation epithermal systems, these volcanic rocks commonly host the veins — // they fracture well and react with the "
           "fluids."),
          ("Weights of Evidence says host rock is a weak clue. Why?",
           "Favourable rock covers more than half the licence, // so being in it does not narrow the search much. // Faults and alteration "
           "are far more selective.")],
         say="This is the trap clue — the host rock. // Andesite and tuff are favourable, intrusive rocks and sediments are not. // It "
             "matters, but it is a weak clue because good host rock covers more than half the area.")

s += MAP("Map: fz_alteration — altered rock", "crop_fz_alteration.png",
         [["Layer", "Alteration membership (0–1)"], ["Built from", "Average of (magnetic low OR tilt low) and (K/Th high OR K above normal)"],
          ["Range", "0 to ≈ 0.94"]],
         ["<b>Bright round blobs</b> = places where both the magnetic clue and the potassium clue say ‘altered’. Most are on workings and "
          "targets.",
          "Thin bright curves follow rock contacts where the magnetic clue alone is high — weaker evidence.",
          "The white box = no magnetic data."],
         [("How is this map built?",
           "It joins two independent signs of alteration: // magnetite destruction, from the magnetic residual and tilt, // and potassium "
           "gain, from K/Th and K above normal. // Each counts half."),
          ("Why combine magnetics and radiometrics?",
           "Each alone can be fooled by rock type. // When both agree, it is much more likely to be real alteration."),
          ("Why is it blank in the corner?",
           "That is the magnetic survey gap — without magnetic data the alteration clue cannot be computed.")],
         say="This is the alteration clue. // It is bright where both magnetics and radiometrics say the rock is altered — // magnetite "
             "destroyed and potassium added — which is the footprint of the gold system.")

s += MAP("Map: fz_leakage — elements leaking to the surface", "crop_fz_leakage.png",
         [["Layer", "Leakage membership"], ["Built from", "Soil gold OR (arsenic + antimony)"],
          ["Values", "0.5 where not sampled (≈ <b>73%</b> of the licence); 0.2–1 where sampled"]],
         ["The flat teal colour (0.5) covers most of the map: <b>no samples = unknown</b>, not zero.",
          "Inside the patches: <b>dark (0.2)</b> = sampled but no anomaly — weak negative evidence; <b>bright</b> = anomaly.",
          "The floor of 0.2 (not 0) is deliberate: blind deposits leak little, so a lack of soil anomaly is only weak evidence."],
         [("Why 0.5 where there are no samples?",
           "Because we don’t know. // Zero would say ‘barren’, which would wrongly punish unexplored ground. // 0.5 is neutral."),
          ("Why is the minimum 0.2 and not zero?",
           "Blind deposits leak very little to the surface. // So ‘sampled, no anomaly’ is only weak negative evidence, not proof of nothing."),
          ("What happened when you first built this map?",
           "It was speckled inside the patches. // Thousands of unsampled cells had the same value and distorted the ranking. // I ranked "
           "soil values only among sampled cells, and the fuzzy model improved from 0.877 to 0.924.")],
         say="This is the leakage clue from soil chemistry. // Grey-teal is unsampled — 0.5, unknown, not zero. // Dark inside the patches "
             "means sampled with no anomaly, and bright means an anomaly.")

# ======================================================================================= PART 4 — engine maps
s += part("Engine maps — three independent rankings",
          "Each engine’s score is converted to a rank from 0 to 1 (0.98 = better than 98% of the licence).")
s += LEARN("How similar are the three engines?", [
    "Spearman correlation between the rank maps: <b>fuzzy–analogue 0.77</b>, <b>ML–fuzzy 0.52</b>, <b>ML–analogue 0.42</b>. The two "
    "knowledge-based engines agree strongly; machine learning adds a partly different view. Where all three agree, confidence is high.",
])
s += MAP("Map: rank_ml — machine-learning engine", "crop_rank_ml.png",
         [["Engine", "ExtraTrees (best of 4 models), trained on the 65 positive cells"],
          ["Validation", "Spatial-CV ROC-AUC 0.939 (random split would give 0.993)"],
          ["Top drivers (SHAP)", "K above normal, tilt, magnetic residual, soil Au"]],
         ["Bright = cells that look like the training workings. Smooth curved patterns outside the patches follow geology and tilt.",
          "<b>Blocky squares</b> inside the soil patches: the model learned that sampled areas often contain workings — this is the "
          "<b>sampling bias</b> showing through the coverage flag. It is a known weakness and a reason we never use ML alone."],
         [("Why does the ML map look blocky in places?",
           "The square blocks match the soil campaigns. // Because most campaigns were done around workings, the model partly learned "
           "‘sampled area = gold’. // That is sampling bias. // The fuzzy and analogue engines don’t have this problem, which is why we "
           "combine all three and show agreement."),
          ("Which model is this and why?",
           "ExtraTrees — it had the best honest score, 0.939, among logistic regression, Random Forest, ExtraTrees and LightGBM."),
          ("What drives the ML scores?",
           "SHAP shows potassium above normal, the tilt, the magnetic residual and soil gold — // the alteration and leakage clues."),
          ("Is this a probability of gold?",
           "No — a ranking. // We only know where gold was found, not where it is absent, so I read it as ‘more or less favourable’.")],
         say="This is the machine-learning engine — ExtraTrees, honest score 0.939. // It learns from the old workings. // You can see "
             "blocky squares where the soil campaigns were — the model partly learned sampling bias, // which is exactly why I combine it with "
             "two engines that don’t depend on labels.")

s += MAP("Map: rank_fuzzy — knowledge-driven fuzzy-logic engine", "crop_rank_fuzzy.png",
         [["Engine", "Fuzzy logic: pathway, trap, alteration and leakage combined with the gamma operator (0.85)"],
          ["Validation", "AUC 0.924 against the workings — without using them to build it"],
          ["Agrees with", "Analogue engine (0.77), ML (0.52)"]],
         ["Bright = cells where the geological rules are satisfied: near faults, in good host rock, altered, and leaking (or unknown).",
          "Dark elongated areas = intrusive rocks and sediments (poor host) away from faults.",
          "Smooth, explainable patterns — every value can be traced back to the four clue maps."],
         [("How does the fuzzy engine work, simply?",
           "Each clue becomes a value from 0 to 1. // Within each clue group the strongest clue counts, // and the four groups are combined "
           "with the gamma operator, so all parts matter but one weak part does not kill the score."),
          ("Why is it useful if ML scores higher?",
           "It needs no training labels, // so it is not biased by where people found gold before, // and every score can be explained "
           "with the four clue maps."),
          ("Why are some areas dark across the whole map?",
           "Those are intrusive rocks and sediments — poor hosts — far from faults, // so the rules give them a low score.")],
         say="This is the fuzzy-logic engine — geology rules only, no training, // yet it scores 0.924 against the workings. // It is "
             "smooth and every value is explainable.")

s += MAP("Map: rank_analogue — Library analogue engine", "crop_rank_analogue.png",
         [["Engine", "Similarity of each cell to the low-sulphidation epithermal profile in the Library"],
          ["Validation", "AUC 0.924"], ["Agrees with", "Fuzzy engine (0.77), ML (0.42)"]],
         ["Bright = cells whose clues look like a typical low-sulphidation epithermal deposit.",
          "Cells that look more like another deposit type (for example a porphyry with a magnetic high) are pushed down.",
          "Similar to the fuzzy map because both use geological knowledge — but from a different angle (comparison with deposit types)."],
         [("How does the analogue engine work?",
           "Each cell gets seven evidence values. // They are compared with the profile of each deposit type in the Library. // The score is "
           "how closely the cell matches low-sulphidation epithermal, lowered if another type fits better."),
          ("Why is it so similar to the fuzzy map?",
           "Both use geological knowledge — the fuzzy engine as rules, the analogue engine as comparison with deposit profiles. // The "
           "correlation is 0.77."),
          ("What would make this engine stronger?",
           "Profiles built from many real deposits — your 10,000-report Library — instead of my small hand-made one.")],
         say="This is the analogue engine. // Each cell is compared with the profile of a low-sulphidation epithermal deposit from the "
             "Library — // bright means it looks like one.")

# ======================================================================================= PART 5 — final maps
s += part("Final maps — prospectivity and confidence")
s += MAP("Map: Prospectivity — the combined score", "crop_Prospectivity.png",
         [["Layer", "Weighted average of the three engine ranks (weights ≈ ⅓ each, from validation skill)"],
          ["Range", "0.02 to 1.00 (median ≈ 0.47)"],
          ["Key fact", "86% of the workings fall in the best 10% of the licence"],
          ["Targets", "The best 3% of cells, joined into 15 patches = the cyan circles"]],
         ["<b>Bright yellow/white</b> = most favourable ground; <b>black</b> = least.",
          "Bright spots sit on the workings (brownfield) and also on new ground without workings (greenfield targets).",
          "Faint lines and blocks are inherited from the faults (pathway) and the soil patches."],
         [("How is the prospectivity calculated?",
           "Each engine’s score is turned into a rank from 0 to 1, // then averaged with weights based on how well each engine validated — "
           "about one third each."),
          ("Does bright mean gold is there?",
           "No. // It means the evidence there is more favourable than elsewhere. // Only drilling confirms gold."),
          ("How good is this map?",
           "86 percent of the known workings fall in the best 10 percent of the area, // and 9 of the 10 hidden blind deposits too."),
          ("Why are there bright spots without workings?",
           "Those are greenfield targets — places with the right clues where nobody has found gold yet. // They are the most interesting "
           "result of the system.")],
         say="This is the final prospectivity map. // It combines the three engines with weights from their validation. // The bright "
             "areas include known workings and new ground — // 86 percent of workings and 9 of 10 blind deposits fall in its best 10 percent.")

s += MAP("Map: confidence — how sure we are", "crop_confidence.png",
         [["Layer", "Confidence = mostly agreement of the three engines + the ML model’s own certainty"],
          ["Range", "About 0.19 to 1.00 (median ≈ 0.68)"],
          ["Classes over the licence", "High 31% · Medium 48% · Low 21% of usable cells"]],
         ["<b>Yellow/green</b> = the three engines agree. <b>Blue</b> = they disagree.",
          "Important: high confidence can mean <b>confidently good OR confidently poor</b> — always read it together with prospectivity.",
          "Lower confidence appears inside the soil patches where the ML (with sampling bias) and the knowledge engines disagree."],
         [("What is the difference between prospectivity and confidence?",
           "Prospectivity says how favourable the ground looks. // Confidence says how much the three methods agree on that. // A cell can be "
           "very favourable but uncertain."),
          ("Why is confidence low inside some soil patches?",
           "There the ML engine is influenced by sampling bias while the fuzzy and analogue engines are not, // so they disagree and "
           "confidence drops — which correctly tells us to look carefully."),
          ("Can a poor area have high confidence?",
           "Yes — if all three engines agree it is poor. // That is why I always read confidence together with prospectivity."),
          ("What do you do with a high-prospectivity, low-confidence target?",
           "Cheap work first — mapping and soil sampling — before drilling.")],
         say="This is confidence — mainly how much the three engines agree. // Read it with prospectivity: // bright on both means drill "
             "first; bright prospectivity but low confidence means check it cheaply first.")

# ======================================================================================= PART 6 — validation figures
s += part("Validation figures (Validation tab)")
s.append(P("Spatial vs random cross-validation", "h2"))
s.append(IMG("04_spatial_vs_random_cv.png", W * 0.75))
s.append(table([["Model", "Spatial AUC (honest)", "Random AUC (leaky)", "Optimism"],
                ["ExtraTrees", "0.939", "0.993", "0.054"], ["LightGBM", "0.935", "0.992", "0.057"],
                ["Random Forest", "0.920", "0.990", "0.070"], ["Logistic regression", "0.883", "0.972", "0.088"]],
               [40 * mm, 40 * mm, 40 * mm, W - 120 * mm]))
s.append(Q("What does this chart show?",
           "Grey bars are a normal random train–test split; blue bars hold out whole 5-kilometre blocks. // Random splits look almost "
           "perfect — 0.99 — because neighbouring cells are near-copies. // The honest spatial score is 0.94 for the best model."))
s.append(Q("What do the other columns of the validation table mean?",
           "The spread — 0.028 for ExtraTrees — shows the score is stable across the five test areas. // PR-AUC, about 0.59, focuses on the "
           "rare gold cells; random guessing would give about 0.09."))
s.append(P("Success-rate curves", "h2"))
s.append(IMG("03_success_rate.png", W * 0.62))
s.append(Q("How do you read a success-rate curve?",
           "Along the bottom is the percentage of the licence searched, starting with the best cells; // up the side, the percentage of "
           "known workings found. // A curve that rises steeply means most workings are found in a small area. // The diagonal is random."))
s.append(Q("Why does the ML curve reach almost 100 percent so fast?",
           "Because it is measured on the same workings it was trained on — it is optimistic. // The honest tests are spatial "
           "cross-validation and hide-and-rediscover. // The combined map captures 86 percent in the best 10 percent of the area."))
s.append(P("SHAP feature importance", "h2"))
s.append(IMG("05_shap_importance.png", W * 0.62))
s.append(Q("What does the SHAP chart show?",
           "How much each feature changes the ML predictions on average. // The top four are potassium above normal, tilt, magnetic "
           "residual and soil gold — // alteration and leakage clues, which makes geological sense."))
s.append(Q("Why is the host rock not at the top?",
           "Because favourable rock covers more than half the licence, // so it does not separate gold cells from others very well — the same "
           "result as Weights of Evidence."))

# ======================================================================================= PART 7 — targets
s += part("The Targets table — all 15 targets", "Know Targets 1, 2 and 5 well; for the others, one line each is enough.")
s.append(table([
    ["#", "Location (E, N)", "Type", "Host", "Depth", "Conf.", "Main reasons / flag"],
    ["1", "766.1, 1546.1 km", "Brownfield", "Andesite", "0–150 m", "0.92", "K above normal, soil As, pathfinders · As/Sb flag"],
    ["2", "745.4, 1538.9", "<b>Greenfield</b>", "Andesite", "0–150 m", "0.91", "K above normal, pathfinders, soil As · As/Sb flag"],
    ["3", "748.1, 1539.9", "Brownfield", "Andesite", "0–150 m", "0.90", "Soil As and Sb anomalies · As/Sb flag"],
    ["4", "757.1, 1541.1", "Brownfield", "Tuff", "0–150 m", "0.88", "K high, soil As"],
    ["5", "759.6, 1539.6", "<b>Greenfield, blind</b>", "Tuff", "150–400 m", "0.89", "K above normal, high K/Th — alteration, no soil gold"],
    ["6", "757.1, 1553.1", "Brownfield", "Andesite", "0–150 m", "0.87", "K high, soil As"],
    ["7", "760.6, 1551.9", "<b>Greenfield</b>", "Andesite", "0–150 m", "0.86", "Soil As, Sb, pathfinders · As/Sb flag"],
    ["8", "741.1, 1562.6", "Brownfield", "Tuff", "150–400 m", "0.78", "Fault density, intersections, tilt · no soil samples"],
    ["9", "754.1, 1543.4", "Brownfield", "Tuff", "150–400 m", "0.77", "K above normal, magnetic low"],
    ["10", "762.4, 1542.6", "<b>Greenfield</b>", "Tuff", "150–400 m", "0.79", "K, magnetic low · no soil samples"],
    ["11", "744.9, 1553.9", "Brownfield", "Tuff", "150–400 m", "0.88", "K, magnetic low · no soil samples"],
    ["12", "755.4, 1554.1", "Brownfield", "Andesite", "150–400 m", "0.81", "K/Th high · no soil samples"],
    ["13", "760.6, 1564.1", "<b>Greenfield</b>", "Tuff", "150–400 m", "0.91", "K/Th high · no soil samples"],
    ["14", "752.9, 1555.9", "<b>Greenfield</b>", "Tuff", "150–400 m", "0.83", "K, magnetic low · no soil samples"],
    ["15", "744.9, 1560.6", "<b>Greenfield</b>", "Tuff", "150–400 m", "0.77", "K, tilt low, fault density · no soil samples"],
], [8 * mm, 26 * mm, 26 * mm, 16 * mm, 17 * mm, 11 * mm, W - 104 * mm]))
s.append(Q("Walk me through Target 1.",
           "Andesite, next to old workings — brownfield. // All three engines rank it about 0.98–0.99 and confidence is 0.92. // Soil gold "
           "and arsenic are present, so it is near-surface: drill 0 to 150 metres, at azimuth 317 and minus 55, across a fault striking 47 "
           "and dipping 84. // Red flag: high arsenic and antimony — check for refractory ore."))
s.append(Q("Walk me through Target 5.",
           "Greenfield, in tuff — no workings. // Strong potassium alteration near a fault but little soil gold, // so it may be a blind "
           "deposit: drill towards 37 degrees at minus 55, testing 150 to 400 metres. // The fault strikes 127 and dips 64."))
s.append(Q("Why do so many targets say ‘no soil samples’?",
           "Because 73 percent of the licence was never sampled. // Those targets are driven by geophysics and structure, // so the cheapest "
           "next step is soil sampling before any drilling."))
s.append(Q("Why are greenfield targets interesting for an investor?",
           "Brownfield targets extend known gold — lower risk. // Greenfield targets are new discoveries — higher risk but much higher "
           "value. // The system finds both and explains why."))
s.append(Q("How is the drilling direction worked out?",
           "From the nearest main fault: the hole is drilled from the side the fault leans over, at about minus 55 degrees, // so it crosses "
           "the vein at a good angle and the intercept is close to the true width."))

# ======================================================================================= PART 8 — library
s += part("The Library table — deposit-type profiles")
s.append(table([
    ["Clue", "LS epithermal", "HS epithermal", "Porphyry", "Orogenic", "Carlin"],
    ["near_structure", "0.9", "0.7", "0.5", "0.9", "0.7"], ["volcanic_host", "0.9", "0.9", "0.4", "0.3", "0.05"],
    ["mag_low", "0.8", "0.8", "0.2", "0.5", "0.4"], ["mag_high", "0.1", "0.1", "0.8", "0.3", "0.1"],
    ["k_alteration", "0.8", "0.2", "0.8", "0.5", "0.2"], ["au_leakage", "0.8", "0.6", "0.4", "0.6", "0.5"],
    ["as_sb_leakage", "0.7", "0.6", "0.3", "0.7", "0.9"],
], [32 * mm] + [(W - 32 * mm) / 5] * 5))
s.append(Q("How do you read this table?",
           "Each column is a deposit type; each number is how strongly that clue is expected, from 0 to 1. // Low-sulphidation epithermal "
           "expects faults, volcanic rock, a magnetic low and potassium alteration. // A porphyry instead expects a magnetic high; high-"
           "sulphidation expects little potassium because acid fluids remove it; Carlin-type is not volcanic and is rich in arsenic and "
           "antimony."))
s.append(Q("Where do these numbers come from?",
           "In my prototype I coded them from published deposit models. // In your system they come from the 10,000-report Library, // which "
           "is far stronger."))

# ======================================================================================= PART 9 — plan
s += part("Your plan — how you will work, contribute, and what comes next",
          "Answers to “What is your plan?”, “How will you contribute?” and “What is next for your prototype?”")
s.append(P("Be clear about where the prototype stands", "h2"))
s.append(SAY("What I have built is a prototype on a synthetic district. // It proves the full workflow works end to end — cleaning, "
             "features, three engines, honest validation and drill-ready targets. // It does not yet prove accuracy on real data. // That "
             "is the next step."))
s.append(Q("What is your plan to work on this project?",
           "Four steps. // First, understand your data and the current system with the team. // Second, prepare the geophysics and geology "
           "layers properly — magnetics, radiometrics and structures, which is my strength. // Third, connect them to the three engines and "
           "validate honestly with spatial testing and hide-and-rediscover on Nicaragua. // Fourth, review the ranked targets with the "
           "geologists and improve the rules."))
s.append(Q("How will you contribute specifically?",
           "Mainly on the geology and geophysics side: // processing and checking the RTP magnetics and the K and Th radiometrics, // building "
           "the structural and alteration features, // helping set the fuzzy rules with the geologists, // and explaining why each target "
           "scores high. // I can also support the Python pipeline and the validation, because I have built exactly that in my prototype."))
s.append(P("First 8 weeks — what you would deliver", "h2"))
s.append(table([
    ["Weeks", "What I do", "What I deliver"],
    ["1–2", "Learn the team’s code and workflow; inventory the Nicaragua data room; check coordinates, units, coverage",
     "A data-inventory and data-quality report"],
    ["3–4", "Process the magnetic and radiometric layers: RTP check (low magnetic latitude) with analytic signal and tilt, magnetic "
     "residual, K/Th; digitise structures", "Clean geophysics layers and structural features on the model grid"],
    ["5–6", "Set the fuzzy rules with the geologists; run the ML engine with spatial cross-validation; hide-and-rediscover on Nicaragua",
     "First validated prospectivity and confidence maps"],
    ["7–8", "Combine with the Library engine; write target cards; review with the team; document everything",
     "Ranked target list with explanations, and a short report"],
], [16 * mm, W - 16 * mm - 58 * mm, 58 * mm]))
s.append(P("Next steps for the prototype", "h2"))
s.append(table([
    ["Priority", "Next step", "Why"],
    ["1", "Run it on a real public dataset (for example USGS data from Nevada, which has similar low-sulphidation epithermal deposits)",
     "Test the workflow on real noise and real data problems"],
    ["2", "Plug in the Nicaragua data room with a new settings file", "The real test case of the company"],
    ["3", "Handle the sampling bias seen in the ML map (coverage flag and sampling-aware negatives)", "Remove the blocky bias"],
    ["4", "Use the analytic signal alongside RTP", "Nicaragua is near the magnetic equator, where RTP is less stable"],
    ["5", "Kriging instead of inverse-distance for soils", "Smoother maps with an error estimate"],
    ["6", "Stricter confidence classes; analogues ranked by similarity; drill dip from the vein dip", "Fix weaknesses seen in my own targets table"],
    ["7", "Build the Library from real reports with the LLM extraction step", "Profiles from many deposits, not five hand-made ones"],
    ["8", "Feedback loop: new drilling results update the labels and retrain", "The system improves every drilling season"],
], [16 * mm, W - 16 * mm - 62 * mm, 62 * mm]))
s.append(Q("What is the next plan with your prototype?",
           "The first step is to move it from synthetic to real data — // first a public dataset, then your Nicaragua data — // because only "
           "real data can show whether the targets are any good. // Then I would fix the weaknesses I already found in my own results: the "
           "sampling bias in the ML map, the generous confidence classes, and the fixed drill dip."))
s.append(Q("How will you move from synthetic to real data?",
           "The code only reads standard files, so the change is a new settings file — projection, boundary, cell size, rock names — // plus "
           "cleaning the real data, which is where most of the time goes. // Then I would rerun the same validation, especially "
           "hide-and-rediscover, before trusting any target."))
s.append(Q("What weaknesses of your prototype would you fix first?",
           "Three I found in my own maps and tables: // the ML map shows sampling bias as blocky squares, // all fifteen targets came out ‘High’ "
           "confidence, so the classes are too generous, // and the drill dip is fixed at minus 55 instead of being calculated from the vein."))
s.append(Q("How will you work with the team?",
           "I would share small results early, // ask the geologists to check every rule and map, // keep the code and decisions documented, "
           "// and make my outputs easy for the mining and metallurgy colleagues to use."))
s.append(Q("What will success look like for you at the end of the internship?",
           "Clean, validated geophysics and structural layers for Nicaragua, // a prospectivity and confidence map the geologists trust, // "
           "and a ranked target list with clear explanations — all documented so the team can reuse it on the next licence."))

# ======================================================================================= PART 10 — rapid fire
s += part("Rapid-fire map questions", "Short answers for quick follow-ups.")
for q, a in [
    ("What are the red dots?", "Cells near historical workings — the positive training labels."),
    ("What are the cyan circles?", "The 15 ranked drill targets, numbered by rank."),
    ("What is the white box?", "A gap in the magnetic survey — left as no data."),
    ("What are the square patches?", "The ten soil-sampling campaigns; outside them there are no soil data."),
    ("What projection are the axes in?", "UTM zone 16 North, in kilometres — the Nicaragua projection."),
    ("How big is one pixel?", "One 250 by 250 metre cell."),
    ("Which map is most important?", "Prospectivity together with confidence — where to look, and how sure we are."),
    ("Which input clue is strongest?", "Soil gold and arsenic by Weights of Evidence; potassium above normal by SHAP."),
    ("Which clue is weakest?", "Host rock — favourable rock covers more than half the licence."),
    ("Which engine is best?", "ML has the highest honest score, 0.939, but fuzzy and analogue reach 0.924 without labels — I use all three."),
    ("Is the data real?", "No — a realistic synthetic district built to test the workflow. Real data is the next step."),
    ("Where can we see it?", "gold-exploration.streamlit.app"),
]:
    s.append(Q(q, a))

# contents
s[TOC_POS:TOC_POS] = [P("Contents", "h2"), table([["Part", "Title"]] + [[str(i + 1), t] for i, t in enumerate(PARTS)],
                                                   [14 * mm, W - 14 * mm])]
doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm, bottomMargin=17 * mm,
                        title="Every Map Explained + Project Plan", author="Md Ghulam Yezdani")
doc.build(s, onFirstPage=cover, onLaterPages=later)
print("ok")
