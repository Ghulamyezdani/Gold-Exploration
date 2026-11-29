"""MASTER interview script: from entering the room to leaving it. Every CV line, every likely cross-question.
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
}


def fmt(t):
    return t.replace("//", "<font color='#C2912E'><b>/</b></font>")


def P(t, st="body"):
    return Paragraph(t, S[st] if isinstance(st, str) else st)


def SAY(t):
    return P(fmt(t), "say")


def MORE(t):
    return KeepTogether([P("IF THEY PUSH FURTHER ↓", "lbl"), P(fmt(t), "more")])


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


def section(num, title, sub=None):
    out = [PageBreak(), P(f"PART {num}", "part"), P(title, "h1")]
    if sub:
        out.append(P(sub, "small"))
    return out


# ------------------------------------------------------------------ page decorations
def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, A4[1] - 120 * mm, A4[0], 120 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.rect(0, A4[1] - 122 * mm, A4[0], 2 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD); c.setFont("DVB", 11)
    c.drawString(20 * mm, A4[1] - 32 * mm, "SUN VALLEY INVESTMENTS · INTERNSHIP INTERVIEW · 1 DECEMBER 2026")
    c.setFillColor(colors.white); c.setFont("DVB", 30)
    c.drawString(20 * mm, A4[1] - 52 * mm, "The Complete")
    c.drawString(20 * mm, A4[1] - 66 * mm, "Interview Script")
    c.setFont("DV", 13)
    c.drawString(20 * mm, A4[1] - 80 * mm, "Integrated Gold Exploration Targeting System")
    c.setFont("DV", 11); c.setFillColor(colors.HexColor("#C9D3E6"))
    c.drawString(20 * mm, A4[1] - 92 * mm, "From entering the room to leaving it · every CV line · every cross-question")
    c.drawString(20 * mm, A4[1] - 100 * mm, "Md Ghulam Yezdani · BS–MS Exploration Geophysics · IIT Kharagpur")
    c.setFillColor(colors.HexColor("#777")); c.setFont("DV", 7.5)
    c.drawString(18 * mm, 10 * mm, "Green = say it · Blue = if they push further · Amber = check your real facts first")
    c.restoreState()


def later(c, doc):
    c.saveState()
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
    c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#777"))
    c.drawString(18 * mm, A4[1] - 10 * mm, "Complete Interview Script · Sun Valley · Integrated Gold Exploration Targeting System")
    c.drawString(18 * mm, 10 * mm, "Green = say it · Blue = if they push further · Amber = check your facts")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    c.restoreState()


s = []
# ================================================================== COVER PAGE CONTENT (below the band)
s.append(Spacer(1, 112 * mm))
s.append(P("How to use this script", "h2"))
s.append(table([
    ["Box", "Meaning", "What you do"],
    ["<font color='#2E7D32'><b>Green</b></font>", "Your answer", "Say it as written. Slow down at every <font color='#C2912E'><b>/</b></font> and look at the interviewer."],
    ["<font color='#3B5BA5'><b>Blue</b></font>", "Deeper answer", "Use only if they ask “why?”, “how?”, “explain more”."],
    ["<font color='#B7791F'><b>Amber</b></font>", "Check first", "A fact only you know (a number, a name). Fill it in tonight with a pen."],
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
s.append(table([
    ["Part", "Title", "When you need it"],
    ["0", "Fill-in sheet — your real facts", "Tonight, with a pen"],
    ["1", "Before the interview", "Tonight and 1 hour before"],
    ["2", "Entering the room (in person / online)", "First 60 seconds"],
    ["3", "Opening and small talk", "First 2 minutes"],
    ["4", "Introduce yourself (1-min and 2-min)", "“Tell us about yourself”"],
    ["5", "Motivation: why geophysics, why ML, why Sun Valley", "Early questions"],
    ["6", "CV defence A — education, scholarships", "Line-by-line CV questions"],
    ["7", "CV defence B — geophysical field training", "Seismic, MASW, radiometric, SP, resistivity, VES"],
    ["8", "CV defence C — geological field training", "Structures, strike/dip, beach profiling"],
    ["9", "CV defence D — Andaman–Nicobar gravity project", "Very likely, high priority"],
    ["10", "CV defence E — gravity & magnetic project (Payakaraopeta)", "Corrections, RTP, Hilbert"],
    ["11", "CV defence F — ML lithofacies project", "SEG 2016, metrics"],
    ["12", "CV defence G — F3 seismic facies deep learning", "CNN, patches, augmentation"],
    ["13", "CV defence H — Smart India Hackathon", "EfficientNetB3, FastAPI, LLM"],
    ["14", "CV defence I — coursework, skills, tools", "“You wrote X on your CV…”"],
    ["15", "CV defence J — projects in your study guide (if on your CV)", "KrishiSahayak, invoice extractor, …"],
    ["16", "The Sun Valley project explained", "“What do you understand about our project?”"],
    ["17", "Your prototype — the full presentation", "“What have you prepared?” (10 min)"],
    ["18", "Live demo script", "“Can you show us?”"],
    ["19", "Project cross-questions", "Follow-ups on the system and your results"],
    ["20", "Technical questions — geology", "Deposits, alteration, structures"],
    ["21", "Technical questions — geophysics", "Gravity, magnetics, radiometrics, electrical"],
    ["22", "Technical questions — ML, GIS, LLM", "Algorithms, validation, data"],
    ["23", "Scenario questions", "“What would you do if…”"],
    ["24", "HR and behavioural questions", "Strengths, weakness, teamwork, CGPA"],
    ["25", "Your questions to them", "“Any questions for us?”"],
    ["26", "Closing and leaving the room + thank-you email", "Last minute and after"],
    ["27", "One-page memory card", "Keep open during the interview"],
], [12 * mm, 95 * mm, W - 107 * mm]))

# ================================================================== PART 0
s += section(0, "Fill-in sheet — your real facts",
             "Write the answers on this page with a pen tonight. Interviewers ask exactly these details.")
s.append(table([
    ["#", "Fact to confirm", "Your answer"],
    ["1", "Andaman–Nicobar Moho depth: CV says ≈ 25 km; an old slide showed ≈ 40 km. Which is your final result?", "______ km"],
    ["2", "Andaman basement depth (CV: ≈ 2.5 km) — confirm", "______ km"],
    ["3", "Andaman: did you use WGM2012 Bouguer or free-air anomaly? Grid size?", "____________"],
    ["4", "Lithofacies: names of your 4 ML models (e.g. SVM, Random Forest, XGBoost, KNN?) and best macro-F1", "____________"],
    ["5", "Lithofacies: how did you split train/test (random, or by well)?", "____________"],
    ["6", "F3 seismic: which CNN (U-Net? simple CNN? patch classifier?), patch size, best metric", "____________"],
    ["7", "SIH: validation/test accuracy (CV shows 95.85% <i>training</i>); which 3 languages; your exact role", "____________"],
    ["8", "Payakaraopeta: number of stations / data source; density used for Bouguer (2.67 g/cc?)", "____________"],
    ["9", "Field training: which array for resistivity profiling (Wenner?) and VES (Schlumberger?)", "____________"],
    ["10", "MPSFER Scholarship — full name and what it is for", "____________"],
    ["11", "Did Sun Valley receive a <b>longer</b> CV (with KrishiSahayak, invoice extractor, RLHF, etc.)? If yes, read Part 15 carefully", "Yes / No"],
    ["12", "Your earliest start date and weekly availability", "____________"],
], [8 * mm, W - 8 * mm - 40 * mm, 40 * mm]))
s.append(P("Why this matters: a wrong number is worse than “let me check — I believe it was around …”. If you are not sure "
           "during the interview, say: <b>“I would like to double-check the exact figure, but it was approximately …”</b>",
           "body"))

# ================================================================== PART 1
s += section(1, "Before the interview")
s.append(P("The night before", "h2"))
s += bullets([
    "Read Parts 4, 5, 16 and 17 aloud — these are 80% of a first interview.",
    "Fill in Part 0. Print or keep this PDF open on a second screen / tablet.",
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
    "Read Part 27 (memory card) once. Then stop reading and relax for 10 minutes.",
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
s += Q("Where are you joining from?", "I am joining from [city / IIT Kharagpur campus].")
s += Q("How has your day been?", "Good, thank you. // I spent the morning revising my project, so I am ready.")

# ================================================================== PART 4
s += section(4, "Introduce yourself", "Use the 1-minute version unless they say “take your time”.")
s.append(P("1-minute version (default)", "h2"))
s.append(SAY(
    "Thank you. // My name is Ghulam Yezdani. // I am in the fourth year of the five-year BS–MS dual degree in Exploration "
    "Geophysics at IIT Kharagpur. //<br/><br/>"
    "My interest is where geoscience meets data science. // In the field, I have trained in seismic refraction and MASW, "
    "// resistivity and vertical electrical sounding, // self-potential, // and radiometric surveys, // and I did geological "
    "mapping in Odisha. //<br/><br/>"
    "In my projects, I processed gravity and magnetic data — // RTP, tilt angle, upward continuation, spectral depth "
    "estimation — // and built a 2D gravity inversion for the Andaman–Nicobar subduction zone. // I have also built "
    "machine-learning models for lithofacies classification from well logs, // and a CNN for seismic facies. //<br/><br/>"
    "Your Integrated Gold Exploration Targeting System combines exactly these two sides, // so to prepare, I built a working "
    "prototype of its workflow, // and I would be happy to show it."))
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
s += section(6, "CV defence A — education and awards")
s += Q("Your CGPA is 6.81. Why is it not higher?",
       "My CGPA does not fully show my practical abilities. // I have spent a lot of time on applied work — // field training, "
       "geophysical processing, inversion and machine-learning projects — // and this prototype is an example of what I can build. "
       "// I am working to improve my grades, // but I am confident in the skills this role needs.",
       "In some early semesters I did not balance coursework and projects well. // I have learned to plan better, // and my "
       "project work shows steady growth.")
s += Q("Which subjects were your favourite / strongest?",
       "Gravity and magnetic methods, // geophysical inversion, // signal processing, // and machine learning. // They connect "
       "directly — for example, the Fourier transform is used both in signal processing and in potential-field filtering.")
s += Q("You studied in Aligarh and then in Karnataka. Why?",
       "I did my secondary schooling at STS School, AMU, in Aligarh, // and then moved to Karnataka for higher secondary at HKBK PU "
       "College. // It taught me to adapt to new places and people.",
       verify="Give your real reason for moving (family, coaching, etc.) in one simple sentence.")
s += Q("Tell us about the Reliance Foundation Scholarship.",
       "In 2023, I was awarded the Reliance Foundation Scholarship for undergraduates. // It is merit-based, // and I was selected "
       "from more than 58,000 applicants nationwide, // based on academic performance and an aptitude test.",
       verify="Confirm the selection steps you went through (test / interview / essay).")
s += Q("What is the MPSFER Scholarship?",
       "It is a merit-based scholarship I received in 2025, // after being placed among the top 25 eligible candidates at the "
       "interview stage nationwide.",
       verify="Write the full name of MPSFER and what it supports in Part 0. Do not guess the expansion in the interview.")
s += Q("Your CV says “self-declared, CDC could not verify”. What does that mean?",
       "That is a standard note on our institute’s CV format. // It means the content is written by the student; // I can provide "
       "certificates or project reports for anything on it.")

# ================================================================== PART 7
s += section(7, "CV defence B — geophysical field training",
             "CV: Geophysical Field Training, West Bengal, Nov–Dec 2025 (Prof. P. S. Gupta, Prof. Dip Singh, Prof. S. P. Sharma).")
s += Q("Tell us about your geophysical field training.",
       "In November–December 2025 we had field training in West Bengal. // In the seismic part, we did 2D seismic refraction and "
       "MASW surveys — // source generation, geophone layout and multi-profile acquisition — // and processed the data in Rayfract "
       "and SoilSpy to make velocity models. // In the radiometric and electrical part, we did radiometric profiling with a GM "
       "counter, // self-potential with copper–copper sulphate electrodes, // and resistivity profiling and vertical electrical "
       "sounding with an ABEM Terrameter. // Then we processed and interpreted the data to find anomalies and lithological changes.",
       "What I learned most is that data quality starts in the field: // geophone coupling, electrode contact, noise, and "
       "recording positions correctly. // A model is only as good as the data going into it — // which is very relevant to your "
       "targeting system.")
s.append(P("Seismic refraction", "h3"))
s += Q("What is seismic refraction?",
       "We create a seismic wave at the surface — with a hammer or weight drop — // and record arrival times with a line of "
       "geophones. // When a wave reaches a faster layer below, it bends along the boundary and comes back up. // From the arrival "
       "times we calculate the velocity of each layer and its depth.",
       "On a travel-time graph, each straight segment is one layer; // the slope gives 1/velocity. // The crossover distance and "
       "intercept time give the depth. // Refraction needs velocity to increase with depth — // a slower layer under a faster one, "
       "called a hidden or low-velocity layer, cannot be seen.")
s += Q("What does Rayfract do?",
       "Rayfract is software for refraction tomography. // Instead of assuming flat layers, it builds a 2D velocity model from "
       "first-arrival times // and improves it step by step until the calculated times match the picked times.")
s += Q("What did you personally do in the seismic survey?",
       "I helped lay out the geophones and cables, // took part in generating the source and recording shots, // and then picked "
       "first arrivals and built the velocity model in the software.",
       verify="Adjust to exactly what you did yourself vs. what the group did.")
s.append(P("MASW", "h3"))
s += Q("What is MASW?",
       "Multichannel Analysis of Surface Waves. // Surface waves — mainly Rayleigh waves — travel at different speeds at different "
       "frequencies; // low frequencies feel deeper ground. // We record them with many geophones, // make a dispersion curve — "
       "velocity against frequency — // and invert it to get shear-wave velocity with depth.",
       "Shear-wave velocity, Vs, tells us about stiffness of the ground. // It is used for engineering site classification, // and "
       "in exploration for near-surface layering and weathering depth.")
s += Q("Difference between refraction and MASW?",
       "Refraction uses first-arrival body waves and mainly gives P-wave velocity and layer depths. // MASW uses surface waves and "
       "gives shear-wave velocity profiles, // and it works even when a slow layer lies under a fast one.")
s += Q("What is SoilSpy?", "It is the system and software we used for MASW acquisition and processing — // recording the surface "
       "waves and producing the dispersion curves and Vs profile.",
       verify="Confirm what exactly you did in SoilSpy (acquisition, dispersion picking, inversion).")
s.append(P("Radiometric survey", "h3"))
s += Q("How did you do radiometric profiling?",
       "We used a GM counter — a Geiger–Müller counter — // and took readings at regular stations along a profile, // counting "
       "radiation for a fixed time at each point. // Then we plotted counts along the profile to see changes linked to rock type "
       "and weathering.")
s += Q("What is the limitation of a GM counter?",
       "It gives total counts. // It cannot separate potassium, uranium and thorium. // For that we need a gamma-ray spectrometer, // "
       "which measures the energy of each gamma ray. // Your project uses K and Th data, which come from spectrometer surveys.",
       "Readings also need background correction, // the same counting time at every station, // and the result depends on soil "
       "cover and moisture.")
s += Q("How is your radiometric experience relevant to us?",
       "Your project has a radiometric K and Th layer. // I understand how natural radiation is measured and how noisy it can be. // "
       "And I know why K/Th is useful: // alteration adds potassium while thorium stays almost the same, // so the ratio highlights "
       "alteration. // But high K/Th is not unique to gold.")
s.append(P("Self-potential (SP)", "h3"))
s += Q("What is the self-potential method?",
       "SP is a passive method: // we do not inject current. // We measure natural voltages in the ground between two electrodes. // "
       "These come from electrochemical effects — for example around sulphide bodies — // and from groundwater flow.")
s += Q("Why copper–copper sulphate electrodes?",
       "Because they are non-polarising. // A plain metal stake creates its own small voltage at the contact with soil, // which "
       "spoils the measurement. // The copper sulphate solution gives a stable contact.")
s += Q("What does an SP anomaly over a sulphide body look like?",
       "Usually a negative anomaly over the top of the body, // because of the electrochemical cell between the oxidising upper "
       "part and the reducing lower part. // But SP anomalies can also come from water flow, // so they are not unique.")
s.append(P("Resistivity and VES", "h3"))
s += Q("What is electrical resistivity?",
       "How strongly a material resists electric current, // measured in ohm-metres. // It depends on rock type, porosity, water "
       "content, salinity, clay and minerals. // Clay and salty water are conductive; // dry, solid rock and quartz veins are "
       "resistive.")
s += Q("How does a resistivity survey work?",
       "Two current electrodes inject current, // two potential electrodes measure the voltage. // From current, voltage and a "
       "geometric factor for the electrode layout, // we calculate apparent resistivity.")
s += Q("What is VES and how is it different from profiling?",
       "Vertical Electrical Sounding: // we keep the centre fixed and expand the electrode spacing, // so the current goes deeper — "
       "// it gives resistivity changing with depth at one point. // Profiling keeps the spacing fixed and moves along a line — // it "
       "shows lateral changes.",
       "VES is usually done with the Schlumberger array, // profiling often with Wenner. // The VES curve is interpreted as layers "
       "with resistivity and thickness, // by curve matching or inversion.",
       verify="Confirm which arrays you used and how you interpreted the VES curve (software / curve matching).")
s += Q("What is an ABEM Terrameter?",
       "It is a resistivity instrument — // it sends current into the ground and measures voltage, // and calculates resistance, "
       "which we convert to apparent resistivity.")
s += Q("How could resistivity or IP help gold exploration?",
       "Silicified quartz veins are often resistive, // and clay alteration is conductive, // so resistivity can map alteration and "
       "structures. // Induced polarisation measures chargeability, // which is high where there are disseminated sulphides. // "
       "Neither proves gold, but they add evidence.")
s += Q("Which field method was hardest and why?",
       "Seismic refraction, // because picking first arrivals in noisy records needs care, // and a small picking error changes the "
       "depth. // It taught me to check data quality before interpreting.")

# ================================================================== PART 8
s += section(8, "CV defence C — geological field training",
             "CV: Geological Field Training, Odisha, Dec 2024 — dykes, folds, faults, contacts, strike & dip, beach profiling at "
             "Bangriposi and Dagara Beach, coastal and fluvial processes.")
s += Q("Tell us about your geological field training.",
       "In December 2024 we did geological field training in Odisha. // We examined dykes, folds, faults and lithological "
       "contacts, // and measured strike and dip with a clinocompass, // using topographic maps to locate ourselves. // We also did "
       "beach profiling and geological surveys at Bangriposi and Dagara Beach, // and interpreted coastal and river processes — "
       "erosion, paleochannels and stratigraphy — // to understand how the area evolved.")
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
       "changes with erosion and deposition.",
       verify="Recall how you measured it (tape, levelling staff, auto-level?) and what you observed at Dagara Beach.")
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
s += section(9, "CV defence D — Andaman–Nicobar gravity project (MATLAB)",
             "CV: WGM2012 gravity + GEBCO bathymetry, UTM mapping; basement ≈ 2.5 km, Moho ≈ 25 km by spectral analysis, upward "
             "continuation, power spectrum; HGM, Tilt Angle, Shape Index; 2D weighted compact gravity inversion; slab geometry.")
s.append(VER("Your final Moho depth (25 km on CV vs ≈ 40 km on an old slide). Quote only the number you can defend. "
             "The Central Anatolia paper is only your <i>method</i> reference — never quote its depths as your results."))
s += Q("Explain your Andaman–Nicobar project.",
       "The goal was to understand the crust and subduction structure of the Andaman–Nicobar region using gravity. // I used "
       "WGM2012 gravity data and GEBCO bathymetry, // projected them to UTM so distances are in metres. // I estimated depths with "
       "the power spectrum — // about 2.5 kilometres for the basement and about [25] kilometres for the Moho. // I used upward "
       "continuation to separate regional and local signals, // and horizontal gradient, tilt angle and shape index to map faults "
       "and structural boundaries. // Finally I wrote a 2D weighted compact gravity inversion in MATLAB // to reconstruct the "
       "density structure and see the slab geometry.")
s += Q("What is the tectonic setting there?",
       "The Indian plate is subducting beneath the Burma–Sunda plate. // So we have a trench, an accretionary prism, the island arc "
       "with volcanoes like Barren Island, // and a back-arc basin — the Andaman Sea. // It is very active — the 2004 Sumatra–Andaman "
       "earthquake happened there.")
s += Q("What is WGM2012?",
       "The World Gravity Map 2012, from the Bureau Gravimétrique International. // It is a global gravity grid — // free-air, "
       "Bouguer and isostatic anomalies — // built from a global gravity model and terrain data, // at about 2 arc-minute resolution.",
       verify="Which anomaly you used (Bouguer is usual for crustal structure).")
s += Q("Why GEBCO bathymetry?",
       "GEBCO is a global grid of sea-floor depth. // Offshore, the water layer strongly affects gravity, // so bathymetry helps "
       "interpret anomalies and see features like the trench.")
s += Q("Why convert to UTM?",
       "Latitude and longitude are angles. // Filters, gradients and depth estimates need distances in metres, // so I projected the "
       "grid to UTM.")
s += Q("How does spectral depth estimation work?",
       "I take the 2D Fourier transform of the gravity grid // and average the power in rings — the radially averaged power spectrum. "
       "// Plotting log of power against wavenumber gives straight segments. // Deep sources dominate low wavenumbers, shallow ones "
       "high wavenumbers. // The slope of each segment gives the depth of that source layer.",
       "If wavenumber is in cycles per kilometre, // depth is roughly minus the slope divided by 4π. // This is the Spector and Grant "
       "approach. // The result is an average depth for the whole window, // and it depends on window size and on choosing the "
       "segments carefully.")
s += Q("What is upward continuation?",
       "It calculates what the field would look like if measured higher up. // In the Fourier domain we multiply by e to the minus k h. "
       "// Short wavelengths from shallow sources fade quickly, // so the regional, deeper field remains. // Subtracting it from the "
       "original gives the residual.")
s += Q("What is HGM?",
       "Horizontal gradient magnitude — // the square root of the sum of the squared x and y derivatives. // Its maxima lie over "
       "steep boundaries, like faults or contacts.")
s += Q("What is the tilt angle?",
       "The arctangent of the vertical derivative divided by the horizontal gradient. // It ranges from minus 90 to plus 90 degrees. // "
       "It balances strong and weak anomalies, // and the zero contour roughly follows source edges.")
s += Q("What is the shape index?",
       "It describes the local shape of the field surface from its curvatures — // from minus 1 to plus 1. // Negative values mean "
       "valley or basin shapes, positive values ridge or dome shapes. // It helps classify structures.")
s += Q("What is gravity inversion and what is the problem with it?",
       "Forward modelling goes from a density model to gravity. // Inversion goes backwards: from observed gravity to a density model. "
       "// The problem is non-uniqueness: // many different models can fit the same data. // So we add constraints.")
s += Q("What is weighted compact inversion?",
       "It is a 2D inversion where the subsurface is divided into cells. // A depth-weighting function stops all the density from being "
       "placed near the surface, // and a compactness constraint favours small, solid bodies instead of smooth smears. // The idea of "
       "compact inversion comes from Last and Kubik. // I used it to see the shape of the dense subducting slab.",
       "Without depth weighting, gravity inversion puts the mass too shallow, // because gravity kernels decay with depth. // I tuned the "
       "weights and stopped iterating when the fit to the data was good enough, // and checked that the model made geological sense.")
s += Q("What did you find?",
       "Basement at about 2.5 kilometres, // Moho at about [25] kilometres, // the main fault and boundary trends from HGM and tilt, // "
       "and a dense slab dipping beneath the arc in the inversion section.",
       verify="Use your final figures and one sentence describing your slab result.")
s += Q("What are the limitations of your project?",
       "Gravity inversion is non-unique; // spectral depths are averages; // and I had no seismic or well data to constrain the model. "
       "// With more time, I would use seismic or receiver-function depths as constraints.")
s += Q("How is this relevant to gold exploration?",
       "It is not a gold project. // But the skills transfer directly: // processing potential-field data, filtering, edge detection to "
       "map faults, depth estimation and inversion. // In your system, the same filters — upward continuation and tilt — are used on "
       "the magnetic data, // and fault mapping feeds the pathway features.")

# ================================================================== PART 10
s += section(10, "CV defence E — gravity and magnetic project (Payakaraopeta)",
             "CV: free-air and Bouguer anomalies; 3rd-order polynomial regional–residual; IGRF correction; Hilbert transform; RTP maps.")
s += Q("Explain this project.",
       "We processed gravity data from Payakaraopeta in Andhra Pradesh. // I calculated free-air and Bouguer anomalies, // then fitted a "
       "third-order polynomial surface to remove the regional field and keep the residual. // For the magnetic data, I applied IGRF "
       "correction, // used the Hilbert transform, // and produced RTP maps for structural interpretation.")
s += Q("What are the gravity corrections?",
       "Latitude correction for Earth’s shape and rotation; // free-air correction for height — about 0.3086 milligal per metre; // "
       "Bouguer correction for the rock between the station and the datum — 0.0419 times density milligal per metre; // and terrain "
       "correction for nearby hills and valleys. // Also drift and tide corrections from repeat base readings.")
s += Q("Free-air vs Bouguer anomaly?",
       "Free-air corrects only for height. // Bouguer also removes the attraction of the rock slab under the station, // so it shows "
       "density differences inside the crust better on land.")
s += Q("Why a 3rd-order polynomial for the regional?",
       "A low-order surface captures the smooth regional trend without following local anomalies. // First order is just a tilted plane; "
       "// third order allows some curvature. // Too high an order would start removing the local anomalies we want.")
s += Q("What is IGRF correction?",
       "IGRF is the International Geomagnetic Reference Field — a model of Earth’s main field. // We subtract it from the measured total "
       "field // to get the anomaly caused by local rocks.")
s += Q("IGRF vs diurnal correction?",
       "Diurnal correction removes time changes during the day, using a base-station magnetometer. // IGRF removes the large, steady "
       "main field of the Earth.")
s += Q("Why did you use the Hilbert transform?",
       "In 2D profiles, the Hilbert transform links the horizontal and vertical derivatives of a potential field. // So from the "
       "horizontal derivative we get the vertical derivative, // and together they give the analytic signal, // whose amplitude peaks "
       "over the edges of sources.")
s += Q("What is RTP and why use it?",
       "Except at the poles, the Earth’s field is inclined, // so a magnetic body gives a lopsided anomaly with a high and a low, // "
       "shifted from the body. // Reduction to pole transforms the data as if the field were vertical, // so the anomaly sits over its "
       "source.",
       "It assumes induced magnetisation in the present field direction; // remanent magnetisation breaks that. // At low magnetic "
       "latitudes, like Central America, RTP becomes unstable, // so the analytic signal or tilt are safer.")

# ================================================================== PART 11
s += section(11, "CV defence F — ML lithofacies classification (Jun–Jul 2026)",
             "CV: SEG 2016 dataset, 4,149 well-log samples, 9 wells; preprocessing, feature engineering, normalisation, EDA; 4 ML "
             "models; accuracy, macro F1, confusion matrix; hyperparameter tuning; feature importance.")
s.append(VER("The names of your 4 models, your best macro-F1, and how you split train/test. Fill Part 0, items 4–5."))
s += Q("Explain your lithofacies project.",
       "The task was to predict rock type — lithofacies — from well logs, // so geologists do not have to label every metre by hand. // "
       "I used the SEG 2016 machine-learning contest dataset: 4,149 samples from 9 wells. // I cleaned and normalised the logs, // did "
       "exploratory analysis and feature engineering, // and compared four models using accuracy, macro F1 and the confusion matrix. "
       "// Then I tuned hyperparameters and looked at feature importance.")
s += Q("What is in the SEG 2016 dataset?",
       "Wells from the Hugoton and Panoma gas fields in Kansas. // The logs are gamma ray, resistivity, neutron–density porosity "
       "difference and average, photoelectric effect, // plus a marine/non-marine indicator and relative position. // There are nine "
       "facies, from sandstones and siltstones to mudstones, wackestones, dolomite, packstones and bafflestone.")
s += Q("Why macro F1 instead of accuracy?",
       "The facies are imbalanced — some classes are rare. // Accuracy can look high by predicting common classes well. // Macro F1 "
       "averages F1 equally over all classes, // so rare facies count as much as common ones.")
s += Q("What does the confusion matrix show?",
       "Which classes are mixed up. // In this dataset, most mistakes are between neighbouring facies — // like a fine siltstone vs a "
       "coarse siltstone — // which is geologically understandable.")
s += Q("How did you split training and testing?",
       "[Say your real method.] // The honest way is to hold out whole wells, // because samples from the same well are very similar. "
       "// That is exactly the same idea as spatial cross-validation in your gold project.",
       verify="If you used a random split, say so, and add: “Now I would hold out whole wells, because random splits leak.”")
s += Q("How did you handle missing values?",
       "Some wells were missing the photoelectric log. // [Say your approach — dropping those rows, or predicting PE from other logs.] "
       "// I would never fill with zero, because zero is a real value.",
       verify="Your actual treatment of missing PE.")
s += Q("Which features were most important?",
       "[Say your result] — // usually photoelectric effect, the marine indicator and gamma ray, // which makes sense because they "
       "separate carbonates from clastics.",
       verify="Your real feature-importance ranking.")
s += Q("How does this relate to Sun Valley?",
       "Same structure of problem: // labelled examples, geophysical features, class imbalance, // and the need to validate on data the "
       "model has not seen. // Wells there are like spatial blocks here.")

# ================================================================== PART 12
s += section(12, "CV defence G — F3 Netherlands seismic facies (deep learning, Jul 2026)",
             "CV: F3 dataset; normalisation, patch extraction, augmentation; CNN models; metrics; tuning; visualisation.")
s.append(VER("Your CNN architecture, patch size and best metric (Part 0, item 6)."))
s += Q("Explain your seismic facies project.",
       "The goal was to classify seismic facies automatically in a 3D seismic volume. // I used the F3 block from the Dutch North Sea. "
       "// I normalised the amplitudes, // cut the sections into small patches, // used augmentation like flipping and small shifts, // "
       "trained and compared CNN models, // tuned them, and visualised the predicted facies on sections.")
s += Q("What are the facies in F3?",
       "The public benchmark has six classes: // Upper, Middle and Lower North Sea groups, // Rijnland and Chalk, // Scruff, // and "
       "Zechstein.")
s += Q("Why patches?",
       "A full section is too large for the network and there are few labelled volumes. // Patches give many training examples, // and "
       "each patch is labelled by its centre pixel or as a whole.")
s += Q("What is the main risk in splitting F3 data?",
       "Leakage: // neighbouring inlines are almost identical. // If training and test patches come from adjacent lines, the score is too "
       "high. // The test region must be separate — // the same lesson as spatial cross-validation.")
s += Q("What is a CNN, simply?",
       "A neural network that slides small filters over an image // to detect edges, textures and shapes, // and combines them in deeper "
       "layers to recognise patterns — here, seismic reflection patterns.")
s += Q("Which metrics did you use?",
       "[Say yours] — // pixel accuracy, class accuracy, and often mean intersection-over-union, // because some facies are thin and rare.")

# ================================================================== PART 13
s += section(13, "CV defence H — Smart India Hackathon (Sep 2025)",
             "CV: AI-powered Smart Crop Advisory Platform; EfficientNetB3, 95.85% training accuracy; multilingual speech in 3 "
             "languages; FastAPI backend orchestrating 2 AI models, LLM queries and multimodal pipelines.")
s.append(VER("Your validation/test accuracy, the 3 languages, your exact role. If your longer CV calls this KrishiSahayak with "
             "LLaMA 3.x, F1 0.85+ and 12% yield uplift, use <b>those</b> exact numbers and be ready to explain how yield uplift was measured."))
s += Q("Tell us about your hackathon project.",
       "In the Smart India Hackathon we built an AI crop-advisory platform for farmers. // A fine-tuned EfficientNetB3 model detects pests "
       "from crop images, // a speech module lets farmers talk in three languages, // and an LLM gives advice. // I built the FastAPI "
       "backend that connects the two AI models, the LLM queries and the image and voice inputs.")
s += Q("95.85% is training accuracy. What about validation?",
       "Good point — training accuracy alone can hide overfitting. // Our validation accuracy was [your number]. // I learned to always "
       "report the held-out score, // which is why in my gold prototype I report spatial cross-validation, not training scores.")
s += Q("Why EfficientNetB3?",
       "EfficientNet scales depth, width and image resolution together, // so it gives good accuracy for its size. // B3 was a balance "
       "between accuracy and speed for a mobile-friendly app, // and transfer learning from ImageNet helped with a limited dataset.")
s += Q("What is FastAPI and why use it?",
       "A Python web framework for building APIs. // It is fast, supports asynchronous requests, and checks input data automatically. "
       "// It let the app send an image or voice clip and get the models’ results back.")
s += Q("What did you learn that applies to Sun Valley?",
       "How to join several models and data types into one decision-support tool for non-experts — // which is what your targeting system "
       "does for geologists and investors.")

# ================================================================== PART 14
s += section(14, "CV defence I — coursework, skills and tools",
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
       "// which helped in my F3 work.",
       verify="Say exactly what you did in OpendTect.")
s += Q("What is LangChain?",
       "A Python framework for building LLM applications — // connecting prompts, models, documents and tools. // I used it for the LLM "
       "part of our hackathon project.",
       verify="Confirm where you used LangChain.")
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
s += section(15, "CV defence J — projects in your study guide",
             "Use this part ONLY if these appear on the CV Sun Valley received. They are not on the ‘Core’ CV you uploaded.")
s.append(VER("Check which CV they have. Never talk about a project they cannot see on paper unless they ask about your other work."))
s += Q("Explain KrishiSahayak.",
       "KrishiSahayak was our smart crop-advisory platform. // It used LLaMA 3.x and vision models // to combine crop images and farmer "
       "questions into advice. // It reached an F1 score above 0.85, // and in a small pilot we saw about 12 percent yield uplift. // The "
       "connection to Sun Valley is decision support: // combining several information sources into a clear recommendation.",
       "The yield number came from [describe the pilot honestly: how many farmers, compared with what]. // I would not claim it as a "
       "controlled scientific result.",
       verify="How the 12% uplift and F1 were measured.")
s += Q("Explain your GoogleNet bean-leaf project.",
       "I classified bean leaves as healthy or diseased with GoogleNet in PyTorch. // GoogleNet, or Inception v1, runs filters of "
       "different sizes in parallel, // so it sees small and large patterns at once. // I used transfer learning and augmentation.")
s += Q("Explain your audio CNN project.",
       "I converted audio to spectrograms — time against frequency — // and trained a CNN to recognise the reciter. // The geology link is "
       "weak, but the skills are the same: preprocessing, features, training and evaluation.")
s += Q("Explain your multilingual invoice extractor.",
       "I used Gemini Pro Vision to read invoices in different languages // and extract fields like date, amount and vendor into structured "
       "data. // This is directly relevant to your Global Deposit Library: // turning long technical reports into a structured database. "
       "// But geological extraction is harder — terms, units and context — so it needs verification against the source.")
s += Q("What was your RLHF / AI evaluation work?",
       "I evaluated AI responses for accuracy, relevance, instruction-following and hallucination. // That taught me not to trust LLM "
       "output blindly — // which matters when extracting facts from NI 43-101 reports.")
s += Q("What are MLflow, CatBoost, Statsmodels, TensorFlow, Keras, JAX?",
       "MLflow tracks experiments — parameters, metrics and models — for reproducibility. // CatBoost is gradient boosting that handles "
       "categorical features well. // Statsmodels is for statistical models and tests. // TensorFlow, Keras and JAX are deep-learning "
       "frameworks; I mostly use PyTorch.")
s += Q("What is VAS profiling?",
       "[Give the exact meaning from your training notes.]",
       verify="Do not guess what VAS stands for. Your Core CV says Vertical Electrical Sounding — prefer that wording.")

# ================================================================== PART 16
s += section(16, "The Sun Valley project explained", "Answer to “What do you understand about our project?”")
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
s += section(17, "Your prototype — the full presentation",
             "About 8–10 minutes. Read straight through if they let you. Stop after each block and check: “Shall I continue?”")
s.append(CUE("Optional: share gold-exploration.streamlit.app (Map tab) while you speak."))
s.append(P("1. The idea", "h3"))
s.append(SAY("To prepare, I built a working prototype of your workflow. // A gold system leaves a footprint much larger than the "
             "orebody. // Hot water rises along faults, // it changes the rocks — adding potassium and destroying magnetite — // and some "
             "gold, arsenic and antimony leak into the soil. // My system looks for these clues and ranks the land."))
s.append(P("2. The data", "h3"))
s.append(SAY("Your data room is internal, so I generated a realistic synthetic district: // thirty by thirty kilometres, in UTM zone 16 "
             "North, the Nicaragua projection. // It has your six layers: // magnetics, radiometrics, soil geochemistry, faults, historical "
             "workings, and drill holes for checking only. // I placed thirty deposits; ten are blind — deep, with almost no soil signal "
             "and no workings — // and they are never used anywhere, so they are a fair test. // I also added real problems: duplicates, "
             "mixed units, values below detection, one campaign in latitude–longitude, a survey gap, and biased soil sampling."))
s.append(P("3. Clean and grid", "h3"))
s.append(SAY("GeoClean removed 88 duplicates, // converted 7,833 gold values from ppb to ppm, // reprojected 1,008 samples into UTM, // "
             "and replaced values below detection — about nineteen percent of gold — with half the detection limit, with a flag. // Then I "
             "cut the licence into 250-metre squares: 14,400 squares. // Positive labels are squares near old workings — 65 squares. // "
             "Negatives are random squares more than 2 km away, ten per positive."))
s.append(P("4. Features", "h3"))
s.append(SAY("Each square gets 23 numbers. // Pathway: distance to faults and fault intersections, and their density. // Trap: rock type "
             "and favourability. // Alteration — my geophysics part: // RTP, a magnetic residual, the tilt derivative after 200 metres of "
             "upward continuation, // potassium, thorium, K over Th, and potassium above the normal for each rock. // Leakage: gold, arsenic "
             "and antimony z-scores, a PCA pathfinder factor, and a coverage flag."))
s.append(P("5. Three models", "h3"))
s.append(SAY("One: machine learning — I compared logistic regression, Random Forest, ExtraTrees and LightGBM, // with twenty bootstrap "
             "models for uncertainty and SHAP for explanations. // Two: fuzzy logic — each clue becomes zero to one, // combined with the "
             "fuzzy gamma operator, gamma 0.85. // No soil samples means 0.5, unknown, not zero. // Three: analogue similarity — each square "
             "compared with five deposit-type models in a small Library."))
s.append(P("6. Honest validation", "h3"))
s.append(SAY("With a random split, ExtraTrees scored 0.993 — almost perfect. // With spatial blocks of five kilometres, it scored 0.939. // "
             "The difference is because neighbouring squares are almost identical. // The fuzzy and analogue models scored 0.924 each without "
             "any training. // Nine of ten blind deposits fell in the top ten percent of the area. // Hide-and-rediscover found about two of "
             "three hidden districts. // And good drill holes scored around the 97th percentile, poor ones around the 58th."))
s.append(P("7. Combine and targets", "h3"))
s.append(SAY("The three scores are turned into percentile ranks and averaged, weighted by validation skill — about one third each. // "
             "Confidence is their agreement plus ML certainty. // The top three percent of the area becomes fifteen targets — eight "
             "brownfield, seven greenfield — // each with location, drill direction from the nearest fault, depth window, evidence, analogues "
             "and red flags. // Target 5, for example, is greenfield and blind: strong potassium alteration near a fault but little soil "
             "gold, // so drill towards 37 degrees at minus 55, 150 to 400 metres."))
s.append(P("8. Limits and close", "h3"))
s.append(SAY("The limits: synthetic data, labels biased to easy deposits, uneven soils, a 2D model, a small Library. // On your real data "
             "I would start by understanding the data room with your geologists. // That is the whole workflow — happy to show the app or go "
             "deeper into any part."))

# ================================================================== PART 18
s += section(18, "Live demo script", "Share only the browser tab. 5 minutes.")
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
s += section(19, "Project cross-questions")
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
s += Q("What would you improve first?",
       "Kriging for soils, checking RTP at low latitude, tuning fuzzy rules with geologists, stricter confidence, and a real LLM-built Library.")

# ================================================================== PART 20
s += section(20, "Technical questions — geology")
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
s += section(21, "Technical questions — geophysics")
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
s += Q("What is Euler deconvolution?",
       "A method that estimates source positions and depths from the field and its derivatives, // using a structural index for the source shape.")
s += Q("What is an aeromagnetic survey?",
       "A magnetometer flown on a plane or helicopter along parallel lines at fixed height and spacing, // with tie lines to level the data.")
s += Q("GM counter vs gamma-ray spectrometer?",
       "A GM counter gives total counts. // A spectrometer measures gamma energies and separates K, U and Th.")
s += Q("SP vs resistivity?",
       "SP is passive — natural voltages. // Resistivity is active — we inject current and measure voltage.")
s += Q("What is IP?",
       "Induced polarisation: after switching off the current, the voltage decays slowly where minerals store charge — chargeability. // "
       "Disseminated sulphides give high chargeability.")
s += Q("What is EM surveying?",
       "A transmitter creates a changing magnetic field, // which induces currents in conductors underground; // their secondary field is "
       "measured. // It maps conductivity.")
s += Q("Which geophysics would you add to the gold project?",
       "IP and resistivity for sulphides and silicified veins, // gravity for structure, // and magnetic inversion for depth.")

# ================================================================== PART 22
s += section(22, "Technical questions — machine learning, GIS and LLMs")
s += Q("Features vs labels?",
       "Features are the inputs — like distance to fault. // Labels are the answers to learn — here, old workings = 1.")
s += Q("What is feature engineering?",
       "Turning raw data into meaningful numbers for the model — // for example, turning fault lines into distance-to-fault for every square. "
       "// It needs geology so the features mean something.")
s += Q("Random Forest, simply?",
       "Many decision trees, each trained on a random sample with random features, // and they vote. // The vote is more stable than one tree.")
s += Q("Gradient boosting, simply?",
       "Trees built one after another, each fixing the previous errors. // XGBoost, LightGBM and CatBoost are examples. // Powerful, but can "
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
s += Q("What is RAG? Embeddings?",
       "RAG retrieves relevant documents and gives them to the LLM as context, with sources. // Embeddings turn text into vectors so similar "
       "texts can be found. // But similar words do not always mean similar geology.")

# ================================================================== PART 23
s += section(23, "Scenario questions — “What would you do if…”")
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
       "Early in my studies I took on too many projects and my grades suffered. // I learned to plan and prioritise, // and now I finish what I "
       "start, step by step.")
s += Q("How do you handle pressure / deadlines?",
       "I break the work into small steps and finish the most important first. // This prototype is an example — two days, step by step, with "
       "checks at each stage.")
s += Q("Where do you see yourself in five years?",
       "Working on data-driven exploration — // building tools that help geologists and investors decide where to explore, // with strong "
       "geophysics and machine-learning skills.")
s += Q("Are you comfortable with fieldwork / travel?",
       "Yes. // I have done geophysical and geological field training, // and I understand the care fieldwork needs.")
s += Q("Can you work remotely? Availability?",
       "Yes, I am comfortable working remotely with Python, Git and online tools. // I am available from [your start date], about [hours] per week.",
       verify="Your real start date and hours (Part 0, item 12).")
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
           "I enjoyed discussing [one topic from the interview, e.g. spatial validation / the Nicaragua data].<br/><br/>"
           "The prototype I showed is available here: gold-exploration.streamlit.app. I would be very glad to contribute on the "
           "geology and geophysics side and to learn from your team.<br/><br/>"
           "Kind regards,<br/>Md Ghulam Yezdani<br/>BS–MS Exploration Geophysics, IIT Kharagpur<br/>[phone] · [email]", "say"))

# ================================================================== PART 27
s += section(27, "One-page memory card", "Keep this open during the interview.")
s.append(table([
    ["Topic", "Remember"],
    ["You", "4th-year BS–MS Exploration Geophysics, IIT KGP · field: seismic, MASW, GM counter, SP, resistivity/VES · Odisha mapping"],
    ["Andaman", "WGM2012 + GEBCO · UTM · basement ≈ 2.5 km · Moho ≈ [__] km · HGM, tilt, shape index · 2D weighted compact inversion (MATLAB)"],
    ["Payakaraopeta", "Free-air & Bouguer · 3rd-order polynomial regional · IGRF · Hilbert transform · RTP"],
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

doc = SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm,
                        bottomMargin=17 * mm, title="Complete Interview Script — Sun Valley", author="Md Ghulam Yezdani")
doc.build(s, onFirstPage=cover, onLaterPages=later)
print("ok")
