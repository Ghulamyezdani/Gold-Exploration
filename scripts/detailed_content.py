"""Extra depth for the detailed interview script.

build(h) returns:
  PRE[title]   -> flowables placed right after a section header (explanations first)
  POST[title]  -> flowables placed at the end of that section (more questions + gold link)
  NEW_BEFORE[title] -> list of (title, subtitle, flowables) new parts inserted before that section
"""


def build(h):
    P, SAY, MORE, CUE, bullets, Q, table, LEARN, LINK, W, mm = (
        h.P, h.SAY, h.MORE, h.CUE, h.bullets, h.Q, h.table, h.LEARN, h.LINK, h.W, h.mm)
    PRE, POST, NEW_BEFORE = {}, {}, {}

    # =====================================================================================
    # PART: Introduce yourself — extra variants
    # =====================================================================================
    POST["Introduce yourself"] = [
        P("30-second version (if they say “very briefly”)", "h2"),
        SAY("I am Ghulam Yezdani, // a fourth-year BS–MS student of Exploration Geophysics at IIT Kharagpur. // I work at the meeting "
            "point of geophysics and machine learning — // field surveys, gravity and magnetic processing, inversion, // and ML on well "
            "logs and seismic data. // For this interview I built a working prototype of your gold targeting workflow."),
        P("Common follow-ups to your introduction", "h2"),
        *Q("What does a fourth-year BS–MS student study?",
           "The first years cover physics, mathematics, geology and programming. // Then come the core geophysics subjects — seismic, "
           "gravity and magnetic, electrical, radiometry, borehole geophysics and inversion — // plus field training. // The final year "
           "focuses on research and the master’s thesis."),
        *Q("Which part of your background is most relevant to us?",
           "Three parts together: // my potential-field processing — RTP, tilt, upward continuation, inversion — // because your "
           "magnetic layer needs exactly that; // my radiometric field work, because of your K and Th layer; // and my machine-learning "
           "projects, because the ML engine needs a careful pipeline and honest validation."),
        *Q("Have you done an industry internship before?",
           "This would be my first industry internship. // My practical experience comes from field training and my projects, // and I "
           "prepared for this one by building a working prototype of your workflow."),
    ]

    # =====================================================================================
    # PART: Motivation — extra
    # =====================================================================================
    POST["Motivation questions"] = [
        *Q("What is mineral exploration, in simple words?",
           "Finding new mineral deposits that can be mined profitably. // It works like a funnel: // from a country, to a mineral belt, to "
           "a district, to a prospect, and finally to a drill hole. // At each step we use geology, geophysics and geochemistry to drop "
           "the poor areas and focus money on the best ones."),
        *Q("Why is targeting so important for an investor?",
           "Drilling is the most expensive step, and most holes miss. // Better targeting means fewer wasted holes, // faster discoveries, "
           "// and decisions that can be explained to investors and partners."),
        *Q("What excites you most about this project?",
           "That a single system can take very different data — magnetics, radiometrics, soils, faults — // and turn it into a ranked, "
           "explained drill plan. // And the honesty of it: confidence and explanations, not just a number."),
        *Q("What do you think is the biggest challenge in this project?",
           "Labels. // We only know where gold was found, never where it is truly absent, // and old workings are biased towards easy, "
           "outcropping deposits. // That is why the knowledge-driven and analogue engines are so important — they do not depend on "
           "those labels."),
    ]

    # =====================================================================================
    # CV — Education
    # =====================================================================================
    PRE["CV — Education"] = [
        LEARN("What your degree gives you", [
            "<b>BS–MS (5-year dual degree) in Exploration Geophysics, IIT Kharagpur, graduating 2028.</b> Geophysics uses physics to "
            "see under the ground without digging: gravity (density), magnetics (magnetite), seismic (elastic waves), electrical "
            "(resistivity, chargeability), radiometrics (natural radioactivity) and borehole logs.",
            "Every method measures one <b>physical property</b>. Interpretation means linking that property to <b>geology</b>. In "
            "gold exploration, the link is: alteration changes physical properties (magnetite destroyed → magnetic low; potassium "
            "added → radiometric K high; quartz veins → resistive; sulphides → chargeable/conductive).",
        ]),
    ]
    POST["CV — Education"] = [
        *Q("What is the difference between geology and geophysics?",
           "Geology studies rocks directly — what they are, how they formed, how they are arranged. // Geophysics measures physical fields "
           "— gravity, magnetism, waves, electricity — to infer the geology we cannot see. // In exploration they always work together: "
           "geophysics finds the anomaly, geology explains it."),
        *Q("Why a dual degree instead of a four-year B.Tech?",
           "The dual degree gives both breadth and depth — // the bachelor’s foundation plus a master’s level specialisation and thesis in "
           "five years. // It suits me because I want to work in applied geophysics with data science."),
        *Q("What would you like your master’s work to focus on?",
           "Applying machine learning to potential-field and exploration data — // the same direction as this project. // An internship "
           "here would help me choose a strong, practical thesis topic."),
        *Q("How do you balance coursework with so many projects?",
           "I plan the week around fixed academic deadlines first, // then give the remaining time to one project at a time, // and I break "
           "big projects into small steps I can finish."),
        LINK("Your degree covers exactly the physical properties the gold system uses: magnetics (RTP layer), radiometry (K and Th "
             "layer), electrical methods (possible future IP/resistivity layer) and borehole geophysics (downhole logs in drill holes). "
             "Inversion and signal processing courses are the maths behind filters like upward continuation and tilt."),
    ]

    # =====================================================================================
    # CV — Geophysical field training
    # =====================================================================================
    PRE["CV — Training: geophysical field training"] = [
        LEARN("Seismic refraction — the physics", [
            "A wave hitting a boundary between a slow layer (velocity V1) and a fast layer (V2) bends by <b>Snell’s law</b>: "
            "sin i₁ / V1 = sin i₂ / V2. At the <b>critical angle</b> i_c = arcsin(V1/V2) the wave travels along the boundary at V2 and "
            "sends energy back up — the <b>head wave</b>.",
            "On a <b>travel-time graph</b> (time vs distance), the direct wave is a line with slope 1/V1 and the head wave a line with "
            "slope 1/V2. Where they cross is the <b>crossover distance</b>. The head-wave line’s <b>intercept time</b> t_i gives the "
            "depth: h = t_i·V1·V2 / (2·√(V2² − V1²)).",
            "Limits: velocity must increase with depth (a slow layer under a fast one is a <b>hidden layer</b>), and thin layers can be "
            "missed (<b>blind zone</b>). Refraction <b>tomography</b> (Rayfract) removes the flat-layer assumption and builds a 2D "
            "velocity image.",
        ]),
        LEARN("MASW — the physics", [
            "Surface (Rayleigh) waves travel along the surface. Their energy reaches a depth of roughly one-third to one-half of their "
            "wavelength, so <b>long wavelengths (low frequencies) sample deeper</b>. Because velocity changes with depth, different "
            "frequencies travel at different speeds — this is <b>dispersion</b>.",
            "Steps: record with many geophones (often low-frequency, e.g. 4.5 Hz) → transform to a <b>dispersion image</b> (phase "
            "velocity vs frequency) → pick the fundamental-mode curve → <b>invert</b> it for a shear-wave velocity (Vs) profile.",
        ]),
        LEARN("Radiometrics — the physics", [
            "Three natural radioactive sources dominate: <b>potassium-40</b> (gamma at 1.46 MeV), <b>uranium</b> (measured through its "
            "daughter Bi-214 at 1.76 MeV) and <b>thorium</b> (through Tl-208 at 2.61 MeV). A <b>spectrometer</b> separates these by "
            "energy; a <b>GM counter</b> only counts ionising events (total count).",
            "Gamma rays come only from the top ~30–50 cm of soil and rock, so radiometrics maps the <b>surface</b> — rock type, "
            "weathering and alteration. Potassium is added by sericite and adularia alteration; thorium is relatively immobile, so the "
            "<b>K/Th ratio</b> highlights potassic alteration while reducing the rock-type effect.",
        ]),
        LEARN("Self-potential and resistivity — the physics", [
            "<b>SP</b> is passive. Natural voltages come from (1) <b>streaming potential</b> — water flowing through pores, (2) "
            "<b>diffusion/electrochemical</b> potentials — different ion concentrations, (3) <b>mineralisation potential</b> — a sulphide "
            "body crossing the water table acts like a battery (Sato and Mooney), giving a negative anomaly over its top. "
            "Non-polarising Cu–CuSO₄ electrodes avoid false contact voltages.",
            "<b>Resistivity</b> is active: inject current I between electrodes A and B, measure voltage ΔV between M and N. "
            "<b>Apparent resistivity</b> ρa = K·ΔV/I, where K is the geometric factor (Wenner: K = 2πa; Schlumberger: "
            "K = π(L² − l²)/(2l) with L = AB/2, l = MN/2). Larger spacing → deeper current.",
            "<b>Archie’s law</b> links rock resistivity to porosity and water: ρ = a·ρw·φ^(−m)·Sw^(−n). So wet, porous, clay-rich or "
            "salty rock is conductive; dry, tight, silicified rock (like quartz veins) is resistive.",
            "<b>VES</b> expands the spread at one centre → resistivity vs depth (curve types like H, K, A, Q describe layer sequences). "
            "<b>Profiling</b> keeps spacing fixed and moves along a line → lateral changes. Wenner gives strong signal and good vertical "
            "layering; dipole–dipole gives better lateral resolution; Schlumberger is efficient for soundings.",
        ]),
    ]
    POST["CV — Training: geophysical field training"] = [
        P("More cross-questions", "h2"),
        *Q("What is the critical angle?",
           "The angle at which the refracted wave travels exactly along the boundary. // It equals arcsine of V1 over V2, // and it only "
           "exists when the lower layer is faster."),
        *Q("How do you get layer depth from a refraction survey?",
           "From the intercept time of the head-wave line on the travel-time graph, // together with the two velocities: // depth equals "
           "intercept time times V1 times V2, divided by twice the square root of V2 squared minus V1 squared."),
        *Q("What is a hidden layer?",
           "A slower layer lying under a faster one. // The wave bends away from the vertical there, so no head wave forms, // and "
           "refraction cannot see it. // MASW or resistivity can help in that case."),
        *Q("P-wave vs S-wave?",
           "P-waves are compressional — particles move in the direction of travel — and they are faster and travel through fluids. // "
           "S-waves are shear — particles move sideways — slower, and they cannot travel through fluids."),
        *Q("How do you improve the signal in a noisy seismic record?",
           "Stack several hammer blows at the same point, // use good geophone coupling, // record at quiet times, // and filter out "
           "noise frequencies during processing."),
        *Q("Why does MASW use low-frequency geophones?",
           "Low frequencies have long wavelengths that reach deeper, // so to see deeper layers we need geophones that record low "
           "frequencies well, such as 4.5 hertz."),
        *Q("What energy peaks does a gamma-ray spectrometer use?",
           "Potassium-40 at 1.46 MeV, // bismuth-214 for uranium at 1.76 MeV, // and thallium-208 for thorium at 2.61 MeV."),
        *Q("How deep does radiometrics see?",
           "Only the top few tens of centimetres. // So it maps surface rock, soil and weathering — // which is why it must be read with "
           "geology and checked for transported soil cover."),
        *Q("What is apparent resistivity?",
           "The resistivity the ground would have if it were uniform, // calculated from the measured voltage and current and the electrode "
           "geometry. // In layered ground it is a mix of the layers, so we invert it to get true layer values."),
        *Q("What is Archie’s law?",
           "An empirical law: rock resistivity depends on pore-water resistivity, porosity and water saturation. // More porosity, more "
           "water or saltier water → lower resistivity."),
        *Q("Which array would you use for what?",
           "Schlumberger for vertical sounding, because it is efficient and stable; // Wenner for profiling with good signal; // "
           "dipole–dipole when I need good lateral resolution, for example to find a steep vein or fault."),
        *Q("What is induced polarisation and why does it matter for gold?",
           "IP measures how much the ground stores charge — chargeability — after the current is switched off. // Disseminated sulphides, "
           "which often carry gold, are chargeable. // So IP plus resistivity is a standard combination in gold exploration."),
        *Q("What safety and quality steps did you follow in the field?",
           "Checking electrode contact and cable insulation before injecting current, // keeping people away from live electrodes, // "
           "recording station positions carefully, // and repeating readings when values looked odd."),
        LINK("How each field method helps the gold project:<br/>"
             "• <b>Radiometric profiling</b> → you understand the <b>K and Th layer</b> and why K/Th flags sericite–adularia alteration "
             "(one of our 23 features: k_th_ratio, k_residual).<br/>"
             "• <b>Resistivity / VES / SP</b> → the natural next layers to add: silicified veins are resistive, clay alteration is "
             "conductive, sulphides give SP and IP anomalies.<br/>"
             "• <b>Seismic refraction / MASW</b> → depth to fresh bedrock and weathering thickness, which tells how deep soil sampling "
             "and shallow drilling must go.<br/>"
             "• <b>Field discipline</b> → data quality checks: exactly what GeoClean does with duplicates, units and coordinates."),
    ]

    # =====================================================================================
    # CV — Geological field training
    # =====================================================================================
    PRE["CV — Training: geological field training"] = [
        LEARN("Structures and why they control gold", [
            "<b>Anderson’s theory</b>: the type of fault depends on stress. Vertical maximum stress → <b>normal</b> faults (extension); "
            "vertical minimum stress → <b>reverse/thrust</b> faults (compression); vertical intermediate stress → <b>strike-slip</b>.",
            "Gold-bearing fluids flow where rocks are <b>broken and open</b>: fault intersections, bends and <b>dilational jogs</b> "
            "(places where a fault steps and opens space), fracture networks, and contacts between rocks of different strength.",
            "How to recognise a fault in the field: offset of layers, <b>slickensides</b> (polished, striated surfaces), fault "
            "<b>breccia</b> or <b>gouge</b>, sudden changes in rock type, and aligned springs or valleys.",
            "<b>Strike/dip</b> describe a plane; <b>dip direction</b> = strike + 90° (right-hand rule). True thickness of a dipping "
            "layer or vein = apparent width × sin(angle between section and plane) — that is why drilling perpendicular to a vein matters.",
        ]),
        LEARN("Coastal and river processes (beach profiling)", [
            "Beaches change with waves, tides and seasons: storms erode, calm periods build. A <b>beach profile</b> (height vs distance "
            "across the beach) repeated over time shows erosion or growth. Rivers leave <b>paleochannels</b> — abandoned channels filled "
            "with sediment — and stack sediments in an order that <b>stratigraphy</b> reads (oldest at the bottom: principle of "
            "superposition).",
        ]),
    ]
    POST["CV — Training: geological field training"] = [
        P("More cross-questions", "h2"),
        *Q("How do you recognise a fault in the field?",
           "Offset of layers or veins, // slickensides — polished, scratched surfaces — // broken rock called breccia, or clay gouge, // "
           "and sudden changes in rock type along a line."),
        *Q("What are slickensides?",
           "Smooth, polished fault surfaces with scratches, // made when the blocks rubbed past each other. // The scratches show the "
           "direction of movement."),
        *Q("Bedding vs foliation?",
           "Bedding is the original layering of sedimentary rocks. // Foliation is a new planar fabric made by pressure and metamorphism, "
           "like in schist."),
        *Q("What is a dilational jog and why does it matter for gold?",
           "A place where a fault steps sideways and the movement opens space instead of closing it. // Fluids rush into that space, pressure "
           "drops, // and minerals — including gold — can precipitate. // Many rich ore shoots sit in such jogs."),
        *Q("What scale were the toposheets?",
           "Survey of India toposheets, typically 1 to 50,000. // We used them to locate stations, read contours and plot our structural "
           "measurements."),
        *Q("How do you plot a strike and dip on a map?",
           "Draw a short line in the strike direction at the station, // add a small tick on the dip side, // and write the dip angle next "
           "to it."),
        *Q("What is the principle of superposition?",
           "In undisturbed layers, the oldest is at the bottom and the youngest on top."),
        *Q("What is an unconformity?",
           "A surface representing a gap in time — erosion or non-deposition — between two rock packages."),
        *Q("How do field observations become data for a model?",
           "Every observation gets coordinates, a type and its measurements — // for example a fault with strike and dip. // Then we "
           "compute features from them, like distance to the nearest fault or fault density, on the model grid."),
        LINK("Your structural field skills feed the <b>structures-and-veins layer</b> and the <b>pathway</b> clue group directly:<br/>"
             "• Faults → our features <b>dist_fault, fault_density, dist_intersection, intersection_density</b>.<br/>"
             "• Strike/dip → the <b>drill azimuth and dip</b> of each target (drill from the hanging wall, perpendicular to the vein).<br/>"
             "• Contacts → <b>dist_contact</b> and host-rock favourability (the <b>trap</b> group).<br/>"
             "• Field discipline (accurate locations) → clean coordinates, which GeoClean enforces."),
    ]

    # =====================================================================================
    # CV — Project 1: lithofacies
    # =====================================================================================
    PRE["CV — Project 1: ML lithofacies classification (Jun–Jul 2026)"] = [
        LEARN("Well logs in one page", [
            "<b>Gamma ray (GR)</b>: natural radioactivity — high in shales (clay holds K and Th), low in clean sand and carbonate.",
            "<b>Resistivity (ILD)</b>: high in hydrocarbons or tight rock, low in salty water and clay. Often used as log10.",
            "<b>Neutron and density porosity (PHIND, DeltaPHI)</b>: their average and difference separate lithologies and gas effects.",
            "<b>Photoelectric factor (PE)</b>: depends on mineralogy — roughly 1.8 for quartz, 3.1 for dolomite, 5.1 for calcite — so it "
            "separates sandstone, dolomite and limestone.",
            "<b>NM_M</b>: non-marine / marine indicator. <b>RELPOS</b>: relative position within the formation.",
        ]),
        LEARN("The ML pipeline", [
            "1) Explore data (distributions, missing values, class counts). 2) Clean and <b>normalise</b> (e.g. standard scaling: "
            "(x − mean)/std) so logs with big numbers do not dominate distance-based models. 3) <b>Feature engineering</b> — e.g. log "
            "transforms, gradients, moving averages along depth. 4) Train several models. 5) Evaluate with accuracy, <b>macro F1</b> and "
            "the <b>confusion matrix</b>. 6) <b>Tune hyperparameters</b> (grid or random search inside cross-validation). 7) Read "
            "<b>feature importance</b>.",
            "<b>F1</b> = 2·precision·recall / (precision + recall). <b>Macro F1</b> = average of the per-class F1 scores, so every facies "
            "counts equally even if it is rare.",
        ]),
    ]
    POST["CV — Project 1: ML lithofacies classification (Jun–Jul 2026)"] = [
        P("More cross-questions", "h2"),
        *Q("Why normalise the logs?",
           "Logs have very different ranges — gamma ray in tens to hundreds, PE around one to six. // Models that use distances or gradients "
           "would be dominated by the large numbers. // Scaling puts them on the same footing. // Tree models need it less, but it does not "
           "hurt."),
        *Q("Standard scaling vs min–max scaling?",
           "Standard scaling subtracts the mean and divides by the standard deviation. // Min–max squeezes values between zero and one, but "
           "one extreme value can squash everything else."),
        *Q("What feature engineering helps with well logs?",
           "Log transform of resistivity, // gradients along depth to catch boundaries, // and moving averages to add context from the "
           "samples above and below."),
        *Q("How do you tune hyperparameters properly?",
           "Inside cross-validation only — grid search or random search — // never by looking at the test set, // otherwise the test score "
           "becomes optimistic."),
        *Q("What does a high accuracy but low macro F1 tell you?",
           "The model is good on common facies but poor on rare ones. // Accuracy hides that; macro F1 shows it."),
        *Q("What is precision and recall for one facies?",
           "Precision: of the samples predicted as that facies, how many really are. // Recall: of the real samples of that facies, how many "
           "we found."),
        *Q("Why do neighbouring facies get confused?",
           "Because their log responses overlap — // a coarse and a fine siltstone look very similar on logs. // Some studies even report "
           "‘adjacent-facies accuracy’, counting a neighbour as nearly correct."),
        *Q("How would you deploy this model on a new well?",
           "Apply the same cleaning and scaling learned on the training wells, // predict facies along depth, // and check the result "
           "against any core or cuttings description available."),
        LINK("This project uses the <b>same pipeline</b> as the gold ML engine: clean → scale → engineer features → several models → honest "
             "validation → tuning → feature importance. Two lessons transfer directly: <b>macro F1 / PR-AUC for imbalanced classes</b> (gold "
             "cells are rare) and <b>hold out whole wells</b> (in gold: hold out whole 5 km blocks). Downhole logs are also used in gold "
             "drilling (e.g. magnetic susceptibility, density) to understand alteration around veins."),
    ]

    # =====================================================================================
    # CV — Project 2: F3 seismic facies
    # =====================================================================================
    PRE["CV — Project 2: F3 Netherlands seismic facies (Jul 2026)"] = [
        LEARN("Seismic reflection and facies", [
            "Reflections happen where <b>acoustic impedance</b> (density × velocity) changes. A seismic section is an image of these "
            "boundaries. <b>Seismic facies</b> are regions with a typical reflection pattern — continuous, chaotic, parallel, "
            "transparent — which reflect the depositional environment.",
            "The <b>F3 block</b> (Dutch North Sea) is a public 3D survey. The facies benchmark (Alaudah and others, 2019) labels six "
            "units: Upper, Middle and Lower North Sea groups, Rijnland/Chalk, Scruff and Zechstein.",
        ]),
        LEARN("How a CNN works", [
            "<b>Convolution</b>: small filters slide over the image and respond to patterns (edges, textures). <b>ReLU</b> keeps positive "
            "responses. <b>Pooling</b> shrinks the image and keeps the strongest responses. Deeper layers combine simple patterns into "
            "complex ones. <b>Batch normalisation</b> stabilises training; <b>dropout</b> randomly switches off neurons to reduce "
            "overfitting. The last layer uses <b>softmax</b> to give class probabilities, trained with <b>cross-entropy loss</b>.",
            "<b>Patch classification</b> labels a small window by its centre; <b>segmentation</b> networks (encoder–decoder, e.g. U-Net) "
            "label every pixel. <b>Augmentation</b> (flips, small shifts, noise) creates varied examples. <b>IoU</b> = TP / (TP + FP + FN) "
            "per class; mean IoU averages over classes.",
        ]),
    ]
    POST["CV — Project 2: F3 Netherlands seismic facies (Jul 2026)"] = [
        P("More cross-questions", "h2"),
        *Q("What is acoustic impedance?",
           "Density times velocity. // Where it changes, part of the seismic energy reflects. // So reflections mark changes in rock "
           "properties."),
        *Q("Why normalise seismic amplitudes?",
           "Amplitudes vary with depth, gain and processing. // Normalising — for example to zero mean and unit variance — // lets the "
           "network focus on patterns, not absolute values."),
        *Q("What does a pooling layer do?",
           "It reduces the image size — usually by taking the maximum in small windows — // which keeps the strongest responses and makes the "
           "network less sensitive to small shifts."),
        *Q("What is dropout?",
           "During training, random neurons are switched off. // The network cannot rely on any single neuron, // so it generalises better."),
        *Q("What is transfer learning?",
           "Starting from a network already trained on a large dataset // and fine-tuning it on our smaller dataset. // It needs less data "
           "and trains faster."),
        *Q("How do you handle thin, rare facies?",
           "Weighted loss so rare classes count more, // patches sampled more often from rare classes, // and metrics like class accuracy and "
           "IoU instead of only overall accuracy."),
        *Q("Patch-based vs segmentation network?",
           "Patch-based classifies one window at a time — simple, but slow to map a full volume and blocky. // Segmentation networks like "
           "U-Net label every pixel at once — smoother boundaries and faster."),
        LINK("Two direct transfers to the gold project: (1) <b>spatial leakage</b> — in F3, neighbouring inlines are near-copies, exactly like "
             "neighbouring 250 m cells; the cure is a separate test region = <b>spatial block CV</b>. (2) <b>Image-based learning</b> — "
             "magnetic, radiometric and geological maps are images; with enough labelled deposits in future, CNNs could learn patterns "
             "from map patches, and transfer learning helps when labels are few."),
    ]

    # =====================================================================================
    # CV — Project 3: Andaman–Nicobar
    # =====================================================================================
    PRE["CV — Project 3: Andaman–Nicobar subduction zone (MATLAB)"] = [
        LEARN("Gravity basics", [
            "Gravity at a point depends on the mass below. Units: <b>1 mGal = 10⁻⁵ m/s²</b> (Earth’s gravity ≈ 980,000 mGal). A buried "
            "dense body adds a small positive anomaly; a light body (sediments, salt) a negative one. The <b>Bouguer slab</b> formula "
            "Δg = 2πGρh shows that a thick layer of density contrast ρ adds a constant gravity.",
            "In a <b>subduction zone</b>, gravity typically shows a <b>low over the trench</b> (deep water and light sediments), a "
            "<b>high over the fore-arc / outer arc</b> and changes across the arc and back-arc basin — the pattern your maps and "
            "inversion explain.",
            "<b>Basement</b> = top of the old crystalline crust under the sediments. <b>Moho</b> = boundary between crust and mantle, "
            "a large density jump.",
        ]),
        LEARN("Spectral depth, filters and derivatives", [
            "Take the 2D Fourier transform; average the power in rings of equal wavenumber → <b>radially averaged power spectrum</b>. For "
            "sources at depth h, power falls as e^(−2kh) (k in radians per km), so ln(power) vs k is a straight line with slope −2h "
            "(or −4πh with k in cycles per km). Steep segment = deep source (Moho), next segment = shallower (basement).",
            "<b>Upward continuation</b>: multiply the spectrum by e^(−kh) — a smooth low-pass filter with physical meaning. "
            "<b>Vertical derivative</b>: multiply by k — sharpens shallow sources but amplifies noise.",
            "<b>HGM</b> = √((∂g/∂x)² + (∂g/∂y)²) → peaks over steep boundaries. <b>Tilt</b> = arctan(VDR / HGM) → −90° to +90°, zero "
            "near edges, balances weak and strong anomalies. <b>Shape index</b> uses the two principal curvatures of the field to label "
            "local shape from −1 (bowl/basin) to +1 (dome), with valleys and ridges in between.",
        ]),
        LEARN("Inversion in one page", [
            "Forward problem: d = G·m (data from model). Inversion finds m that fits d. Because many models fit (non-uniqueness), we "
            "minimise <b>misfit + β × model penalty</b> (regularisation).",
            "<b>Depth weighting</b> w(z) ∝ (z + z₀)^(−β/2) counteracts the natural decay of gravity with depth, so mass is not all placed "
            "near the surface. <b>Compactness</b> (Last and Kubik, 1983) rewards solutions with the smallest anomalous area — sharp, "
            "solid bodies instead of smooth smears. Iterations stop when the data are fitted to the noise level.",
        ]),
    ]
    POST["CV — Project 3: Andaman–Nicobar subduction zone (MATLAB)"] = [
        P("More cross-questions", "h2"),
        *Q("What is a milligal?",
           "A unit of gravity acceleration: ten to the minus five metres per second squared. // Earth’s gravity is about 980,000 milligals; "
           "geological anomalies are usually a few to a few hundred."),
        *Q("What gravity pattern do you expect across a subduction zone?",
           "A low over the trench, because of deep water and light sediments, // a high over the fore-arc and outer arc, // and lower values "
           "again towards the back-arc basin. // The dense slab adds a broad high under the arc side."),
        *Q("Why is the power spectrum plotted as a log?",
           "Because power decays exponentially with depth times wavenumber. // On a log scale that becomes a straight line, // and the slope "
           "gives the depth."),
        *Q("How did you choose the segments on the spectrum?",
           "I looked for clear changes in slope: // the low-wavenumber steep part for the deep interface, // the middle part for the shallower "
           "one, // and I ignored the noisy high-wavenumber end."),
        *Q("What happens if you upward-continue too much?",
           "You remove almost everything except very deep, broad features, // and you may lose the structures you care about. // So I compare "
           "several heights."),
        *Q("Why is the vertical derivative noisy?",
           "It multiplies the spectrum by the wavenumber, // so short wavelengths — where noise lives — get boosted the most."),
        *Q("Tilt angle vs HGM — which is better?",
           "HGM shows strong edges well but weak anomalies disappear. // Tilt normalises amplitude, so weak and strong edges show equally. // I "
           "use both: HGM for main boundaries, tilt for subtle ones."),
        *Q("What is regularisation in inversion?",
           "An extra term that prefers simple or geologically reasonable models, // so that among the many models that fit the data, we choose "
           "a stable and sensible one."),
        *Q("How do you know your inversion result is reasonable?",
           "It must fit the data within the noise, // the densities must be realistic, // and the shapes must agree with geology — here, a slab "
           "dipping under the arc and a reasonable Moho depth."),
        *Q("What is isostasy?",
           "The idea that the crust floats on the denser mantle, // so thick crust under mountains is balanced by a deeper Moho. // It explains "
           "why large regional gravity anomalies often reflect Moho depth changes."),
        *Q("What would you do differently today?",
           "Use seismic or receiver-function Moho depths as constraints in the inversion, // test the sensitivity to density contrast, // and "
           "possibly add magnetic data for joint interpretation."),
        LINK("This project is the strongest technical match for the gold system’s <b>alteration</b> features: the same Fourier tools you used "
             "— <b>upward continuation, vertical derivative, tilt angle, HGM</b> — are used in our prototype on the RTP magnetic grid "
             "(tilt after 200 m upward continuation; magnetic residual = RTP minus a smooth 2 km regional). Edge detection maps faults for the "
             "<b>pathway</b> group, and inversion is the route to the missing <b>depth</b> of drill targets (3D magnetic inversion of the "
             "magnetic low)."),
    ]

    # =====================================================================================
    # CV — Project 4: Payakaraopeta
    # =====================================================================================
    PRE["CV — Project 4: gravity and magnetic anomalies (Payakaraopeta)"] = [
        LEARN("Gravity data reduction — step by step", [
            "1) <b>Drift and tide</b>: repeat base readings, remove the slow instrument drift. 2) <b>Latitude</b>: subtract normal gravity "
            "for that latitude (international gravity formula). 3) <b>Free-air</b>: + 0.3086 mGal per metre of height. 4) <b>Bouguer</b>: "
            "− 0.04193·ρ mGal per metre (ρ in g/cc; 0.1119 mGal/m for 2.67 g/cc). 5) <b>Terrain</b>: correct for nearby hills and valleys. "
            "Result: the <b>Bouguer anomaly</b>, which reflects density changes in the crust.",
            "<b>Regional–residual</b>: fit a smooth surface (here a 3rd-order polynomial, by least squares) to represent deep, broad "
            "sources; subtract it to get the residual from shallow, local sources.",
        ]),
        LEARN("Magnetics — step by step", [
            "Earth’s field is about 25,000–65,000 nT, inclined (steep near the poles, flat near the equator). Rocks with magnetite create "
            "local anomalies of a few to thousands of nT. Because the field is inclined, a body produces a <b>dipole-shaped</b> anomaly — "
            "a high and a low, shifted from the body.",
            "Processing: <b>diurnal</b> correction (base magnetometer), <b>IGRF</b> removal (main field model) → total magnetic anomaly → "
            "<b>RTP</b> (Fourier filter that makes the field vertical, so anomalies sit over sources; unstable at low magnetic latitude; "
            "assumes induced magnetisation).",
            "<b>Hilbert transform</b>: in 2D, the vertical derivative is the Hilbert transform of the horizontal derivative (Nabighian, "
            "1972). Together they form the <b>analytic signal</b>, whose amplitude peaks over source edges with little dependence on "
            "magnetisation direction.",
        ]),
    ]
    POST["CV — Project 4: gravity and magnetic anomalies (Payakaraopeta)"] = [
        P("More cross-questions", "h2"),
        *Q("Why 2.67 g/cc as Bouguer density?",
           "It is the standard average density of upper continental crust. // If the local rocks are known to differ, we can choose a better "
           "value — for example with the Nettleton method, picking the density that least correlates with topography."),
        *Q("What is instrument drift and how do you remove it?",
           "Gravimeter readings slowly change with time even at the same place. // We return to a base station regularly and remove the drift as "
           "a function of time."),
        *Q("Why does a magnetic anomaly have a high and a low?",
           "Because the Earth’s field is inclined, // the body’s induced magnetisation acts like a tilted dipole, // giving a positive part and a "
           "negative part on opposite sides."),
        *Q("At the magnetic equator, what does a magnetic body look like?",
           "Mostly a low over the body with small highs on the north and south sides — // nearly the opposite of the pole. // That is why RTP is "
           "hard there and reduction to the equator or analytic signal is used."),
        *Q("What is remanent magnetisation and why does it matter?",
           "Magnetisation locked in when the rock formed. // It can point in a different direction from the present field, // so RTP, which "
           "assumes induced magnetisation, can place the anomaly wrongly."),
        *Q("Polynomial regional vs upward continuation regional?",
           "A polynomial is a purely mathematical smooth surface; // upward continuation is physics-based — what the field would look like higher "
           "up. // I used a third-order polynomial here and upward continuation in the Andaman project."),
        *Q("What is the analytic signal?",
           "The combined amplitude of the horizontal and vertical derivatives. // Its maxima sit over source edges, // and it depends much less on "
           "the magnetisation direction."),
        LINK("This is <b>exactly</b> the processing behind the gold project’s <b>RTP aeromagnetics layer</b>: IGRF and diurnal corrections → RTP → "
             "regional–residual separation. In our prototype, <b>mag_residual</b> (RTP minus a smooth 2 km regional) finds local magnetic lows "
             "from <b>magnetite destruction</b>, and the <b>analytic signal</b> you computed is the safer alternative to RTP for Nicaragua’s "
             "low magnetic latitude."),
    ]

    # =====================================================================================
    # CV — SIH
    # =====================================================================================
    PRE["CV — Competition: Smart India Hackathon (Sep 2025)"] = [
        LEARN("The technology in simple words", [
            "<b>Transfer learning with EfficientNetB3</b>: start from a network pre-trained on ImageNet (millions of photos), replace the last "
            "layer with our pest classes, and fine-tune. EfficientNet scales depth, width and image resolution together (“compound "
            "scaling”), giving good accuracy for its size; B3 works at about 300×300 pixels.",
            "<b>Speech pipeline</b>: speech-to-text in the farmer’s language → text query → LLM → answer → text-to-speech back in the same "
            "language.",
            "<b>FastAPI backend</b>: a Python web service with <b>endpoints</b> (URLs) such as /predict-image or /ask. It validates inputs, "
            "calls the right model, and returns JSON. It orchestrated the two AI models, the LLM queries and the multimodal (image + "
            "voice + text) pipeline.",
        ]),
    ]
    POST["CV — Competition: Smart India Hackathon (Sep 2025)"] = [
        P("More cross-questions", "h2"),
        *Q("Fine-tuning vs feature extraction?",
           "Feature extraction freezes the pre-trained layers and trains only the new last layer. // Fine-tuning also updates some deeper layers "
           "with a small learning rate. // Fine-tuning usually gives better accuracy when we have enough data."),
        *Q("How do you reduce overfitting with images?",
           "Data augmentation, // dropout, // early stopping on validation loss, // and transfer learning instead of training from scratch."),
        *Q("What is an API endpoint?",
           "A specific URL of the backend that performs one task — // for example, send an image, receive the predicted pest and confidence."),
        *Q("How did the backend combine two models and an LLM?",
           "Each request is routed by type: // images to the vision model, // voice to the speech model, // and the resulting text, plus the "
           "prediction, goes to the LLM to produce advice."),
        *Q("What would you improve?",
           "Report validation and field-test accuracy clearly, // add confidence thresholds so low-confidence predictions ask for a human check, "
           "// and log real user feedback to improve the models."),
        LINK("The hackathon shows you can build an end-to-end <b>decision-support tool</b> that joins several models and data types for "
             "non-experts — the same shape as the gold system (three engines + several data layers → a target card). The LLM part "
             "connects to the <b>Global Deposit Library</b> (extracting facts from NI 43-101 reports), and the backend/app experience "
             "is how we delivered the prototype as a Streamlit app."),
    ]

    # =====================================================================================
    # CV — Coursework, skills
    # =====================================================================================
    POST["CV — Coursework, skills and tools"] = [
        P("How each skill helps the gold project", "h2"),
        table([
            ["Skill on your CV", "Where it is used in the gold project"],
            ["Python, NumPy, Pandas", "The whole pipeline: tables of soils, grids of 14,400 cells, feature tables"],
            ["SciPy", "cKDTree for distance to faults and IDW; gaussian_filter for regional fields and densities; FFT for derivatives"],
            ["scikit-learn", "Logistic regression, Random Forest, ExtraTrees, GroupKFold spatial CV, PCA, DBSCAN, metrics"],
            ["PyTorch, Torchvision", "Future: CNNs on map patches or core photos when enough labels exist"],
            ["OpenCV", "Future: digitising scanned maps and figures from old reports"],
            ["Streamlit", "The live app (maps, target cards, validation, library)"],
            ["LangChain", "Future: LLM pipelines for the Global Deposit Library (extraction, RAG search)"],
            ["MATLAB", "Prototyping potential-field filters and inversion"],
            ["Git / GitHub", "Version control of the prototype; deployed from GitHub to Streamlit Cloud"],
            ["OpendTect", "3D interpretation skills; useful if seismic data exist over a project"],
            ["Rayfract, SoilSpy", "Near-surface velocity — weathering thickness, depth to bedrock"],
            ["Excel", "Quick QA/QC of assay tables and data inventories"],
            ["Well-log interpretation", "Downhole geophysics in gold drill holes (susceptibility, density, resistivity)"],
            ["Facies classification", "Same task as classifying alteration or lithology from geophysics"],
            ["Velocity modelling", "Physical-property modelling of the subsurface — the mindset behind 3D targets"],
        ], [42 * mm, W - 42 * mm]),
        P("More cross-questions on skills", "h2"),
        *Q("What is a KD-tree and why use it?",
           "A data structure that splits space so nearest-neighbour searches are fast. // In the prototype, finding the nearest fault point for "
           "14,400 cells takes a fraction of a second with SciPy’s cKDTree."),
        *Q("Pandas vs NumPy?",
           "NumPy is for fast numerical arrays. // Pandas adds labelled tables with columns, grouping and joins — ideal for assay and sample "
           "tables."),
        *Q("How do you write reliable code?",
           "Small functions, // clear names, // unit tests for tricky rules — the prototype has eight tests, for example for ‘less than’ values "
           "and unit conversions — // and version control."),
        *Q("What is a virtual environment and why use it?",
           "An isolated set of Python packages for one project, // so versions do not clash and the work is reproducible."),
    ]

    # =====================================================================================
    # CV — Awards
    # =====================================================================================
    POST["CV — Awards and achievements"] = [
        *Q("Which achievement are you most proud of?",
           "Being selected for the Reliance Foundation Scholarship from more than 58,000 applicants. // And, recently, building a full working "
           "prototype for this interview in two days."),
        LINK("Scholarships show consistency and motivation; the prototype shows you can deliver under time pressure — both matter for a "
             "short, intense internship."),
    ]

    # =====================================================================================
    # NEW PART A: Core gold geology, mining and metallurgy
    # =====================================================================================
    gold_geo = [
        LEARN("The exploration funnel", [
            "Country → mineral belt → district → prospect → drill target → discovery → resource → mine. At each step the area shrinks "
            "and the cost per square kilometre rises. Prospectivity modelling works at the district-to-prospect scale.",
        ]),
        P("Main gold deposit types — know this table", "h2"),
        table([
            ["Type", "Setting & depth", "Alteration", "Geophysics", "Pathfinders", "Examples"],
            ["Low-sulphidation epithermal", "Volcanic arcs; < ~1 km; boiling zone", "Quartz–adularia, sericite/illite, clays; outer propylitic",
             "Magnetic low, K high, resistive silica", "Ag, As, Sb, Hg, Se", "Hishikari, Midas, El Limón"],
            ["High-sulphidation epithermal", "Above porphyries; shallow", "Advanced argillic: alunite, kaolinite, pyrophyllite; vuggy silica",
             "Magnetic low, K depleted", "Cu, As, Sb, Bi", "Yanacocha, Pueblo Viejo"],
            ["Porphyry Cu–Au", "Intrusions; 1–5 km", "Potassic core (K-feldspar, biotite, magnetite), phyllic, propylitic",
             "Magnetic high core, IP chargeable halo", "Cu, Mo, Au", "Bingham, Grasberg"],
            ["Orogenic", "Shear zones in metamorphic belts; 2–20 km formation", "Quartz–carbonate–sericite",
             "Linear magnetic breaks, conductors", "As, W, Sb, Te", "Kalgoorlie, Muruntau"],
            ["Carlin-type", "Silty carbonates; shallow", "Decalcification, silicification (jasperoid)",
             "Subtle; structural", "As, Sb, Hg, Tl", "Goldstrike (Nevada)"],
        ], [26 * mm, 30 * mm, 36 * mm, 28 * mm, 20 * mm, W - 140 * mm]),
        LEARN("Anatomy of a low-sulphidation system (top to bottom)", [
            "<b>Surface</b>: sinter (hot-spring silica), steam-heated clay blankets. <b>Upper ~100–300 m</b>: boiling zone — bladed calcite, "
            "colloform–crustiform banded quartz, adularia, highest gold grades in ore shoots. <b>Deeper</b>: base-metal-richer veins, lower "
            "gold. <b>Around</b>: sericite/illite → smectite clays → propylitic chlorite–epidote halo kilometres wide.",
            "Gold travels as the bisulphide complex Au(HS)₂⁻. Boiling removes H₂S into the vapour → complex breaks → gold precipitates. "
            "Hence ore is concentrated over a limited vertical range — the depth window matters.",
        ]),
        LEARN("Mining words you must know", [
            "<b>Grade</b>: grams of gold per tonne (g/t). <b>1 troy ounce = 31.1 g</b>. <b>Contained ounces</b> = tonnes × grade ÷ 31.1.",
            "<b>Cut-off grade</b>: lowest grade that pays to mine and process. <b>Resource</b> (Inferred → Indicated → Measured, by "
            "confidence) vs <b>Reserve</b> (Probable → Proven, economically mineable after studies). NI 43-101 (Canada) / JORC (Australia) "
            "set the rules; a Qualified / Competent Person signs.",
            "<b>Drilling</b>: <b>RC</b> (reverse circulation, rock chips, cheaper and faster) vs <b>diamond core</b> (solid core, structure "
            "and orientation, more expensive); shallow <b>aircore/RAB</b> for geochemistry under cover. Each hole has a <b>collar</b> "
            "(X, Y, Z), <b>surveys</b> (azimuth and dip down the hole) and <b>assay intervals</b>. Intervals are <b>composited</b> to equal "
            "lengths. <b>True width</b> ≈ intercept length × sin(angle between hole and vein).",
            "<b>QA/QC</b>: certified reference materials (standards), blanks and duplicates are inserted in sample batches to check the lab.",
        ]),
        LEARN("Metallurgy in one paragraph", [
            "<b>Free-milling</b> gold is recovered by gravity separation and <b>cyanide leaching</b> (CIL/CIP in tanks, or heap leach for "
            "low grade), often > 90% recovery. <b>Refractory</b> gold is locked in sulphides (arsenopyrite, arsenian pyrite) and needs "
            "<b>flotation</b> plus pre-treatment — roasting, pressure oxidation (POX) or bio-oxidation (BIOX) — before leaching. Carbon in "
            "Carlin ores can be <b>preg-robbing</b>. Arsenic, antimony and mercury are <b>deleterious</b> (penalties, environment). That is "
            "why our targets carry an <b>As/Sb red flag</b>.",
        ]),
        P("Cross-questions on gold geology and mining", "h2"),
        *Q("Why do epithermal veins often have banded quartz and bladed calcite?",
           "Banded, colloform quartz forms from repeated pulses of silica-rich fluid. // Bladed calcite forms when the fluid boils and loses CO₂. // "
           "So bladed calcite is a direct clue that we are near the boiling zone, where gold drops out."),
        *Q("What is a sinter and why is it important?",
           "Silica deposited by hot springs at the old surface. // Finding sinter means the paleosurface is preserved, // so the ore zone may "
           "lie a few hundred metres below."),
        *Q("RC vs diamond drilling — which for a first test?",
           "RC is cheaper and faster for testing many targets. // Diamond core is better when we need structure, vein orientation and "
           "high-quality samples — // often used for the best targets or to follow up RC hits."),
        *Q("What is true width and why do investors care?",
           "The real thickness of the vein, not the length the hole crossed. // A hole drilled at a low angle to a vein gives a long, "
           "misleading intercept. // Investors compare true widths to judge tonnage."),
        *Q("Resource vs reserve?",
           "A resource is gold that has reasonable prospects of extraction. // A reserve is the part shown to be economically mineable after "
           "engineering and economic studies."),
        *Q("What is cut-off grade?",
           "The lowest grade that pays for mining and processing. // It depends on the gold price, costs and recovery."),
        *Q("Why would a mining investor care about arsenic early?",
           "Because high arsenic often means refractory gold — // more expensive processing, lower recovery, smelter penalties and "
           "environmental costs. // It can change whether a deposit is worth developing."),
    ]
    NEW_BEFORE["Gold project — the Sun Valley system explained"] = [
        ("Core concepts — gold geology, mining and metallurgy",
         "Read this once: it lets you answer the geologists, mining engineers and metallurgists in the panel.", gold_geo),
    ]

    # =====================================================================================
    # NEW PART B: ML and algorithms from zero
    # =====================================================================================
    ml = [
        LEARN("Machine learning basics", [
            "<b>Supervised</b> learning: learn from examples with answers (labels) — classification (gold / not gold) or regression "
            "(grade). <b>Unsupervised</b>: find structure without labels — clustering (k-means, DBSCAN), dimension reduction (PCA), "
            "anomaly detection.",
            "<b>Training / validation / test</b>: train on one part, tune on another, report on a part never used. <b>Cross-validation</b> "
            "rotates the held-out part to use data efficiently. <b>Bias–variance</b>: too simple → misses patterns (bias); too complex → "
            "memorises noise (variance, overfitting).",
            "<b>Metrics</b>: accuracy; precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2PR/(P+R); ROC-AUC = probability a random "
            "positive scores above a random negative; PR-AUC = area under precision–recall curve (baseline = share of positives).",
        ]),
        P("The algorithms — one card each", "h2"),
        table([
            ["Algorithm", "How it works (simple)", "Strengths / weaknesses", "Key settings"],
            ["Logistic regression", "Weighted sum of features → sigmoid → probability; trained by minimising log-loss",
             "Simple, explainable, fast / only linear boundaries", "C (inverse regularisation), class_weight"],
            ["Decision tree", "Splits data with yes/no questions that make groups purer (Gini = 1 − Σp²)",
             "Readable, non-linear / unstable, overfits alone", "max_depth, min_samples_leaf"],
            ["Random Forest", "Many trees on bootstrap samples, random feature subset at each split; average the votes",
             "Robust, little tuning / less sharp than boosting", "n_estimators, max_features, min_samples_leaf"],
            ["ExtraTrees", "Like RF but split thresholds are random too", "Even lower variance, fast / slightly higher bias", "same as RF"],
            ["Gradient boosting", "Trees added one by one; each fits the errors (gradients) of the current model; learning rate shrinks steps",
             "Very accurate on tables / can overfit small data", "n_estimators, learning_rate, depth/leaves"],
            ["LightGBM", "Fast gradient boosting: histogram binning, grows the leaf with the biggest gain", "Fast, strong / needs leaf limits",
             "num_leaves, min_child_samples, subsample"],
            ["XGBoost", "Gradient boosting with strong regularisation", "Accurate, popular / many settings", "max_depth, eta, lambda"],
            ["SVM", "Finds the widest margin between classes; kernels for curves", "Good on small data / slow on big, needs scaling", "C, kernel, gamma"],
            ["KNN", "Class of the k nearest training samples", "Simple / needs scaling, slow at prediction", "k, distance"],
            ["k-means", "Groups points around k centres", "Fast / needs k, round clusters", "k"],
            ["DBSCAN", "Groups points that are within distance eps of each other", "Any shape, finds noise / sensitive to eps", "eps, min_samples"],
            ["PCA", "Rotates data to directions of largest variance", "Reduces dimensions, shows associations / linear", "n_components"],
            ["CNN", "Learned filters slide over images; layers build complex patterns", "Best for images / needs lots of data", "layers, filters, learning rate"],
        ], [24 * mm, 56 * mm, 46 * mm, W - 126 * mm]),
        LEARN("Explaining models: SHAP", [
            "SHAP gives each feature a contribution to one prediction, based on <b>Shapley values</b> from game theory — the average extra "
            "effect of adding that feature over all possible orders. Contributions add up to (prediction − average prediction). TreeSHAP "
            "computes them exactly and quickly for tree models.",
        ]),
        LEARN("Spatial data science words", [
            "<b>Spatial autocorrelation</b>: near things are more alike (Tobler’s first law). <b>Spatial block CV</b>: hold out whole "
            "areas. <b>Variogram</b>: how similarity decreases with distance; its <b>range</b> tells how far correlation reaches. "
            "<b>Kriging</b>: interpolation that uses the variogram and gives an error map. <b>IDW</b>: weights by 1/distanceᵖ. "
            "<b>Positive–unlabelled (PU) learning</b>: only positives are known; the rest is unknown, not negative.",
        ]),
        LEARN("LLMs in one page", [
            "A large language model predicts the next <b>token</b> using a <b>transformer</b> (attention lets every word look at every other "
            "word). <b>Embeddings</b> turn text into vectors so similar meanings are close. <b>RAG</b> retrieves relevant passages and "
            "gives them to the model, so answers cite sources. <b>Structured output</b> forces answers into a fixed schema (fields, types). "
            "<b>Hallucination</b> = confident but unsupported text; control it with schemas, citations, ‘unknown’ allowed and human checks.",
        ]),
        P("The algorithms we used in the gold prototype — and why", "h2"),
        table([
            ["Where", "Algorithm / method", "Exact setting", "Why this choice"],
            ["Soil interpolation", "IDW", "16 nearest samples, power 2, max 600 m, min distance 125 m", "Fast, transparent; kriging is the upgrade"],
            ["Geochem scaling", "Robust z-score on log10", "(x − median)/(1.4826 × MAD)", "Anomalies do not distort the background"],
            ["Pathfinder factor", "PCA", "PC1 of standardised log Au, As, Sb", "Captures the joint epithermal signal (loadings ≈ 0.56–0.59)"],
            ["Distances", "KD-tree", "Faults densified every 25 m", "Exact nearest-fault distance for 14,400 cells"],
            ["Magnetic filters", "FFT upward continuation + derivatives", "200 m UC; regional = Gaussian σ 2 km", "Tilt and residual without noise blow-up"],
            ["ML baseline", "Logistic regression", "Scaled, C = 0.3, balanced", "Shows whether non-linear models add value"],
            ["ML", "Random Forest", "400 trees, leaf ≥ 3, √features, balanced_subsample", "Robust standard"],
            ["ML (best)", "ExtraTrees", "400 trees, leaf ≥ 3, balanced", "Best spatial AUC 0.939 — low variance with 65 positives"],
            ["ML", "LightGBM", "300 trees, lr 0.03, 15 leaves, subsample 0.8", "Strong boosting comparison (0.935)"],
            ["Validation", "GroupKFold", "5 folds on 5 km blocks", "Honest spatial test"],
            ["Uncertainty", "Bootstrap ensemble", "Resampled positives and negatives (20 models in a full run)", "Spread = model uncertainty"],
            ["Explanation", "SHAP TreeExplainer", "On top-10% cells", "Key evidence for each target"],
            ["Knowledge model", "Fuzzy logistic memberships + gamma", "γ = 0.85; memberships in percentile space", "Rules transfer between surveys"],
            ["Statistics check", "Weights of Evidence", "7 binary patterns", "Which clues really associate with workings"],
            ["Analogue", "1 − RMS similarity", "7 evidence dimensions × 5 deposit types", "Compare with deposit models"],
            ["Hide-and-rediscover", "DBSCAN", "eps 2.5 km → 15 districts", "Group workings into districts to hide"],
            ["Targets", "Connected components", "Top 3% cells, 8-connected, ≥ 3 cells", "Turn a map into patches"],
        ], [26 * mm, 32 * mm, 52 * mm, W - 110 * mm]),
        P("Cross-questions on algorithms", "h2"),
        *Q("Why does a Random Forest use random feature subsets?",
           "So the trees are different from each other. // If every tree used the strongest feature first, they would all look alike, // and "
           "averaging similar trees does not reduce errors much."),
        *Q("What is out-of-bag error?",
           "Each tree is trained on a bootstrap sample, so about a third of the data is left out for that tree. // Predicting those left-out samples "
           "gives a free validation estimate — // but on maps it is still a random split, so I prefer spatial CV."),
        *Q("What does the learning rate do in boosting?",
           "It shrinks each new tree’s contribution. // Smaller learning rate needs more trees but usually generalises better."),
        *Q("Why can boosting overfit more than Random Forest?",
           "Because each tree keeps chasing the remaining errors, // including noise, // while Random Forest averages independent trees."),
        *Q("What is regularisation?",
           "Any constraint that keeps a model simpler — // penalties on weights, limits on tree depth or leaf size, fewer leaves, subsampling — // "
           "to reduce overfitting."),
        *Q("Gini vs entropy?",
           "Both measure how mixed a group is. // Gini is one minus the sum of squared class shares; entropy uses logarithms. // They usually give "
           "very similar trees."),
        *Q("Why are tree models good for exploration data?",
           "They handle mixed features — distances, ratios, categories — // non-linear effects and interactions, // need little scaling, and work "
           "with explanation tools like SHAP."),
        *Q("What are Shapley values intuitively?",
           "Imagine features as players sharing a prize — the prediction. // A feature’s Shapley value is its average extra contribution over all "
           "orders in which players can join. // It is fair and the parts add up to the total."),
        *Q("What is calibration?",
           "Whether a predicted probability of 0.8 really means 80 percent. // Our scores are rankings from PU learning, so I do not treat them as "
           "calibrated probabilities."),
        *Q("When would you use DBSCAN instead of k-means?",
           "When clusters have irregular shapes or I don’t know their number, // and when I want isolated points marked as noise — // like grouping "
           "old workings into districts."),
    ]
    NEW_BEFORE["Gold project — the Sun Valley system explained"].append(
        ("Core concepts — machine learning and algorithms from zero",
         "Everything the ML engine, your CV projects and the cross-questions rely on.", ml))

    # =====================================================================================
    # Gold project — system explained (extra)
    # =====================================================================================
    POST["Gold project — the Sun Valley system explained"] = [
        LEARN("Why each of the six layers is in the model", [
            "<b>RTP aeromagnetics</b> — alteration destroys magnetite → local magnetic low; also maps faults and intrusions.",
            "<b>Radiometrics (K, Th)</b> — sericite/adularia add potassium; K/Th removes the rock-type effect.",
            "<b>Soil Au, As, Sb</b> — the system leaks pathfinders to the surface; As and Sb spread wider than gold.",
            "<b>Structures and veins</b> — fluid pathways and traps; distance, density, intersections, orientation.",
            "<b>Historical workings</b> — where gold was found → positive labels (biased to outcropping deposits).",
            "<b>Drill collars</b> — validation only: they encode past decisions, so using them as inputs would leak the answer.",
        ]),
        *Q("What does ‘reusable on any licence’ mean technically?",
           "No location is hard-coded. // The projection, boundary, cell size, layer files and geology rules sit in a settings file. // A new "
           "licence means a new settings file and cleaning its data — the code stays the same."),
        *Q("Why does the Library prevent finding only ‘more of the same’?",
           "If we only learn from local workings, the model finds places that look like those workings. // The Library brings what deposits look "
           "like worldwide, // so a new style of target — like a blind deposit — can still score well."),
        *Q("What is the feedback loop?",
           "When new drilling or field checks come in, they update the labels, // and the models are retrained. // So the system improves with every "
           "drilling season."),
    ]

    # =====================================================================================
    # NEW PART C: how our prototype works — module by module
    # =====================================================================================
    arch = [
        LEARN("Data flow at a glance", [
            "settings file → <b>synthetic data room</b> (GeoTIFF, GeoPackage, CSV) → <b>GeoClean</b> → <b>250 m grid</b> → <b>23 features</b> "
            "+ <b>labels</b> → three engines (<b>ML</b>, <b>fuzzy + WofE</b>, <b>analogue</b>) → <b>validation</b> → <b>integration</b> "
            "(prospectivity + confidence) → <b>targets</b> → GeoTIFFs, CSV, GeoPackage, figures → <b>Streamlit app</b> (online from GitHub). "
            "Whole run ≈ 40–60 seconds; 8 unit tests.",
        ]),
        P("Module 1 — settings file", "h2"),
        LEARN("What it holds", [
            "Name, projection (EPSG:32616 = UTM 16N for Nicaragua; Chile would be UTM 19S), licence bounds (30 × 30 km), cell size 250 m, "
            "block size 5 km, file names of the six layers, host-rock favourability (andesite 1.0, tuff 0.9, rhyolite 0.5, sediments 0.15, "
            "intrusive 0.1), label rules (positive within 250 m of a working; negatives beyond 2 km), fuzzy rules and gamma, target rules "
            "(top 3%, ≥ 3 cells).",
        ]),
        P("Module 2 — synthetic data room", "h2"),
        LEARN("How the fake district was built (and why it is realistic)", [
            "Survey grids at <b>100 m</b> (finer than the model grid, like real surveys). Five rock units from a smoothed random field. "
            "<b>21 faults</b>: 3 regional NE ‘feeders’ (22–32 km long), NE and NW secondary faults.",
            "<b>30 deposits</b>: 55% placed near fault intersections, the rest along faults (feeders preferred), accepted mostly in andesite or "
            "tuff, at least 1.5 km apart. Each had a 40% chance of being <b>blind</b> (top 150–400 m deep, only 12% of the soil signal) — "
            "this run produced <b>10 blind</b> deposits.",
            "Around each deposit: magnetic <b>low</b> (≈ 650 m halo), <b>K up</b> and <b>Th slightly down</b> (≈ 700 m halo), soil Au "
            "(≈ 300 m), As and Sb (≈ 550 m). A <b>6 × 5 km gap</b> in the magnetic survey. <b>Workings</b> on 80% of outcropping deposits "
            "plus 2 random pits (label noise). <b>Soils</b>: 7 campaigns around workings + 3 grassroots (sampling bias), 200 × 100 m "
            "spacing, censored values, one campaign in lat/lon and Au in ppm, 1% duplicates. <b>55 drill holes</b> (60% near deposits).",
        ]),
        *Q("Isn’t a synthetic test too easy?",
           "In some ways yes — I designed the geology, so the rules match it. // But I made it hard on purpose: label noise, biased sampling, blind "
           "deposits with weak signals, a survey gap and messy data. // The point is to prove the workflow and the validation are correct."),
        P("Module 3 — GeoClean", "h2"),
        LEARN("Rules", [
            "Remove duplicate sample IDs (88). Parse ‘&lt;2’ → half the detection limit + flag (19% of Au). Convert all gold to ppm "
            "(7,833 values from ppb). Reproject every row from its recorded EPSG code to the licence projection with pyproj (1,008 rows "
            "from lat/lon). Output: one clean table with x, y, Au_ppm, As_ppm, Sb_ppm and censoring flags.",
        ]),
        P("Module 4 — grid and labels", "h2"),
        LEARN("Rules", [
            "120 × 120 cells of 250 m = 14,400 cells (13,920 valid — the magnetic gap removes the rest). Survey grids are resampled by "
            "<b>cell averaging</b>. Each cell gets a 5 km <b>block id</b>. Positives: cells within 250 m of a working → <b>65</b>. "
            "Negatives: random cells more than 2 km from any working, 10 per positive.",
        ]),
        P("Module 5 — the 23 features (formulas)", "h2"),
        table([
            ["Group", "Feature", "How it is computed"],
            ["Pathway", "dist_fault", "KD-tree distance to fault points every 25 m"],
            ["", "fault_density", "Fault length per km², Gaussian-smoothed (σ = 1 km)"],
            ["", "dist_intersection / intersection_density", "Distance to / smoothed count (σ = 1.5 km) of fault crossings"],
            ["Trap", "host_membership", "Favourability of the rock unit from the settings file"],
            ["", "dist_contact", "Distance to the nearest change of rock unit"],
            ["", "host_* (one-hot)", "One column per rock unit"],
            ["Alteration", "rtp", "RTP magnetic value"],
            ["", "mag_residual", "RTP minus Gaussian-smoothed regional (σ = 2 km) → local lows"],
            ["", "tilt", "arctan(VDR / THDR) after 200 m upward continuation (FFT)"],
            ["", "k, th, k_th_ratio", "Radiometric K, Th and K / Th"],
            ["", "k_residual", "K minus the median K of that rock unit"],
            ["Leakage", "au_z, as_z, sb_z", "Robust z of log10 values, IDW to the grid"],
            ["", "pathfinder_pc1", "First principal component of log Au, As, Sb"],
            ["", "geochem_coverage", "1 if a soil sample lies within 600 m, else 0"],
        ], [22 * mm, 48 * mm, W - 70 * mm]),
        P("Module 6 — the ML engine", "h2"),
        LEARN("Steps", [
            "Build the training set (65 positives + 650 far negatives) → compare four models with <b>5-fold GroupKFold on 5 km blocks</b> "
            "and with random 5-fold (to show the leak) → pick the best tree model (ExtraTrees) → train a <b>bootstrap ensemble</b> (mean = "
            "ML score, spread = uncertainty) → <b>SHAP</b> on the top 10% of cells for explanations.",
        ]),
        P("Module 7 — fuzzy logic and Weights of Evidence", "h2"),
        LEARN("Formulas", [
            "Membership μ = 1 / (1 + e^(−(r − i)/s)) where r = percentile rank of the value, i = inflection percentile, s = slope; "
            "reversed for ‘decreasing’ clues. Rules: distance to fault (decreasing, 30th pct), to intersection (25th), magnetic residual "
            "(decreasing, 20th), tilt (30th), K/Th and K residual (increasing, 80th), Au/As/Sb z (increasing, 85th; ranked only among "
            "sampled cells).",
            "<b>Pathway</b> = OR(fault, intersection). <b>Trap</b> = host favourability. <b>Alteration</b> = ½·[OR(mag low, tilt) + "
            "OR(K/Th, K residual)]. <b>Leakage</b> = OR(Au, mean(As, Sb)), scaled to 0.2–1 where sampled, 0.5 where not sampled.",
            "<b>Gamma</b>: μ = (1 − Π(1 − μᵢ))^γ × (Π μᵢ)^(1−γ), γ = 0.85.",
            "<b>WofE</b>: W⁺ = ln[P(B|D)/P(B|¬D)], W⁻ = ln[P(¬B|D)/P(¬B|¬D)], contrast C = W⁺ − W⁻; studentised C > 2 is significant.",
        ]),
        P("Module 8 — analogue engine", "h2"),
        LEARN("Formula", [
            "Seven evidence values per cell (near structure, volcanic host, magnetic low, magnetic high, K alteration, Au leakage, As–Sb "
            "leakage) compared with each deposit-type profile: similarity = 1 − RMS difference. Score = similarity to LS epithermal − "
            "0.5 × (how much better another type fits, if any). Analogues = named deposits of the best-matching type.",
        ]),
        P("Module 9 — validation", "h2"),
        LEARN("Four checks", [
            "<b>Spatial vs random CV</b> (0.939 vs 0.993). <b>Success-rate curves</b> (% workings captured vs % area). "
            "<b>Hide-and-rediscover</b>: DBSCAN (eps 2.5 km) groups workings into 15 districts; each is hidden in turn (labels within 1.5 km "
            "removed), the model is retrained, and we check if the district reappears in the top 10%. <b>Blind deposits</b>: are any of "
            "their 3 × 3 cells in the top 10%? <b>Drill holes</b>: percentile of good (≥ 1 g/t) vs poor holes.",
        ]),
        P("Module 10 — integration", "h2"),
        LEARN("Formulas", [
            "Each engine → percentile rank. Weight ∝ max(AUC − 0.5, 0.02) → ≈ ⅓ each here. Prospectivity = weighted mean. "
            "Agreement = 1 − std(three ranks)/0.5. Relative ML uncertainty = spread / (mean + 0.05), ranked. "
            "<b>Confidence = 0.7 × agreement + 0.3 × (1 − uncertainty rank)</b>. Classes: High ≥ 0.75, Medium ≥ 0.55, Low below.",
        ]),
        P("Module 11 — targets", "h2"),
        LEARN("Rules", [
            "Top 3% of cells → join 8-connected neighbours → keep patches ≥ 3 cells → 15 targets. Location = best cell. Orientation = the "
            "most common nearest fault in the patch → strike, dip; dip direction = strike + 90°; drill azimuth = dip direction + 180°; drill "
            "dip −55°. Depth: mean soil Au z > 1.5 with coverage → 0–150 m, else 150–400 m (possible blind). Evidence = top 3 mean SHAP "
            "features. Red flags: mean As or Sb z > 2 (metallurgy); coverage < 30% (sample first). "
            "<b>Rank score</b> = 0.5 × best prospectivity + 0.3 × confidence + 0.2 × min(area/1 km², 1).",
        ]),
        P("Module 12 — delivery", "h2"),
        LEARN("Outputs", [
            "GeoTIFFs (ML probability, uncertainty, fuzzy, analogue, prospectivity, confidence), targets as CSV and GeoPackage, five "
            "figures, metrics JSON. <b>Streamlit app</b> with Map, Targets, Validation and Library tabs, deployed free on Streamlit "
            "Community Cloud from GitHub; it builds the results itself on first start. Also a Google Colab notebook.",
        ]),
    ]
    NEW_BEFORE["Gold project — our prototype: the full presentation"] = [
        ("Gold project — how our prototype works, module by module",
         "The exact design and settings. Read this so no ‘how exactly did you…?’ question surprises you.", arch),
    ]

    # =====================================================================================
    # Gold project — more cross-questions
    # =====================================================================================
    POST["Gold project — cross-questions"] = [
        P("More project cross-questions", "h2"),
        *Q("Why 250-metre cells?",
           "The company brief suggests 250 to 500 metres. // 250 metres matches the size of alteration halos and soil anomalies — hundreds of "
           "metres — // while keeping the grid small enough to run fast. // Much smaller cells would give false precision, because the soil "
           "spacing and the survey resolution do not support it."),
        *Q("Why percentile ranks before combining?",
           "The three engines give numbers on different scales — a probability, a fuzzy value, a similarity. // Ranks put them on the same 0 to 1 "
           "scale, so a weighted average is fair."),
        *Q("Why weight by AUC minus 0.5?",
           "0.5 is random guessing, so AUC minus 0.5 is real skill. // A method that is no better than random gets almost no weight."),
        *Q("Why negatives at more than 2 km?",
           "To avoid calling the edge of a known deposit ‘barren’. // Halos reach hundreds of metres to about a kilometre, // so 2 km keeps "
           "negatives outside them."),
        *Q("Why ten negatives per positive?",
           "Enough examples of background without drowning the 65 positives. // Class weights balance the rest."),
        *Q("Are your features correlated? Is that a problem?",
           "Yes, some are — for example K and K/Th. // Tree models handle correlation for prediction, // but it can split importance between "
           "related features, so I read SHAP by groups — pathway, trap, alteration, leakage."),
        *Q("Why median and MAD instead of mean and standard deviation?",
           "Because anomalies are exactly the outliers we look for. // Mean and standard deviation are pulled by them; median and MAD are not."),
        *Q("Why 200 metres of upward continuation?",
           "It removes the shortest-wavelength noise before taking derivatives, // while keeping anomalies of a few hundred metres — the size of "
           "alteration halos."),
        *Q("How did you handle the gap in the magnetic survey?",
           "Cells without magnetic data are marked invalid and left out, // instead of being filled with invented values. // In a real project we "
           "would mark them ‘no data’ on the map."),
        *Q("How would you validate the fuzzy model if it uses no labels?",
           "By checking it against the known workings afterwards — AUC 0.924 — and with the same success-rate and hide-and-rediscover tests. // The "
           "labels are used only to score it, never to build it."),
        *Q("What does the analogue penalty do?",
           "If a cell looks even more like another deposit type — for example a porphyry with a magnetic high — // its epithermal score is reduced, "
           "so we do not chase the wrong system."),
        *Q("Why the top 3 percent for targets?",
           "It gives a manageable number of targets — fifteen — for a 900 square-kilometre licence. // The threshold is a setting; a company can "
           "choose it from its budget."),
        *Q("What does a spatial AUC standard deviation of 0.028 mean?",
           "The score changed little between the five spatial folds, // so performance is stable across different parts of the licence."),
        *Q("Why did LightGBM not win?",
           "It was close — 0.935 against 0.939. // With only 65 positives, boosting has less room to learn than on big data, // and the extra "
           "randomness of ExtraTrees helps with variance."),
        *Q("How would you transfer this to Chile?",
           "New settings file — UTM 19 South, new boundary and rock names — // clean the new data room, // recalibrate fuzzy thresholds with local "
           "geologists, // and test with hide-and-rediscover there before trusting it."),
        *Q("How would you add depth properly — a 3D model?",
           "Invert the magnetic data in 3D to see how deep the magnetic low goes, // use drill-hole lithology and assays, // and build a 3D grid "
           "where each block gets the same kind of evidence and score."),
        *Q("How would new drilling update the system?",
           "Good holes become new positives, // holes that missed become reliable negatives — better than random ones — // and the models are "
           "retrained. That is the feedback loop in your workflow."),
        *Q("How long does the system take to run?",
           "About 40 to 60 seconds for 14,400 cells on a normal computer, // including all the validation tests."),
        *Q("How did you test your code?",
           "Eight unit tests — for example, ‘less than two ppb’ becomes 0.001 ppm with a flag, unit conversion, grid indexing, fuzzy gamma "
           "limits, Weights of Evidence signs and the success-rate curve. // And I checked every map visually."),
        *Q("Why Streamlit and how is it deployed?",
           "Streamlit turns a Python script into a web app quickly. // It runs free on Streamlit Community Cloud, connected to the GitHub "
           "repository, // and the app builds its results automatically on the first start."),
        *Q("What was the hardest bug?",
           "The speckled soil maps. // One cause was a sample very close to a cell centre dominating the interpolation; // the other was thousands "
           "of unsampled cells sharing the same value and distorting the percentile ranking. // Fixing both raised the fuzzy AUC from 0.877 to 0.924."),
        *Q("If you had one more week, what would you do?",
           "Run it on real public data — for example USGS data from Nevada, which has similar epithermal deposits — // replace IDW with kriging, // "
           "and build a small real Library with LLM extraction."),
    ]

    # =====================================================================================
    # Technical — extra questions
    # =====================================================================================
    POST["Gold project — technical questions: geology"] = [
        *Q("What is the propylitic halo good for in targeting?",
           "It marks the outer footprint of the system — kilometres wide. // It tells us we are inside a hydrothermal system, // then we vector "
           "inwards towards sericite, adularia and silica."),
        *Q("What is vectoring?",
           "Using changes in alteration, geochemistry or vein textures to move step by step towards the centre of a system."),
        *Q("What is supergene enrichment?",
           "Near the surface, weathering can dissolve and re-deposit metals, // sometimes concentrating gold in an oxidised zone. // It can make shallow "
           "ore richer and easier to process."),
        *Q("Why is preservation important in epithermal systems?",
           "Because they form near the surface. // If erosion removes the top few hundred metres, the ore may be gone; // if too little is eroded, the "
           "ore is still deep. // Sinter or steam-heated clays tell us the paleosurface is close."),
    ]
    POST["Gold project — technical questions: geophysics"] = [
        *Q("What is reduction to the equator?",
           "Like RTP, but transforming to a horizontal field. // It is more stable at low magnetic latitudes, // though anomalies are harder to read."),
        *Q("How does magnetic susceptibility help in drill core?",
           "A hand-held meter measures susceptibility along the core. // Drops in susceptibility show magnetite destruction around veins — // a quick "
           "way to map alteration in drill holes."),
        *Q("What survey line spacing would you want for epithermal targeting?",
           "Tight enough to see halos of a few hundred metres — // typically 100 to 200 metre line spacing for detailed aeromagnetics or drone "
           "surveys."),
        *Q("What is a drone magnetic survey and why is it useful?",
           "A magnetometer flown on a drone at low height. // It gives high resolution over small prospects at lower cost, // and fits the prospect "
           "scale of drill targeting."),
    ]
    POST["Gold project — technical questions: ML, GIS and LLMs"] = [
        *Q("What is a GeoTIFF and a GeoPackage?",
           "A GeoTIFF is an image grid with its coordinates and projection inside. // A GeoPackage is a single database file for vector data — points, "
           "lines, polygons — and their attributes."),
        *Q("What is EPSG?",
           "A catalogue of coordinate systems with numbers — // for example EPSG 4326 is latitude–longitude, and 32616 is UTM zone 16 North."),
        *Q("What is resampling and which method did you use?",
           "Moving grid data onto a different grid. // I used cell averaging, because a 250-metre cell should represent the average of the finer "
           "100-metre survey values inside it."),
        *Q("What is a spatial join?",
           "Attaching information from one map layer to another by location — // for example, which rock unit each soil sample lies in."),
        *Q("What is RAG and how would it help the Library?",
           "Retrieval-augmented generation: find the most relevant report passages first, then let the LLM answer from them with citations. // "
           "Geologists could ask ‘find deposits like this one’ and get sourced answers."),
        *Q("How would you measure the quality of LLM extraction?",
           "Make a hand-checked sample, // compare field by field, // and compute precision and recall per field — // then only trust fields above a "
           "set quality."),
    ]
    POST["Gold project — scenario questions"] = [
        *Q("Soil sampling covers only 30 percent of the licence. What do you do?",
           "Treat unsampled areas as unknown, not barren, // rely more on geophysics, structure and analogues there, // and recommend soil sampling "
           "over high-scoring unsampled targets before drilling."),
        *Q("The best target is under a village or protected area.",
           "Flag it immediately. // Access, permits and community relations are part of a target’s value. // We would rank it lower or plan "
           "consultation early — the model is one input to the decision."),
        *Q("Your validation score drops a lot on a new licence.",
           "Check whether the deposit style or data quality differs, // whether features mean the same thing there, // and lean more on the "
           "knowledge-driven and analogue engines until local labels exist."),
        *Q("A manager asks for one number: probability of gold here.",
           "I would explain that our score is a ranking, not a calibrated probability, // and give the score, the confidence and the key evidence — // "
           "then suggest the next cheapest step to reduce uncertainty."),
        *Q("Someone wants to use drill collars as a feature to ‘improve accuracy’.",
           "I would explain that it improves the score but not the targeting, // because it teaches the model where people drilled, // and keep "
           "collars for validation only."),
    ]

    # =====================================================================================
    # HR — many more
    # =====================================================================================
    POST["HR and behavioural questions"] = [
        P("More HR questions", "h2"),
        *Q("Describe yourself in three words.",
           "Curious, // hard-working, // honest."),
        *Q("What is your biggest achievement so far?",
           "Getting the Reliance Foundation Scholarship from over 58,000 applicants — // and, practically, building a complete tested prototype of "
           "your targeting workflow in two days."),
        *Q("Tell us about a time you learned something new quickly.",
           "For this interview I had to learn gold deposit models and prospectivity methods fast. // I read the key papers, studied epithermal "
           "systems, // and applied them directly in the prototype — features, fuzzy rules and validation."),
        *Q("Tell us about a time you worked with incomplete or messy data.",
           "In the prototype, the soil data had duplicates, two units, values below detection and one campaign in latitude–longitude, // and the "
           "magnetic survey had a gap. // I wrote cleaning rules with tests, // and left the gap as ‘no data’ instead of inventing values."),
        *Q("Tell us about a mistake you made and what you learned.",
           "My first version gave every target ‘Medium’ confidence, which made the ranking useless. // I realised the uncertainty measure grew with "
           "the score itself, // switched to relative uncertainty, and checked the output again. // I learned to question results that look too "
           "uniform."),
        *Q("How do you take criticism?",
           "I listen fully, ask questions to understand it, // and treat it as free help. // In this preparation I changed my scripts many times based on "
           "feedback."),
        *Q("How do you handle a task you find boring, like data cleaning?",
           "I remind myself that bad data ruins the best model, // and I automate it — write the rule once, test it, and reuse it."),
        *Q("How do you prioritise when everything is urgent?",
           "I ask what has the biggest impact and what blocks others, // do that first, // and tell my supervisor early if something will be late."),
        *Q("Are you comfortable with ambiguity?",
           "Yes. // Exploration is full of uncertainty. // I make reasonable assumptions, write them down, test them, and stay ready to change them."),
        *Q("What would your professors say about you?",
           "That I am curious, ask many questions, // and like to connect theory with practical work — // especially in field training and "
           "potential-field projects."),
        *Q("Do you prefer working alone or in a team?",
           "Both. // I like deep focus on my own part, // but projects like this need geologists, geophysicists, data scientists and engineers to "
           "work together, // so I communicate my outputs in a way others can use."),
        *Q("Have you ever led something?",
           "In our hackathon team I owned the backend, // which meant coordinating the inputs and outputs of the other parts and making sure the "
           "pieces worked together on time."),
        *Q("How do you explain technical work to a non-technical person?",
           "With an everyday comparison and one picture. // For example: ‘The system is like a detective that collects clues from many maps, and "
           "where all clues point the same way, we drill.’"),
        *Q("What motivates you?",
           "Solving real problems with science, // and seeing my work used for a real decision."),
        *Q("How do you stay updated?",
           "I read papers and technical blogs, // follow open-source tools in geophysics and ML, // and learn by building small projects."),
        *Q("What are your plans after graduation?",
           "To work in applied exploration geophysics and data science, // building tools like this one. // I am open to further research later, but "
           "industry experience is my first goal."),
        *Q("Why should we NOT hire you?",
           "If you need someone with years of industry experience in mine geology, // I am not that yet. // But if you need someone who can connect "
           "geophysics, data and ML, and learns fast, I am a good fit."),
        *Q("Would you be able to relocate or travel for fieldwork?",
           "Yes, I am comfortable travelling for fieldwork when needed."),
        *Q("What are your stipend expectations?",
           "My priority is learning and contributing to this project. // I am comfortable with your standard internship stipend."),
        *Q("What would you do in your first week?",
           "Understand the team and the existing code and data, // read the Nicaragua data inventory, // ask questions early, // and deliver one small "
           "useful result — for example a data-quality report."),
        *Q("If you finish your task early, what would you do?",
           "Tell my supervisor, // offer to help a teammate, // or improve documentation and tests of my part."),
        *Q("Someone in the team asks you to present results as better than they are.",
           "I would politely refuse and show the honest numbers with their limits. // In an investment company, trust in the numbers is everything."),
        *Q("Tell us something not on your CV.",
           "That I built and deployed a working gold-targeting prototype online for this interview — // it is at gold-exploration.streamlit.app."),
        *Q("Rate yourself out of 10 in geophysics, Python and ML.",
           "Geophysics about 7 — strong in potential fields and field methods, still learning ore geology. // Python about 7. // ML about 6 to 7 — "
           "good fundamentals and projects, still growing in large-scale work."),
    ]

    return PRE, POST, NEW_BEFORE
