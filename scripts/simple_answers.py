"""Simpler-word versions of the CV follow-up answers. question -> (answer, more or None)."""

SIMPLE = {
    # ---------------- Andaman
    "What is the tectonic setting there?": (
        "The Indian plate is sliding down under the Burma–Sunda plate. // So from west to east we have a deep trench in the sea, // a "
        "pile of scraped-off sediments, // a line of volcanic islands like Barren Island, // and a basin behind them — the Andaman Sea. // "
        "It is very active — the big 2004 Sumatra–Andaman earthquake happened there.", None),
    "What is WGM2012?": (
        "WGM2012 is the World Gravity Map, made in 2012 by the International Gravimetric Bureau. // It is a free gravity map of the whole "
        "Earth, // with grid points about every 2 arc-minutes — a few kilometres apart.", None),
    "Why GEBCO bathymetry?": (
        "GEBCO is a free world map of sea-floor depth. // At sea, the deep water itself changes the gravity, // so knowing the sea-floor shape "
        "helps me read the gravity correctly and see features like the trench.", None),
    "Why convert to UTM?": (
        "Latitude and longitude are angles, not distances. // My filters and depth estimates need distances in metres, // so I converted the "
        "maps to UTM, which uses metres.", None),
    "How does spectral depth estimation work?": (
        "I break the gravity map into waves of different lengths, using a Fourier transform. // Then I plot how strong each wave length is. "
        "// Deep rocks only create long, smooth waves; shallow rocks also create short ones. // On the plot this gives straight parts, // "
        "and the steeper the part, the deeper the rock layer that made it.",
        "The answer is an average depth for the whole area, // and it depends on choosing the straight parts carefully."),
    "What is upward continuation?": (
        "It calculates what the gravity would look like if we measured it from higher up. // From higher up, small shallow features fade "
        "away and only the big deep pattern remains. // Subtracting it from the original leaves the shallow, local features.", None),
    "What is HGM?": (
        "Horizontal gradient magnitude — how fast the gravity changes from place to place. // It is highest over sharp boundaries, like faults "
        "or the edge between two rocks.", None),
    "What is the tilt angle?": (
        "An angle made from how the field changes up-down and side-to-side. // It goes from minus 90 to plus 90 degrees. // Its big advantage "
        "is that weak and strong features look equally clear, // and its zero line roughly follows the edges of rock bodies.", None),
    "What is the shape index?": (
        "It describes the local shape of the gravity surface, from minus 1 to plus 1. // Negative means bowl or valley shapes, positive "
        "means ridge or dome shapes. // It helps to classify structures.", None),
    "What is gravity inversion and what is the problem with it?": (
        "Normally we go from rocks to gravity — that is forward modelling. // Inversion goes backwards: from the gravity we measured, to the "
        "rocks that could cause it. // The problem is that many different rock models can give the same gravity, // so we must add sensible "
        "rules to choose one.", None),
    "What is weighted compact inversion?": (
        "I divided the ground under my profile into many small boxes and let the program find the density of each box. // Two rules guide "
        "it. // Depth weighting stops it from putting all the heavy rock right under the surface. // Compactness makes it prefer solid, clear "
        "bodies instead of a blurry spread. // With these rules I could see the shape of the dense, sinking plate.",
        "I kept improving the model step by step until the calculated gravity matched the measured gravity well enough, // and I checked that "
        "the result made geological sense."),
    "What did you find?": (
        "The basement is about 2.5 kilometres deep, // and the Moho, the bottom of the crust, about 25 kilometres. // The edge tools mapped "
        "the main faults and structural breaks, // and the inversion showed how density changes underground and the shape of the sinking "
        "slab.", None),
    "What are the limitations of your project?": (
        "Gravity alone cannot give one unique answer, // the depths from the spectrum are averages, // and I had no seismic or well data to "
        "check against.", None),
    "How is this relevant to gold exploration?": (
        "It is not a gold project. // But the tools are the same: // cleaning up potential-field maps, finding edges to map faults, and "
        "estimating depth. // In my gold prototype I used upward continuation and tilt on the magnetic map, // and faults are the pathways "
        "for gold.", None),
    # ---------------- gravity & magnetic
    "What are the gravity corrections?": (
        "First, drift — the instrument slowly changes, so we repeat readings at a base point. // Latitude — gravity is a bit stronger near the "
        "poles. // Free-air — gravity gets weaker as you go higher. // Bouguer — removes the pull of the rock between the station and sea "
        "level. // And terrain — nearby hills and valleys also pull.", None),
    "Free-air vs Bouguer anomaly?": (
        "Free-air corrects only for height. // Bouguer also removes the pull of the rock under the station, // so on land it shows the "
        "differences in rock density more clearly.", None),
    "Why a 3rd-order polynomial for the regional?": (
        "I needed a smooth surface for the deep, wide part of the gravity. // A flat tilted plane is too simple; // a third-order surface can "
        "bend a little; // but a higher order would start copying the local features I wanted to keep.", None),
    "What is IGRF correction?": (
        "IGRF is a model of the Earth’s own main magnetic field. // I subtract it from the measured field, // so what remains is the small "
        "part caused by the local rocks.", None),
    "IGRF vs diurnal correction?": (
        "The diurnal correction removes the small changes of the magnetic field during the day, using a base station. // IGRF removes the large, "
        "steady main field of the Earth.", None),
    "Why did you use the Hilbert transform?": (
        "Along a profile, the Hilbert transform connects how the field changes sideways with how it changes up and down. // Using both, we "
        "get the analytic signal, // which peaks right over the edges of magnetic bodies.", None),
    "What is RTP and why use it?": (
        "Except at the poles, the Earth’s magnetic field is tilted, // so a magnetic rock gives an uneven anomaly — a high on one side and a low "
        "on the other — shifted away from the rock. // RTP, reduction to the pole, recalculates the map as if we were at the magnetic pole, "
        "// so each anomaly sits right above the rock that causes it.",
        "RTP assumes the rock is magnetised by today’s field. // Near the magnetic equator, like in Central America, it becomes less stable, "
        "// so the analytic signal or tilt are safer there."),
    # ---------------- field training
    "What is seismic refraction?": (
        "We make a seismic wave at the surface // and record when it arrives at a line of geophones. // When the wave reaches a faster rock "
        "layer below, it travels along the top of that layer and comes back up. // From the arrival times we work out how fast each layer is "
        "and how deep it is.",
        "On a graph of time against distance, each straight line belongs to one layer. // It only works when the layers get faster with "
        "depth."),
    "What does Rayfract do?": (
        "Rayfract turns the first-arrival times into a 2D picture of wave speed under the ground, // improving the picture step by step until "
        "it matches the recorded times.", None),
    "What is MASW?": (
        "MASW means Multichannel Analysis of Surface Waves. // Waves that travel along the surface go deeper when their frequency is lower, "
        "// and their speed changes with depth. // We record them with many geophones, // and from that we calculate the shear-wave speed at "
        "each depth, // which tells us how stiff the ground is.", None),
    "Difference between refraction and MASW?": (
        "Refraction uses the first waves that arrive and mainly gives layer speeds and depths. // MASW uses surface waves and gives shear-wave "
        "speed with depth, // and it still works when a soft layer lies under a hard one.", None),
    "What is SoilSpy?": (
        "It is what we used for the MASW part — recording the surface waves and getting the shear-wave speed profile.", None),
    "How did you do radiometric profiling?": (
        "We walked along a line with a GM counter, // stopping at regular points, // and counted the natural radiation for the same time at "
        "each point. // Then we plotted the counts along the line to see changes in soil and rock.", None),
    "What is the limitation of a GM counter?": (
        "It only counts total radiation. // It cannot tell potassium, uranium and thorium apart. // For that we need a gamma-ray spectrometer — "
        "and your potassium and thorium data come from that kind of survey.", None),
    "What is the self-potential method?": (
        "We measure the natural voltage in the ground between two electrodes — // we do not send any current. // These voltages come from "
        "water moving through the ground, and from some minerals, like sulphides, that act like a small battery.", None),
    "Why copper–copper sulphate electrodes?": (
        "A plain metal stake creates its own small voltage where it touches the soil, which would spoil the reading. // Copper in copper-sulphate "
        "solution gives a steady contact, so we measure only the ground’s voltage.", None),
    "What does an SP anomaly over a sulphide body look like?": (
        "Usually a negative anomaly over the top of the body, // because the body works like a natural battery. // But water flow can also cause "
        "SP anomalies, so they are not proof of minerals.", None),
    "What is electrical resistivity?": (
        "How strongly a material blocks electric current. // Wet clay and salty water let current flow easily; // dry, hard rock and quartz veins "
        "block it.", None),
    "How does a resistivity survey work?": (
        "Two electrodes push current into the ground, // two other electrodes measure the voltage, // and from current, voltage and the distance "
        "between electrodes we calculate the resistivity.", None),
    "What is VES and how is it different from profiling?": (
        "VES means vertical electrical sounding. // We keep the centre fixed and move the electrodes further apart step by step, // so the current "
        "goes deeper — // that tells us how resistivity changes with depth at one spot. // In profiling we keep the spacing fixed and move "
        "along a line, // which shows changes from place to place.", None),
    "What is an ABEM Terrameter?": (
        "It is the instrument we used for resistivity. // It sends current into the ground, measures the voltage, // and gives the resistance, "
        "which we turn into resistivity.", None),
    "Which field method was hardest and why?": (
        "Seismic refraction, // because picking the exact first-arrival time in a noisy record is tricky, // and a small mistake changes the "
        "depth. // It taught me to check data quality before interpreting.", None),
    # ---------------- lithofacies
    "What is in the SEG 2016 dataset?": (
        "Well logs from gas fields in Kansas, USA. // The logs include natural radioactivity, electrical resistance, porosity and a mineral-type "
        "log called the photoelectric factor, // plus information on whether the rock is marine or non-marine. // Each sample is labelled with "
        "one of nine rock types — from sandstones and siltstones to limestones and dolomite.", None),
    "Why macro F1 instead of accuracy?": (
        "Some rock types are rare. // A model can get high accuracy by being good only at the common ones. // Macro F1 gives every rock type the "
        "same importance, // so the rare ones are not ignored.", None),
    "What does the confusion matrix show?": (
        "A table of which rock types the model mixes up. // Most mistakes were between rock types that look alike on logs — // which makes "
        "geological sense.", None),
    # ---------------- F3
    "What are the facies in F3?": (
        "The public labels have six rock units: // the Upper, Middle and Lower North Sea groups, // Rijnland and Chalk, // Scruff, // and "
        "Zechstein.", None),
    "Why patches?": (
        "A whole seismic section is too big for the network, and we have only a few labelled volumes. // Cutting it into small patches gives "
        "many training examples.", None),
    "What is the main risk in splitting F3 data?": (
        "Neighbouring seismic lines look almost the same. // If training and test patches come from neighbouring lines, the score looks too "
        "good. // The test area must be separate — the same idea as spatial testing in the gold project.", None),
    "What is a CNN, simply?": (
        "A neural network that slides small filters over an image to find edges and textures, // and combines them in deeper layers to recognise "
        "bigger patterns — here, seismic patterns.", None),
    # ---------------- SIH
    "Why EfficientNetB3?": (
        "EfficientNet is a family of image networks that are accurate for their size. // B3 gave a good balance between accuracy and speed for "
        "an app, // and starting from a network already trained on many images helped with our limited data.", None),
    "What is FastAPI and why use it?": (
        "FastAPI is a Python tool for building a web server. // It is fast and checks the incoming data automatically, // so the app could send an "
        "image or a voice clip and get the result back.", None),
}
