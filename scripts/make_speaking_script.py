"""Word-for-word speaking script for the interview:  python scripts/make_speaking_script.py docs/IGETS_Speaking_Script.pdf"""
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
pdfmetrics.registerFont(TTFont("DVI", FD + "DejaVuSans.ttf"))
for b in (0, 1):
    for i in (0, 1):
        addMapping("DV", b, i, "DVB" if b else "DV")

NAVY, GOLD, LIGHT, GRID = (colors.HexColor(c) for c in ("#1F2A44", "#B8892B", "#F3F1EC", "#C9C4B8"))
GREEN = colors.HexColor("#EEF6EF")
W = A4[0] - 36 * mm
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=23, leading=29, textColor=NAVY),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12, leading=17, textColor=colors.HexColor("#555")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=20, textColor=NAVY, spaceBefore=8, spaceAfter=4, keepWithNext=1),
    "time": ParagraphStyle("tm", fontName="DV", fontSize=8.8, leading=11, textColor=GOLD, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.6, leading=13.6, spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.6, leading=13.4, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "say": ParagraphStyle("say", fontName="DV", fontSize=11, leading=16.5, backColor=GREEN,
                          borderPadding=(8, 8, 8, 8), spaceBefore=12, spaceAfter=14),
    "cue": ParagraphStyle("cue", fontName="DVB", fontSize=8.8, leading=11.5, textColor=colors.HexColor("#8A5A00"),
                          spaceBefore=2, spaceAfter=4),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=10, leading=13.5, textColor=NAVY, spaceBefore=6, spaceAfter=2, keepWithNext=1),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.6, leading=11.2),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9, leading=12.6, backColor=LIGHT,
                           borderPadding=(6, 6, 6, 6), spaceBefore=6, spaceAfter=10),
}


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def SAY(t):
    # '//' marks a pause; [CLICK ...] marks an action
    t = t.replace("//", "<font color='#B8892B'><b>/</b></font>")
    return P(t, "say")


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
    c.drawString(18 * mm, 10 * mm, "IGETS — Interview Speaking Script")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.restoreState()


s = []
s += [Spacer(1, 10 * mm), P("SPEAKING SCRIPT", ParagraphStyle("k", fontName="DVB", fontSize=10, textColor=GOLD)),
      P("What to say, word for word", "title"),
      P("Sun Valley Investments · Integrated Gold Exploration Targeting System · 1 December 2026", "sub"),
      Spacer(1, 4 * mm)]
s.append(P("How to use this script", "h1"))
s += bullets([
    "Text in the <b>green boxes</b> is what you say. Read it aloud until it sounds like you, then speak from memory. "
    "Change any word that does not feel natural; meaning matters more than exact words.",
    "<font color='#B8892B'><b>/</b></font> = a short pause. Pausing makes you sound confident. Speak slowly, about 130 words a minute.",
    "<b>▶ brown lines</b> are actions (clicks in the app) or tips. Do not read them aloud.",
    "Practise in this order: Part 1 (introduction), Part 2 (project pitch), Part 3 (demo). These three come up in almost every interview.",
    "If they interrupt with a question, answer it, then say: “Shall I continue with the demo?”",
])
s.append(table([
    ["Part", "When it is used", "Length"],
    ["1. Introduce yourself", "“Tell us about yourself.”", "≈ 1 min"],
    ["2. Why this role and this company", "“Why do you want this internship?”", "≈ 40 s"],
    ["3. Project pitch", "“Tell us about the project / what have you prepared?”", "≈ 1.5 min"],
    ["4. Live demo", "“Can you show us?” or offer it yourself", "≈ 5 min"],
    ["5. Answers to the 25 most likely questions", "Follow-up questions", "20–45 s each"],
    ["6. Difficult moments", "Synthetic data, AI help, “I don’t know”, grades", "short"],
    ["7. Your questions and closing", "“Do you have any questions for us?”", "≈ 1 min"],
    ["8. Backup if the demo fails", "Internet or app problems", "—"],
], [60 * mm, W - 60 * mm - 22 * mm, 22 * mm]))

# ======================================================= PART 1
s.append(PageBreak())
s.append(P("Part 1 — Introduce yourself", "h1"))
s.append(P("About 1 minute", "time"))
s.append(SAY(
    "Good morning, // and thank you for having me. // My name is Ghulam Yezdani. // I am in the fourth year of the five-year "
    "BS–MS dual degree in Exploration Geophysics at IIT Kharagpur. //<br/><br/>"
    "My background sits right at the boundary between geoscience and data science. // On the geoscience side, I have done "
    "field training in seismic refraction, resistivity, self-potential and radiometric surveys, // and geological mapping in "
    "Odisha. // In my course projects I processed gravity and magnetic data — // RTP, tilt angle, upward continuation, "
    "spectral depth estimation — // and I built a 2D gravity inversion for the Andaman–Nicobar subduction zone. //<br/><br/>"
    "On the data side, I have built machine-learning models for lithofacies classification from well logs, // and a CNN for "
    "seismic facies on the F3 Netherlands dataset. //<br/><br/>"
    "When I saw your Integrated Gold Exploration Targeting System, // I realised it combines exactly these two sides. // So to "
    "prepare, I built a working prototype of the full workflow from your slides, // and I would be happy to show it to you."))

s.append(P("Part 2 — Why this role, why Sun Valley", "h1"))
s.append(P("About 40 seconds", "time"))
s.append(SAY(
    "Three reasons. // First, the problem is real and important: // most exploration money is spent on holes that miss, // "
    "and a transparent ranking system directly improves investment decisions. //<br/><br/>"
    "Second, I like that your approach is not just a black-box model. // You combine geological knowledge, known deposits and "
    "machine learning, // and you insist on explanations and confidence. // As a geophysicist, I find that much more convincing. //<br/><br/>"
    "And third, // you are an investor across the whole supply chain, // so I would learn not only the science, // but also how "
    "technical results turn into decisions about where to spend money."))

# ======================================================= PART 3
s.append(P("Part 3 — Project pitch", "h1"))
s.append(P("About 1.5 minutes. Learn this one best.", "time"))
s.append(SAY(
    "From your slides, the goal is a mineral prospectivity system // that ranks exploration targets // by combining geological "
    "knowledge, // comparison to known deposits, // and machine learning — // and every target should come with a score, a "
    "confidence and an explanation. // So I built a prototype of exactly that. //<br/><br/>"
    "Because your Nicaragua data room is internal, // I generated a synthetic low-sulphidation epithermal district — // thirty by "
    "thirty kilometres, // with faults, volcanic host rocks, alteration halos, soil geochemistry, historical workings and drill holes. // "
    "I also built in real-world problems: // mixed units, below-detection values, one campaign recorded in latitude–longitude, "
    "duplicates, // and soil sampling that is biased towards known workings. //<br/><br/>"
    "The system follows your eight-step workflow. // It cleans the data, // puts it on a two-hundred-fifty-metre grid, // and turns "
    "the geology into features: // pathway — distance to faults and intersections; // trap — the host rock; // alteration — magnetic "
    "lows and high potassium-to-thorium ratio; // and leakage — gold, arsenic and antimony in soils. //<br/><br/>"
    "Then three independent approaches score every cell: // a machine-learning model, // a fuzzy-logic model that encodes geological "
    "rules, // and an analogue score that compares each cell with deposit-type models. // I validate with spatial block "
    "cross-validation, // because a random split overstated the accuracy by five to nine AUC points. //<br/><br/>"
    "The three scores are combined into prospectivity, // with confidence based on how much they agree, // and each target gets a "
    "location, a drill direction, a depth window and a written explanation. // On the synthetic district, // it found nine out of "
    "ten blind deposits in the top ten percent of the area. //<br/><br/>"
    "I want to be clear: // these numbers prove the workflow, not real-world accuracy. // The real test is your Nicaragua data — // "
    "and that is the part I would love to work on."))

# ======================================================= PART 4
s.append(PageBreak())
s.append(P("Part 4 — Live demo", "h1"))
s.append(P("About 5 minutes. Open the app one hour before. Share only the browser tab.", "time"))
s.append(CUE("Before starting: app open on the top of the page, Map tab selected, layer = prospectivity."))
s.append(SAY("Let me share my screen. // This is the prototype, running online. // Can you see the page?"))
s.append(CUE("Wait for “yes”. Point at the four numbers at the top."))
s.append(SAY(
    "At the top are three checks. // The machine-learning model has a spatial cross-validated AUC of 0.94. // The fuzzy-logic model "
    "reaches 0.92 without using any training labels. // And ninety percent of the blind deposits — // ones the system never saw — // "
    "fall in the top ten percent of the area. // It produced fifteen ranked targets."))
s.append(CUE("Map tab → choose layer rtp."))
s.append(SAY(
    "First, the inputs. // This is the reduced-to-pole magnetic map. // The blue lows around the red triangles — the historical "
    "workings — // are where alteration has destroyed magnetite. // I use a residual — RTP minus a smooth regional field — // so a "
    "weakly magnetic rock type is not mistaken for alteration."))
s.append(CUE("Choose layer k_th_ratio."))
s.append(SAY(
    "This is the potassium-to-thorium ratio from radiometrics. // Potassium is added by sericite and adularia alteration, // while "
    "thorium is fairly immobile, // so the ratio removes the rock-type effect // and highlights alteration."))
s.append(CUE("Choose layer as_z."))
s.append(SAY(
    "And this is soil arsenic, as a robust z-score. // Notice the soils only cover some parts of the licence — // mostly around known "
    "workings. // That is sampling bias, // so in the fuzzy model unsampled ground is treated as unknown, not barren, // and the ML "
    "model gets a coverage flag."))
s.append(CUE("Choose rank_ml, then rank_fuzzy, then rank_analogue (about 10 seconds each)."))
s.append(SAY(
    "Now the three approaches, side by side. // This is the machine-learning model — // it learns from historical workings. // This is "
    "fuzzy logic — // geological rules, no training. // And this is the analogue score — // similarity to a low-sulphidation epithermal "
    "deposit model. // They broadly agree, // and where they disagree, the confidence goes down."))
s.append(CUE("Choose prospectivity, then confidence."))
s.append(SAY(
    "This is the combined prospectivity. // Each method is converted to a percentile rank, // and they are averaged with weights based "
    "on how well each one validated. // And this is the confidence map: // mainly agreement between the three methods, // plus the "
    "machine-learning model’s own uncertainty."))
s.append(CUE("Targets tab. In the table, find the highest-ranked target that says greenfield and depth 150–400. Select its number in "
             "“Target card”. Say its number where the script says [number]."))
s.append(SAY(
    "Here are the ranked targets. // Let me open target [number], // because it is the most interesting type. // It is greenfield — // "
    "no historical workings. // It has strong alteration — // high potassium and a magnetic low — // and it is close to a structure, // "
    "but there is no gold in the soil. // So the system classifies it as a possible blind deposit // and recommends testing between "
    "150 and 400 metres. //<br/><br/>"
    "The drill direction comes from the controlling structure: // we drill from the hanging wall, perpendicular to the vein, at about "
    "minus fifty-five degrees, // so the intercept is close to the true width. // The card also lists the evidence, // the matching "
    "deposit model, // similar real deposits, // and red flags — // for example high arsenic, which matters for metallurgy, // or no soil "
    "coverage, which means: sample before you drill."))
s.append(CUE("Validation tab → point at the bar chart."))
s.append(SAY(
    "This chart is the most important lesson for me. // Grey is a normal random train–test split: // AUC around 0.99. // Blue is spatial "
    "block cross-validation, // where whole five-kilometre blocks are held out: // 0.94. // The difference is because neighbouring cells "
    "are almost identical, // so a random split puts near-copies in the test set. // The blue number is the honest one. //<br/><br/>"
    "I also did hide-and-rediscover: // hide one district of workings, // retrain, // and check whether the system still finds it. // "
    "And drill holes are used only as an independent check — // never as a feature."))
s.append(CUE("Library tab."))
s.append(SAY(
    "Finally, the Library. // These are the deposit-type models and some named deposits, // including El Limón and La Libertad in "
    "Nicaragua. // In your system the Library comes from more than ten thousand reports. // I wrote the extraction step for that: // it "
    "takes the geology, deposit-type and resource sections of an NI 43-101 report, // and asks an LLM to fill a strict schema, // with "
    "page numbers for every fact. //<br/><br/>"
    "That is the full workflow. // I am happy to go deeper into any part."))

# ======================================================= PART 5
s.append(PageBreak())
s.append(P("Part 5 — Spoken answers to the 25 most likely questions", "h1"))
s.append(P("Each answer is 20–45 seconds. Answer, then stop. If they want more, they will ask.", "time"))
s += [
    QA("Why did you use synthetic data?",
       "Two reasons. // Your Nicaragua data room is internal, // and I had only two days. // But synthetic data also has an advantage "
       "for testing: // I know the truth. // I placed ten blind deposits that no model ever saw, // so I could check whether the system "
       "really finds hidden targets. // The code reads standard files, // so moving to real data means writing a new configuration file, "
       "// and mostly, cleaning the data room with your geologists."),
    QA("Isn’t that circular? You designed the data and the model.",
       "Partly, yes, // and that is a fair point. // The generator uses the same geological logic as the fuzzy rules, // so the fuzzy "
       "and analogue scores are flattered. // The machine-learning model and the validation code are independent of it. // So the "
       "synthetic test shows that the pipeline is correct and the validation is honest. // It cannot show real-world skill — // only "
       "hide-and-rediscover on real data can do that."),
    QA("Why do random train–test splits fail on maps?",
       "Because of spatial autocorrelation. // Two neighbouring cells are almost the same, // so if one is in training and the other in "
       "testing, // the model is basically tested on data it has already seen. // In my project, random splitting gave 0.99, // spatial "
       "blocks gave 0.94. // In real exploration we always predict into new ground, // so the spatial number is the honest one."),
    QA("How did you choose the block size?",
       "I used five kilometres, // which is larger than the alteration and geochemical halos, // which are hundreds of metres to about "
       "a kilometre. // The proper way is to look at the variogram range of the data // and choose blocks larger than that — // and test "
       "a few sizes to see how sensitive the result is."),
    QA("Which machine-learning models did you use, and which was best?",
       "Logistic regression as a simple baseline, // then Random Forest, ExtraTrees and LightGBM. // ExtraTrees was best, // with a "
       "spatial AUC of 0.939. // With only sixty-five positive cells, // the extra randomness of ExtraTrees reduces variance. // The "
       "logistic baseline got 0.88, // so the tree models add real value."),
    QA("How did you get negative examples?",
       "That is the hardest part. // We know where gold was found, // but we never know for sure that a place is barren. // So I treat it "
       "as a positive–unlabelled problem: // negatives are random cells more than two kilometres from any working, // ten for each positive. "
       "// Some of those may hide deposits, // so I read the output as a ranking, not a true probability."),
    QA("How do you explain a prediction?",
       "With SHAP values. // For every cell they show how much each feature pushed the score up or down. // The strongest drivers were "
       "potassium above the normal value for the rock type, // the tilt derivative, // the magnetic low, // and soil gold. // That makes "
       "geological sense, // which is itself a useful check."),
    QA("Explain your fuzzy-logic model.",
       "Each evidence layer becomes a membership between zero and one // using a logistic curve: // for example, closer to a fault is "
       "better. // Inside each mineral-system component I use fuzzy OR, // so one strong piece of evidence is enough. // Then I combine "
       "pathway, trap, alteration and leakage with the gamma operator, gamma 0.85. // That means all four components matter, // but one "
       "weak component does not completely kill the score."),
    QA("Why gamma 0.85?",
       "Gamma close to one behaves like OR — very lenient. // Close to zero behaves like AND — very strict. // The literature typically "
       "uses 0.8 to 0.95. // I chose 0.85 as a starting point, // and with real data I would tune it on success-rate curves // and show "
       "the sensitivity."),
    QA("What does Weights of Evidence tell you?",
       "It tells me which layers are statistically linked to the known deposits. // Soil gold and arsenic had the strongest contrast, "
       "about 3.7. // Potassium-to-thorium, faults and magnetic lows were about 2.6 to 2.8. // The host rock was weak, 0.27, // because "
       "andesite and tuff cover more than half the area. // Weights of Evidence assumes the layers are independent, // so I use it as a "
       "diagnostic, not as the final model."),
    QA("How do you combine the three approaches?",
       "Each score is converted to a percentile rank, // so they are on the same scale. // Then I take a weighted average, // with weights "
       "based on how well each method validated — // AUC minus 0.5. // Confidence is mainly the agreement between the three, // plus the "
       "machine-learning model’s own uncertainty from twenty bootstrap models."),
    QA("What if the models disagree?",
       "Then the confidence is low, // and that is useful information. // For example, a high ML score with a low fuzzy score might be a "
       "pattern the rules missed, // or it might be an artefact of biased labels. // Those targets should go to a geologist for review // "
       "before any money is spent."),
    QA("How do you decide the drilling direction and depth?",
       "The direction comes from the dominant structure near the target. // We collar on the hanging-wall side and drill perpendicular "
       "to the vein, at about minus fifty-five degrees, // so the intercept is close to the true width. // The depth comes from the deposit "
       "model: // low-sulphidation epithermal ore is usually in the upper few hundred metres. // If there is strong gold in the soil, I "
       "suggest zero to 150 metres; // if there is alteration but no leakage, it may be blind, so 150 to 400 metres. // Real depth needs "
       "drilling and geophysical inversion."),
    QA("Describe a low-sulphidation epithermal deposit.",
       "It forms at shallow depth, usually less than a kilometre, // above a magmatic heat source in a volcanic arc. // The fluids are "
       "near-neutral and dilute, like a geothermal system. // Gold is in quartz veins with adularia and sericite, // often with banded "
       "textures and bladed calcite. // The pathfinders are gold, silver, arsenic, antimony and mercury. // The key process is boiling: // "
       "hydrogen sulphide escapes into the steam, // the gold complex becomes unstable, // and gold precipitates."),
    QA("Why does a magnetic low indicate alteration?",
       "Hot fluids convert magnetite into pyrite or hematite, // which are much less magnetic. // So altered rock around a vein system "
       "shows up as a magnetic low."),
    QA("Is RTP a problem in Nicaragua?",
       "It can be. // Reduction to pole becomes unstable at low magnetic latitudes, // and Central America is fairly close to the "
       "magnetic equator. // So I would compare RTP with the analytic signal and the tilt derivative, // which are less sensitive to "
       "inclination."),
    QA("What is the tilt derivative?",
       "It is the arctangent of the vertical derivative divided by the horizontal gradient. // It ranges from minus ninety to plus ninety "
       "degrees, // so weak and strong sources show up equally, // and the zero contour roughly follows the edges of the source. // "
       "Derivatives amplify noise, // so I upward-continued the field by 200 metres first — // something I also did in my Andaman project."),
    QA("How did you handle below-detection values?",
       "Values like ‘less than two ppb’ were replaced by half the detection limit, // and I kept a flag. // About nineteen percent of the "
       "gold values were censored. // There are more rigorous methods, like regression on order statistics, // which I would use on real data."),
    QA("Why not use the drill holes as a feature?",
       "Because drill holes show where people decided to drill — // they contain existing ideas, not independent evidence. // Using them "
       "would leak the answer into the model. // So I only use them as an independent check: // good holes averaged the 97th percentile "
       "of the map, // poor holes the 58th."),
    QA("How would you build the Library from ten thousand reports?",
       "NI 43-101 reports have a standard structure. // Item 7 is geology and mineralisation, // Item 8 is deposit types, // Item 14 is "
       "resources. // I extract those sections, // send them to an LLM with a strict JSON schema, // require a page number for every fact, "
       "// and allow the answer ‘unknown’. // Then I check about ten percent by hand // to measure accuracy for each field."),
    QA("How do you stop the LLM from inventing facts?",
       "Four things. // A strict schema. // Permission to say ‘unknown’. // Page citations that I can check against the text. // And numeric "
       "cross-checks — // for example, tonnes times grade should match the contained ounces. // Plus human spot checks."),
    QA("What are the main limitations?",
       "The data is synthetic. // The labels are biased towards outcropping deposits that were easy to find. // Soil sampling is biased. "
       "// The model is two-dimensional, // so depth is rule-based. // The Library is small and hand-made, // and I used inverse-distance "
       "interpolation instead of kriging. // I know each of these, // and I know how I would improve them."),
    QA("What would you do in your first month here?",
       "Week one: // understand the data room and talk to the geologists. // Week two: // clean the real files and check every layer in "
       "QGIS. // Week three: // build the features and the fuzzy rules together with the geologists. // Week four: // train the models with "
       "spatial validation, // run hide-and-rediscover on Nicaragua, // and review the first ranked targets with the team."),
    QA("What would you improve first?",
       "Kriging for the geochemistry with a proper variogram; // a magnetic filter that is safe at low latitude; // better "
       "positive–unlabelled learning; // and a real Library built with the LLM extraction."),
    QA("Did you write all this code yourself?",
       "I built it with AI-assisted coding, // which let me go from your slides to a working, tested prototype in two days. // But I "
       "designed the workflow, // checked every result, // and I can explain and defend every step — // which is what matters when the "
       "output decides where money is spent."),
]

# ======================================================= PART 6
s.append(PageBreak())
s.append(P("Part 6 — Difficult moments", "h1"))
s.append(P("When you don’t know the answer", "q"))
s.append(SAY("That is a good question. // I have not worked with that directly yet. // My understanding is … // and the way I would "
             "check it is … // Is that the direction you mean?"))
s.append(P("When you need time to think", "q"))
s.append(SAY("Let me think about that for a moment."))
s.append(CUE("Pause 3–5 seconds. Silence is fine. It looks thoughtful, not weak."))
s.append(P("When you didn’t understand the question", "q"))
s.append(SAY("Sorry, // just to make sure I understand: // do you mean … ?"))
s.append(P("When they point out a mistake or weakness", "q"))
s.append(SAY("You are right, // that is a limitation. // The way I would fix it is …"))
s.append(P("If they ask about your CGPA", "q"))
s.append(SAY("My CGPA does not fully reflect my practical work. // I have focused on applied projects — // gravity and magnetic "
             "processing, inversion, machine learning on well logs and seismic — // and this prototype is an example of what I can "
             "build. // I am confident in the skills this role needs."))
s.append(P("If they ask for a weakness", "q"))
s.append(SAY("I am stronger in geophysics and data than in ore-deposit geology and mineralogy. // To close that gap, // for this "
             "project I studied epithermal deposit models and alteration, // and I would like to learn from your geologists, // "
             "especially on how targets are judged in the field."))

# ======================================================= PART 7
s.append(P("Part 7 — Your questions and closing", "h1"))
s.append(P("Ask two or three. Pick the ones not already answered.", "time"))
s.append(SAY("Yes, I have a few questions. //<br/><br/>"
             "First, // how complete is the Nicaragua data room in practice — // the geophysics, soils and drilling? //<br/><br/>"
             "Second, // how do your geologists rank targets today, // and how would they like to use the confidence and the explanations? //<br/><br/>"
             "And third, // what would success look like for an intern after three months?"))
s.append(P("Closing", "q"))
s.append(SAY("Thank you very much for your time. // I really enjoyed preparing for this — // building the prototype taught me a lot, // "
             "especially about spatial validation. // I would be very excited to apply it to the real Nicaragua data with your team."))

# ======================================================= PART 8
s.append(P("Part 8 — Backup if the demo fails", "h1"))
s.append(SAY("It seems the app is not loading — // it is on a free server that sometimes sleeps. // Let me show you the result figures "
             "instead."))
s.append(CUE("Open outputs/demo/figures/02_models_and_targets.png from the zip, then 04_spatial_vs_random_cv.png. Use the same "
             "words as in Part 4, pointing at the panels: ML, fuzzy, analogue, combined, confidence, targets."))
s.append(SAY("If screen sharing is not possible at all: // I can describe it. // The top row shows the three approaches — machine "
             "learning, fuzzy logic and analogue similarity. // The bottom row shows the combined prospectivity, the confidence, and "
             "the fifteen targets outlined on the map. // The second figure compares a random split, at 0.99, with spatial block "
             "cross-validation, at 0.94."))
s.append(P("Final check, 1 hour before: wake the app · open the two figures in another window · water nearby · notebook with "
           "these three numbers: 0.94 (ML spatial AUC), 0.99 vs 0.94 (random vs spatial), 9 of 10 blind deposits.", "note"))

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="IGETS — Interview Speaking Script", author="Gold Exploration project")
doc.build(s, onFirstPage=on_page, onLaterPages=on_page)
print("ok")
