# treatment — 夜歸路線亮不亮

**Mode.** A single-view tool with one task: pick an MRT exit, tap your home, and see how dark the walk back is. It is neither a scroll film nor a daily shift app, so the cinema budget goes into one signature view and one once-per-route moment, when the beam walks the route.

**Logline.** Someone who gets off the MRT at 11 p.m. wants to walk home on lit streets. They can't tell which stretches have no lamps, because the map only shows roads. After one tap, the walk home is laid out as light and dark, and they can trade a few extra metres for less darkness.

**Audience arc.** They arrive thinking "the way home is fine, there are always lights". They leave knowing there are 3 dark stretches and where they are, and that turning one corner removes 2 of them.

## Casting

| Director / film | Mechanism | Risk / what it's wrong for |
|---|---|---|
| **Edward Yang 楊德昌 《牯嶺街少年殺人事件》 (1991)** ✔ | The flashlight is the only light source the characters control. The rest of the frame stays in true darkness, and things happen in the dark. The frames are wide and still, and people are small in them. | Too much darkness means nothing to read, so the words have to live in the panel. |
| Wong Kar-wai 《墮落天使》 | Neon, wide-angle lenses, step-printing. | The city would look exciting, the opposite of this product's question. Set aside. |
| Tsai Ming-liang 《郊遊》 | Long static takes and sodium light. | Too slow for a 5-minute task. Set aside. |

**Why Yang.** The data is a set of light sources in a dark city, and the reader's own action decides where light falls. That is the flashlight mechanism, not a costume. Could a competitor use this direction unchanged? Only if their data were lamps.

**Mechanisms → this tool**

1. **True darkness as ground** [I]. The map has no tiles. Roads are drawn at about 13% visibility, and nothing else is lit until a light source exists.
2. **Practical sources only** [I]. Every glow on screen is a real light source from the data: warm sodium-like pools for street lamps, pale fluorescent green for shops open at the chosen hour (the tube lighting of Yang's shopfronts and classrooms). There are no decorative gradients or glowing buttons.
3. **The flashlight** [P: Xiao Si'r's flashlight taken from the film studio]. After the guess, one handheld beam walks the route from the exit to the home. The path it passes is revealed as lit or dark, and the city's lamps come on only after it arrives.
4. **Wide and still** [I]. The camera frames the whole route once (fitBounds) and holds. There is no follow-cam and no auto-zoom per stretch unless the reader asks for it.
5. **The intertitle** [I]. The result is a black card with one line of white serif text ("3 段暗路"). It is the verdict, set like a title card, not a dashboard KPI.

Tags: [P] = a plot fact I'm confident of; [I] = my reading of the film, not measured from frames. **No stills were gathered and the grade is unmeasured.**

## GRADE (unmeasured)

- **Ground:** near-black with a green cast, `#070908`. Panel `#0b0e0d`. Rules `#1b211f`.
- **Ink:** `#dcd6c3` (warm paper white). Dim text `#7f8782`.
- **Light:** lamp pools `#f1dc9c`, shop fluorescent `#bfe6d0`, both composited additively. Beam core `#fff4d6`.
- **Time:** the hour slider is the gaffer's dimmer. Dragging it later switches shops off one by one; the lamps never change.
- **Accent, one meaning ("this stretch is dark"):** `#d0704f`, used only for dark-stretch dashes and their numbers.
- **Banned:** pure white, saturated blue, purple.

## ART / UI map

- **Shape:** thin rules and square corners. Controls are text buttons with a rule underneath; there are no pills or cards.
- **Type:** Noto Serif TC for the title and the intertitle number; the system sans for working text at 14 px.
- **Exits:** small square plates with station names, like station signage, not pins.
- **Home:** a single small window-light square.
- **Lead:** the route. Its states are absent → faint dotted guess line → beam walking → lit/dark ribbon → the brighter alternative laid over it.

## Coverage

- **Screened:** desktop 1280 and phone 375.
- **Reduced motion:** the beam walk is skipped and the result appears at once.
