"""DETAILED interview script (built on the master script + scripts/detailed_content.py): from entering the room to leaving it. Every CV line, every likely cross-question.
python scripts/make_master_script.py docs/IGETS_Master_Interview_Script.pdf"""
import sys

from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
for b in (0, 1):
    for i in (0, 1):
        addMapping("DV", b, i, "DVB" if b else "DV")

NAVY = colors.HexColor("#1B2A4A")
GOLD = colors.HexColor("#C2912E")
LIGHT = colors.HexColor("#F5F2EA")
GRID = colors.HexColor("#CFC8B8")
GREEN = colors.HexColor("#EAF5EC")
BLUE = colors.HexColor("#EBF1FB")
AMBER = colors.HexColor("#FFF3D6")
W = A4[0] - 36 * mm

S = {
    "part": ParagraphStyle("part", fontName="DVB", fontSize=9, leading=11, textColor=GOLD, spaceBefore=0, spaceAfter=2,
                           keepWithNext=1),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=17, leading=22, textColor=NAVY, spaceBefore=2, spaceAfter=6,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=12, leading=16, textColor=NAVY, spaceBefore=10, spaceAfter=3,
                         keepWithNext=1, borderPadding=(0, 0, 2, 0)),
    "h3": ParagraphStyle("h3", fontName="DVB", fontSize=10.5, leading=14, textColor=GOLD, spaceBefore=6, spaceAfter=2,
                         keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.8, leading=14, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName="DV", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#555"),
                            spaceAfter=4),
    "bul": ParagraphStyle("bu", fontName="DV", fontSize=9.8, leading=13.8, leftIndent=12, bulletIndent=2, spaceAfter=1.5),
    "say": ParagraphStyle("say", fontName="DV", fontSize=10.8, leading=16.2, backColor=GREEN,
                          borderPadding=(7, 8, 7, 8), spaceBefore=10, spaceAfter=12),
    "more": ParagraphStyle("more", fontName="DV", fontSize=10.2, leading=15.2, backColor=BLUE,
                           borderPadding=(7, 8, 7, 8), spaceBefore=10, spaceAfter=12),
    "verify": ParagraphStyle("ver", fontName="DV", fontSize=9.3, leading=13.2, backColor=AMBER,
                             borderPadding=(6, 8, 6, 8), spaceBefore=8, spaceAfter=10),
    "lbl": ParagraphStyle("lbl", fontName="DVB", fontSize=7.8, leading=9.5, textColor=colors.HexColor("#3B5BA5"),
                          keepWithNext=1),
    "q": ParagraphStyle("q", fontName="DVB", fontSize=10.2, leading=13.6, textColor=NAVY, spaceBefore=7, spaceAfter=1,
                        keepWithNext=1),
    "cue": ParagraphStyle("cue", fontName="DVB", fontSize=8.8, leading=11.5, textColor=colors.HexColor("#8A5A00"),
                          spaceBefore=3, spaceAfter=3, keepWithNext=1),
    "cell": ParagraphStyle("c", fontName="DV", fontSize=8.6, leading=11.3),
    "head": ParagraphStyle("hd", fontName="DVB", fontSize=8.7, leading=11, textColor=colors.white),
    "toc": ParagraphStyle("toc", fontName="DV", fontSize=10, leading=15),
    "learn": ParagraphStyle("learn", fontName="DV", fontSize=9.7, leading=14, backColor=colors.HexColor("#F1F3F7"),
                            borderPadding=(5, 8, 5, 8), spaceBefore=4, spaceAfter=6),
    "learnlbl": ParagraphStyle("ll", fontName="DVB", fontSize=8.2, leading=10, textColor=colors.HexColor("#44506A"),
                               spaceBefore=8, spaceAfter=4, keepWithNext=1),
    "link": ParagraphStyle("link", fontName="DV", fontSize=9.7, leading=14, backColor=colors.HexColor("#FFF3D1"),
                           borderPadding=(7, 8, 7, 8), spaceBefore=10, spaceAfter=12),
    "linklbl": ParagraphStyle("kl", fontName="DVB", fontSize=8.2, leading=10, textColor=colors.HexColor("#8A6100"),
                              spaceBefore=10, spaceAfter=2, keepWithNext=1),
}


def fmt(t):
    return t.replace("//", "<font color='#C2912E'><b>/</b></font>")


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


_SIMPLE = [("delineated", "mapped"), ("Delineated", "Mapped"), ("hydrothermal fluids", "hot fluids"),
           ("Hydrothermal fluids", "Hot fluids"), ("lithological", "rock-type"), ("lithology", "rock type"),
           ("transparent decision-support framework", "clear, explainable decision tool"),
           ("precipitates", "drops out"), ("orchestrating", "connecting"), ("orchestrated", "connected")]


def simple(t):
    for a, b in _SIMPLE:
        t = t.replace(a, b)
    return t


def SAY(t):
    return P(fmt(simple(t)), "say")


def MORE(t):
    return KeepTogether([P("IF THEY PUSH FURTHER ↓", "lbl"), P(fmt(simple(t)), "more")])


def VER(t):
    return P("<b>⚠ CHECK BEFORE THE INTERVIEW:</b> " + t, "verify")


def CUE(t):
    return P("▶ " + t, "cue")


def bullets(items):
    return [Paragraph(i, S["bul"], bulletText="•") for i in items]


def Q(q, say, more=None, verify=None):
    out = [KeepTogether([P("“" + q + "”", "q"), SAY(say)])]
    if more:
        out.append(MORE(more))
    if verify:
        out.append(VER(verify))
    return out


def table(rows, widths, head=True):
    data = [[Paragraph(c, S["head" if (head and r == 0) else "cell"]) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if head:
        st.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2 if head else 1, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


def LEARN(title, paras):
    out = [P("<font color='#44506A'>■</font> UNDERSTAND IT FIRST — " + title.upper(), "learnlbl")]
    out += [P(simple(x), "learn") for x in paras]
    return out


def LINK(text):
    return [KeepTogether([P("<font color='#C2912E'>■</font> HOW THIS HELPS THE GOLD EXPLORATION PROJECT", "linklbl"), P(text, "link")])]


def _flat(x):
    out = []
    for i in x:
        if isinstance(i, (list, tuple)):
            out += _flat(i)
        else:
            out.append(i)
    return out


import os as _os, sys as _sys, types as _types
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import detailed_content as _dc

SECTIONS, _CUR, _NUM = [], [None], [0]
_H = None


def _header(title, sub):
    _NUM[0] += 1
    SECTIONS.append((_NUM[0], title))
    out = [PageBreak(), P(f"PART {_NUM[0]}", "part"), P(title, "h1")]
    if sub:
        out.append(P(sub, "small"))
    return out


def section(num, title, sub=None):
    PRE, POST, NEW = _H
    out = _flat(POST.get(_CUR[0], [])) if _CUR[0] else []
    for t2, sub2, flows in NEW.get(title, []):
        out += _header(t2, sub2) + _flat(flows)
    out += _header(title, sub) + _flat(PRE.get(title, []))
    _CUR[0] = title
    return out


# ------------------------------------------------------------------ page decorations
def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, A4[1] - 120 * mm, A4[0], 120 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.rect(0, A4[1] - 122 * mm, A4[0], 2 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.setFont("DVB", 11)
    c.drawString(20 * mm, A4[1] - 32 * mm, "SUN VALLEY INVESTMENTS · INTERNSHIP INTERVIEW · 1 DECEMBER 2026")
    c.setFillColor(colors.white); c.setFont("DVB", 30)
    c.drawString(20 * mm, A4[1] - 52 * mm, "The Detailed")
    c.drawString(20 * mm, A4[1] - 66 * mm, "Interview Script")
    c.setFont("DV", 13)
    c.drawString(20 * mm, A4[1] - 80 * mm, "Integrated Gold Exploration Targeting System")
    c.setFont("DV", 11); c.setFillColor(colors.HexColor("#C9D3E6"))
    c.drawString(20 * mm, A4[1] - 92 * mm, "Explanations · cross-questions · gold-project links · by CV and project")
    c.drawString(20 * mm, A4[1] - 100 * mm, "Md Ghulam Yezdani · BS–MS Exploration Geophysics · IIT Kharagpur")
    c.setFillColor(colors.HexColor("#777")); c.setFont("DV", 7.5)
    c.drawString(18 * mm, 10 * mm, "Green = say it · Blue = if they push further · Brown = action")
    c.restoreState()


def later(c, doc):
    c.saveState()
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, A4[1] - 10 * mm, "Detailed Interview Script · Sun Valley · Integrated Gold Exploration Targeting System")
    c.drawString(18 * mm, 10 * mm, "Green = say it · Blue = if they push further · Brown = action")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.restoreState()


_H = _dc.build(_types.SimpleNamespace(P=P, SAY=SAY, MORE=MORE, CUE=CUE, bullets=bullets, Q=Q, table=table,
                                       LEARN=LEARN, LINK=LINK, W=W, mm=mm))
s = []
# ================================================================== COVER PAGE CONTENT (below the band)
s.append(Spacer(1, 112 * mm))
s.append(P("How to use this script", "h2"))
s.append(table([
    ["Box", "Meaning", "What you do"],
    ["<font color='#2E7D32'><b>Green</b></font>", "Your answer", "Say it as written. Slow down at every <font color='#C2912E'><b>/</b></font> and look at the interviewer."],
    ["<font color='#3B5BA5'><b>Blue</b></font>", "Deeper answer", "Use only if they ask “why?”, “how?”, “explain more”."],
    ["<font color='#44506A'><b>■ Grey</b></font>", "Understand it first", "The concept explained simply — read before the questions."],
    ["<font color='#8A6100'><b>■ Gold</b></font>", "Gold-project link", "How this skill helps the gold exploration project — say it when relevant."],
    ["<font color='#8A5A00'><b>▶ Brown</b></font>", "Action / tip", "Do it, don’t read it aloud."],
], [22 * mm, 30 * mm, W - 52 * mm]))
s.append(Spacer(1, 4 * mm))
s.append(P("Three golden rules: <b>(1)</b> be honest — the prototype uses synthetic data, say so; <b>(2)</b> a score is "
           "evidence, never proof of gold; <b>(3)</b> if you don’t know, say so calmly and explain how you would find out.",
           "body"))

# ================================================================== CONTENTS
s.append(PageBreak())
s.append(P("CONTENTS", "part"))
s.append(P("What is inside", "h1"))
TOC_POS = len(s)

# ================================================================== PART 1
s += section(1, "Before the interview")
s.append(P("The night before", "h2"))
s += bullets([
    "Read aloud: your introduction, motivation, ‘the Sun Valley system explained’ and ‘our prototype: the full presentation’ — these are 80% of a first interview. Read the ‘Understand it first’ boxes of your CV projects once.",
    "Print or keep this PDF open on a second screen / tablet.",
    "Charge laptop and phone. Test camera, microphone and internet. Close all other tabs and notifications.",
    "Keep ready: CV (printed if in person), a pen, a notebook, water.",
    "Sleep at a normal time. Tired = slow answers.",
])
s.append(P("One hour before", "h2"))
s += bullets([
    "Open your app <b>gold-exploration.streamlit.app</b> and wait until it loads (free apps sleep).",
    "Open the two backup figures (02_models_and_targets.png, 04_spatial_vs_random_cv.png) in another window.",
    "Online: plain background, light on your face (window in front of you, not behind), camera at eye level.",
    "Dress: a clean formal shirt (and blazer if you have one). Same for online — it changes how you sit and speak.",
    "Read the one-page memory card (last part) once. Then stop reading and relax for 10 minutes.",
])
s.append(P("Five minutes before", "h2"))
s += bullets([
    "Online: join 3–5 minutes early. In person: arrive 15 minutes early, phone on silent.",
    "Take three slow breaths. Smile before you join — it changes your voice.",
])

# ================================================================== PART 2
s += section(2, "Entering the room")
s.append(P("If the interview is in person", "h2"))
s.append(CUE("Knock lightly, open the door slightly."))
s.append(SAY("May I come in?"))
s.append(CUE("Walk in calmly. Close the door softly. Stand near the chair. Do not sit until they offer."))
s.append(SAY("Good morning, sir. // Good morning, ma’am."))
s.append(CUE("If they offer a handshake: firm, short, eye contact. If they say “please sit”:"))
s.append(SAY("Thank you."))
s.append(CUE("Sit straight, back against the chair, hands on the table or lap. Keep your CV/folder on your lap or table, "
             "not in your hands. Keep eye contact with whoever is speaking; when you answer, look at all panel members."))
s.append(P("If the interview is online", "h2"))
s.append(CUE("When you are admitted, wait one second for the video to connect, then:"))
s.append(SAY("Good morning. // Can you hear me clearly?"))
s.append(CUE("If there is a problem:"))
s.append(SAY("I think there is a small delay on my side. // Could you please repeat the question?"))
s.append(CUE("If your internet drops: rejoin immediately, then say:"))
s.append(SAY("I am very sorry — my connection dropped for a moment. // I am back now. // Could you please repeat the last question?"))
s.append(P("Body language — the whole interview", "h2"))
s += bullets([
    "Look at the camera (online) when you speak, not at your own video.",
    "Nod slightly while they speak. Never interrupt. Wait one second after they finish, then answer.",
    "Speak slower than normal. Pauses sound confident; fast speech sounds nervous.",
    "Hands visible and calm. No touching face or hair. No pen-clicking.",
])

# ================================================================== PART 3
s += section(3, "Opening and small talk")
s += Q("How are you?",
       "I am doing well, thank you. // A little excited, because I have been preparing for this project for the last few days. // How are you?")
s += Q("Did you find the place easily? / Is your connection okay?",
       "Yes, thank you, // everything is fine.")
s += Q("Shall we begin?", "Yes, please.")
s += Q("How has your day been?", "Good, thank you. // I spent the morning revising my project, so I am ready.")

# ================================================================== PART 4
s += section(4, "Introduce yourself", "Use the 1-minute version unless they say “take your time”.")
s.append(P("1-minute version (default)", "h2"))
s.append(SAY(
    "Thank you. // My name is Ghulam Yezdani. // I am in the fourth year of the five-year BS–MS dual degree in Exploration "
    "Geophysics at IIT Kharagpur. //<br/><br/>"
    "I like working where earth science meets data science. // In the field, I have done seismic surveys, // electrical surveys — "
    "resistivity, vertical electrical sounding and self-potential — // radiometric surveys, // and geological mapping in Odisha. //<br/><br/>"
    "In my projects, I processed gravity and magnetic data — // for example, I made RTP magnetic maps, // estimated how deep rock layers "
    "are, // and built a gravity model of the Andaman–Nicobar subduction zone in MATLAB. // I have also built machine-learning models that "
    "predict rock types from well logs, // and a deep-learning model that recognises patterns in seismic data. //<br/><br/>"
    "Your gold targeting project combines exactly these two sides, // so to prepare, I built a working prototype of it, // and I "
    "would be happy to show it."))
s.append(P("2-minute version (if they say “take your time” or “tell us in detail”)", "h2"))
s.append(SAY(
    "My name is Ghulam Yezdani, // and I am a fourth-year student of the five-year BS–MS dual degree in Exploration "
    "Geophysics at IIT Kharagpur. // I did my schooling at STS School, AMU Aligarh, // and my higher secondary at HKBK PU "
    "College in Karnataka. //<br/><br/>"
    "I chose geophysics because I like using physics and data to understand what is under the ground. // Over time I became "
    "very interested in combining that with machine learning. //<br/><br/>"
    "<b>Field experience:</b> // in November–December 2025 I did geophysical field training in West Bengal — // seismic "
    "refraction and MASW, // processed with Rayfract and SoilSpy; // radiometric profiling with a GM counter; // self-potential "
    "with copper–copper sulphate electrodes; // and resistivity profiling and vertical electrical sounding with an ABEM "
    "Terrameter. // Before that, in Odisha, I did geological mapping — // folds, faults, dykes, contacts, strike and dip. //<br/><br/>"
    "<b>Geophysics projects:</b> // for the Andaman–Nicobar subduction zone I used WGM2012 gravity and GEBCO bathymetry, // "
    "estimated basement and Moho depths with spectral analysis, // mapped faults with horizontal gradient and tilt angle, // and "
    "wrote a 2D weighted compact gravity inversion in MATLAB. // In another project I processed gravity and magnetic data — "
    "Bouguer anomalies, IGRF correction and RTP. //<br/><br/>"
    "<b>Data science:</b> // I classified lithofacies from well logs with machine learning, // classified seismic facies with "
    "CNNs on the F3 dataset, // and in the Smart India Hackathon I built the backend of an AI crop-advisory platform. // I was "
    "also awarded the Reliance Foundation Scholarship. //<br/><br/>"
    "For this interview, I built a working prototype of your gold targeting workflow on a synthetic district. // I would be happy "
    "to walk you through it."))

# ================================================================== PART 5
s += section(5, "Motivation questions")
s += Q("Why did you choose Exploration Geophysics?",
       "Because it combines physics, geology, mathematics and computing. // We use indirect measurements — gravity, magnetics, "
       "seismic — // to understand what we cannot see underground. // I like that mix of science and problem-solving, // and that "
       "it has real use in finding resources.")
s += Q("Why combine geophysics with machine learning?",
       "Exploration produces many different datasets, // and a person can only compare a few maps at a time. // Machine learning "
       "can find patterns across all of them together. // But geology is needed to check that the patterns make sense. // So the "
       "combination is more powerful than either one alone.")
s += Q("What do you know about Sun Valley Investments?",
       "Sun Valley is a global mining investment firm, // with offices across the Americas, Europe and Asia. // You finance the "
       "whole precious and critical metals supply chain — // exploration, mine construction, production, processing and "
       "refining. // Your team combines investment skills with hands-on experience in senior and junior mining companies. // And "
       "this project shows you use data science to make exploration decisions more transparent.")
s += Q("Why do you want to join Sun Valley / this internship?",
       "Three reasons. // First, the problem matters: most exploration money goes into holes that miss, // and a transparent ranking "
       "system improves where that money goes. // Second, I like your approach — not a black box, // but geology, known deposits and "
       "machine learning together, with confidence and explanations. // Third, as an investor across the whole chain, // you would "
       "teach me how technical results become real decisions.")
s += Q("Why Sun Valley rather than a normal geophysics internship?",
       "A normal internship might focus on acquiring or processing one dataset. // This project combines geology, geophysics, "
       "geochemistry and machine learning // to produce actual exploration decisions. // I want to work exactly at that intersection.")
s += Q("Why are you interested in gold exploration?",
       "Gold exploration needs many geological processes to come together — // faults, hot fluids, alteration, geochemistry. // And "
       "the geophysics is challenging, because we interpret indirect signals. // Combining all of that with machine learning makes it "
       "really interesting for me.")
s += Q("What do you expect to learn here?",
       "How real exploration data is checked, cleaned and combined; // how geologists judge targets; // and how a prospectivity model "
       "is validated so that people can trust it.")

# ================================================================== PART 6
s += section(6, "CV — Education")
s += Q("Your CGPA is 6.81. Why is it not higher?",
       "My CGPA does not fully show my practical abilities. // I have spent a lot of time on applied work — // field training, "
       "geophysical processing, inversion and machine-learning projects — // and this prototype is an example of what I can build. "
       "// I am working to improve my grades, // but I am confident in the skills this role needs.")
s += Q("Which subjects were your favourite / strongest?",
       "Gravity and magnetic methods, // geophysical inversion, // signal processing, // and machine learning. // They connect "
       "directly — for example, the Fourier transform is used both in signal processing and in potential-field filtering.")
s += Q("You studied in Aligarh and then in Karnataka. Why?",
       "I did my secondary schooling at STS School, AMU, in Aligarh, // and then moved to Karnataka for higher secondary at HKBK PU "
       "College. // It taught me to adapt to new places and people.")
s += Q("Your CV says “self-declared, CDC could not verify”. What does that mean?",
       "That is a standard note on our institute’s CV format. // It means the content is written by the student; // I can provide "
       "certificates or project reports for anything on it.")

# ================================================================== PART 7
s += section(7, "CV — Training: geophysical field training",
             "CV: Geophysical Field Training, West Bengal, Nov–Dec 2025 (Prof. P. S. Gupta, Prof. Dip Singh, Prof. S. P. Sharma).")
s += Q('Tell us about your geophysical field training.', 'In November and December 2025, our class did geophysical field training in West Bengal, // guided by Professor P. S. Gupta, Professor Dip Singh and Professor S. P. Sharma. // We worked in two parts — a seismic part, and a radiometric and electrical part. //<br/><br/><b>The seismic part.</b> // We did 2D seismic refraction and MASW surveys. // First we generated the seismic waves ourselves at the surface. // Then we laid out a line of geophones, the small sensors that record ground movement, // and recorded the waves along several lines, one after another. // Then we picked the time when the first wave arrived at each geophone, // and we used Rayfract software to turn those times into a picture of how fast waves travel under the ground. // Fast means hard rock, slow means soft soil. // For MASW we used SoilSpy. // MASW uses the waves that travel along the surface, // and gives the shear-wave speed with depth — which tells us how stiff the ground is. //<br/><br/><b>The radiometric part.</b> // We walked along a line with a GM counter, // which counts natural radiation from the rocks and soil. // At each point we counted for the same time and wrote down the number. // Changes along the line showed changes in soil and rock. //<br/><br/><b>The electrical part.</b> // We did self-potential surveys — measuring the natural voltage in the ground — // with special copper and copper-sulphate electrodes that do not create their own voltage. // We also did resistivity profiling and vertical electrical sounding with an ABEM Terrameter. // Here we push electric current into the ground and measure the voltage, // which tells us how easily current flows — wet clay lets it flow, hard dry rock does not. // In profiling we moved along a line to see changes from place to place; // in sounding we spread the electrodes wider and wider at one point to see changes with depth. //<br/><br/><b>What we got and what I learned.</b> // We processed all the data, made profiles and models, // and found anomalies and changes of rock type under the ground. // The biggest lesson for me was that good data starts in the field — // good contact of sensors, careful notes of positions, repeating doubtful readings. // A model is only as good as its data, // and that is exactly what the cleaning step of your gold system is about.', 'Of all the methods, the radiometric work is closest to your project, // because your gold system uses potassium and thorium data to find altered rock.')
s.append(P("Seismic refraction", "h3"))
s += Q('What is seismic refraction?', 'We make a seismic wave at the surface // and record when it arrives at a line of geophones. // When the wave reaches a faster rock layer below, it travels along the top of that layer and comes back up. // From the arrival times we work out how fast each layer is and how deep it is.', 'On a graph of time against distance, each straight line belongs to one layer. // It only works when the layers get faster with depth.')
s += Q('What does Rayfract do?', 'Rayfract turns the first-arrival times into a 2D picture of wave speed under the ground, // improving the picture step by step until it matches the recorded times.')
s += Q("What did you personally do in the seismic survey?",
       "I helped lay out the geophones and cables, // took part in generating the source and recording shots, // and then picked "
       "first arrivals and built the velocity model in the software.")
s.append(P("MASW", "h3"))
s += Q('What is MASW?', 'MASW means Multichannel Analysis of Surface Waves. // Waves that travel along the surface go deeper when their frequency is lower, // and their speed changes with depth. // We record them with many geophones, // and from that we calculate the shear-wave speed at each depth, // which tells us how stiff the ground is.')
s += Q('Difference between refraction and MASW?', 'Refraction uses the first waves that arrive and mainly gives layer speeds and depths. // MASW uses surface waves and gives shear-wave speed with depth, // and it still works when a soft layer lies under a hard one.')
s += Q('What is SoilSpy?', 'It is what we used for the MASW part — recording the surface waves and getting the shear-wave speed profile.')
s.append(P("Radiometric survey", "h3"))
s += Q('How did you do radiometric profiling?', 'We walked along a line with a GM counter, // stopping at regular points, // and counted the natural radiation for the same time at each point. // Then we plotted the counts along the line to see changes in soil and rock.')
s += Q('What is the limitation of a GM counter?', 'It only counts total radiation. // It cannot tell potassium, uranium and thorium apart. // For that we need a gamma-ray spectrometer — and your potassium and thorium data come from that kind of survey.')
s += Q("How is your radiometric experience relevant to us?",
       "Your project has a radiometric K and Th layer. // I understand how natural radiation is measured and how noisy it can be. // "
       "And I know why K/Th is useful: // alteration adds potassium while thorium stays almost the same, // so the ratio highlights "
       "alteration. // But high K/Th is not unique to gold.")
s.append(P("Self-potential (SP)", "h3"))
s += Q('What is the self-potential method?', 'We measure the natural voltage in the ground between two electrodes — // we do not send any current. // These voltages come from water moving through the ground, and from some minerals, like sulphides, that act like a small battery.')
s += Q('Why copper–copper sulphate electrodes?', 'A plain metal stake creates its own small voltage where it touches the soil, which would spoil the reading. // Copper in copper-sulphate solution gives a steady contact, so we measure only the ground’s voltage.')
s += Q('What does an SP anomaly over a sulphide body look like?', 'Usually a negative anomaly over the top of the body, // because the body works like a natural battery. // But water flow can also cause SP anomalies, so they are not proof of minerals.')
s.append(P("Resistivity and VES", "h3"))
s += Q('What is electrical resistivity?', 'How strongly a material blocks electric current. // Wet clay and salty water let current flow easily; // dry, hard rock and quartz veins block it.')
s += Q('How does a resistivity survey work?', 'Two electrodes push current into the ground, // two other electrodes measure the voltage, // and from current, voltage and the distance between electrodes we calculate the resistivity.')
s += Q('What is VES and how is it different from profiling?', 'VES means vertical electrical sounding. // We keep the centre fixed and move the electrodes further apart step by step, // so the current goes deeper — // that tells us how resistivity changes with depth at one spot. // In profiling we keep the spacing fixed and move along a line, // which shows changes from place to place.')
s += Q('What is an ABEM Terrameter?', 'It is the instrument we used for resistivity. // It sends current into the ground, measures the voltage, // and gives the resistance, which we turn into resistivity.')
s += Q('Which field method was hardest and why?', 'Seismic refraction, // because picking the exact first-arrival time in a noisy record is tricky, // and a small mistake changes the depth. // It taught me to check data quality before interpreting.')
# ================================================================== PART 8
s += section(8, "CV — Training: geological field training",
             "CV: Geological Field Training, Odisha, Dec 2024 — dykes, folds, faults, contacts, strike & dip, beach profiling at "
             "Bangriposi and Dagara Beach, coastal and fluvial processes.")
s += Q('Tell us about your geological field training.', 'In December 2024 we did geological field training in Odisha. // The aim was to learn how to read rocks and structures directly in the field. //<br/><br/><b>Structures.</b> // We looked at dykes — sheets of old magma that cut through other rocks; // folds — rock layers that were bent; // faults — breaks where the rock has moved; // and contacts — the boundary lines between two different rocks. // For each one I measured strike and dip with a clinocompass. // Strike is the direction of the rock surface, and dip is how steeply it slopes. // We used topographic maps to find our position and mark each measurement. //<br/><br/><b>Beach and land survey.</b> // At Bangriposi and Dagara Beach we did beach profiling and geological surveys — // measuring the shape of the beach from the land to the water, // and describing the rocks and sediments. //<br/><br/><b>Reading the history of the area.</b> // From erosion features, old river channels called paleochannels, and the order of sediment layers, // we worked out how the coast and the rivers changed over time — // in other words, how the area evolved. //<br/><br/><b>Why it matters for gold.</b> // Gold-bearing fluids travel through faults and broken rock. // In this training I learned to recognise and measure exactly those structures, // and in my gold prototype, faults become features like distance to the nearest fault, // and fault direction decides which way to drill.', 'We did not study gold veins there — the training was about structures, rock types and coastal processes. // But the skill of finding and measuring structures is the same skill used to map veins.')
s += Q("What are strike and dip?",
       "Strike is the direction of a horizontal line on a tilted plane. // Dip is the steepest angle of the plane from horizontal, "
       "// with its direction. // For example, “strike 040, dip 60 towards south-east”.",
       "Dip direction is 90 degrees from strike. // With the right-hand rule, // when you face the strike direction, the plane dips to "
       "your right. // In my prototype I use exactly this to set the drill direction.")
s += Q("How do you use a clinocompass?",
       "For strike, I place the compass edge horizontally on the plane, using the level bubble, and read the bearing. // For dip, I "
       "turn it vertical, perpendicular to strike, and read the angle on the clinometer.")
s += Q("What is the difference between a fault and a joint?",
       "Both are fractures. // A fault has movement along it; // a joint has little or no movement.")
s += Q("Normal, reverse and strike-slip faults?",
       "Normal: hanging wall moves down — extension. // Reverse: hanging wall moves up — compression. // Strike-slip: blocks move "
       "sideways.")
s += Q("What is a dyke?",
       "A sheet-like igneous intrusion that cuts across the layers of the host rock. // It forms when magma fills a fracture. // "
       "Its direction tells us about the stress field at that time.")
s += Q("Anticline vs syncline?",
       "An anticline arches upward, with older rocks in the core. // A syncline folds downward, with younger rocks in the core.")
s += Q("What is beach profiling?",
       "Measuring the shape of the beach along a line from the land to the water — // height against distance — // to see how the beach "
       "changes with erosion and deposition.")
s += Q("What is a paleochannel?",
       "An old river channel that has been abandoned and filled with sediment. // It can be seen from landforms or sediment types, "
       "// and it can matter for groundwater or placer deposits.")
s += Q("How is your structural geology relevant to us?",
       "Your project has a structures-and-veins layer. // Faults and fractures are the pathways for gold-bearing fluids. // I know "
       "how structures are measured in the field, // and how to turn them into map features — // like distance to fault, fault "
       "density, and vein orientation for drill direction.")
s += Q("Did you see any mineralisation or gold-bearing veins?",
       "No, our training focused on structures, lithology and coastal processes, // not on mineralised veins. // But the skills — "
       "recognising and measuring structures — are the same ones used to map veins.")

# ================================================================== PART 9
s += section(9, "CV — Project 1: ML lithofacies classification (Jun–Jul 2026)",
             "CV: SEG 2016 dataset, 4,149 well-log samples, 9 wells; preprocessing, feature engineering, normalisation, EDA; 4 ML "
             "models; accuracy, macro F1, confusion matrix; hyperparameter tuning; feature importance.")
s += Q('Explain your lithofacies project.', 'This project was in June and July 2026. //<br/><br/><b>The problem.</b> // When a well is drilled, geologists want to know which rock type — called the lithofacies — is at each depth. // Labelling every metre by hand is slow. // So the goal was to teach a computer to predict the rock type from well logs. // Well logs are measurements taken down the hole — like natural radioactivity, electrical resistance and porosity. //<br/><br/><b>The data.</b> // I used the public SEG 2016 machine-learning dataset: // 4,149 samples from 9 wells, each sample with several log values and a known rock type. //<br/><br/><b>What I did, step by step.</b> // First I explored the data — looked at the ranges, missing values, and how many samples each rock type had. // Then I cleaned it and engineered features — made new useful columns from the logs. // I normalised the logs, so that logs with big numbers did not dominate the ones with small numbers. // Then I trained four different machine-learning models and compared them. //<br/><br/><b>How I judged them.</b> // I used accuracy — the share of correct answers; // macro F1 — which gives every rock type equal importance, so rare rock types are not ignored; // and the confusion matrix — a table that shows which rock types get mixed up. // Then I tuned the settings of the models to get the best performance, // and looked at feature importance — which logs helped the model most. //<br/><br/><b>What I learned.</b> // Most mistakes were between rock types that look similar on logs, which makes geological sense, // and I learned to always test a model on data it has never seen. // The same steps — clean, build features, compare models, test honestly, explain — // are exactly what I used in the machine-learning part of my gold prototype.', 'If I did it again I would test by holding out whole wells, // because samples from the same well are very similar — // the same idea as testing on whole areas in the gold project.')
s += Q('What is in the SEG 2016 dataset?', 'Well logs from gas fields in Kansas, USA. // The logs include natural radioactivity, electrical resistance, porosity and a mineral-type log called the photoelectric factor, // plus information on whether the rock is marine or non-marine. // Each sample is labelled with one of nine rock types — from sandstones and siltstones to limestones and dolomite.')
s += Q('Why macro F1 instead of accuracy?', 'Some rock types are rare. // A model can get high accuracy by being good only at the common ones. // Macro F1 gives every rock type the same importance, // so the rare ones are not ignored.')
s += Q('What does the confusion matrix show?', 'A table of which rock types the model mixes up. // Most mistakes were between rock types that look alike on logs — // which makes geological sense.')
s += Q("How did you split training and testing?",
       "Samples from the same well are very similar, // so the strict way to test is to hold out whole wells — // a model must "
       "work on a new well. // That is exactly the same idea as spatial cross-validation in your gold project.")
s += Q("How did you handle missing values?",
       "In this dataset, some wells do not have the photoelectric log. // The sensible options are to leave those rows out of training, "
       "// or to predict PE from the other logs. // I would never fill with zero, because zero is a real value.")
s += Q("Which features were most important?",
       "In this dataset, the photoelectric effect, the marine/non-marine indicator and gamma ray carry the most information, // which "
       "makes geological sense, because they separate carbonates from clastic rocks and shaly from clean rocks.")
s += Q("How does this relate to Sun Valley?",
       "Same structure of problem: // labelled examples, geophysical features, class imbalance, // and the need to validate on data the "
       "model has not seen. // Wells there are like spatial blocks here.")

# ================================================================== PART 10
s += section(10, "CV — Project 2: F3 Netherlands seismic facies (Jul 2026)",
             "CV: F3 dataset; normalisation, patch extraction, augmentation; CNN models; metrics; tuning; visualisation.")
s += Q('Explain your seismic facies project.', 'This was a deep-learning project in July 2026. //<br/><br/><b>The problem.</b> // Seismic data is like an ultrasound picture of the ground. // Different rock packages show different patterns in that picture — smooth parallel lines, messy chaotic areas, and so on. // These patterns are called seismic facies. // Marking them by hand on a big 3D survey takes a long time, // so the goal was to let a computer do it. //<br/><br/><b>The data.</b> // I used the public F3 dataset from the Netherlands North Sea, // which has labelled rock units. //<br/><br/><b>What I did, step by step.</b> // First I normalised the seismic amplitudes, so that the strength of the signal was on a similar scale everywhere. // Then I cut the big seismic sections into small square pieces, called patches — // each patch is one training example. // I used data augmentation — flipping and slightly shifting patches — // to create more varied examples and help the model learn better. // Then I built and compared CNN models — // a CNN is a type of neural network that is very good at recognising patterns in images. //<br/><br/><b>How I judged them.</b> // I measured the models with standard evaluation scores, // tuned their settings, // and showed the predicted facies on the seismic sections, // so I could check them by eye against the geology. //<br/><br/><b>What I learned.</b> // Neighbouring seismic lines look almost the same, // so the test data must come from a separate area, otherwise the score looks too good. // That lesson is exactly why I use spatial testing in my gold prototype.', 'The main risk is that training and test patches come from neighbouring lines — // then the model has basically seen the answer. // Keeping the test area separate solves it.')
s += Q('What are the facies in F3?', 'The public labels have six rock units: // the Upper, Middle and Lower North Sea groups, // Rijnland and Chalk, // Scruff, // and Zechstein.')
s += Q('Why patches?', 'A whole seismic section is too big for the network, and we have only a few labelled volumes. // Cutting it into small patches gives many training examples.')
s += Q('What is the main risk in splitting F3 data?', 'Neighbouring seismic lines look almost the same. // If training and test patches come from neighbouring lines, the score looks too good. // The test area must be separate — the same idea as spatial testing in the gold project.')
s += Q('What is a CNN, simply?', 'A neural network that slides small filters over an image to find edges and textures, // and combines them in deeper layers to recognise bigger patterns — here, seismic patterns.')
s += Q("Which metrics did you use?",
       "Standard segmentation metrics — // pixel accuracy, class accuracy and mean intersection-over-union, // because some facies are "
       "thin and rare, so overall accuracy alone is not enough.")

# ================================================================== PART 11
s += section(11, "CV — Project 3: Andaman–Nicobar subduction zone (MATLAB)",
             "CV: WGM2012 gravity + GEBCO bathymetry, UTM mapping; basement ≈ 2.5 km, Moho ≈ 25 km by spectral analysis, upward "
             "continuation, power spectrum; HGM, Tilt Angle, Shape Index; 2D weighted compact gravity inversion; slab geometry.")
s += Q('Explain your Andaman–Nicobar project.', 'This was a MATLAB course project from February to April 2026. //<br/><br/><b>The question.</b> // The Andaman–Nicobar region is a subduction zone — // the Indian plate is sliding under the Burma–Sunda plate. // I wanted to see the structure under the sea floor: // how deep the hard basement rock is, how deep the crust ends, and how the sinking plate is shaped. //<br/><br/><b>The data.</b> // I used WGM2012, a world gravity map, // and GEBCO, a world map of sea-floor depth. // Gravity changes slightly with the weight of the rocks below — // heavy rock gives a little more gravity, light rock a little less. // I converted the maps to UTM coordinates, so all distances are in metres. //<br/><br/><b>Step 1 — depths.</b> // I used spectral analysis, also called the power spectrum. // It splits the gravity map into long and short waves. // Deep rocks only make long, smooth waves; shallow rocks also make short ones. // From the slope of these parts I estimated the basement at about 2.5 kilometres // and the Moho — the bottom of the crust — at about 25 kilometres. //<br/><br/><b>Step 2 — separating deep and shallow.</b> // I used upward continuation. // It shows the gravity as if measured from higher up, // so small shallow features fade and the big deep pattern remains. //<br/><br/><b>Step 3 — finding faults.</b> // I used three edge tools: // the horizontal gradient, which is highest where gravity changes fastest; // the tilt angle, which shows both strong and weak edges equally; // and the shape index, which tells whether a shape is like a basin, a valley, a ridge or a dome. // Together they mapped the main faults and structural breaks. //<br/><br/><b>Step 4 — the picture underground.</b> // I wrote a 2D weighted compact gravity inversion in MATLAB. // Inversion works backwards — from the gravity we measured to the rocks that could cause it. // Many answers can fit the same data, // so I added two rules: depth weighting, so the program does not put all the heavy rock near the surface, // and compactness, so it prefers solid, clear bodies. // The result showed how the density changes underground and the shape of the sinking slab. //<br/><br/><b>Why it matters for gold.</b> // It is not a gold project, // but I used the same tools — upward continuation and tilt — on the magnetic map of my gold prototype, // and the edge tools help map faults, which are the pathways for gold.', 'The main limit is that gravity alone cannot give one unique answer, // and the depths from the spectrum are averages for the whole area. // So I checked that the results made geological sense.')
s += Q('What is the tectonic setting there?', 'The Indian plate is sliding down under the Burma–Sunda plate. // So from west to east we have a deep trench in the sea, // a pile of scraped-off sediments, // a line of volcanic islands like Barren Island, // and a basin behind them — the Andaman Sea. // It is very active — the big 2004 Sumatra–Andaman earthquake happened there.')
s += Q('What is WGM2012?', 'WGM2012 is the World Gravity Map, made in 2012 by the International Gravimetric Bureau. // It is a free gravity map of the whole Earth, // with grid points about every 2 arc-minutes — a few kilometres apart.')
s += Q('Why GEBCO bathymetry?', 'GEBCO is a free world map of sea-floor depth. // At sea, the deep water itself changes the gravity, // so knowing the sea-floor shape helps me read the gravity correctly and see features like the trench.')
s += Q('Why convert to UTM?', 'Latitude and longitude are angles, not distances. // My filters and depth estimates need distances in metres, // so I converted the maps to UTM, which uses metres.')
s += Q('How does spectral depth estimation work?', 'I break the gravity map into waves of different lengths, using a Fourier transform. // Then I plot how strong each wave length is. // Deep rocks only create long, smooth waves; shallow rocks also create short ones. // On the plot this gives straight parts, // and the steeper the part, the deeper the rock layer that made it.', 'The answer is an average depth for the whole area, // and it depends on choosing the straight parts carefully.')
s += Q('What is upward continuation?', 'It calculates what the gravity would look like if we measured it from higher up. // From higher up, small shallow features fade away and only the big deep pattern remains. // Subtracting it from the original leaves the shallow, local features.')
s += Q('What is HGM?', 'Horizontal gradient magnitude — how fast the gravity changes from place to place. // It is highest over sharp boundaries, like faults or the edge between two rocks.')
s += Q('What is the tilt angle?', 'An angle made from how the field changes up-down and side-to-side. // It goes from minus 90 to plus 90 degrees. // Its big advantage is that weak and strong features look equally clear, // and its zero line roughly follows the edges of rock bodies.')
s += Q('What is the shape index?', 'It describes the local shape of the gravity surface, from minus 1 to plus 1. // Negative means bowl or valley shapes, positive means ridge or dome shapes. // It helps to classify structures.')
s += Q('What is gravity inversion and what is the problem with it?', 'Normally we go from rocks to gravity — that is forward modelling. // Inversion goes backwards: from the gravity we measured, to the rocks that could cause it. // The problem is that many different rock models can give the same gravity, // so we must add sensible rules to choose one.')
s += Q('What is weighted compact inversion?', 'I divided the ground under my profile into many small boxes and let the program find the density of each box. // Two rules guide it. // Depth weighting stops it from putting all the heavy rock right under the surface. // Compactness makes it prefer solid, clear bodies instead of a blurry spread. // With these rules I could see the shape of the dense, sinking plate.', 'I kept improving the model step by step until the calculated gravity matched the measured gravity well enough, // and I checked that the result made geological sense.')
s += Q('What did you find?', 'The basement is about 2.5 kilometres deep, // and the Moho, the bottom of the crust, about 25 kilometres. // The edge tools mapped the main faults and structural breaks, // and the inversion showed how density changes underground and the shape of the sinking slab.')
s += Q('What are the limitations of your project?', 'Gravity alone cannot give one unique answer, // the depths from the spectrum are averages, // and I had no seismic or well data to check against.')
s += Q('How is this relevant to gold exploration?', 'It is not a gold project. // But the tools are the same: // cleaning up potential-field maps, finding edges to map faults, and estimating depth. // In my gold prototype I used upward continuation and tilt on the magnetic map, // and faults are the pathways for gold.')
# ================================================================== PART 12
s += section(12, "CV — Project 4: Subsurface Mapping Using Gravity and Magnetic Anomalies",
             "CV: free-air and Bouguer anomalies; 3rd-order polynomial regional–residual; IGRF correction; Hilbert transform; RTP maps.")
s += Q('Explain this project.', 'This was a course project from January to April 2026 — Subsurface Mapping Using Gravity and Magnetic Anomalies. //<br/><br/><b>The gravity part.</b> // I processed gravity data from Payakaraopeta in Andhra Pradesh. // Raw gravity readings depend on many things besides the rocks — // the instrument slowly changes over time, gravity changes with latitude and height, and nearby hills pull too. // So I corrected step by step. // The free-air anomaly corrects for the height of each station. // The Bouguer anomaly also removes the pull of the rock layer between the station and sea level, // so what is left shows differences in rock density. //<br/><br/><b>Regional and residual.</b> // The gravity map mixes deep, wide features and shallow, local ones. // I fitted a smooth third-order polynomial surface to stand for the deep, regional part, // and subtracted it. // What remains — the residual — shows the local features I wanted to interpret. //<br/><br/><b>The magnetic part.</b> // In the same project I processed magnetic data. // First I removed the Earth’s main magnetic field using the IGRF model, // so only the effect of the local rocks was left. // Then I used the Hilbert transform, // which helps find the edges of magnetic bodies. // Finally I made RTP maps — reduced to the pole — // which move each magnetic anomaly so it sits right above the rock that causes it. // Then I used these maps to interpret the structures underground. //<br/><br/><b>Why it matters for gold.</b> // Your project uses an RTP magnetic map as one of its six layers. // I have done exactly this processing myself, // and in my gold prototype I used the same idea — removing the smooth regional part to find local magnetic lows, // which appear where hot fluids destroyed the magnetic mineral magnetite around gold deposits.', 'RTP is harder near the magnetic equator, // so for Nicaragua I would also check the analytic signal, // which comes from the same Hilbert-transform idea I used here.')
s += Q('What are the gravity corrections?', 'First, drift — the instrument slowly changes, so we repeat readings at a base point. // Latitude — gravity is a bit stronger near the poles. // Free-air — gravity gets weaker as you go higher. // Bouguer — removes the pull of the rock between the station and sea level. // And terrain — nearby hills and valleys also pull.')
s += Q('Free-air vs Bouguer anomaly?', 'Free-air corrects only for height. // Bouguer also removes the pull of the rock under the station, // so on land it shows the differences in rock density more clearly.')
s += Q('Why a 3rd-order polynomial for the regional?', 'I needed a smooth surface for the deep, wide part of the gravity. // A flat tilted plane is too simple; // a third-order surface can bend a little; // but a higher order would start copying the local features I wanted to keep.')
s += Q('What is IGRF correction?', 'IGRF is a model of the Earth’s own main magnetic field. // I subtract it from the measured field, // so what remains is the small part caused by the local rocks.')
s += Q('IGRF vs diurnal correction?', 'The diurnal correction removes the small changes of the magnetic field during the day, using a base station. // IGRF removes the large, steady main field of the Earth.')
s += Q('Why did you use the Hilbert transform?', 'Along a profile, the Hilbert transform connects how the field changes sideways with how it changes up and down. // Using both, we get the analytic signal, // which peaks right over the edges of magnetic bodies.')
s += Q('What is RTP and why use it?', 'Except at the poles, the Earth’s magnetic field is tilted, // so a magnetic rock gives an uneven anomaly — a high on one side and a low on the other — shifted away from the rock. // RTP, reduction to the pole, recalculates the map as if we were at the magnetic pole, // so each anomaly sits right above the rock that causes it.', 'RTP assumes the rock is magnetised by today’s field. // Near the magnetic equator, like in Central America, it becomes less stable, // so the analytic signal or tilt are safer there.')
# ================================================================== PART 13
s += section(13, "CV — Competition: Smart India Hackathon (Sep 2025)",
             "CV: AI-powered Smart Crop Advisory Platform; EfficientNetB3, 95.85% training accuracy; multilingual speech in 3 "
             "languages; FastAPI backend orchestrating 2 AI models, LLM queries and multimodal pipelines.")
s += Q('Tell us about your hackathon project.', 'In September 2025, in the Smart India Hackathon, our team built an AI crop-advisory platform for farmers. //<br/><br/><b>The problem.</b> // Farmers often cannot identify a pest quickly, // and many prefer to speak in their own language rather than type. //<br/><br/><b>The image part.</b> // We fine-tuned an EfficientNetB3 model — // a well-known image-recognition network — // on a pest image dataset. // Fine-tuning means starting from a network that already knows general images, // and teaching it our pest classes. // It reached 95.85 percent training accuracy for pest prediction under different conditions. //<br/><br/><b>The voice part.</b> // We added speech recognition in three languages, // so a farmer can speak a question and get advice by voice in real time. //<br/><br/><b>My part — the backend.</b> // I built the FastAPI backend — // the server program that receives the farmer’s image or voice, // sends it to the right AI model, // sends questions to a large language model for advice, // and returns the answer to the app. // It connected two AI models, the LLM queries and the image and voice processing smoothly. //<br/><br/><b>What I learned.</b> // How to join several models and kinds of data into one simple tool for non-experts — // which is very close to what your gold system does for geologists and investors.', '95.85 percent is the training accuracy. // A model must also be checked on new data it has never seen, // and that lesson is why I report honest, held-out scores in my gold prototype.')
s += Q("95.85% is training accuracy. What about validation?",
       "Good point — training accuracy alone can hide overfitting. // A model must also be checked on held-out data it has never seen. // "
       "That lesson is why, in my gold prototype, I report spatial cross-validation, not training scores.")
s += Q('Why EfficientNetB3?', 'EfficientNet is a family of image networks that are accurate for their size. // B3 gave a good balance between accuracy and speed for an app, // and starting from a network already trained on many images helped with our limited data.')
s += Q('What is FastAPI and why use it?', 'FastAPI is a Python tool for building a web server. // It is fast and checks the incoming data automatically, // so the app could send an image or a voice clip and get the result back.')
s += Q("What did you learn that applies to Sun Valley?",
       "How to join several models and data types into one decision-support tool for non-experts — // which is what your targeting system "
       "does for geologists and investors.")

# ================================================================== PART 14
s += section(14, "CV — Coursework, skills and tools",
             "Interviewers often point at one word on your CV. One clear sentence each, plus how you used it.")
s.append(P("Coursework — one-line answers", "h2"))
s.append(table([
    ["Course", "Say this"],
    ["Seismology & seismic methods", "Wave propagation, refraction and reflection surveys; I used refraction and MASW in the field."],
    ["Borehole geophysics", "Well logs — gamma, resistivity, density, neutron, PE; used in my lithofacies project."],
    ["Electric & EM methods", "Resistivity, SP, IP and EM conductivity surveys; I did resistivity, VES and SP in the field."],
    ["Gravity & magnetic methods", "Corrections, anomalies, filters, RTP, interpretation — my two potential-field projects."],
    ["Radiometry", "Natural K, U, Th radiation; GM counter vs spectrometer; K/Th for alteration."],
    ["Petrology", "Igneous, sedimentary and metamorphic rocks — helps understand host rocks and alteration minerals."],
    ["Geophysical inversion", "Estimating models from data with constraints; non-uniqueness — my compact gravity inversion."],
    ["Signal processing", "Fourier transform, filtering, convolution — used for upward continuation and derivatives."],
    ["Stratigraphy", "Order and correlation of rock layers — used in my field mapping and facies work."],
    ["Probability & statistics", "Distributions, hypothesis tests — used in AUC, Weights of Evidence and geochemistry."],
    ["Linear algebra", "Matrices, least squares — the core of inversion and PCA."],
    ["PDEs / calculus / transforms", "Laplace’s equation for potential fields; Fourier/Laplace transforms for filtering."],
    ["Programming & data structures", "C and Python fundamentals — efficient code, e.g. KD-trees for distance to faults."],
    ["Machine learning / deep learning", "Trees, ensembles, validation; CNNs — my facies projects and this prototype."],
], [50 * mm, W - 50 * mm]))
s.append(P("Software and tools", "h2"))
s += Q("Rate your Python.",
       "I would say intermediate to good: // I use NumPy, Pandas, SciPy, scikit-learn, PyTorch and Matplotlib regularly, // and I "
       "built this prototype’s pipeline, tests and app in Python. // I am still improving in large-scale software design.")
s += Q("What is OpendTect?",
       "Open-source seismic interpretation software. // I used it for viewing seismic volumes, picking horizons and computing attributes, "
       "// which helped in my F3 work.")
s += Q("What is LangChain?",
       "A Python framework for building LLM applications — // connecting prompts, models, documents and tools. // I used it for the LLM "
       "part of our hackathon project.")
s += Q("What is Streamlit?",
       "A Python library to build simple web apps for data. // My gold-targeting prototype’s dashboard is built with Streamlit.")
s += Q("What is OpenCV / Torchvision?",
       "OpenCV is for image processing — resizing, filtering, edge detection. // Torchvision gives image datasets, transforms and "
       "pre-trained models for PyTorch — I used it for augmentation and transfer learning.")
s += Q("C vs Python?",
       "C is low-level and fast, with manual memory control. // Python is high-level and easier for data work, // and its libraries call "
       "fast C code inside.")
s += Q("Git/GitHub?",
       "Version control. // My prototype is on GitHub with commits for every step, so the work is traceable and reproducible.")
s += Q("Seismic interpretation, reservoir characterisation, velocity modelling — explain briefly.",
       "Seismic interpretation is mapping horizons and faults on seismic data. // Reservoir characterisation is estimating rock and fluid "
       "properties of a reservoir from seismic and logs. // Velocity modelling is building the subsurface velocity field — I did it from "
       "refraction data.")

# ================================================================== PART 15
s += section(15, "CV — Awards and achievements",
             "CV: Reliance Foundation Scholarship (2023); MPSFER Scholarship (2025).")
s += Q("Tell us about the Reliance Foundation Scholarship.",
       "In 2023, I was awarded the Reliance Foundation Scholarship. // I was selected from more than 58,000 applicants nationwide, "
       "// for academic excellence and aptitude.")
s += Q("Tell us about the MPSFER Scholarship.",
       "In 2025 I was awarded the merit-based MPSFER Scholarship, // after securing a place among the top 25 eligible interview "
       "candidates nationwide.")
s += Q("What did these scholarships mean to you?",
       "They showed that consistent effort is recognised, // and they gave me the freedom to focus on learning and projects. // "
       "I take them as a responsibility to keep performing.")

# ================================================================== PART 16
s += section(16, "Gold project — the Sun Valley system explained", "Answer to “What do you understand about our project?”")
s += Q("What do you understand about our Integrated Gold Exploration Targeting System?",
       "It is a Mineral Prospectivity Modelling system // that ranks gold exploration targets // by combining geological knowledge, "
       "comparison with known deposits, and machine learning. // It is meant to be a transparent decision-support framework, not just a "
       "model, // and reusable on any licence — Nicaragua and Chile are test cases. // Every target should have a prospectivity score, a "
       "confidence, and an explanation, // and the final output is drill-ready targets: location, depth, orientation and supporting "
       "evidence.")
s.append(P("The key pieces — learn this table", "h2"))
s.append(table([
    ["Piece", "What it is"],
    ["Two databases", "<b>Library</b> = Global Deposit Database from 10,000+ public reports: fingerprint of each deposit + empirical model per "
     "deposit type (reference only). <b>Project Data</b> = the licence’s maps, geochemistry, geophysics, drilling (what we search)."],
    ["Three engines", "<b>Fuzzy logic</b> (geological rules) · <b>Library analogues</b> (similar known deposits) · <b>Supervised ML</b> "
     "(Random Forest / Gradient Boosting learning from labels)."],
    ["Six layers", "RTP aeromagnetics (magnetite destroyed by alteration) · Radiometrics K (clay–sericite alteration) · Soil Au, As, Sb "
     "(leakage) · Structures & veins (fluid pathways) · Historical workings (<b>positive labels</b>) · Drill collars (<b>validation only</b>)."],
    ["Geology → features", "Pathway (distance to faults, density, intersections) · Trap (vein orientation, host rock) · Alteration (K, Th/K, "
     "magnetic lows) · Leakage (Au, As, Sb, Hg) · Analogues (NI 43-101 library)."],
    ["8 steps", "Ingest → Clean (GeoClean) → Grid (250–500 m) → Features → Model → Validate (spatial block CV, success-rate, uncertainty) "
     "→ Map → Rank targets. Feedback loop: new drilling updates labels and models retrain."],
    ["Outputs", "Prospectivity · Confidence (higher when approaches agree) · Explanation (features, deposit models, analogues, method)."],
    ["Next phase", "Combine the three into one ranked list; validate on Nicaragua (hide-and-rediscover); test transfer to Chile, Colombia, Canada."],
], [32 * mm, W - 32 * mm]))
s += Q("Why three approaches and not one?",
       "Each sees something different. // Fuzzy logic uses what geologists know and works even with few deposits. // The Library brings "
       "experience from thousands of known deposits, so we don’t only find “more of the same”. // Machine learning finds patterns people "
       "miss, but needs examples. // When all three agree, confidence is high; when they disagree, we should see it, not hide it.")
s += Q("What is the difference between prospectivity and confidence?",
       "Prospectivity is how favourable the ground looks. // Confidence is how much we trust that score — // high when methods agree and the "
       "data are good, // low when they disagree or data are thin. // An area can be high prospectivity but low confidence.")
s += Q("Does a high score mean there is gold?",
       "No. // It means the evidence is more favourable than elsewhere. // Only drilling confirms gold.")
s += Q("What would be your role in this project?",
       "Mainly the geology and geophysics side: // understanding the deposit model, // processing and interpreting the magnetic and "
       "radiometric data, // turning structures, alteration and geochemistry into good features, // supporting the fuzzy rules and the ML, "
       "// and helping explain why a target ranks high. // I can also help with Python and validation. // I don’t claim to be an expert in "
       "mining or metallurgy — I would learn from those teammates.")
s += Q("Have you completed the targeting system?",
       "No — not the full system on real data. // To prepare, I built a working prototype of the full workflow // on a synthetic district, "
       "because your data room is internal. // It proves the steps work end to end, // but real performance can only be measured on your "
       "Nicaragua data.")

# ================================================================== PART 17
s += section(17, "Gold project — our prototype: the full presentation",
             "About 8–10 minutes. Read straight through if they let you. Stop after each block and check: “Shall I continue?”")
s.append(CUE("Optional: share gold-exploration.streamlit.app (Map tab) while you speak."))
s.append(P("1. The idea", "h3"))
s.append(SAY("To prepare for this interview, I built a working prototype of your system. // The idea is simple: // a gold deposit leaves "
             "clues around it that are much bigger than the gold itself. // Hot water that carried the gold rose along faults — breaks in the "
             "rock. // On its way it changed the rocks: it added potassium and destroyed magnetite, the magnetic mineral. // And small amounts "
             "of gold, arsenic and antimony leaked up into the soil. // My system looks for all these clues together and ranks the land from "
             "most promising to least promising."))
s.append(P("2. The data", "h3"))
s.append(SAY("Your Nicaragua data is private, so I created a realistic practice area — a synthetic district — // thirty by thirty kilometres, "
             "using the same map coordinates as Nicaragua. // It has the same six layers as your project: // magnetic data, potassium and "
             "thorium data, soil chemistry, faults, old mine workings, and drill holes, which I use only for checking. // I placed thirty "
             "hidden gold deposits. // Ten of them are ‘blind’ — deep, with almost no sign in the soil and no old workings — // and the system "
             "never sees them, so they are a fair test. // I also added real-world problems on purpose: // repeated samples, gold in two "
             "different units, values too small for the lab to measure, one survey recorded in latitude and longitude, a gap in the magnetic "
             "survey, and soil samples taken mostly near known workings."))
s.append(P("3. Cleaning and the grid", "h3"))
s.append(SAY("The cleaning step fixed those problems: // it removed 88 repeated samples, // converted 7,833 gold values to the same unit, // "
             "moved 1,008 samples into the right coordinates, // and for values too small to measure — about one in five gold values — it used "
             "half of the lab’s limit and marked them. // Then I divided the area into small squares of 250 by 250 metres — 14,400 squares. // "
             "Squares near old workings are the ‘yes, gold’ examples — 65 squares. // For ‘no’ examples I took random squares more than two "
             "kilometres from any working."))
s.append(P("4. The clues for each square", "h3"))
s.append(SAY("For every square the system measures 23 clues, in four groups. // <b>Pathway</b> — how close it is to a fault or a place where "
             "two faults cross. // <b>Trap</b> — what kind of rock it is, and how good that rock is for holding gold. // <b>Alteration</b> — "
             "this is my geophysics part: // the magnetic map, a local magnetic low, the tilt of the magnetic field, // potassium, thorium, and "
             "potassium compared with thorium. // <b>Leakage</b> — gold, arsenic and antimony in the soil, // and a flag that says whether "
             "the square has soil samples at all."))
s.append(P("5. Three ways of scoring", "h3"))
s.append(SAY("Three independent methods give each square a score. // <b>One — machine learning.</b> // It learns from the 65 squares with "
             "old workings. // I compared four models and the best was ExtraTrees — many decision trees voting together. // I also measured "
             "how sure the model is, // and used a method called SHAP to explain which clues raised each score. // <b>Two — fuzzy logic.</b> // "
             "It follows a geologist’s rules: each clue gets a value from zero to one — // for example, the closer to a fault, the higher — // and "
             "the four clue groups are combined. // It needs no training at all. // Where there are no soil samples, the leakage clue is set to "
             "‘unknown’, not ‘no gold’. // <b>Three — comparison with known deposits.</b> // Each square is compared with the typical clue "
             "pattern of five types of gold deposits, // and scored by how much it looks like the Nicaragua type."))
s.append(P("6. Honest testing", "h3"))
s.append(SAY("Testing is the part I learned the most from. // If I test the model by picking test squares at random, it scores 0.993 out of "
             "one — almost perfect. // But neighbouring squares are almost the same, so that test is like seeing the exam answers. // When I "
             "hide whole five-kilometre blocks and test on them, it scores 0.939 — the honest number. // The fuzzy and comparison methods scored "
             "0.924 each without any training. // Nine of the ten blind deposits fell in the best ten percent of the area. // When I hid one "
             "district of workings at a time, the model found about two out of three again. // And good drill holes ranked far higher than "
             "poor ones."))
s.append(P("7. Combining and the targets", "h3"))
s.append(SAY("The three scores are put on the same zero-to-one scale and averaged — // each method counts about one third, based on how well "
             "it tested. // Confidence is high when the three methods agree. // The best three percent of the area becomes fifteen drill targets "
             "— // eight near old workings and seven on new ground. // Each target tells you where to drill, // which direction, from the "
             "nearest fault, // how deep, // why it scored high, // which known deposits it looks like, // and any warnings. // For example, "
             "Target 5 is on new ground: the rock is altered and close to a fault, but there is little gold in the soil, // so it may be a hidden "
             "deposit — drill towards 37 degrees, sloping down at 55 degrees, to 150 to 400 metres deep."))
s.append(P("8. Limits and closing", "h3"))
s.append(SAY("To be honest about the limits: // the data is synthetic, // the old workings favour easy, visible deposits, // soil sampling "
             "is uneven, // depth is estimated by simple rules, // and my library of deposit types is small. // On your real data, I would start "
             "by understanding the data with your geologists. // That is the whole system — I am happy to show the app or explain any part in "
             "more detail."))

# ================================================================== PART 18
s += section(18, "Gold project — live demo script", "Share only the browser tab. 5 minutes.")
for cue, say in [
    ("Top of the page", "At the top: machine learning 0.939 on honest spatial testing, // fuzzy logic 0.924 with no training, // 90 percent of "
     "blind deposits found, // fifteen targets."),
    ("Map → rtp", "The magnetic map. // The blue lows near the old workings are where alteration destroyed magnetite."),
    ("Map → k_th_ratio", "Potassium over thorium. // High values mean alteration, not just a different rock."),
    ("Map → fz_alteration", "The fuzzy alteration score joins both clues — magnetic and potassium."),
    ("Map → fz_leakage", "Soil leakage. // The flat colour is where nobody sampled — 0.5, unknown, not zero."),
    ("Map → rank_ml, rank_fuzzy, rank_analogue", "The three methods side by side. They mostly agree."),
    ("Map → prospectivity, confidence", "Combined prospectivity, and confidence from their agreement."),
    ("Targets → Target card 1", "Target 1: andesite, brownfield, confidence 0.92, shallow drilling, // red flag for arsenic and antimony — "
     "possible refractory gold."),
    ("Targets → Target card 5", "Target 5: greenfield, possible blind deposit — // fault striking 127, dipping 64, // drill towards 37 degrees "
     "at minus 55, 150 to 400 metres."),
    ("Validation tab", "Random split 0.993, spatial blocks 0.939. // The honest number is 0.939."),
    ("Library tab", "Deposit-type models: epithermal expects a magnetic low, porphyry a magnetic high. // That is the full workflow."),
]:
    s.append(CUE(cue)); s.append(SAY(say))
s.append(P("If the app does not load: “It is on a free server that sometimes sleeps — let me show the result figures instead.”", "small"))

# ================================================================== PART 19
s += section(19, "Gold project — cross-questions")
s += Q("Why synthetic data? Isn’t that a weakness?",
       "It is a limitation, and I say it clearly. // Your data is internal and I had two days. // But synthetic data gave me a known truth, // "
       "including ten blind deposits, so I could test fairly.",
       "Because I designed the geology, the fuzzy and analogue scores look better than they would on real data. // So I only claim the workflow "
       "works. // The real test is hide-and-rediscover on your Nicaragua deposits.")
s += Q("Why do random splits fail on maps?",
       "Neighbouring squares are nearly the same. // A random split puts near-copies in training and testing, // so the model has basically "
       "seen the answer. // Random gave 0.993, spatial 0.939.")
s += Q("How did you choose 5 km blocks?",
       "Bigger than the alteration and soil halos, which are hundreds of metres to about one kilometre. // Properly, I would use the variogram "
       "range and test a few sizes.")
s += Q("Why are drill collars validation only?",
       "They show where people decided to drill — existing ideas, not independent evidence. // Using them as inputs leaks the answer. // I use "
       "them only as a final check.")
s += Q("How did you get negative examples?",
       "We never know a place is barren — only that nothing was found. // So I took random squares more than 2 km from workings, ten per "
       "positive, // and treat the output as a ranking, not a true probability.")
s += Q("Which model won and why?",
       "ExtraTrees, 0.939. // With only 65 positives, its extra randomness reduces overfitting. // Logistic regression got 0.883, so the "
       "non-linear models add value.")
s += Q("What drives the ML model?",
       "SHAP shows: potassium above normal, tilt, magnetic residual and soil gold. // That matches the geology, which is a good check.")
s += Q("Explain fuzzy gamma.",
       "Gamma mixes strict AND with lenient OR. // At 0.85, all four clue groups matter, // but one weak group does not completely kill the "
       "score.")
s += Q("How are the three combined?",
       "Percentile ranks, then a weighted average with weights from AUC minus 0.5. // Confidence is agreement between them plus ML certainty.")
s += Q("How do you choose drill direction and depth?",
       "Direction from the nearest main fault: drill from the hanging wall, perpendicular to the vein, at minus 55. // Depth: soil gold → 0 to "
       "150 metres; alteration but no soil gold → maybe blind, 150 to 400.")
s += Q("All 15 targets are ‘High’ confidence. Is that realistic?",
       "No — good observation. // The targets are the top three percent where methods agree, so my thresholds are too generous. // I would make "
       "them stricter.")
s += Q("Why are analogues always Midas, Sleeper, Mule Canyon?",
       "My Library is small, and the code takes the first three of the matching type. // Ranking by similarity would bring in Nicaraguan ones "
       "like El Limón.")
s += Q("Why is drill dip always −55°?",
       "A standard starting angle. // A better version calculates it from the vein dip.")
s += Q("ML captures 100% of workings in the top 10%. Isn’t that great?",
       "No — that is on training data. // The honest numbers are 0.939 spatial AUC and hide-and-rediscover.")
s += Q("How would you build the Library with LLMs?",
       "NI 43-101 reports have fixed items: 7 geology, 8 deposit types, 14 resources. // Send those sections to an LLM with a strict form, // "
       "page number for every fact, // permission to say ‘unknown’, // and check about ten percent by hand.")
s += Q("How do you stop LLM hallucination?",
       "Strict schema, ‘unknown’ allowed, page citations, number checks — like tonnes times grade equals ounces — and human checks.")
s += Q("Did you write all the code yourself?",
       "I built it with AI-assisted coding, // which let me build a full prototype in two days. // But I designed the workflow, checked every "
       "result, and I can explain every step.")
# ================================================================== PART 20
s += section(20, "Gold project — technical questions: geology")
s += Q("Mineral occurrence, deposit, prospect, prospectivity — difference?",
       "An occurrence is where the mineral has been seen. // A deposit is a concentration that may be economic. // A prospect is an area worth "
       "exploring further. // Prospectivity is how favourable an area looks — a relative score.")
s += Q("What is a mineral system?",
       "Source of fluids and metals, // pathway — faults and fractures, // trap — where gold is deposited, // and preservation — survived "
       "erosion.")
s += Q("Explain low-sulphidation epithermal gold.",
       "Shallow, less than about one kilometre, above magma in volcanic arcs. // Near-neutral hot water rises along faults, boils, // and "
       "deposits gold in quartz–adularia veins.",
       "Features: banded quartz, bladed calcite from boiling, adularia–sericite and clay alteration, // outer propylitic halo with chlorite and "
       "epidote. // Pathfinders: silver, arsenic, antimony, mercury, selenium. // Examples: Hishikari, Midas, El Limón.")
s += Q("Why does boiling deposit gold?",
       "Gold travels as a sulphur complex. // Boiling removes hydrogen sulphide into the steam, // the complex breaks and gold drops out. // So "
       "the boiling zone often has the best grades.")
s += Q("High- vs low-sulphidation?",
       "Low: neutral, reduced fluids, adularia–sericite. // High: acidic, oxidised magmatic fluids, advanced argillic alteration, vuggy silica, "
       "often copper.")
s += Q("What is hydrothermal alteration? Name the zones.",
       "Change of rock minerals by hot fluids. // Near the veins: silicification, adularia and sericite; then clay — argillic; // outermost: "
       "propylitic — chlorite, epidote, calcite.")
s += Q("Alteration vs mineralisation vs vein?",
       "Alteration is changed rock. // Mineralisation is concentration of valuable minerals. // A vein is a mineral-filled fracture. // You can "
       "have alteration without gold.")
s += Q("What are pathfinder elements?",
       "Elements that travel with gold and spread wider — arsenic, antimony, mercury — // so they show up even when gold is too low to detect.")
s += Q("Fault zone, quartz veins and high arsenic but no gold. Interpretation?",
       "Favourable evidence, not proof. // It could be the upper part of a system, gold could be deeper, // or sampling missed it. // I would map, "
       "sample rocks, and consider drilling only if more evidence supports it.")
s += Q("What makes a structural site favourable?",
       "Fault intersections, bends and jogs, dense fracturing, vein networks — // where space opens and fluid flow focuses.")
s += Q("What is refractory gold?",
       "Gold locked inside sulphides like arsenopyrite or pyrite. // It needs roasting, pressure oxidation or bio-oxidation before cyanide, so it "
       "costs more. // Free-milling gold leaches easily.")
s += Q("What do NI 43-101 and JORC mean?",
       "Reporting standards for mineral projects — Canada and Australia. // Reports are signed by a Qualified or Competent Person, // and "
       "resources are Inferred, Indicated or Measured.")

# ================================================================== PART 21
s += section(21, "Gold project — technical questions: geophysics")
s += Q("Gravity vs magnetic methods?",
       "Gravity measures density differences; magnetics measures magnetic properties, mainly magnetite. // Gravity is good for basins, intrusions "
       "and big structures; // magnetics for lithology, faults, intrusions and alteration. // They complement each other.")
s += Q("What is magnetic susceptibility?",
       "How easily a rock becomes magnetised in a magnetic field. // Magnetite-rich rocks have high susceptibility.")
s += Q("Why can alteration produce a magnetic low?",
       "Hot fluids convert magnetite to pyrite or hematite, which are weakly magnetic. // But other causes — rock type, depth — can also give "
       "lows.")
s += Q("Remanent vs induced magnetisation?",
       "Induced follows the present field. // Remanent was locked in when the rock formed, and can point another way — // it can make RTP "
       "wrong.")
s += Q("What is the analytic signal?",
       "The combined amplitude of the horizontal and vertical derivatives. // Its peaks are over source edges, // and it depends much less on "
       "magnetisation direction — useful near the equator.")
s += Q("What is an aeromagnetic survey?",
       "A magnetometer flown on a plane or helicopter along parallel lines at fixed height and spacing, // with tie lines to level the data.")
s += Q("GM counter vs gamma-ray spectrometer?",
       "A GM counter gives total counts. // A spectrometer measures gamma energies and separates K, U and Th.")
s += Q("SP vs resistivity?",
       "SP is passive — natural voltages. // Resistivity is active — we inject current and measure voltage.")
# ================================================================== PART 22
s += section(22, "Gold project — technical questions: ML, GIS and LLMs")
s += Q("Features vs labels?",
       "Features are the inputs — like distance to fault. // Labels are the answers to learn — here, old workings = 1.")
s += Q("What is feature engineering?",
       "Turning raw data into meaningful numbers for the model — // for example, turning fault lines into distance-to-fault for every square. "
       "// It needs geology so the features mean something.")
s += Q("Random Forest, simply?",
       "Many decision trees, each trained on a random sample with random features, // and they vote. // The vote is more stable than one tree.")
s += Q("Gradient boosting, simply?",
       "Trees built one after another, each fixing the previous errors. // LightGBM, which we used, is one example. // Powerful, but can "
       "overfit small data.")
s += Q("Bagging vs boosting?",
       "Bagging trains models independently and averages — reduces variance. // Boosting trains in sequence to correct errors — reduces bias.")
s += Q("What is overfitting?",
       "When a model memorises training data and fails on new data — // here, learning exact mine locations instead of the geology.")
s += Q("What is data leakage?",
       "When information the model should not have gets into training, // making scores look too good — // like using drill collars as inputs.")
s += Q("What is class imbalance and how to handle it?",
       "Very few gold squares compared to the rest. // Use class weights, controlled negative sampling, // and metrics like PR-AUC instead of "
       "accuracy.")
s += Q("Precision, recall, F1, ROC-AUC?",
       "Precision: of predicted positives, how many are right. // Recall: of real positives, how many we found. // F1 balances both. // ROC-AUC: "
       "chance a real positive scores above a negative.")
s += Q("What is a success-rate curve?",
       "Percent of known deposits captured against percent of area searched, from the best squares. // Good maps capture most deposits in a "
       "small area.")
s += Q("What is SHAP?",
       "It shows how much each feature pushed a prediction up or down — the reasons behind each score.")
s += Q("Why not deep learning for everything?",
       "Few labelled deposits and tabular features → tree models are more reliable and explainable. // Deep learning needs much more data.")
s += Q("Raster vs vector?",
       "Raster is a grid of cells, like a magnetic map. // Vector is points, lines and polygons, like samples, faults and geology.")
s += Q("What is a CRS and why does it matter?",
       "A coordinate reference system defines how positions are written. // If layers use different systems, they don’t line up and the "
       "analysis is wrong. // I found and fixed one such campaign in my prototype.")
s += Q("Why not replace missing values with zero?",
       "Zero is a real measurement; missing means unknown. // Zero creates false signals. // First understand why it is missing.")
s += Q("IDW vs kriging?",
       "IDW weights by distance. // Kriging uses the variogram — the spatial correlation — and gives an error estimate.")
# ================================================================== PART 23
s += section(23, "Gold project — scenario questions")
s += Q("We give you magnetic, radiometric and soil data. How do you start?",
       "First inspect, not model. // Check coordinate systems, coverage, resolution, units, missing values and quality. // Align them on one "
       "grid, look at distributions, build geological features, // keep validation data separate, // and only then model with spatial "
       "validation.")
s += Q("Magnetic low but no soil gold anomaly — conclusion?",
       "Not decided yet. // The low could be alteration or just rock type; // no soil gold could mean barren, or a blind deposit, or poor "
       "sampling. // I would check geology, structures, radiometrics and sampling quality.")
s += Q("The three approaches give different rankings. What do you do?",
       "Not hide it by averaging. // Find out why — maybe the ML has no similar training examples, or the fuzzy rules miss something. // The "
       "disagreement itself is information, shown as lower confidence.")
s += Q("High prospectivity but low confidence — what does it mean?",
       "The ground looks favourable, but the evidence is weak or conflicting — // for example, no soil samples. // Do cheap work first: sampling, "
       "mapping, IP.")
s += Q("Only a few known gold locations — what then?",
       "Check the labels are reliable, // rely more on fuzzy logic and analogues, // handle imbalance, and validate spatially.")
s += Q("Your model likes a target but the geologist disagrees.",
       "Understand the geologist’s reasons first, // check which features drove the score and whether the data have problems. // The model "
       "supports geological judgement — it does not replace it.")
s += Q("Two datasets contradict each other.",
       "Check alignment, resolution and quality. // Different methods measure different properties, so they need not agree. // Keep the "
       "disagreement visible as uncertainty.")
s += Q("Your model gives an unexpected result.",
       "Check data, coordinates, preprocessing and features first, // then leakage and validation, // then compare with geology.")
s += Q("Your results are not reproducible.",
       "Check that data versions, parameters, random seeds and software versions were recorded. // Reproducibility matters because results "
       "decide spending.")
s += Q("You must use software you have never used.",
       "Understand the goal, read the documentation and examples, try a small test, // and ask a specific question early if stuck.")
s += Q("How would you explain a target to a mining engineer?",
       "Location, depth, orientation and geological context, // the evidence, the score and the confidence, // and the uncertainties, so they "
       "can judge it practically.")
s += Q("With one drill hole only, which target?",
       "Target 1 — all methods agree, high confidence, next to workings, lower risk. // And I would send a team to sample Target 5, because a "
       "blind discovery is more valuable.")

# ================================================================== PART 24
s += section(24, "HR and behavioural questions")
s += Q("Why should we select you?",
       "I combine exploration geophysics with practical machine learning. // I have field experience, potential-field processing and "
       "inversion, and ML projects. // And I showed I can learn fast: from your slides to a tested working prototype in two days. // I don’t "
       "know everything yet, but I have the right foundation and I will work hard.")
s += Q("What are your strengths?",
       "Working across geophysics and programming; // learning fast; // and caring about honest results — I would rather report 0.939 than "
       "0.993.")
s += Q("What is your weakness?",
       "My ore-deposit geology is weaker than my geophysics and data skills. // For this project I studied epithermal deposits and alteration, "
       "// and I want to learn more from your geologists.")
s += Q("Are you an ML expert?",
       "No, I would not call myself an expert. // I have practical experience and understand the fundamentals, // and I can learn what the "
       "problem needs.")
s += Q("Tell us about a challenge you faced.",
       "In this prototype, the numbers looked fine at first, but the maps were speckled in the soil areas. // I found two causes: one sample "
       "very close to a square’s centre dominated it, // and thousands of unsampled squares with the same value distorted the ranking. // I "
       "fixed both, and the fuzzy model improved from 0.877 to 0.924. // Lesson: always look at the maps, not only the numbers.")
s += Q("Tell us about teamwork.",
       "In the Smart India Hackathon, I built the FastAPI backend // and had to agree the inputs and outputs with teammates working on the "
       "models and speech. // We met deadlines by splitting tasks clearly and testing together early.")
s += Q("How do you handle disagreement in a team?",
       "Understand their reasoning first, // compare options with data, // and if needed test both and compare the results.")
s += Q("Tell us about a failure.",
       "In my gold prototype, my first targets were too large — four to six square kilometres — // and every target came out as "
       "‘Medium’ confidence, so the ranking was not useful. // I found the cause — uncertainty was growing with the score itself — // "
       "switched to relative uncertainty and tightened the target threshold. // Lesson: check whether the output is useful, not only "
       "whether the code runs.")
s += Q("How do you handle pressure / deadlines?",
       "I break the work into small steps and finish the most important first. // This prototype is an example — two days, step by step, with "
       "checks at each stage.")
s += Q("Where do you see yourself in five years?",
       "Working on data-driven exploration — // building tools that help geologists and investors decide where to explore, // with strong "
       "geophysics and machine-learning skills.")
s += Q("Are you comfortable with fieldwork / travel?",
       "Yes. // I have done geophysical and geological field training, // and I understand the care fieldwork needs.")
s += Q("Can you work remotely? Availability?",
       "Yes, I am comfortable working remotely with Python, Git and online tools, // and I will align my schedule with the internship "
       "timeline you need.")
s += Q("What if you get a better offer?",
       "This project matches exactly what I want to learn — geophysics with data science for exploration — // so it is my first choice.")
s += Q("Do you have other interviews?",
       "I am exploring a few opportunities, // but this one fits my interests best.")
s += Q("Anything else you want to tell us?",
       "Only that I really enjoyed preparing for this. // Building the prototype taught me a lot, especially about honest validation, // and I "
       "would be excited to continue on your real data.")

# ================================================================== PART 25
s += section(25, "Your questions to them", "Never say “no questions”. Ask two or three.")
s.append(SAY("Yes, thank you, I have a few questions. //<br/><br/>"
             "First, // what would be the intern’s main responsibilities on the geology and geophysics side? //<br/><br/>"
             "Second, // what is the current stage of the targeting workflow, // and which part would I start with? //<br/><br/>"
             "And third, // what would a successful internship look like after three months?"))
s.append(P("Extra questions (if time)", "h3"))
s += bullets([
    "“How complete is the Nicaragua data room — geophysics, soils and drilling?”",
    "“How do your geologists use the confidence and the explanations today?”",
    "“How will the team judge whether the integrated model really improves targeting?”",
])
s.append(P("Do not ask about salary or leave in a first technical interview unless they raise it.", "small"))

# ================================================================== PART 26
s += section(26, "Closing and leaving the room")
s += Q("We are done from our side. Thank you.",
       "Thank you very much for your time. // Preparing for this taught me a lot, especially about honest testing on maps. // I would be "
       "really excited to work on your real data with your team. // Have a good day.")
s.append(CUE("In person: stand up, push the chair in, shake hands if offered, say “Thank you” again at the door, close it softly. "
             "Online: smile, say “Thank you, goodbye”, wait for them to end the call or leave politely."))
s += Q("When can you start? / What happens next? (if you want to ask)",
       "Could you tell me what the next steps are, and roughly when I might hear back?")
s.append(P("Thank-you email (send within 24 hours)", "h2"))
s.append(P("<b>Subject:</b> Thank you — Integrated Gold Exploration Targeting System interview<br/><br/>"
           "Dear [Name],<br/><br/>"
           "Thank you for taking the time to speak with me today about the Integrated Gold Exploration Targeting System. "
           "I especially enjoyed discussing how the system could be validated on your Nicaragua data.<br/><br/>"
           "The prototype I showed is available here: gold-exploration.streamlit.app. I would be very glad to contribute on the "
           "geology and geophysics side and to learn from your team.<br/><br/>"
           "Kind regards,<br/>Md Ghulam Yezdani<br/>BS–MS Exploration Geophysics, IIT Kharagpur", "say"))

# ================================================================== PART 27
s += section(27, "One-page memory card", "Keep this open during the interview.")
s.append(table([
    ["Topic", "Remember"],
    ["You", "4th-year BS–MS Exploration Geophysics, IIT KGP · field: seismic, MASW, GM counter, SP, resistivity/VES · Odisha mapping"],
    ["Andaman", "WGM2012 + GEBCO · UTM · basement ≈ 2.5 km · Moho ≈ 25 km · HGM, tilt, shape index · 2D weighted compact inversion (MATLAB)"],
    ["Gravity & magnetic", "Payakaraopeta gravity: free-air & Bouguer, 3rd-order polynomial regional · magnetic: IGRF, Hilbert transform, RTP"],
    ["ML / DL", "SEG 2016 lithofacies: 4,149 samples, 9 wells, 4 models, macro-F1 · F3 seismic facies CNN · SIH EfficientNetB3 + FastAPI"],
    ["Company", "Global mining investor, exploration → refining · Americas, Europe, Asia"],
    ["Project", "MPM system · 2 databases (Library, Project Data) · 3 engines (fuzzy, analogue, ML) · 6 layers · 8 steps"],
    ["Layers", "RTP · K/Th · soil Au-As-Sb · structures & veins = inputs · workings = labels · collars = validation only"],
    ["Deposit", "Low-sulphidation epithermal: shallow, faults, boiling, quartz–adularia, Au-Ag-As-Sb-Hg"],
    ["Prototype", "Synthetic 30×30 km, UTM 16N, 250 m, 14,400 squares, 23 features, 65 positive squares"],
    ["Numbers", "ExtraTrees 0.939 (random 0.993) · fuzzy 0.924 · analogue 0.924 · blind 9/10 · rediscover ≈ 2/3 · good holes 97th pct"],
    ["Targets", "15 (8 brownfield, 7 greenfield) · T1 andesite, conf 0.92, 0–150 m, As red flag · T5 blind, az 37° at −55°, 150–400 m"],
    ["Honesty", "Synthetic data · score ≠ proof · I don’t know → how I’d find out"],
    ["Ask them", "Intern responsibilities · current stage · success after 3 months"],
    ["App", "gold-exploration.streamlit.app"],
], [26 * mm, W - 26 * mm]))

s += _flat(_H[1].get(_CUR[0], []))


def _group(t):
    if t.startswith("CV"):
        return "Your CV"
    if t.startswith("Core concepts"):
        return "Core concepts"
    if t.startswith("Gold project"):
        return "Gold project"
    return "Interview"


_rows = [["Part", "Title", "Group"]] + [[str(n), t, _group(t)] for n, t in SECTIONS]
s[TOC_POS:TOC_POS] = [table(_rows, [12 * mm, W - 12 * mm - 32 * mm, 32 * mm])]

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="Detailed Interview Script — Sun Valley", author="Md Ghulam Yezdani")
doc.build(s, onFirstPage=cover, onLaterPages=later)
print("ok")
