"""Extra depth for the detailed interview script — focused version.

Only content about the CV and the gold exploration project we built. No heavy formulas, no future/speculative ideas,
no topics outside the CV and the project.

build(h) returns:
  PRE[title]   -> flowables placed right after a section header (explanations first)
  POST[title]  -> flowables placed at the end of that section (more questions + gold link)
  NEW_BEFORE[title] -> list of (title, subtitle, flowables) new parts inserted before that section
"""


def build(h):
    P, SAY, MORE, CUE, bullets, Q, table, LEARN, LINK, W, mm = (
        h.P, h.SAY, h.MORE, h.CUE, h.bullets, h.Q, h.table, h.LEARN, h.LINK, h.W, h.mm)
    PRE, POST, NEW_BEFORE = {}, {}, {}

    # ============================================================ Introduce yourself
    POST["Introduce yourself"] = [
        P("30-second version (if they say “very briefly”)", "h2"),
        SAY("I am Ghulam Yezdani, // a fourth-year BS–MS student of Exploration Geophysics at IIT Kharagpur. // I work at the meeting "
            "point of geophysics and machine learning — // field surveys, gravity and magnetic processing, inversion, // and ML on well "
            "logs and seismic data. // For this interview I built a working prototype of your gold targeting workflow."),
        P("Common follow-ups to your introduction", "h2"),
        *Q("Which part of your background is most relevant to us?",
           "Three parts together: // my potential-field processing — RTP, tilt, upward continuation, inversion — // because your "
           "magnetic layer needs exactly that; // my radiometric field work, because of your K and Th layer; // and my machine-learning "
           "projects, because the ML engine needs a careful pipeline and honest validation."),
        *Q("Have you done an industry internship before?",
           "This would be my first industry internship. // My practical experience comes from field training and my projects, // and I "
           "prepared for this one by building a working prototype of your workflow."),
    ]

    # ============================================================ Motivation
    POST["Motivation questions"] = [
        *Q("What is mineral exploration, in simple words?",
           "Finding new mineral deposits that can be mined profitably. // It works like a funnel — from a large region down to a few drill "
           "holes. // At each step we use geology, geophysics and geochemistry to drop the poor areas and focus money on the best ones."),
        *Q("Why is targeting so important for an investor?",
           "Drilling is the most expensive step, and most holes miss. // Better targeting means fewer wasted holes // and decisions that can be "
           "explained to investors and partners."),
        *Q("What do you think is the biggest challenge in this project?",
           "Labels. // We only know where gold was found, never where it is truly absent, // and old workings are biased towards easy, "
           "outcropping deposits. // That is why the fuzzy-logic and analogue engines matter — they do not depend on those labels."),
    ]

    # ============================================================ CV — Education
    PRE["CV — Education"] = [
        LEARN("What your degree gives you", [
            "Geophysics uses physics to see under the ground without digging: gravity (density), magnetics (magnetite), seismic "
            "(elastic waves), electrical (resistivity), radiometrics (natural radioactivity) and borehole logs.",
            "Each method measures one <b>physical property</b>; interpretation links it to <b>geology</b>. In gold exploration the link "
            "is alteration: magnetite destroyed → magnetic low; potassium added → radiometric K high.",
        ]),
    ]
    POST["CV — Education"] = [
        *Q("What is the difference between geology and geophysics?",
           "Geology studies rocks directly — what they are and how they are arranged. // Geophysics measures physical fields — gravity, "
           "magnetism, waves, electricity — to infer the geology we cannot see. // In exploration they work together: geophysics finds the "
           "anomaly, geology explains it."),
        *Q("Why a dual degree instead of a four-year B.Tech?",
           "The dual degree gives the bachelor’s foundation plus master’s-level depth and a thesis in five years. // It suits me because I "
           "want to work in applied geophysics with data science."),
        *Q("How do you balance coursework with so many projects?",
           "I plan the week around fixed academic deadlines first, // then give the remaining time to one project at a time, // and I break "
           "big projects into small steps I can finish."),
        LINK("Your degree covers the physical properties the gold system uses: <b>magnetics</b> (the RTP layer), <b>radiometry</b> (the K "
             "and Th layer) and <b>signal processing</b> — the maths behind the filters we used on the magnetic data (upward continuation, "
             "tilt)."),
    ]

    # ============================================================ CV — Geophysical field training
    PRE["CV — Training: geophysical field training"] = [
        LEARN("Seismic refraction", [
            "When a wave meets a faster layer below, part of it bends and travels along the boundary, then returns to the surface. "
            "Geophones record the first arrival times. On a <b>travel-time graph</b>, each straight line belongs to one layer: a "
            "steeper line means a slower layer. The break between lines and where the deeper line starts give the <b>depth</b>.",
            "Limits: velocity must increase with depth — a slow layer under a fast one is a <b>hidden layer</b> and cannot be seen. "
            "<b>Rayfract</b> builds a 2D velocity image (tomography) instead of assuming flat layers.",
        ]),
        LEARN("MASW", [
            "Surface waves of different frequencies reach different depths — low frequencies go deeper — and travel at different "
            "speeds. This is <b>dispersion</b>. We record them with many geophones, draw velocity against frequency, and invert that "
            "curve to get <b>shear-wave velocity (Vs) with depth</b>, which shows how stiff the ground is.",
        ]),
        LEARN("Radiometric profiling", [
            "Rocks contain small amounts of radioactive <b>potassium, uranium and thorium</b>. A <b>GM counter</b> counts all radiation "
            "together (total count). A <b>gamma-ray spectrometer</b> separates K, U and Th. Radiation comes only from the top few tens "
            "of centimetres, so the method maps the <b>surface</b>.",
            "Alteration (sericite, adularia) adds potassium while thorium hardly moves — so the <b>K/Th ratio</b> highlights alteration "
            "and reduces the effect of rock type.",
        ]),
        LEARN("Self-potential and resistivity", [
            "<b>SP</b> is passive: it measures natural voltages in the ground. They come from water flow, from differences in water "
            "chemistry, and from sulphide bodies that act like a natural battery (usually a negative anomaly over the top). "
            "<b>Cu–CuSO₄ electrodes</b> are non-polarising, so they do not create false voltages.",
            "<b>Resistivity</b> is active: we inject current through two electrodes and measure the voltage between two others, then "
            "calculate <b>apparent resistivity</b> using the electrode layout. Wider spacing sends current deeper. Wet, clay-rich or salty "
            "rock is conductive; dry, solid rock and quartz veins are resistive.",
            "<b>VES</b> widens the spacing at one centre → resistivity changing with depth. <b>Profiling</b> keeps the spacing and moves "
            "along a line → changes from place to place.",
        ]),
    ]
    POST["CV — Training: geophysical field training"] = [
        P("More cross-questions", "h2"),
        *Q("What is the critical angle?",
           "The angle at which the wave travels exactly along the boundary between two layers. // It only exists when the lower layer is "
           "faster."),
        *Q("How do you get layer depth from a refraction survey?",
           "From the travel-time graph: // the velocities come from the slopes of the lines, // and the depth comes from where the deeper "
           "layer’s line starts — its intercept time — together with those velocities."),
        *Q("What is a hidden layer?",
           "A slower layer lying under a faster one. // No wave travels along its top, so refraction cannot see it."),
        *Q("P-wave vs S-wave?",
           "P-waves push and pull in the direction of travel; they are faster and pass through fluids. // S-waves shake sideways; they are "
           "slower and cannot pass through fluids."),
        *Q("How do you improve the signal in a noisy seismic record?",
           "Stack several hammer blows at the same point, // make sure geophones are firmly planted, // and record at quiet times."),
        *Q("Why does MASW use many geophones?",
           "To measure how the surface waves change speed with frequency across the spread — // that dispersion is what gives us the "
           "velocity profile."),
        *Q("How deep does radiometrics see?",
           "Only the top few tens of centimetres. // So it maps surface rock, soil and weathering, // and must be read together with geology."),
        *Q("What is apparent resistivity?",
           "The resistivity the ground would have if it were uniform, // calculated from the measured current, voltage and electrode layout. // "
           "In layered ground it is a mix of the layers."),
        *Q("Which array would you use for what?",
           "Schlumberger is efficient for vertical sounding; // Wenner gives a strong signal for profiling."),
        *Q("What safety and quality steps did you follow in the field?",
           "Checking electrode contact and cables before injecting current, // keeping people away from live electrodes, // recording station "
           "positions carefully, // and repeating readings when values looked odd."),
        LINK("• <b>Radiometric profiling</b> → you understand the <b>K and Th layer</b> and why K/Th flags alteration — two of our features "
             "are <b>k_th_ratio</b> and <b>k_residual</b>.<br/>"
             "• <b>Resistivity and SP</b> → you understand how alteration and veins change electrical properties.<br/>"
             "• <b>Field discipline</b> → data quality: exactly what our GeoClean step does with duplicates, units and coordinates."),
    ]

    # ============================================================ CV — Geological field training
    PRE["CV — Training: geological field training"] = [
        LEARN("Structures and why they control gold", [
            "Faults form under stress: pulling apart gives <b>normal</b> faults, squeezing gives <b>reverse</b> faults, sideways "
            "movement gives <b>strike-slip</b> faults.",
            "Gold-bearing fluids flow where rock is <b>broken and open</b>: fault intersections, bends, places where a fault steps and "
            "opens space, fracture networks, and contacts between different rocks.",
            "Recognising a fault in the field: offset layers, <b>slickensides</b> (polished, scratched surfaces), broken rock "
            "(<b>breccia</b>) or clay <b>gouge</b>, and sudden changes in rock type.",
            "<b>Strike and dip</b> describe a plane; the dip direction is at right angles to the strike. We use them to decide the "
            "drilling direction, so a hole crosses a vein at a good angle.",
        ]),
        LEARN("Beach profiling and rivers", [
            "A <b>beach profile</b> is the shape of the beach from land to water; repeating it over time shows erosion or growth. Rivers "
            "leave <b>paleochannels</b> — old, filled-in channels — and <b>stratigraphy</b> reads the order of layers (oldest at the bottom).",
        ]),
    ]
    POST["CV — Training: geological field training"] = [
        P("More cross-questions", "h2"),
        *Q("How do you recognise a fault in the field?",
           "Offset of layers or veins, // slickensides — polished, scratched surfaces — // broken rock called breccia, or clay gouge, // and "
           "sudden changes in rock type along a line."),
        *Q("What are slickensides?",
           "Smooth, polished fault surfaces with scratches, made when blocks rubbed past each other. // The scratches show the direction of "
           "movement."),
        *Q("Bedding vs foliation?",
           "Bedding is the original layering of sedimentary rocks. // Foliation is a new layering made by pressure and metamorphism, like in "
           "schist."),
        *Q("Why do fault bends and intersections matter for gold?",
           "Where a fault bends or two faults cross, the rock breaks more and space can open. // Fluids flow there, pressure drops, and minerals "
           "— including gold — can be deposited."),
        *Q("How do you plot a strike and dip on a map?",
           "Draw a short line in the strike direction at the station, // add a small tick on the dip side, // and write the dip angle next to it."),
        *Q("What is the principle of superposition?",
           "In undisturbed layers, the oldest is at the bottom and the youngest on top."),
        *Q("How do field observations become data for a model?",
           "Every observation gets coordinates, a type and its measurements — // for example a fault with strike and dip. // Then we compute "
           "features from them on the model grid, like distance to the nearest fault."),
        LINK("Your structural skills feed the <b>structures-and-veins layer</b> and the <b>pathway</b> clues: faults → our features "
             "<b>dist_fault, fault_density, dist_intersection, intersection_density</b>; strike and dip → each target’s <b>drill "
             "direction</b>; contacts → <b>dist_contact</b> and host-rock favourability (the <b>trap</b> clues)."),
    ]

    # ============================================================ CV — Lithofacies
    PRE["CV — Project 1: ML lithofacies classification (Jun–Jul 2026)"] = [
        LEARN("Well logs in simple words", [
            "<b>Gamma ray</b>: natural radioactivity — high in shale, low in clean sand and carbonate. <b>Resistivity</b>: high in tight "
            "rock or hydrocarbons, low with salty water or clay. <b>Neutron–density porosity</b>: how much pore space, and lithology "
            "effects. <b>Photoelectric factor (PE)</b>: depends on the minerals, so it separates sandstone, limestone and dolomite. Plus a "
            "<b>marine / non-marine indicator</b> and the <b>relative position</b> in the formation.",
        ]),
        LEARN("The ML pipeline", [
            "Explore the data → clean and <b>normalise</b> → engineer features → train several models → evaluate with accuracy, "
            "<b>macro F1</b> and the <b>confusion matrix</b> → tune hyperparameters → read <b>feature importance</b>.",
            "<b>Macro F1</b> is the average of the F1 score of each facies, so rare facies count as much as common ones.",
        ]),
    ]
    POST["CV — Project 1: ML lithofacies classification (Jun–Jul 2026)"] = [
        P("More cross-questions", "h2"),
        *Q("Why normalise the logs?",
           "Logs have very different ranges — gamma ray in tens to hundreds, PE around one to six. // Without scaling, the large numbers would "
           "dominate some models. // Scaling puts them on the same footing."),
        *Q("How do you tune hyperparameters properly?",
           "Only inside cross-validation — grid or random search — // never by looking at the test set, // otherwise the test score becomes "
           "optimistic."),
        *Q("What does a high accuracy but low macro F1 tell you?",
           "The model is good on common facies but poor on rare ones. // Accuracy hides that; macro F1 shows it."),
        *Q("What are precision and recall for one facies?",
           "Precision: of the samples predicted as that facies, how many really are. // Recall: of the real samples of that facies, how many we "
           "found."),
        *Q("Why do neighbouring facies get confused?",
           "Their log responses overlap — // a coarse and a fine siltstone look very similar on logs."),
        LINK("The <b>same pipeline</b> as our gold ML engine: clean → scale → features → several models → honest validation → importance. "
             "Two lessons carry over directly: use <b>macro F1 / PR-AUC</b> when one class is rare (gold cells are rare), and <b>hold out "
             "whole wells</b> — in the gold project we hold out whole <b>5 km blocks</b>."),
    ]

    # ============================================================ CV — F3
    PRE["CV — Project 2: F3 Netherlands seismic facies (Jul 2026)"] = [
        LEARN("Seismic facies in simple words", [
            "Seismic reflections appear where rock properties change. <b>Seismic facies</b> are areas with a typical reflection pattern — "
            "continuous, chaotic, parallel — which tell us how the sediments were deposited. The <b>F3 block</b> (Dutch North Sea) is a "
            "public dataset with six labelled units: Upper, Middle and Lower North Sea groups, Rijnland/Chalk, Scruff and Zechstein.",
            "A <b>CNN</b> learns small filters that detect patterns in images and combines them into larger patterns. We cut sections into "
            "<b>patches</b>, <b>augment</b> them (flips, small shifts) to get more varied examples, train, and evaluate per facies.",
        ]),
    ]
    POST["CV — Project 2: F3 Netherlands seismic facies (Jul 2026)"] = [
        P("More cross-questions", "h2"),
        *Q("Why do reflections happen?",
           "Where density or seismic velocity changes between layers, part of the wave bounces back. // So reflections mark changes in rock "
           "properties."),
        *Q("Why normalise seismic amplitudes?",
           "Amplitudes vary with depth and processing. // Normalising lets the network focus on patterns, not absolute values."),
        *Q("What is data augmentation and why use it?",
           "Making new training examples by small changes — flips, shifts, noise. // It gives the network more variety and reduces overfitting."),
        *Q("How do you handle thin, rare facies?",
           "Give rare classes more weight during training, // sample their patches more often, // and judge with per-class metrics, not only "
           "overall accuracy."),
        LINK("The key lesson is <b>spatial leakage</b>: in F3, neighbouring inlines are almost copies of each other — exactly like neighbouring "
             "250 m cells in the gold project. The cure in both cases is a <b>separate test region</b> — in the gold project, <b>spatial "
             "block cross-validation</b>."),
    ]

    # ============================================================ CV — Andaman
    PRE["CV — Project 3: Andaman–Nicobar subduction zone (MATLAB)"] = [
        LEARN("Gravity and the subduction zone", [
            "Gravity changes with the mass underground: denser rock → slightly higher gravity. Anomalies are measured in <b>milligals</b>. "
            "Across a subduction zone gravity is <b>low over the trench</b> (deep water, light sediments) and <b>higher over the "
            "fore-arc and arc</b>.",
            "<b>Basement</b> = top of the old crystalline crust under the sediments. <b>Moho</b> = boundary between crust and mantle.",
        ]),
        LEARN("Spectral depth, filters and edge detection", [
            "The <b>power spectrum</b> splits the gravity map into wavelengths. Deep sources make only long wavelengths; shallow sources "
            "add short ones. On the spectrum this shows as straight segments — the <b>steeper</b> the segment, the <b>deeper</b> the "
            "source. That gave basement ≈ 2.5 km and Moho ≈ 25 km.",
            "<b>Upward continuation</b> shows the field as if measured higher up — shallow, short features fade and the deep regional "
            "field remains. <b>HGM</b> (horizontal gradient) peaks over steep boundaries. <b>Tilt angle</b> balances strong and weak "
            "anomalies; its zero line follows edges. <b>Shape index</b> labels local shapes — basin, valley, ridge, dome.",
        ]),
        LEARN("Inversion", [
            "Forward modelling: density model → gravity. <b>Inversion</b>: gravity → density model. Many models fit the same data "
            "(<b>non-uniqueness</b>), so we add rules: <b>depth weighting</b> stops all the mass from being placed near the surface, and "
            "<b>compactness</b> prefers solid, sharp bodies. The result resolved the slab geometry.",
        ]),
    ]
    POST["CV — Project 3: Andaman–Nicobar subduction zone (MATLAB)"] = [
        P("More cross-questions", "h2"),
        *Q("What is a milligal?",
           "A small unit of gravity used for anomalies. // Geological anomalies are usually a few to a few hundred milligals."),
        *Q("What gravity pattern do you expect across a subduction zone?",
           "A low over the trench, because of deep water and light sediments, // a high over the fore-arc and arc, // and the dense slab adds a "
           "broad high on the arc side."),
        *Q("How did you choose the segments on the power spectrum?",
           "I looked for clear changes in slope: // the steep part at long wavelengths for the deep interface, // the next part for the "
           "shallower one, // and ignored the noisy short-wavelength end."),
        *Q("What happens if you upward-continue too much?",
           "Almost everything except very deep, broad features disappears, // so you can lose the structures you care about."),
        *Q("Why is the vertical derivative noisy?",
           "It boosts short wavelengths the most — // and that is where noise lives."),
        *Q("Tilt angle vs HGM — which is better?",
           "HGM shows strong edges but weak ones disappear. // Tilt shows weak and strong edges equally. // I used both."),
        *Q("What is regularisation in inversion?",
           "Extra rules that prefer simple, geologically sensible models, // so we choose one stable answer among the many that fit."),
        *Q("How do you know your inversion result is reasonable?",
           "It fits the data, // the densities are realistic, // and the shapes agree with geology — a slab dipping under the arc and a sensible "
           "Moho depth."),
        LINK("The strongest technical match to our gold system: the same tools you used here — <b>upward continuation, vertical derivative, "
             "tilt angle, HGM</b> — are used in our prototype on the RTP magnetic map (<b>tilt</b> after 200 m upward continuation; "
             "<b>magnetic residual</b> = RTP minus a smooth regional field). Edge detection maps faults for the <b>pathway</b> clues."),
    ]

    # ============================================================ CV — Payakaraopeta
    PRE["CV — Project 4: Subsurface Mapping Using Gravity and Magnetic Anomalies"] = [
        LEARN("Gravity processing in order", [
            "Remove instrument <b>drift</b> (repeat base readings) → <b>latitude</b> correction → <b>free-air</b> correction for height → "
            "<b>Bouguer</b> correction for the rock between station and datum → <b>terrain</b> correction. The result, the <b>Bouguer "
            "anomaly</b>, shows density changes in the crust. A smooth <b>3rd-order polynomial</b> surface is the regional; subtracting "
            "it leaves the local <b>residual</b>.",
        ]),
        LEARN("Magnetic processing in order", [
            "Earth’s field is inclined (steep near the poles, flat near the equator), so a magnetic body gives a <b>two-part anomaly</b> "
            "(a high and a low) shifted from the body. Steps: <b>diurnal</b> correction (daily changes) → <b>IGRF</b> removal (Earth’s "
            "main field) → <b>RTP</b> (makes the field vertical so anomalies sit over their sources; difficult near the magnetic equator).",
            "The <b>Hilbert transform</b> links the horizontal and vertical changes of the field; together they give the <b>analytic "
            "signal</b>, which peaks over the edges of magnetic bodies.",
        ]),
    ]
    POST["CV — Project 4: Subsurface Mapping Using Gravity and Magnetic Anomalies"] = [
        P("More cross-questions", "h2"),
        *Q("Why 2.67 g/cc as Bouguer density?",
           "It is the standard average density of the upper continental crust. // If local rocks are known to differ, a better value can be "
           "chosen."),
        *Q("What is instrument drift?",
           "Gravimeter readings slowly change with time even at the same place. // We return to a base station regularly and remove that change."),
        *Q("Why does a magnetic anomaly have a high and a low?",
           "Because the Earth’s field is inclined, // the magnetised body behaves like a tilted magnet, // giving a positive and a negative part."),
        *Q("What is remanent magnetisation and why does it matter?",
           "Magnetisation locked in when the rock formed. // It can point in another direction, // so RTP, which assumes the present field "
           "direction, can place the anomaly wrongly."),
        *Q("Polynomial regional vs upward continuation regional?",
           "A polynomial is a purely mathematical smooth surface; // upward continuation is physics-based. // I used the polynomial here and "
           "upward continuation in the Andaman project."),
        LINK("This is <b>exactly</b> the processing behind the gold project’s <b>RTP aeromagnetic layer</b>: IGRF and diurnal corrections → RTP → "
             "regional–residual separation. In our prototype the <b>magnetic residual</b> finds local lows from <b>magnetite destruction</b> "
             "around deposits, and the <b>analytic signal</b> you used is the safer choice near the magnetic equator, as in Nicaragua."),
    ]

    # ============================================================ CV — SIH
    PRE["CV — Competition: Smart India Hackathon (Sep 2025)"] = [
        LEARN("The technology in simple words", [
            "<b>EfficientNetB3</b> was fine-tuned: we started from a network already trained on millions of images and retrained it for "
            "pest classes. EfficientNet balances depth, width and image size, so it is accurate for its size.",
            "<b>Speech</b>: the farmer speaks in one of three languages → speech becomes text → the question and the prediction go to the "
            "<b>LLM</b> → the advice comes back.",
            "<b>FastAPI backend</b>: a Python web service with separate endpoints for images, voice and questions; it routes each request "
            "to the right model and returns the answer. It orchestrated the two AI models, the LLM queries and the multimodal pipeline.",
        ]),
    ]
    POST["CV — Competition: Smart India Hackathon (Sep 2025)"] = [
        P("More cross-questions", "h2"),
        *Q("What does fine-tuning mean?",
           "Taking a network already trained on a large image collection // and continuing its training on our pest images. // It needs much "
           "less data than training from scratch."),
        *Q("How do you reduce overfitting with images?",
           "Data augmentation, // stopping training when validation performance stops improving, // and fine-tuning a pre-trained network."),
        *Q("What is an API endpoint?",
           "A specific address of the backend that does one task — // for example, send an image, receive the predicted pest."),
        *Q("How did the backend combine two models and an LLM?",
           "Each request is routed by type: // images to the vision model, // voice to the speech model, // and the resulting text plus the "
           "prediction go to the LLM for advice."),
        LINK("The hackathon shows you can build a <b>decision-support tool</b> that joins several models and data types for non-experts — the "
             "same shape as the gold system (three engines + several data layers → one target card). The LLM experience connects to the "
             "<b>NI 43-101 extraction</b> step of the Library, and the app experience is how we delivered the prototype as a Streamlit app."),
    ]

    # ============================================================ CV — skills
    POST["CV — Coursework, skills and tools"] = [
        P("How your skills were used in the gold project", "h2"),
        table([
            ["Skill on your CV", "Where it is used in the gold project"],
            ["Python, NumPy, Pandas", "The whole pipeline: soil tables, the 14,400-cell grid, the feature table"],
            ["SciPy", "Distance to faults, interpolation of soils, smoothing for regional fields, Fourier filters for tilt"],
            ["scikit-learn", "Logistic regression, Random Forest, ExtraTrees, spatial cross-validation, PCA, DBSCAN, metrics"],
            ["Streamlit", "The live app — maps, target cards, validation, library"],
            ["Git / GitHub", "Version control; the app is deployed from GitHub"],
            ["MATLAB", "Your potential-field filters — the same ideas used on the magnetic data"],
            ["Gravity & magnetic methods", "RTP, magnetic residual, tilt derivative features"],
            ["Radiometry", "K, Th and K/Th features"],
            ["Machine learning", "The ML engine, validation and SHAP explanations"],
        ], [42 * mm, W - 42 * mm]),
        P("More cross-questions on skills", "h2"),
        *Q("Pandas vs NumPy?",
           "NumPy is for fast numerical arrays. // Pandas adds labelled tables with columns, grouping and joins — ideal for sample and assay tables."),
        *Q("How do you write reliable code?",
           "Small functions, // clear names, // unit tests for tricky rules — the prototype has eight tests, for example for ‘less than’ values "
           "and unit conversions — // and version control."),
    ]

    # ============================================================ CV — Awards
    POST["CV — Awards and achievements"] = [
        *Q("Which achievement are you most proud of?",
           "Being selected for the Reliance Foundation Scholarship from more than 58,000 applicants. // And, recently, building a full working "
           "prototype for this interview in two days."),
    ]

    # ============================================================ NEW: ML used in the CV and the gold project
    ml = [
        LEARN("Machine learning basics", [
            "<b>Supervised</b> learning learns from examples with answers (labels) — here, gold / not gold. <b>Unsupervised</b> learning "
            "finds structure without labels — we used <b>PCA</b> and <b>DBSCAN</b>.",
            "Train on one part of the data, test on a part the model never saw. <b>Cross-validation</b> repeats this with different held-out "
            "parts. <b>Overfitting</b> = memorising the training data and failing on new data.",
            "Metrics in words: <b>precision</b> — of the predicted positives, how many are right; <b>recall</b> — of the real positives, how "
            "many we found; <b>F1</b> — a balance of both; <b>ROC-AUC</b> — the chance a real positive scores above a negative; "
            "<b>PR-AUC</b> — focuses on the rare positives.",
        ]),
        P("The algorithms we used — one card each", "h2"),
        table([
            ["Algorithm", "How it works (simple)", "Where we used it"],
            ["Logistic regression", "Adds up weighted features and turns the total into a probability", "Gold project — simple baseline (0.883)"],
            ["Decision tree", "A chain of yes/no questions that split the data into purer groups", "The building block of RF, ExtraTrees, LightGBM"],
            ["Random Forest", "Many trees on random samples and random features; they vote", "Gold project (0.920); lithofacies-type problems"],
            ["ExtraTrees", "Like Random Forest, but the split points are also random", "Gold project — best model (0.939)"],
            ["LightGBM (gradient boosting)", "Trees added one after another, each fixing the previous errors", "Gold project (0.935)"],
            ["PCA", "Finds the main direction in which several variables change together", "Gold project — Au–As–Sb pathfinder factor"],
            ["DBSCAN", "Groups points that lie close to each other", "Gold project — groups workings into 15 districts"],
            ["CNN", "Learns image filters that detect patterns", "Your F3 seismic facies and SIH (EfficientNetB3) projects"],
            ["SHAP", "Shows how much each feature pushed one prediction up or down", "Gold project — key evidence of each target"],
        ], [32 * mm, 70 * mm, W - 102 * mm]),
        LEARN("Spatial data science words used in the project", [
            "<b>Spatial autocorrelation</b>: nearby places are alike. <b>Spatial block cross-validation</b>: hold out whole areas (5 km "
            "blocks). <b>IDW</b>: interpolation where nearer samples count more. <b>Positive–unlabelled</b> problem: we only know where "
            "gold was found; everything else is unknown, not ‘barren’.",
        ]),
        LEARN("LLM extraction, as used in our Library step", [
            "The LLM reads the geology, deposit-type and resource sections of an NI 43-101 report and fills a fixed form (structured "
            "output) with a page number for each fact. ‘Unknown’ is allowed, so it does not invent values; a person checks a sample.",
        ]),
        P("Cross-questions on the algorithms", "h2"),
        *Q("Why does a Random Forest use random feature subsets?",
           "So the trees are different from each other. // Averaging many different trees reduces errors much more than averaging similar ones."),
        *Q("What is the difference between Random Forest and ExtraTrees?",
           "Both use many trees and voting. // ExtraTrees also picks the split points randomly, // which makes it even less likely to overfit — "
           "useful with only 65 gold cells."),
        *Q("What does the learning rate do in LightGBM?",
           "It makes each new tree’s correction smaller. // A smaller learning rate needs more trees but usually generalises better."),
        *Q("Why can boosting overfit more than Random Forest?",
           "Each new tree keeps chasing the remaining errors, including noise, // while Random Forest averages independent trees."),
        *Q("Why are tree models good for exploration data?",
           "They handle mixed features — distances, ratios, rock types — // capture non-linear effects and interactions, // and work with SHAP "
           "for explanations."),
        *Q("What are Shapley values in simple words?",
           "Imagine the features as a team sharing a prize — the prediction. // Each feature’s share is its average extra contribution. // The "
           "shares add up to the prediction."),
        *Q("Why use DBSCAN to group workings?",
           "Because we do not know how many districts there are, // and DBSCAN groups points simply by how close they are — // workings within "
           "2.5 km end up in the same district."),
        *Q("Are your scores probabilities?",
           "No — they are rankings. // Because we only know positives, I read the scores as ‘more or less favourable’, not as a percent chance "
           "of gold."),
    ]
    NEW_BEFORE["Gold project — the Sun Valley system explained"] = [
        ("Core concepts — the machine learning we used",
         "Only the algorithms and ideas used in your CV projects and in our gold prototype.", ml),
    ]

    # ============================================================ Gold project — system explained (extra)
    POST["Gold project — the Sun Valley system explained"] = [
        LEARN("Why each of the six layers is in the model", [
            "<b>RTP aeromagnetics</b> — alteration destroys magnetite → local magnetic low; also maps faults.",
            "<b>Radiometrics (K, Th)</b> — alteration adds potassium; K/Th removes the rock-type effect.",
            "<b>Soil Au, As, Sb</b> — the system leaks these elements to the surface; As and Sb spread wider than gold.",
            "<b>Structures and veins</b> — fluid pathways and traps.",
            "<b>Historical workings</b> — where gold was found → positive labels.",
            "<b>Drill collars</b> — validation only; they show past decisions, so using them as inputs would leak the answer.",
        ]),
        *Q("What does ‘reusable on any licence’ mean technically?",
           "No location is built into the code. // The projection, boundary, cell size, layer files and geology rules sit in a settings file, // so "
           "a new licence means a new settings file and cleaning its data."),
        *Q("Why does the Library help avoid finding only ‘more of the same’?",
           "If we learn only from local workings, the model finds places that look like those workings. // The Library describes what deposits "
           "look like in general, // so a different-looking target — like a blind deposit — can still score well."),
    ]

    # ============================================================ NEW: prototype module by module (no formulas)
    arch = [
        LEARN("Data flow at a glance", [
            "settings file → <b>synthetic data room</b> → <b>GeoClean</b> → <b>250 m grid</b> → <b>23 features</b> + <b>labels</b> → three "
            "engines (<b>ML</b>, <b>fuzzy logic + Weights of Evidence</b>, <b>analogue</b>) → <b>validation</b> → <b>prospectivity and "
            "confidence</b> → <b>15 targets</b> → maps, tables and the <b>Streamlit app</b>. The whole run takes about a minute; 8 unit tests.",
        ]),
        P("1 — Settings file", "h2"),
        LEARN("What it holds", [
            "Projection UTM zone 16N (Nicaragua), a 30 × 30 km licence, 250 m cells, 5 km validation blocks, the six layer files, "
            "host-rock favourability (andesite 1.0, tuff 0.9, rhyolite 0.5, sediments 0.15, intrusive 0.1), label rules, fuzzy rules and "
            "target rules.",
        ]),
        P("2 — Synthetic data room", "h2"),
        LEARN("How the practice district was built", [
            "Five rock units, <b>21 faults</b> (3 long NE ‘feeder’ faults plus NE and NW secondary faults), survey grids at 100 m.",
            "<b>30 deposits</b>, mostly near fault intersections in andesite or tuff. <b>10 are blind</b>: deep, with only a weak soil signal "
            "and no workings — never used in training.",
            "Around each deposit: a <b>magnetic low</b>, <b>more potassium</b>, and <b>gold, arsenic and antimony</b> in the soil. Real "
            "problems added on purpose: a <b>gap in the magnetic survey</b>, workings on only some deposits plus 2 random pits, soil "
            "campaigns mostly around known workings, values below detection, one campaign in latitude–longitude, duplicates. "
            "<b>55 drill holes</b> for checking only.",
        ]),
        *Q("Isn’t a synthetic test too easy?",
           "In some ways yes — I designed the geology. // But I made it hard on purpose: label noise, biased sampling, blind deposits with weak "
           "signals, a survey gap and messy data. // The goal is to prove the workflow and the validation are correct."),
        P("3 — GeoClean", "h2"),
        LEARN("What it fixed", [
            "Removed <b>88 duplicates</b>; turned values like ‘&lt;2’ into half the detection limit with a flag (19% of gold); converted "
            "<b>7,833</b> gold values from ppb to ppm; moved <b>1,008</b> samples from latitude–longitude into UTM metres.",
        ]),
        P("4 — Grid and labels", "h2"),
        LEARN("What it does", [
            "<b>14,400 cells</b> of 250 m (13,920 usable — the magnetic gap removes the rest). Survey grids are averaged into each cell. "
            "<b>65 positive cells</b> lie within 250 m of a working; negatives are random cells more than 2 km from any working, ten per "
            "positive.",
        ]),
        P("5 — The 23 features", "h2"),
        table([
            ["Clue group", "Features", "Meaning"],
            ["Pathway", "Distance to fault, fault density, distance to fault crossing, crossing density", "Where fluids could flow"],
            ["Trap", "Host-rock favourability, distance to rock contact, rock type", "Where gold could be deposited"],
            ["Alteration", "RTP, magnetic residual, tilt, K, Th, K/Th, K above the rock’s normal", "Changed rock around deposits"],
            ["Leakage", "Soil Au, As, Sb scores, pathfinder factor (PCA), soil coverage flag", "Elements leaking to the surface"],
        ], [24 * mm, 80 * mm, W - 104 * mm]),
        P("6 — The ML engine", "h2"),
        LEARN("What it does", [
            "Four models compared with <b>5-fold spatial cross-validation on 5 km blocks</b>, and again with a random split to show the "
            "leak. ExtraTrees was best. A set of models trained on resampled data gives the score and its uncertainty; <b>SHAP</b> explains "
            "the top cells.",
        ]),
        P("7 — Fuzzy logic and Weights of Evidence", "h2"),
        LEARN("What it does", [
            "Each clue becomes a value from 0 to 1 (‘how much does this look like ore-related evidence?’). Within a clue group, the strongest "
            "clue counts (fuzzy OR). The four groups are combined with the <b>fuzzy gamma operator (0.85)</b>, so all groups matter but one "
            "weak group does not kill the score. Where no soil samples exist, leakage is 0.5 — unknown, not zero.",
            "<b>Weights of Evidence</b> checks which clues are statistically linked to the workings — strongest: soil Au and As, K/Th, being "
            "near a fault, magnetic low; weakest: host rock.",
        ]),
        P("8 — Analogue engine", "h2"),
        LEARN("What it does", [
            "Each cell’s clues are compared with five deposit-type profiles in the Library. The score is how closely the cell matches "
            "low-sulphidation epithermal, lowered if another type matches better. Each target lists the most similar named deposits.",
        ]),
        P("9 — Validation", "h2"),
        LEARN("Four checks", [
            "<b>Spatial vs random testing</b> (0.939 vs 0.993). <b>Success-rate curves</b> (how many workings are in the best part of the "
            "map). <b>Hide-and-rediscover</b>: hide one district at a time, retrain, and see if it comes back in the top 10% — about two "
            "out of three did. <b>Blind deposits</b>: 9 of 10 in the top 10%. <b>Drill holes</b>: good holes rank much higher than poor ones.",
        ]),
        P("10 — Prospectivity and confidence", "h2"),
        LEARN("What it does", [
            "Each engine’s score is turned into a rank from 0 to 1. Prospectivity is their weighted average, with weights from how well "
            "each engine validated — about one third each. <b>Confidence</b> is mostly how much the three agree, plus the ML model’s own "
            "certainty.",
        ]),
        P("11 — Targets", "h2"),
        LEARN("What it does", [
            "The best 3% of cells are joined into patches → <b>15 targets</b>. Each target gets: the best location; the drill direction "
            "from the nearest main fault (drill from the hanging wall, across the vein, at −55°); a depth window (soil gold → 0–150 m; "
            "alteration without soil gold → 150–400 m, possible blind); the top three reasons from SHAP; the matching deposit type and "
            "analogues; and red flags (high arsenic/antimony, or no soil samples). Targets are ranked by best score, confidence and size.",
        ]),
        P("12 — Delivery", "h2"),
        LEARN("What it produces", [
            "Maps (GeoTIFF), target tables (CSV and GeoPackage), five figures, and the <b>Streamlit app</b> at gold-exploration.streamlit.app, "
            "deployed from GitHub, which builds its own results on first start.",
        ]),
    ]
    NEW_BEFORE["Gold project — our prototype: the full presentation"] = [
        ("Gold project — how our prototype works, module by module",
         "What each step does, in plain words, with the real numbers from our run.", arch),
    ]

    # ============================================================ Gold project — more cross-questions
    POST["Gold project — cross-questions"] = [
        P("More project cross-questions", "h2"),
        *Q("Why 250-metre cells?",
           "The company suggests 250 to 500 metres. // 250 metres matches the size of alteration halos and soil anomalies, // and smaller cells "
           "would give false precision, because the data are not that detailed."),
        *Q("Why convert scores to ranks before combining?",
           "The three engines give numbers on different scales. // Ranks put them on the same 0-to-1 scale, so averaging is fair."),
        *Q("Why weight the engines by validation skill?",
           "An engine that predicts better deserves more say, // and one that is no better than guessing gets almost none."),
        *Q("Why negatives at more than 2 km?",
           "So we don’t call the edge of a known deposit ‘barren’. // Halos reach hundreds of metres to about a kilometre."),
        *Q("Why ten negatives per positive?",
           "Enough background examples without drowning the 65 positives; // class weights balance the rest."),
        *Q("Are your features correlated?",
           "Yes, some are — for example K and K/Th. // Tree models handle that, // and I read the explanations by clue group — pathway, trap, "
           "alteration, leakage."),
        *Q("Why median-based scores for soil chemistry?",
           "Because the anomalies are exactly the extreme values we look for. // Median-based scores are not pulled by them."),
        *Q("Why 200 metres of upward continuation before the tilt?",
           "It removes the shortest, noisiest wavelengths before taking derivatives, // while keeping anomalies of a few hundred metres — the size "
           "of alteration halos."),
        *Q("How did you handle the gap in the magnetic survey?",
           "Those cells are marked unusable and left out, // instead of being filled with invented values."),
        *Q("How did you check the fuzzy model if it uses no labels?",
           "By comparing it with the known workings afterwards — AUC 0.924 — // and with the same blind-deposit and hide-and-rediscover tests."),
        *Q("Why the top 3 percent for targets?",
           "It gives a manageable fifteen targets for a 900 square-kilometre licence."),
        *Q("What does a spatial AUC spread of 0.028 mean?",
           "The score changed very little between the five test areas, // so the model is stable across the licence."),
        *Q("Why did LightGBM not win?",
           "It was close — 0.935 against 0.939. // With only 65 positives, the extra randomness of ExtraTrees helps more."),
        *Q("How long does the system take to run?",
           "About a minute for 14,400 cells, including all the validation."),
        *Q("How did you test your code?",
           "Eight unit tests — for example ‘less than two ppb’ becomes half the detection limit with a flag, unit conversion, grid indexing, "
           "the fuzzy gamma limits — // and I checked every map visually."),
        *Q("Why Streamlit and how is it deployed?",
           "Streamlit turns a Python script into a web app quickly. // It runs free on Streamlit Community Cloud, connected to GitHub, // and the "
           "app builds its results on first start."),
        *Q("What was the hardest bug?",
           "The speckled soil maps. // One sample very close to a cell centre dominated that cell, // and thousands of unsampled cells with the same "
           "value distorted the ranking. // Fixing both raised the fuzzy AUC from 0.877 to 0.924."),
    ]

    # ============================================================ Technical — extra (project-relevant only)
    POST["Gold project — technical questions: geology"] = [
        *Q("What is the propylitic halo?",
           "The outer, low-temperature alteration zone — chlorite, epidote, calcite — // kilometres wide. // It shows we are inside a hydrothermal "
           "system."),
        *Q("Why is preservation important for epithermal deposits?",
           "They form near the surface, // so if erosion removes the top few hundred metres, the ore may be gone."),
    ]
    POST["Gold project — technical questions: ML, GIS and LLMs"] = [
        *Q("What is a GeoTIFF and a GeoPackage?",
           "A GeoTIFF is a grid image with its coordinates inside. // A GeoPackage is one file holding map points, lines and polygons with their "
           "attributes."),
        *Q("What is EPSG?",
           "A numbered list of coordinate systems — // 4326 is latitude–longitude, 32616 is UTM zone 16 North, which we used."),
        *Q("How did you put the 100 m survey grids onto 250 m cells?",
           "By averaging the finer values inside each cell, // so each cell represents its whole area."),
        *Q("How would you check the quality of LLM extraction?",
           "Compare the extracted fields with a hand-checked sample, field by field, // and only trust fields that are accurate enough."),
    ]
    POST["Gold project — scenario questions"] = [
        *Q("Soil sampling covers only part of the licence. What do you do?",
           "Treat unsampled areas as unknown, not barren, // rely more on geophysics and structure there, // and flag high-scoring unsampled targets "
           "with ‘sample before drilling’ — as our targets do."),
        *Q("A manager asks: what is the probability of gold here?",
           "I explain that our score is a ranking, not a probability, // and give the score, the confidence and the key evidence."),
        *Q("Someone wants to use drill collars as a feature to ‘improve accuracy’.",
           "It would raise the score but not the targeting, // because it teaches the model where people drilled. // Collars stay validation only."),
    ]

    # ============================================================ HR — more
    POST["HR and behavioural questions"] = [
        P("More HR questions", "h2"),
        *Q("Describe yourself in three words.", "Curious, // hard-working, // honest."),
        *Q("What is your biggest achievement so far?",
           "The Reliance Foundation Scholarship from over 58,000 applicants — // and building a complete, tested prototype of your targeting "
           "workflow in two days."),
        *Q("Tell us about a time you learned something new quickly.",
           "For this interview I had to learn gold deposit models and prospectivity methods fast. // I studied epithermal systems and applied them "
           "directly in the prototype — features, fuzzy rules and validation."),
        *Q("Tell us about a time you worked with messy data.",
           "In the prototype, the soil data had duplicates, two units, values below detection and one campaign in latitude–longitude, // and the "
           "magnetic survey had a gap. // I wrote cleaning rules with tests, and left the gap as ‘no data’ instead of inventing values."),
        *Q("Tell us about a mistake you made and what you learned.",
           "My first version gave every target ‘Medium’ confidence, which made the ranking useless. // I found the uncertainty measure grew with "
           "the score itself, fixed it, and checked again. // I learned to question results that look too uniform."),
        *Q("How do you take criticism?",
           "I listen fully, ask questions to understand it, // and treat it as free help."),
        *Q("How do you handle a task you find boring, like data cleaning?",
           "I remind myself that bad data ruins the best model, // and I automate it — write the rule once, test it, reuse it."),
        *Q("How do you prioritise when everything is urgent?",
           "I do first what has the biggest impact or blocks others, // and tell my supervisor early if something will be late."),
        *Q("Are you comfortable with uncertainty?",
           "Yes. // Exploration is full of it. // I write down my assumptions, test them, and change them when the data say so."),
        *Q("Do you prefer working alone or in a team?",
           "Both. // I like deep focus on my part, // but this project needs geologists, geophysicists and data scientists together, // so I "
           "share my results in a way others can use."),
        *Q("Have you ever led something?",
           "In our hackathon team I owned the backend, // which meant coordinating the inputs and outputs of the other parts so everything worked "
           "together on time."),
        *Q("How do you explain technical work to a non-technical person?",
           "With an everyday comparison: // ‘The system is like a detective collecting clues from many maps; where all clues point the same way, "
           "we drill.’"),
        *Q("What motivates you?", "Solving real problems with science, // and seeing my work used for a real decision."),
        *Q("How do you stay updated?",
           "I read papers and technical blogs, // follow open-source tools in geophysics and ML, // and learn by building projects."),
        *Q("Why should we NOT hire you?",
           "If you need someone with years of industry experience in mine geology, I am not that yet. // But if you need someone who connects "
           "geophysics, data and ML and learns fast, I am a good fit."),
        *Q("Would you travel for fieldwork?", "Yes, I am comfortable travelling for fieldwork when needed."),
        *Q("What are your stipend expectations?",
           "My priority is learning and contributing to this project. // I am comfortable with your standard internship stipend."),
        *Q("What would you do in your first week?",
           "Understand the team, the code and the data, // ask questions early, // and deliver one small useful result — for example a data-quality "
           "report."),
        *Q("If you finish your task early, what would you do?",
           "Tell my supervisor, offer to help a teammate, or improve the documentation and tests of my part."),
        *Q("Someone asks you to present results as better than they are.",
           "I would politely refuse and show the honest numbers with their limits. // In an investment company, trust in the numbers is everything."),
        *Q("Tell us something not on your CV.",
           "I built and deployed a working gold-targeting prototype for this interview — // it is at gold-exploration.streamlit.app."),
        *Q("Rate yourself out of 10 in geophysics, Python and ML.",
           "Geophysics about 7 — strong in potential fields and field methods, still learning ore geology. // Python about 7. // ML about 6 to 7."),
    ]

    return PRE, POST, NEW_BEFORE
