"""Complete, continuous interview script (read-aloud), from greeting to goodbye.
python scripts/make_full_script.py docs/IGETS_Full_Interview_Script.pdf"""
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
BLUE = colors.HexColor("#EEF2FA")
W = A4[0] - 36 * mm
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=23, leading=29, textColor=NAVY),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12, leading=17, textColor=colors.HexColor("#555")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=20, textColor=NAVY, spaceBefore=8, spaceAfter=4,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=GOLD, spaceBefore=8, spaceAfter=2,
                         keepWithNext=1),
    "time": ParagraphStyle("tm", fontName="DV", fontSize=8.8, leading=11, textColor=GOLD, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.8, leading=14, spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.8, leading=13.8, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "say": ParagraphStyle("say", fontName="DV", fontSize=11.2, leading=17, backColor=GREEN,
                          borderPadding=(8, 8, 8, 8), spaceBefore=12, spaceAfter=14),
    "more": ParagraphStyle("more", fontName="DV", fontSize=10.6, leading=16, backColor=BLUE,
                           borderPadding=(8, 8, 8, 8), spaceBefore=12, spaceAfter=14),
    "cue": ParagraphStyle("cue", fontName="DVB", fontSize=8.8, leading=11.5, textColor=colors.HexColor("#8A5A00"),
                          spaceBefore=2, spaceAfter=4, keepWithNext=1),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=10.2, leading=13.5, textColor=NAVY, spaceBefore=8, spaceAfter=2,
                        keepWithNext=1),
    "lbl": ParagraphStyle("lbl", fontName="DVB", fontSize=8.5, leading=10, textColor=colors.HexColor("#3B5BA5"),
                          spaceBefore=0, spaceAfter=0, keepWithNext=1),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.6, leading=11.3),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9.3, leading=13, backColor=LIGHT,
                           borderPadding=(6, 6, 6, 6), spaceBefore=8, spaceAfter=10),
}


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def _fmt(t):
    return t.replace("//", "<font color='#B8892B'><b>/</b></font>")


def SAY(t):
    return P(_fmt(t), "say")


def MORE(t):
    return KeepTogether([P("IF THEY ASK MORE ↓", "lbl"), P(_fmt(t), "more")])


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


def Q2(q, a, more=None):
    out = [KeepTogether([P("“" + q + "”", "q"), SAY(a)])]
    if more:
        out.append(MORE(more))
    return out


def on_page(c, doc):
    c.saveState()
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, 10 * mm, "IGETS — Full Interview Script · read the green, use the blue for follow-ups")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.restoreState()


s = []
# ================================================================== COVER
s += [Spacer(1, 6 * mm), P("FULL INTERVIEW SCRIPT", ParagraphStyle("k", fontName="DVB", fontSize=10, textColor=GOLD)),
      P("From “Good morning” to “Thank you”", "title"),
      P("Sun Valley Investments · Integrated Gold Exploration Targeting System · 1 December 2026", "sub"),
      Spacer(1, 3 * mm)]
s.append(P("Read this page first", "h1"))
s += bullets([
    "<b>Green box</b> = say this. <b>Blue box (“If they ask more”)</b> = the deeper answer when they push further. "
    "<font color='#B8892B'><b>/</b></font> = pause. <b>▶</b> = action, do not read.",
    "The script follows the real order of an interview: greeting → about you → why us → project presentation → demo → "
    "follow-up questions → your questions → goodbye.",
    "<b>How to read it on a video call:</b> put this PDF in a window right next to your camera, zoom so the green box is large, "
    "and look at the camera at every <font color='#B8892B'><b>/</b></font> pause. Read slowly. Short sentences sound natural.",
    "<b>The honest truth:</b> no script guarantees a job. What wins is (1) a clear story, (2) honest numbers, (3) calm answers to "
    "follow-ups. This script gives you all three — but read each section aloud at least three times tonight so it sounds like you.",
])
s.append(table([
    ["Section", "When", "Length"],
    ["A. Opening and small talk", "First 30 seconds", "short"],
    ["B. Tell us about yourself", "Almost always first question", "1 min"],
    ["C. Why this role / why us", "Usually second", "40 s"],
    ["D. Full project presentation (13 parts)", "“Tell us about your project” — read all of it if they let you talk", "10–12 min"],
    ["E. Short version of the presentation", "If they say “briefly” or time is short", "2 min"],
    ["F. Live demo", "“Can you show us?”", "5 min"],
    ["G. Follow-up questions with deep answers", "Rest of the interview", "—"],
    ["H. Tricky questions about your own results", "If they look closely at your tables", "—"],
    ["I. HR / personal questions", "Strengths, weakness, CGPA, plans", "—"],
    ["J. Your questions and goodbye", "Last 3 minutes", "2 min"],
    ["K. One-page memory card", "Keep it open during the interview", "—"],
], [70 * mm, W - 70 * mm - 22 * mm, 22 * mm]))

# ================================================================== A
s.append(PageBreak())
s.append(P("A. Opening and small talk", "h1"))
s.append(P("“Hello, can you hear me?”", "q"))
s.append(SAY("Yes, I can hear you clearly. // Good morning, // and thank you for taking the time to meet me."))
s.append(P("“How are you?”", "q"))
s.append(SAY("I am doing well, thank you. // A little excited, because I spent the last two days building something for this "
             "project, // and I am looking forward to discussing it. // How are you?"))
s.append(P("“Shall we start?”", "q"))
s.append(SAY("Yes, please."))

# ================================================================== B
s.append(P("B. Tell us about yourself", "h1"))
s.append(P("≈ 1 minute", "time"))
s.append(SAY(
    "My name is Ghulam Yezdani. // I am in the fourth year of the five-year BS–MS dual degree in Exploration Geophysics at IIT "
    "Kharagpur. //<br/><br/>"
    "My interest is where geoscience meets data science. //<br/><br/>"
    "On the geoscience side, // I have done field training in seismic refraction and MASW, // resistivity and vertical electrical "
    "sounding, // self-potential, // and radiometric surveys with a GM counter. // I have also done geological field mapping in "
    "Odisha, // measuring strike and dip of folds, faults and dykes. //<br/><br/>"
    "In my course projects, // I processed gravity and magnetic data. // For the Andaman–Nicobar subduction zone, // I used spectral "
    "analysis to estimate basement and Moho depth, // tilt angle and horizontal gradient to map faults, // and I wrote a 2D gravity "
    "inversion in MATLAB. // In another project, I made RTP magnetic maps and separated regional and residual fields. //<br/><br/>"
    "On the data side, // I built machine-learning models to classify lithofacies from well logs, // and a CNN for seismic facies on "
    "the F3 Netherlands dataset. //<br/><br/>"
    "When I read about your Integrated Gold Exploration Targeting System, // I felt it combines exactly these two sides. // So to "
    "prepare, // I built a working prototype of the full workflow from your slides, // and I would be happy to walk you through it."))

# ================================================================== C
s.append(P("C. Why this role / why Sun Valley", "h1"))
s.append(SAY(
    "I have three reasons. //<br/><br/>"
    "First, the problem matters. // Most exploration money goes into drill holes that find nothing. // A system that ranks targets "
    "clearly // directly improves where that money goes. //<br/><br/>"
    "Second, I like your approach. // It is not just a black-box model. // You combine geological knowledge, known deposits and "
    "machine learning, // and every target has a confidence and an explanation. // As a geophysicist, I trust that much more. //<br/><br/>"
    "Third, you are an investor across the whole chain — // from exploration to refining. // So I would learn not only the science, "
    "// but how technical results become investment decisions."))
s += Q2("What do you know about Sun Valley Investments?",
        "Sun Valley is a global mining investment firm // with offices in the Americas, Europe and Asia. // You invest across the whole "
        "precious and critical metals supply chain — // exploration, mine construction, production, processing and refining. // Your "
        "team combines investment experience with hands-on experience in senior and junior mining companies. // And this project shows "
        "you are using data science to make exploration decisions more transparent.")

# ================================================================== D
s.append(PageBreak())
s.append(P("D. Full project presentation", "h1"))
s.append(P("10–12 minutes. Read straight through. After each part, pause; if they ask something, answer from section G, then say "
           "“Shall I continue?”", "time"))
s.append(CUE("Optional: share the app (gold-exploration.streamlit.app) and keep it on the Map tab while you talk."))

s.append(P("D1. Introduction", "h2"))
s.append(SAY(
    "Thank you. // Let me start with what I understood from your project, // then explain what I built, step by step, // then the "
    "results, // and finally the limitations and how I would apply it to your real data. //<br/><br/>"
    "From your slides, // the goal is a Mineral Prospectivity Modelling system // that ranks exploration targets // by combining "
    "three things: // geological knowledge, // comparison with known deposits, // and machine learning. // And it should not be just a "
    "model — // it should be a transparent decision-support system. // Every target should have a prospectivity score, // a "
    "confidence, // and an explanation. // And the final output is drill-ready targets: // location, depth, orientation and supporting "
    "evidence."))

s.append(P("D2. The problem", "h2"))
s.append(SAY(
    "Why does this matter? // Exploration drilling is very expensive, // and most holes do not hit economic gold. // Usually a "
    "geologist looks at many maps by eye // and decides where to drill. // That works, // but it is hard to repeat, // hard to compare "
    "across many licences, // and hard to defend to investors. // A transparent scoring system solves that: // the same rules are "
    "applied everywhere, // and every decision has written reasons."))

s.append(P("D3. The geology behind it", "h2"))
s.append(SAY(
    "The key idea is in one of your slides: // a gold system leaves a footprint much larger than the orebody. //<br/><br/>"
    "I focused on low-sulphidation epithermal gold, // the main type in Nicaragua. // It forms at shallow depth, // above a magma "
    "heat source in a volcanic arc. // Hot water rises along faults, // and when it boils, // hydrogen sulphide escapes into the "
    "steam, // the gold can no longer stay dissolved, // and it drops out in quartz veins. //<br/><br/>"
    "Around those veins, the hot water also changes the rock. // It adds potassium minerals — sericite and adularia — // and it "
    "destroys magnetite. // And some gold, arsenic and antimony leak up into the soil. //<br/><br/>"
    "So, like your slide, // I turned the geology into four groups of clues: // <b>pathway</b> — the faults that carried the fluid; // "
    "<b>trap</b> — the host rock where gold was deposited; // <b>alteration</b> — the changed rock; // and <b>leakage</b> — the signal in "
    "the soil."))

s.append(P("D4. The data", "h2"))
s.append(SAY(
    "Your Nicaragua data room is internal, // and I had two days, // so I generated a realistic synthetic district: // thirty by "
    "thirty kilometres, // in UTM zone 16 North, the Nicaragua projection. //<br/><br/>"
    "It has the same six layers as your slide: // aeromagnetics, reduced to pole; // radiometrics — potassium and thorium; // soil "
    "geochemistry — gold, arsenic and antimony; // geology and faults; // historical workings, which are the training labels; // and "
    "drill holes, which I use only for checking, never as an input. //<br/><br/>"
    "I placed thirty deposits near fault intersections in andesite and tuff. // Ten of them are blind: // deep, with almost no "
    "signal in the soil, // and no workings. // Those ten are never used anywhere, // so they are a fair test. //<br/><br/>"
    "I also built in real problems: // duplicates, // gold in two different units, // values below detection limit, // one campaign "
    "recorded in latitude and longitude, // a gap in the magnetic survey, // and soil samples collected mostly around known workings."))

s.append(P("D5. Steps 1 and 2 — Ingest and clean", "h2"))
s.append(SAY(
    "The system follows your eight-step workflow. //<br/><br/>"
    "Step one is ingest: // it reads standard files — GeoTIFF grids, GeoPackage maps, and CSV tables. //<br/><br/>"
    "Step two is cleaning, which you call GeoClean. // It removed 88 duplicate samples. // It converted 7,833 gold values from ppb to "
    "ppm. // It reprojected 1,008 samples from latitude–longitude into UTM metres. // And for values like ‘less than two’, // which "
    "are below the detection limit — about nineteen percent of the gold — // it used half the detection limit, // and kept a flag. "
    "//<br/><br/>"
    "This step is not exciting, // but in real projects it is where most of the time goes, // and errors here spoil everything later."))

s.append(P("D6. Step 3 — Grid and labels", "h2"))
s.append(SAY(
    "Step three is the grid. // I divided the licence into 250-metre squares — // 120 by 120, // so 14,400 squares. // Every map is "
    "resampled onto these squares, // so all layers line up. //<br/><br/>"
    "Then the labels: // a square is ‘positive’ if it is within 250 metres of a historical working. // That gave 65 positive squares. "
    "// For negatives, // I take random squares more than two kilometres from any working, // ten for each positive. //<br/><br/>"
    "This is important: // we never truly know that a square has no gold. // We only know nobody found any. // That is called a "
    "positive–unlabelled problem, // so I treat the result as a ranking, not a true probability."))

s.append(P("D7. Step 4 — Features: geology becomes numbers", "h2"))
s.append(SAY(
    "Step four turns geology into 23 numbers for every square. //<br/><br/>"
    "<b>Pathway:</b> // distance to the nearest fault, // fault density, // distance to the nearest fault intersection, // and "
    "intersection density. //<br/><br/>"
    "<b>Trap:</b> // the rock type, // a favourability value — andesite and tuff high, intrusive rocks low — // and distance to rock "
    "contacts. //<br/><br/>"
    "<b>Alteration</b> — this is where my geophysics comes in: // the RTP magnetic value; // a magnetic residual — RTP minus a smooth "
    "regional field — // so that a low means magnetite destruction, not just a weakly magnetic rock; // the tilt derivative, // which "
    "I computed after 200 metres of upward continuation to reduce noise; // potassium, thorium, // the potassium-to-thorium ratio, // and "
    "potassium above the normal value for each rock type. //<br/><br/>"
    "<b>Leakage:</b> // gold, arsenic and antimony in soil, // as robust z-scores, interpolated onto the grid; // a principal-component "
    "‘pathfinder’ factor — // and in my data, the first component loaded gold, arsenic and antimony almost equally; // and a coverage "
    "flag, // so the model knows where no samples exist."))

s.append(P("D8. Step 5 — Three models side by side", "h2"))
s.append(SAY(
    "Step five is modelling. // Like your slide, I run the approaches side by side — // and I added a third. //<br/><br/>"
    "<b>One — machine learning.</b> // I compared four models: // logistic regression as a simple baseline, // Random Forest, "
    "ExtraTrees and LightGBM. // They learn from the 65 positive squares. // I also trained twenty versions on resampled data, // and "
    "the spread between them is my measure of uncertainty. // And I use SHAP values to explain each prediction. //<br/><br/>"
    "<b>Two — fuzzy logic,</b> the knowledge-driven model. // Each clue becomes a value between zero and one — // for example, the "
    "closer to a fault, the higher. // Inside each group I use fuzzy OR, // so one strong clue is enough. // Then I combine pathway, "
    "trap, alteration and leakage // with the fuzzy gamma operator, gamma 0.85. // It needs no training data, // so it works even where "
    "few deposits are known. // Important detail: // where there are no soil samples, // leakage is set to 0.5 — unknown — // not zero. "
    "//<br/><br/>"
    "<b>Three — analogue similarity,</b> using the Library. // I describe five deposit types — // low- and high-sulphidation "
    "epithermal, porphyry, orogenic and Carlin — // by how strongly they show each clue. // Each square is compared with each type, // "
    "and scored by how similar it is to low-sulphidation epithermal. //<br/><br/>"
    "I also calculated Weights of Evidence, // as a statistical check of which clues really go with the known workings."))

s.append(P("D9. Step 6 — Honest validation", "h2"))
s.append(SAY(
    "Step six is validation, // and this is the part I learned the most from. //<br/><br/>"
    "Neighbouring squares are almost identical. // If I split training and test squares randomly, // the model is tested on near-copies "
    "of what it already saw. // So I used <b>spatial block cross-validation</b>: // the map is cut into five-kilometre blocks, // and "
    "whole blocks are hidden during training. //<br/><br/>"
    "The difference is big. // With a random split, ExtraTrees scores an AUC of 0.993 — almost perfect. // With spatial blocks, it "
    "scores 0.939. // So the random test overstates performance by about five points, // and for logistic regression by almost nine. "
    "// The 0.939 is the honest number. //<br/><br/>"
    "I did three more checks. // <b>Hide-and-rediscover:</b> // I hide one whole district of workings, retrain, // and check whether "
    "it is still in the top ten percent of the area. // Machine learning found about two out of three districts. // <b>Blind "
    "deposits:</b> // nine of the ten hidden deposits are in the top ten percent of the area. // And <b>drill holes:</b> // good holes, "
    "above one gram per tonne, score around the 97th percentile, // poor holes around the 58th."))

s.append(P("D10. Step 7 — Combine: prospectivity and confidence", "h2"))
s.append(SAY(
    "Step seven combines the three. // Each score is converted to a percentile rank, // so they are on the same scale. // Then I take "
    "a weighted average, // where each method’s weight comes from how well it validated. // In my run the weights came out almost "
    "equal: // about one third each, // because all three had AUCs around 0.92 to 0.94. //<br/><br/>"
    "Confidence is mainly agreement: // if the three methods give similar ranks, confidence is high; // if they disagree, it is low. // "
    "I also add the machine-learning model’s own uncertainty. // This matches your slide: // confidence is higher when the approaches "
    "agree."))

s.append(P("D11. Step 8 — Drill-ready targets", "h2"))
s.append(SAY(
    "Step eight makes targets. // I take the best three percent of the area, // join neighbouring squares into patches, // and get "
    "fifteen targets — // eight brownfield, next to old workings, // and seven greenfield, on new ground. //<br/><br/>"
    "Each target gets: // a location; // a drill direction, from the nearest main fault — // drilling from the side the fault leans "
    "over, at minus fifty-five degrees, // so the hole crosses the vein at a good angle; // a depth window — // shallow if there is gold "
    "in the soil, // deeper, 150 to 400 metres, if there is alteration but no soil gold; // the key evidence from SHAP; // the "
    "deposit type it matches; // and red flags. //<br/><br/>"
    "For example, Target 1 is in andesite, next to old workings, // all three methods agree, // confidence 0.92, // shallow drilling, "
    "// with a red flag for high arsenic and antimony, // which can mean refractory gold. //<br/><br/>"
    "Target 5 is the most interesting: // greenfield, in tuff, // strong potassium alteration near a fault, // but very little soil "
    "gold. // So it may be a blind deposit. // The fault strikes 127 and dips 64 degrees, // so it suggests drilling towards 37 "
    "degrees, at minus 55, // to 150 to 400 metres."))

s.append(P("D12. The Library and LLM extraction", "h2"))
s.append(SAY(
    "In your system, the Library is built from more than ten thousand public reports. // My Library is small, // but I wrote the "
    "extraction step. //<br/><br/>"
    "NI 43-101 reports have a fixed structure: // Item 7 is geology and mineralisation, // Item 8 is deposit types, // Item 14 is "
    "resources. // The code sends those sections to an LLM, // and forces the answer into a strict form — // deposit type, host rocks, "
    "alteration, structure, vein orientation, pathfinder elements, depth, tonnes and grade — // with the page number for every fact, // "
    "and the option to say ‘unknown’ instead of guessing. // Then a person checks about ten percent. // I could not run it at scale "
    "because of API credits, // but the code and the schema are ready."))

s.append(P("D13. Limitations, next steps, and close", "h2"))
s.append(SAY(
    "I want to be honest about the limitations. //<br/><br/>"
    "The data is synthetic, // so these numbers prove the workflow, not real accuracy. // The labels come only from old workings, "
    "// which are biased towards easy, outcropping deposits. // Soil sampling is uneven. // The model is two-dimensional, // so depth "
    "is estimated by rules. // And my Library is small. //<br/><br/>"
    "On your real data, my first steps would be: // understand the Nicaragua data room with your geologists; // clean it and check "
    "every layer; // set the fuzzy rules together with them; // use kriging for the soil maps; // check RTP, because Nicaragua is at "
    "low magnetic latitude; // and then run hide-and-rediscover on the real deposits. //<br/><br/>"
    "To summarise: // I built the full eight-step workflow, // with three approaches side by side, // honest spatial validation, // "
    "and drill-ready targets with confidence and explanations. // I would be very excited to take it from this prototype to your "
    "real data. // Thank you — // I am happy to show the app or answer any questions."))

# ================================================================== E
s.append(PageBreak())
s.append(P("E. Short version (if they say “briefly”)", "h1"))
s.append(P("≈ 2 minutes", "time"))
s.append(SAY(
    "In short: // I built a prototype of your gold targeting system. // It takes the data room — // magnetics, radiometrics, soil "
    "geochemistry, faults and old workings — // cleans it, // puts it on 250-metre squares, // and measures four groups of clues: // "
    "pathway, trap, alteration and leakage. //<br/><br/>"
    "Three methods score every square: // machine learning, // fuzzy logic based on geology rules, // and similarity to deposit types. "
    "// I test them honestly with spatial blocks — // a random test gave 0.993, // the honest test 0.939. // On a synthetic "
    "district, // it found nine of ten hidden deposits in the top ten percent of the area. //<br/><br/>"
    "The three scores are combined, // confidence is high when they agree, // and the system gives fifteen drill targets, // each with "
    "location, drill direction, depth and reasons. // The data is synthetic, // so the next step is your real Nicaragua data."))

# ================================================================== F
s.append(P("F. Live demo (≈ 5 minutes)", "h1"))
s.append(CUE("Share browser tab with gold-exploration.streamlit.app, Map tab, layer prospectivity."))
s.append(SAY("Let me share my screen. // Can you see the app? // At the top: // machine learning 0.939, // fuzzy logic 0.924 without "
             "training, // ninety percent of blind deposits found, // fifteen targets."))
s.append(CUE("Layer rtp → k_th_ratio → fz_alteration"))
s.append(SAY("This is the magnetic map: // the lows near the old workings are where magnetite was destroyed. // This is potassium over "
             "thorium: // high means alteration, not just rock type. // And this is the fuzzy alteration score, // which joins both clues."))
s.append(CUE("Layer fz_leakage"))
s.append(SAY("This is soil leakage. // The flat colour is where there are no samples — // set to 0.5, unknown, not zero."))
s.append(CUE("Layers rank_ml → rank_fuzzy → rank_analogue → prospectivity → confidence"))
s.append(SAY("The three methods side by side. // They mostly agree. // Combined, this is prospectivity, // and this is confidence."))
s.append(CUE("Targets tab → Target card 1, then 5"))
s.append(SAY("Target 1: brownfield, all methods agree, shallow, arsenic red flag. // Target 5: greenfield, alteration near a fault but "
             "no soil gold — // a possible blind deposit, // drill towards 37 degrees at minus 55, // 150 to 400 metres."))
s.append(CUE("Validation tab"))
s.append(SAY("And here, the key lesson: // random split 0.993, // spatial blocks 0.939. // The honest number is 0.939."))
s.append(CUE("Library tab"))
s.append(SAY("Finally, the deposit-type models. // For example, epithermal expects a magnetic low, // porphyry a magnetic high. // That "
             "is the full workflow."))
s.append(P("If the app does not load: “It is on a free server that sometimes sleeps — let me show the figures instead.” Open "
           "02_models_and_targets.png and 04_spatial_vs_random_cv.png from the zip.", "note"))

# ================================================================== G
s.append(PageBreak())
s.append(P("G. Follow-up questions — answer, then deeper answer", "h1"))
s.append(P("Say the green answer. Stop. If they ask “why?”, “how?” or “can you explain more?”, use the blue box.", "time"))

s.append(P("G1. About the project", "h2"))
s += Q2("Why synthetic data? Isn’t that a weakness?",
        "It is a limitation, and I say so clearly. // Your data is private, and I had two days. // But synthetic data let me test "
        "against a known truth — // including ten blind deposits.",
        "With real data you never know where all the deposits are, // so you cannot measure how many hidden ones you missed. // With "
        "synthetic data I can. // I also made the data messy on purpose, // so the cleaning code is tested too. // But because I designed "
        "the geology, // the fuzzy and analogue scores look better than they would in reality. // So I only claim the workflow works. "
        "// The real proof would be hide-and-rediscover on your Nicaragua deposits.")
s += Q2("What is new or special in your approach?",
        "Three things: // three independent methods instead of one, // confidence from their agreement, // and honest spatial "
        "validation.",
        "Many prospectivity studies report one model with a random test split, // which looks better than it really is. // I compare "
        "the random and the spatial result side by side, // and I give each target an explanation a geologist can challenge: // the SHAP "
        "reasons, the four fuzzy component scores, the matching deposit type and the red flags.")
s += Q2("How would this work on Nicaragua?",
        "The code is controlled by one settings file. // For Nicaragua I would set the projection, the licence boundary, // and map "
        "their rock names to favourability. // The main work is understanding and cleaning their data room.",
        "Specific points for Nicaragua: // first, it is close to the magnetic equator, so RTP can be unstable — // I would compare it "
        "with the analytic signal. // Second, the deposits there are low-sulphidation epithermal, // like El Limón and La Libertad, "
        "// which fits my model. // Third, I would check whether historical workings cover all the deposit styles, // otherwise the "
        "machine-learning labels are biased.")
s += Q2("What would you do differently with more time?",
        "Use real public data first — // for example USGS data from Nevada, which has similar epithermal deposits — // then kriging, "
        "tuned fuzzy rules, and a real Library.",
        "Also: // better ‘no gold’ sampling with positive–unlabelled learning methods; // stricter confidence classes; // analogues ranked "
        "by similarity; // drill dip calculated from vein dip; // and a 3D step with magnetic inversion for depth.")

s.append(P("G2. Geology", "h2"))
s += Q2("Explain low-sulphidation epithermal deposits.",
        "They form near the surface, less than about one kilometre deep, // above magma in volcanic arcs. // Hot, near-neutral water "
        "rises along faults, boils, // and deposits gold in quartz veins with adularia.",
        "Typical features: // banded quartz veins, // bladed calcite, which shows boiling, // alteration halos of adularia, sericite and "
        "clay, // and an outer propylitic zone with chlorite and epidote. // Pathfinders are silver, arsenic, antimony, mercury and "
        "selenium. // Examples: Hishikari in Japan, Midas in Nevada, El Limón in Nicaragua.")
s += Q2("Why does boiling deposit gold?",
        "Gold travels as a sulphur complex. // When the water boils, // hydrogen sulphide goes into the steam, // the complex breaks, "
        "// and gold precipitates.",
        "Boiling happens over a narrow depth range, // so high-grade gold is often concentrated in a ‘boiling zone’. // That is why depth "
        "matters for drilling, // and why geologists look for textures like bladed calcite and colloform quartz.")
s += Q2("High-sulphidation vs low-sulphidation?",
        "Low-sulphidation: neutral, reduced water, adularia and sericite. // High-sulphidation: acidic, oxidised magmatic fluids, // "
        "advanced argillic alteration and vuggy silica, // often with copper.",
        "That is why my Library gives high-sulphidation a low potassium value — // the acid fluid removes potassium — // while "
        "low-sulphidation has high potassium from adularia.")
s += Q2("What is the mineral systems approach?",
        "It looks at the whole system — // source, pathway, trap and preservation — // not just the deposit. // Each part leaves "
        "evidence we can map.",
        "McCuaig and others, 2010, // described turning these processes into mappable targeting criteria. // My four feature groups — "
        "pathway, trap, alteration, leakage — // follow that idea.")
s += Q2("What is propylitic alteration?",
        "The outer, lower-temperature halo: // chlorite, epidote and calcite. // It is wide, so it marks the big footprint, // but it "
        "does not point exactly to the ore.")

s.append(P("G3. Geophysics", "h2"))
s += Q2("Why does a magnetic low indicate alteration?",
        "Hot fluids turn magnetite into pyrite or hematite, // which are much less magnetic. // So altered rock becomes a magnetic low.",
        "But some rocks are naturally weakly magnetic, // like rhyolite or tuff. // That is why I use a residual — RTP minus a smooth "
        "regional — // so a low means a local change, not just a different rock.")
s += Q2("What is RTP and what is its problem?",
        "Reduction to pole moves anomalies so they sit over their sources, // as if measured at the magnetic pole.",
        "At low magnetic latitudes, // close to the magnetic equator, // RTP becomes unstable and can create stripes along the declination "
        "direction. // For Central America I would compare it with the analytic signal, // which does not depend on inclination, // and "
        "with the tilt derivative.")
s += Q2("Explain the tilt derivative.",
        "It is the angle — arctangent — of the vertical derivative over the horizontal gradient. // It goes from minus 90 to plus 90 "
        "degrees.",
        "Because it is a ratio, // weak and strong anomalies look equally clear, // and the zero contour roughly marks the edges of "
        "bodies. // Derivatives boost noise, // so I upward-continued 200 metres first: // in the Fourier domain, multiply by e to the "
        "minus k h. // I used these same tools in my Andaman project.")
s += Q2("Why K over Th?",
        "Potassium depends on rock type and on alteration. // Thorium hardly moves during alteration. // So the ratio removes the rock "
        "effect and shows alteration.")
s += Q2("What other geophysical methods would help?",
        "IP and resistivity — // quartz veins are resistive and sulphides are chargeable. // Gravity for structure, // and magnetic "
        "inversion for depth.",
        "I have field experience with resistivity profiling and VES using an ABEM Terrameter, // and I wrote a 2D gravity inversion, // "
        "so I could contribute there directly.")
s += Q2("How would you estimate depth from geophysics?",
        "Spectral depth analysis, Euler deconvolution, // or 3D inversion of magnetic or gravity data — // for example with SimPEG.",
        "In my Andaman project I used the power spectrum to estimate basement around 2.5 kilometres and Moho around 25 kilometres. // "
        "For a gold target I would invert the magnetic data to see how deep the magnetic low goes.")

s.append(P("G4. Data and geochemistry", "h2"))
s += Q2("How did you treat values below detection limit?",
        "Half the detection limit, with a flag. // About nineteen percent of gold values were below detection.",
        "It is a common simple method. // A more rigorous one is regression on order statistics, // which estimates the hidden values from "
        "the distribution. // The flag lets me check whether it changes the results.")
s += Q2("Why log-transform and robust z-scores?",
        "Geochemical data are skewed — a few very high values. // Log makes it more normal. // Robust z-scores use the median and MAD, // so "
        "the anomalies do not distort the background.")
s += Q2("Why inverse distance and not kriging?",
        "Speed and simplicity for the prototype. // Kriging is better because it uses the spatial correlation — the variogram — // and "
        "gives an uncertainty.",
        "On real data I would fit a variogram for each element, // use ordinary kriging with PyKrige or GSTools, // and use the kriging "
        "variance as another uncertainty layer.")
s += Q2("What did the PCA show?",
        "The first component loaded gold, arsenic and antimony almost equally — // about 0.56 to 0.59 each. // So they act together, // "
        "the typical epithermal pathfinder association.")

s.append(P("G5. Machine learning", "h2"))
s += Q2("Why tree models?",
        "They handle non-linear relationships and different kinds of features, // need little tuning, // and can be explained with SHAP.",
        "Logistic regression got 0.883, // the tree models 0.92 to 0.94, // so the non-linear models add real value. // ExtraTrees was best "
        "because its extra randomness reduces overfitting when there are only 65 positives.")
s += Q2("Random Forest vs gradient boosting?",
        "Random Forest builds many independent trees and averages them. // Boosting builds trees one after another, // each fixing the "
        "errors of the last.",
        "Random Forest mainly reduces variance; // boosting mainly reduces bias. // Boosting is often more accurate, but can overfit "
        "small datasets more easily, // which is consistent with ExtraTrees slightly beating LightGBM here.")
s += Q2("How did you handle class imbalance?",
        "Class weights, // and a one-to-ten ratio of positives to negatives.",
        "I avoided SMOTE, // because it creates artificial points between real ones, // which may not be geologically realistic on a map.")
s += Q2("What do AUC and PR-AUC mean?",
        "AUC is the chance a real gold square gets a higher score than an empty one. // 0.5 is random, 1 is perfect. // Mine is 0.939.",
        "PR-AUC focuses on finding the rare positives. // Random would be about 0.09 here, // and I get 0.59. // With imbalanced data, "
        "PR-AUC is often more informative.")
s += Q2("How do you explain the model?",
        "SHAP values: // for each square, how much each clue pushed the score up or down.",
        "The top drivers were potassium above normal, the tilt derivative, the magnetic residual and soil gold. // That matches the "
        "geology, // which is a good sign the model learned real patterns, not artefacts.")
s += Q2("How do you avoid overfitting?",
        "Spatial cross-validation, // a simple baseline for comparison, // limited tree depth through minimum leaf size, // and checking "
        "that the explanations make geological sense.")

s.append(P("G6. Validation", "h2"))
s += Q2("Why do random splits fail on maps?",
        "Neighbouring squares are almost the same. // A random split puts near-copies in training and testing, // so the model is "
        "tested on what it has basically seen. // Random gave 0.993, spatial 0.939.",
        "This is called spatial autocorrelation. // In real exploration we always predict into new ground, // so only spatial testing "
        "tells us how the model will really perform. // Roberts and others, 2017, show the same in ecology.")
s += Q2("How did you choose the block size?",
        "Five kilometres — bigger than the alteration and soil halos, // which are hundreds of metres to about one kilometre.",
        "The proper way is to fit a variogram to the features or the model errors // and use blocks larger than the range. // If the "
        "blocks are too big, the test becomes too pessimistic, // because the model has to predict completely different geology.")
s += Q2("What is a success-rate curve?",
        "It shows the percentage of known deposits captured // as you search more and more of the area, starting from the best squares.",
        "If ninety percent of deposits are in the top ten percent of the area, the map is very efficient. // A prediction-rate curve "
        "is the same but with deposits not used in training.")

s.append(P("G7. Fuzzy logic and combination", "h2"))
s += Q2("Why fuzzy logic in addition to ML?",
        "Machine learning needs examples and copies the bias in them. // Fuzzy logic uses geology rules, // works with few deposits, // and "
        "is easy to explain.",
        "It is like your slide says: // ML finds patterns people miss, // fuzzy logic stays explainable where deposits are few. // When "
        "both agree, the target is high confidence.")
s += Q2("How did you choose the membership functions?",
        "The geology decides the direction — for example, closer to a fault is better. // I set the middle point at a percentile of the "
        "data, // so the same rule works in a new area with different units.",
        "This follows Yousefi and Carranza, 2015, // who used logistic functions for continuous evidence. // With real data, the "
        "thresholds should be agreed with the geologists.")
s += Q2("What does gamma 0.85 mean?",
        "Gamma mixes strict AND and lenient OR. // At 0.85 all four clue groups matter, // but one weak group does not completely kill "
        "the score.")
s += Q2("How are the three scores combined?",
        "Percentile ranks, then a weighted average. // Weights come from validation: AUC minus 0.5. // Confidence comes from how much "
        "they agree.")

s.append(P("G8. Drilling, economics, metallurgy", "h2"))
s += Q2("How do you choose drill direction?",
        "From the nearest main fault. // We drill from the side the fault leans over, // at about minus 55 degrees, // so the hole cuts "
        "the vein at a high angle.",
        "Then the length of gold in the hole is close to the true thickness of the vein. // Drilling along the vein would give a long, "
        "misleading intercept.")
s += Q2("What do the arsenic red flags mean for an investor?",
        "High arsenic or antimony can mean refractory gold — // gold locked inside sulphides like arsenopyrite. // It needs roasting, "
        "pressure oxidation or bio-oxidation, // which costs more.",
        "Free-milling gold can recover over 90 percent with simple cyanide leaching. // Refractory ore needs pre-treatment, // and arsenic "
        "also brings environmental costs and smelter penalties. // So it should be checked early, before big spending.")
s += Q2("With a limited budget, how would you choose targets?",
        "High score and high confidence: drill. // High score but low confidence: cheap work first — // mapping, soil sampling, IP. // "
        "Low score: drop.",
        "It is about expected value: // probability of success, times the size of the prize, // compared with the cost. // A balanced "
        "programme tests both safe brownfield and higher-reward greenfield targets.")

s.append(P("G9. LLM, database, tools", "h2"))
s += Q2("How do you stop LLM hallucination?",
        "A strict schema, // the option to say unknown, // page citations, // number checks, // and human spot checks.",
        "For example, tonnes times grade should match the contained ounces. // I would also measure precision for every field on a "
        "hand-checked sample, // and only trust fields that pass.")
s += Q2("How would you design the database?",
        "Tables for licences, samples and assays, drill collars, surveys and intervals, structures, workings, grid cells, features, "
        "predictions and targets. // And Library tables for deposits, documents and extracted facts with citations.",
        "In PostGIS I can run spatial queries, // like ‘all samples within 500 metres of a fault’, // directly in SQL.")
s += Q2("Have you used QGIS / Leapfrog?",
        "My map work has mainly been in Python and MATLAB. // QGIS reads the same GeoTIFF and GeoPackage files I produce, // so I can "
        "check every output there. // I have not used Leapfrog yet, // and I would be glad to learn it.")

# ================================================================== H
s.append(PageBreak())
s.append(P("H. Tricky questions about your own results", "h1"))
s += Q2("All 15 targets are High confidence. Is that realistic?",
        "Good observation — no. // The targets are the top three percent, where all methods agree, // so my thresholds are too "
        "generous. // I would make them stricter, or rank confidence among the targets only.")
s += Q2("Why are prospectivity values all about 0.99?",
        "They are percentile ranks: // 0.99 means better than 99 percent of the area. // Targets are the top three percent, so all are "
        "near one. // That is why the ranking also uses confidence and size.")
s += Q2("Why are the analogues always Midas, Sleeper and Mule Canyon?",
        "Because my Library is small, // and the code just takes the first three deposits of the matching type. // Ranking analogues by "
        "similarity would bring in Nicaraguan ones like El Limón. // That is a clear improvement.")
s += Q2("Why is the drill dip always minus 55?",
        "It is a standard starting angle. // A better version calculates it from the vein dip, // so the hole always cuts the vein at "
        "close to ninety degrees.")
s += Q2("Why do some targets have leakage exactly 0.5?",
        "No soil samples there, // so 0.5 means unknown. // Those targets get the flag ‘sample before drilling’, // because soil sampling "
        "is much cheaper than drilling.")
s += Q2("Why does host rock have weak Weights of Evidence?",
        "Andesite and tuff cover more than half the area, // so being in them does not narrow the search much. // Faults and alteration "
        "are much more selective.")
s += Q2("Machine learning captures 100 percent of workings in the top 10 percent. Isn’t that great?",
        "No — that number is on the training data, so it is optimistic. // The honest numbers are the spatial AUC of 0.939 // and "
        "hide-and-rediscover, about two in three districts.")

# ================================================================== I
s.append(P("I. HR and personal questions", "h1"))
s += Q2("What are your strengths?",
        "I can work on both sides — // geophysics and programming. // I learn fast: // I went from your slides to a working, tested "
        "prototype in two days. // And I care about honest results — // I would rather report 0.939 than 0.993.")
s += Q2("What is your weakness?",
        "My ore-deposit geology is weaker than my geophysics and data skills. // For this project I studied epithermal deposits and "
        "alteration, // and I want to learn more from your geologists.")
s += Q2("Did you write all the code yourself?",
        "I built it with AI-assisted coding, // which let me build a full prototype in two days. // But I designed the workflow, // checked "
        "every result, // and I can explain every step — // which is what matters when results decide where money is spent.")
s += Q2("Your CGPA is 6.81. Why?",
        "My CGPA does not fully reflect my practical work. // I have focused on applied projects — // geophysical processing, inversion "
        "and machine learning — // and this prototype is an example of what I can build. // I am confident in the skills this role needs.")
s += Q2("Tell me about a challenge you faced.",
        "In this project, the numbers looked fine at first, // but the maps had a speckled pattern in the soil areas. // I found two "
        "causes: // a sample sitting almost on a square’s centre was dominating that square, // and thousands of unsampled squares with "
        "the same value were distorting the percentile ranking. // I fixed both — // and the fuzzy model improved from 0.877 to 0.924. // It "
        "taught me to always look at the maps, not only the numbers.")
s += Q2("Tell me about teamwork.",
        "In the Smart India Hackathon, our team built a crop advisory platform. // I built the FastAPI backend that connected two AI models "
        "and LLM queries, // and I had to agree the interfaces with teammates working on the models and the speech part.")
s += Q2("Where do you see yourself in five years?",
        "Working on data-driven exploration — // building tools that help geologists and investors decide where to explore, // with "
        "strong skills in both geophysics and machine learning.")
s += Q2("Can you work remotely / what is your availability?",
        "Yes. // I am comfortable working remotely, // with Python, Git and online tools. // I am available from [say your real start date].")

# ================================================================== J
s.append(P("J. Your questions and goodbye", "h1"))
s.append(P("“Do you have any questions for us?”", "q"))
s.append(SAY("Yes, thank you. // Three questions. //<br/><br/>"
             "First, // how complete is the Nicaragua data room in practice — // the geophysics, soils and drilling? //<br/><br/>"
             "Second, // how do your geologists rank targets today, // and how do they want to use the confidence and explanations? //<br/><br/>"
             "And third, // what would success look like for an intern after three months?"))
s.append(P("Goodbye", "q"))
s.append(SAY("Thank you very much for your time. // Preparing this taught me a lot, // especially about honest testing on maps. // I "
             "would be really excited to work on your real data with your team. // Have a good day."))

# ================================================================== K
s.append(PageBreak())
s.append(P("K. One-page memory card — keep open during the interview", "h1"))
s.append(table([
    ["Topic", "Remember"],
    ["Project in one line", "A transparent system that ranks gold drill targets by combining ML, geology rules and known deposit types"],
    ["Deposit type", "Low-sulphidation epithermal: shallow, volcanic arc, faults, boiling, quartz–adularia, Au–Ag–As–Sb–Hg"],
    ["4 clue groups", "Pathway (faults) · Trap (host rock) · Alteration (mag low, K/Th high) · Leakage (soil Au, As, Sb)"],
    ["Area / grid", "30 × 30 km, UTM 16N, 250 m squares, 14,400 squares, 23 features"],
    ["Cleaning", "88 duplicates · 7,833 ppb→ppm · 1,008 lat/lon reprojected · 19% Au below detection → half DL + flag"],
    ["Labels", "65 positive squares near 25 workings; negatives > 2 km away, 1:10"],
    ["ML (spatial AUC)", "ExtraTrees 0.939 · LightGBM 0.935 · RF 0.920 · Logistic 0.883"],
    ["Random split", "0.993 (too optimistic by ≈ 5 points; logistic ≈ 9)"],
    ["Fuzzy / analogue", "0.924 / 0.924, no training · gamma 0.85 · no soil = 0.5 (unknown)"],
    ["Validation", "Blind deposits 9/10 in top 10% · hide-and-rediscover ≈ 2/3 · good holes 97th pct vs poor 58th"],
    ["WofE strongest", "Soil Au 3.68 · soil As 3.63 · K/Th 2.79 · fault 2.76 · mag low 2.61 · host 0.27 (weak)"],
    ["SHAP top", "K above normal · tilt · magnetic residual · soil Au"],
    ["Targets", "15 = 8 brownfield + 7 greenfield · top 3% area"],
    ["Target 1", "Andesite, brownfield, conf 0.92, 0–150 m, As/Sb red flag"],
    ["Target 5", "Tuff, greenfield, blind, fault 127°/64°, drill az 37° at −55°, 150–400 m"],
    ["Combine", "Percentile ranks · weights ∝ AUC − 0.5 (≈ ⅓ each) · confidence = agreement + ML certainty"],
    ["Limitations", "Synthetic · biased labels · uneven soils · 2D depth · small Library · IDW not kriging"],
    ["Nicaragua tip", "Low magnetic latitude → RTP unstable → compare analytic signal & tilt"],
    ["App", "gold-exploration.streamlit.app"],
], [36 * mm, W - 36 * mm]))

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="IGETS — Full Interview Script", author="Gold Exploration project")
doc.build(s, onFirstPage=on_page, onLaterPages=on_page)
print("ok")
