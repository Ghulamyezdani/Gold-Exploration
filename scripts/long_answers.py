"""Long, simple-word 'explain your project' answers (replace the short ones in the detailed script).

Each entry: question -> (answer, more)."""

LONG = {
    # ------------------------------------------------------------------ geophysical field training
    "Tell us about your geophysical field training.": (
        "In November and December 2025, our class did geophysical field training in West Bengal, // guided by Professor P. S. Gupta, "
        "Professor Dip Singh and Professor S. P. Sharma. // We worked in two parts — a seismic part, and a radiometric and electrical part. "
        "//<br/><br/>"
        "<b>The seismic part.</b> // We did 2D seismic refraction and MASW surveys. // First we generated the seismic waves ourselves at the surface. "
        "// Then we laid out a line of geophones, the small sensors that record ground movement, // and recorded the "
        "waves along several lines, one after another. // Then we picked the time when the first wave arrived at each "
        "geophone, // and we used Rayfract software to turn those times into a picture of how fast waves travel under the ground. // Fast "
        "means hard rock, slow means soft soil. // For MASW we used SoilSpy. // MASW uses the waves that travel along the surface, // and "
        "gives the shear-wave speed with depth — which tells us how stiff the ground is. //<br/><br/>"
        "<b>The radiometric part.</b> // We walked along a line with a GM counter, // which counts natural radiation from the rocks and soil. "
        "// At each point we counted for the same time and wrote down the number. // Changes along the line showed changes in soil and rock. "
        "//<br/><br/>"
        "<b>The electrical part.</b> // We did self-potential surveys — measuring the natural voltage in the ground — // with special copper and "
        "copper-sulphate electrodes that do not create their own voltage. // We also did resistivity profiling and vertical electrical "
        "sounding with an ABEM Terrameter. // Here we push electric current into the ground and measure the voltage, // which tells us how "
        "easily current flows — wet clay lets it flow, hard dry rock does not. // In profiling we moved along a line to see changes from "
        "place to place; // in sounding we spread the electrodes wider and wider at one point to see changes with depth. //<br/><br/>"
        "<b>What we got and what I learned.</b> // We processed all the data, made profiles and models, // and found anomalies and changes of "
        "rock type under the ground. // The biggest lesson for me was that good data starts in the field — // good contact of sensors, careful "
        "notes of positions, repeating doubtful readings. // A model is only as good as its data, // and that is exactly what the cleaning step "
        "of your gold system is about.",
        "Of all the methods, the radiometric work is closest to your project, // because your gold system uses potassium and thorium "
        "data to find altered rock."),
    # ------------------------------------------------------------------ geological field training
    "Tell us about your geological field training.": (
        "In December 2024 we did geological field training in Odisha. // The aim was to learn how to read rocks and structures directly in "
        "the field. //<br/><br/>"
        "<b>Structures.</b> // We looked at dykes — sheets of old magma that cut through other rocks; // folds — rock layers that were bent; // "
        "faults — breaks where the rock has moved; // and contacts — the boundary lines between two different rocks. // For each one I "
        "measured strike and dip with a clinocompass. // Strike is the direction of the rock surface, and dip is how steeply it slopes. // We "
        "used topographic maps to find our position and mark each measurement. //<br/><br/>"
        "<b>Beach and land survey.</b> // At Bangriposi and Dagara Beach we did beach profiling and geological surveys — // measuring the shape "
        "of the beach from the land to the water, // and describing the rocks and sediments. //<br/><br/>"
        "<b>Reading the history of the area.</b> // From erosion features, old river channels called paleochannels, and the order of sediment "
        "layers, // we worked out how the coast and the rivers changed over time — // in other words, how the area evolved. //<br/><br/>"
        "<b>Why it matters for gold.</b> // Gold-bearing fluids travel through faults and broken rock. // In this training I learned to "
        "recognise and measure exactly those structures, // and in my gold prototype, faults become features like distance to the nearest "
        "fault, // and fault direction decides which way to drill.",
        "We did not study gold veins there — the training was about structures, rock types and coastal processes. // But the skill of finding "
        "and measuring structures is the same skill used to map veins."),
    # ------------------------------------------------------------------ lithofacies
    "Explain your lithofacies project.": (
        "This project was in June and July 2026. //<br/><br/>"
        "<b>The problem.</b> // When a well is drilled, geologists want to know which rock type — called the lithofacies — is at each depth. "
        "// Labelling every metre by hand is slow. // So the goal was to teach a computer to predict the rock type from well logs. // Well "
        "logs are measurements taken down the hole — like natural radioactivity, electrical resistance and porosity. //<br/><br/>"
        "<b>The data.</b> // I used the public SEG 2016 machine-learning dataset: // 4,149 samples from 9 wells, each sample with several log "
        "values and a known rock type. //<br/><br/>"
        "<b>What I did, step by step.</b> // First I explored the data — looked at the ranges, missing values, and how many samples each rock "
        "type had. // Then I cleaned it and engineered features — made new useful columns from the logs. // I normalised the logs, so that "
        "logs with big numbers did not dominate the ones with small numbers. // Then I trained four different machine-learning models and "
        "compared them. //<br/><br/>"
        "<b>How I judged them.</b> // I used accuracy — the share of correct answers; // macro F1 — which gives every rock type equal "
        "importance, so rare rock types are not ignored; // and the confusion matrix — a table that shows which rock types get mixed up. // "
        "Then I tuned the settings of the models to get the best performance, // and looked at feature importance — which logs helped the "
        "model most. //<br/><br/>"
        "<b>What I learned.</b> // Most mistakes were between rock types that look similar on logs, which makes geological sense, // and I "
        "learned to always test a model on data it has never seen. // The same steps — clean, build features, compare models, test honestly, "
        "explain — // are exactly what I used in the machine-learning part of my gold prototype.",
        "If I did it again I would test by holding out whole wells, // because samples from the same well are very similar — // the same idea "
        "as testing on whole areas in the gold project."),
    # ------------------------------------------------------------------ F3
    "Explain your seismic facies project.": (
        "This was a deep-learning project in July 2026. //<br/><br/>"
        "<b>The problem.</b> // Seismic data is like an ultrasound picture of the ground. // Different rock packages show different patterns "
        "in that picture — smooth parallel lines, messy chaotic areas, and so on. // These patterns are called seismic facies. // Marking them "
        "by hand on a big 3D survey takes a long time, // so the goal was to let a computer do it. //<br/><br/>"
        "<b>The data.</b> // I used the public F3 dataset from the Netherlands North Sea, // which has labelled rock units. //<br/><br/>"
        "<b>What I did, step by step.</b> // First I normalised the seismic amplitudes, so that the strength of the signal was on a similar "
        "scale everywhere. // Then I cut the big seismic sections into small square pieces, called patches — // each patch is one training "
        "example. // I used data augmentation — flipping and slightly shifting patches — // to create more varied examples and help the model "
        "learn better. // Then I built and compared CNN models — // a CNN is a type of neural network that is very good at recognising "
        "patterns in images. //<br/><br/>"
        "<b>How I judged them.</b> // I measured the models with standard evaluation scores, // tuned their settings, // and showed the "
        "predicted facies on the seismic sections, // so I could check them by eye against the geology. //<br/><br/>"
        "<b>What I learned.</b> // Neighbouring seismic lines look almost the same, // so the test data must come from a separate area, "
        "otherwise the score looks too good. // That lesson is exactly why I use spatial testing in my gold prototype.",
        "The main risk is that training and test patches come from neighbouring lines — // then the model has basically seen the answer. // "
        "Keeping the test area separate solves it."),
    # ------------------------------------------------------------------ Andaman
    "Explain your Andaman–Nicobar project.": (
        "This was a MATLAB course project from February to April 2026. //<br/><br/>"
        "<b>The question.</b> // The Andaman–Nicobar region is a subduction zone — // the Indian plate is sliding under the Burma–Sunda plate. // "
        "I wanted to see the structure under the sea floor: // how deep the hard basement rock is, how deep the crust ends, and how the "
        "sinking plate is shaped. //<br/><br/>"
        "<b>The data.</b> // I used WGM2012, a world gravity map, // and GEBCO, a world map of sea-floor depth. // Gravity changes slightly "
        "with the weight of the rocks below — // heavy rock gives a little more gravity, light rock a little less. // I converted the maps to "
        "UTM coordinates, so all distances are in metres. //<br/><br/>"
        "<b>Step 1 — depths.</b> // I used spectral analysis, also called the power spectrum. // It splits the gravity map into long and short "
        "waves. // Deep rocks only make long, smooth waves; shallow rocks also make short ones. // From the slope of these parts I estimated "
        "the basement at about 2.5 kilometres // and the Moho — the bottom of the crust — at about 25 kilometres. //<br/><br/>"
        "<b>Step 2 — separating deep and shallow.</b> // I used upward continuation. // It shows the gravity as if measured from higher up, // "
        "so small shallow features fade and the big deep pattern remains. //<br/><br/>"
        "<b>Step 3 — finding faults.</b> // I used three edge tools: // the horizontal gradient, which is highest where gravity changes "
        "fastest; // the tilt angle, which shows both strong and weak edges equally; // and the shape index, which tells whether a shape is "
        "like a basin, a valley, a ridge or a dome. // Together they mapped the main faults and structural breaks. //<br/><br/>"
        "<b>Step 4 — the picture underground.</b> // I wrote a 2D weighted compact gravity inversion in MATLAB. // Inversion works backwards — "
        "from the gravity we measured to the rocks that could cause it. // Many answers can fit the same data, // so I added two rules: depth "
        "weighting, so the program does not put all the heavy rock near the surface, // and compactness, so it prefers solid, clear bodies. // "
        "The result showed how the density changes underground and the shape of the sinking slab. //<br/><br/>"
        "<b>Why it matters for gold.</b> // It is not a gold project, // but I used the same tools — upward continuation and tilt — on the "
        "magnetic map of my gold prototype, // and the edge tools help map faults, which are the pathways for gold.",
        "The main limit is that gravity alone cannot give one unique answer, // and the depths from the spectrum are averages for the whole "
        "area. // So I checked that the results made geological sense."),
    # ------------------------------------------------------------------ gravity & magnetic
    "Explain this project.": (
        "This was a course project from January to April 2026 — Subsurface Mapping Using Gravity and Magnetic Anomalies. //<br/><br/>"
        "<b>The gravity part.</b> // I processed gravity data from Payakaraopeta in Andhra Pradesh. // Raw gravity readings depend on many "
        "things besides the rocks — // the instrument slowly changes over time, gravity changes with latitude and height, and nearby hills "
        "pull too. // So I corrected step by step. // The free-air anomaly corrects for the height of each station. // The Bouguer anomaly "
        "also removes the pull of the rock layer between the station and sea level, // so what is left shows differences in rock density. "
        "//<br/><br/>"
        "<b>Regional and residual.</b> // The gravity map mixes deep, wide features and shallow, local ones. // I fitted a smooth third-order "
        "polynomial surface to stand for the deep, regional part, // and subtracted it. // What remains — the residual — shows the local "
        "features I wanted to interpret. //<br/><br/>"
        "<b>The magnetic part.</b> // In the same project I processed magnetic data. // First I removed the Earth’s main magnetic field "
        "using the IGRF model, // so only the effect of the local rocks was left. // Then I used the Hilbert transform, // which helps find "
        "the edges of magnetic bodies. // Finally I made RTP maps — reduced to the pole — // which move each magnetic anomaly so it sits right "
        "above the rock that causes it. // Then I used these maps to interpret the structures underground. //<br/><br/>"
        "<b>Why it matters for gold.</b> // Your project uses an RTP magnetic map as one of its six layers. // I have done exactly this "
        "processing myself, // and in my gold prototype I used the same idea — removing the smooth regional part to find local magnetic lows, // "
        "which appear where hot fluids destroyed the magnetic mineral magnetite around gold deposits.",
        "RTP is harder near the magnetic equator, // so for Nicaragua I would also check the analytic signal, // which comes from the same "
        "Hilbert-transform idea I used here."),
    # ------------------------------------------------------------------ SIH
    "Tell us about your hackathon project.": (
        "In September 2025, in the Smart India Hackathon, our team built an AI crop-advisory platform for farmers. //<br/><br/>"
        "<b>The problem.</b> // Farmers often cannot identify a pest quickly, // and many prefer to speak in their own language rather than "
        "type. //<br/><br/>"
        "<b>The image part.</b> // We fine-tuned an EfficientNetB3 model — // a well-known image-recognition network — // on a pest image "
        "dataset. // Fine-tuning means starting from a network that already knows general images, // and teaching it our pest classes. // It "
        "reached 95.85 percent training accuracy for pest prediction under different conditions. //<br/><br/>"
        "<b>The voice part.</b> // We added speech recognition in three languages, // so a farmer can speak a question and get advice by voice "
        "in real time. //<br/><br/>"
        "<b>My part — the backend.</b> // I built the FastAPI backend — // the server program that receives the farmer’s image or voice, // "
        "sends it to the right AI model, // sends questions to a large language model for advice, // and returns the answer to the app. // It "
        "connected two AI models, the LLM queries and the image and voice processing smoothly. //<br/><br/>"
        "<b>What I learned.</b> // How to join several models and kinds of data into one simple tool for non-experts — // which is very close to "
        "what your gold system does for geologists and investors.",
        "95.85 percent is the training accuracy. // A model must also be checked on new data it has never seen, // and that lesson is why I "
        "report honest, held-out scores in my gold prototype."),
}
