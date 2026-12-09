# treatment: 夜歸路線亮不亮 (v2)

## Mode

A single-view tool with one task: pick a station, set the hour, find home with a flashlight, and read the verdict. The cinema budget goes into three things:

- the opening shot,
- the flashlight the reader holds,
- the moment the verdict appears.

Everything else is a quiet instrument.

## Logline

Someone who gets off the MRT late at night wants to walk home where there is light. They can't see which stretches are dark, because a map only shows roads. Holding a flashlight over the dark city, they find home, and the walk back is laid out as lamp, shop window, and darkness.

## Audience arc

- **Arrives believing:** "The way home is fine; it is lit."
- **Leaves knowing:** "At 1 a.m. there are 3 dark stretches, the worst 85 m just before my lane; turning one corner earlier removes two."

## Casting

| Director / film | Mechanism for this problem | Risk / wrong for |
|---|---|---|
| **楊德昌《牯嶺街少年殺人事件》(1991)** ✔ | A city at night where the light sources are things people hold or switch: a stolen flashlight, a bulb, power cuts. Fixed wide frames full of shadow holes. | Too dark to read, so the words live on intertitle cards, not in the frame. |
| 侯孝賢／李屏賓《海上花》 | One lamp against one window; oil-painting interiors. | Interior only, with no street. Also cast in the previous production (老街環域地圖), so set aside. |
| Michael Mann《Collateral》 | Digital night, the city's mixed sodium and fluorescent light. | Thriller energy: it turns a walk home into danger porn. Set aside. |

**Competitor test:** a different product could not use this direction unchanged, because its signature (a flashlight you hold over real lamp data) only works where the data is light sources.

## Mechanisms

Sources are in `research/a-brighter-summer-day.md`.

1. **The bulb switched on during the credits** [S Bordwell]. This is shot one, the loader. The page opens black. One bare bulb at the top of the panel flickers on twice and holds, and the title is lit by it. Only then does the city's outline come up.
2. **The stolen flashlight** [S BFI, Bordwell]. This is the reader's cursor.
   - On the map, the pointer is a soft beam about 120 px wide. The faint road network is revealed only inside the beam, so the reader searches the dark for home.
   - On touch devices, the beam sits where the finger last was.
   - After the tap, the same beam walks the route from the exit to home.
3. **Power cuts** [S Bordwell]. These are the cuts.
   - Changing station is a hard cut: about 140 ms of black, then the new fixed frame. There is no flyTo pan.
   - Moving the hour later switches shops off instantly, with no fade.
   - Nothing in the tool fades up.
4. **Fixed wide frames, held** [S BFI; S Bordwell, about 28 s per shot]. This is the camera.
   - Each station is one composed frame: the station and a radius of about 1.2 km, framed once.
   - The camera never follows the beam. It reframes only when the reader asks (a dark-stretch row, the station cut).
5. **Shadow holes and doorways** [S Bordwell]. This is the composition.
   - Dark stretches are holes in the ribbon, in the one accent.
   - The panel is the wall around a doorway: the map sits inside a thick dark frame, not edge to edge.
6. **Intertitles** [I: the film's era of making; no source on its title cards]. This is the type.
   - Each step is one card of Ming-style serif text that appears alone, like a title card between scenes.
   - Finished steps collapse into a one-line slate at the top (士林站 · 23:00 · 家).

## Lead: the light on the walk home

States (they belong to one subject, the light the reader carries):

1. A bare bulb (the loader)
2. A flashlight beam searching the dark city
3. The beam walking the route
4. The route as a lit / shop-lit / dark ribbon
5. The hour moving later: shop light going out along the ribbon
6. The brighter alternative laid beside it

## GRADE

**Unmeasured.** No stills were measured; the values below are built from the sourced light sources. Stills are requested in the asset call.

| Item | Value |
|---|---|
| Source | Practical light only: a tungsten bulb and street lamps (warm), shop and classroom fluorescent (cold green-white), the flashlight (warm white). |
| Blacks | Lifted only slightly, with a green-brown cast: `#0a0b09`. Never `#000`. |
| Highlights | Held. Warm halation only around sources (`#e7a35a` at low strength). No global glow. |
| Hues | Ground `#0a0b09`; ink `#ddd3bb` (paper under a bulb); lamp `#f0cf8a`; fluorescent `#cfe8d6`; accent `#c8553d`, meaning "dark stretch", about 3% of the frame. |
| Banned hues | Blue, purple, cyan, pure white. |
| Grain | Fine print grain on the map canvas, about 4% opacity, frozen in reduced motion. |
| Costume refused | No 1960s posters, no Elvis, no school uniforms, no baseball bat, no film-title lettering. |

## ART / UI map

| Element | Treatment |
|---|---|
| Shape | Rectangular openings (doorways, cupboard bunk, windows); 1 px rules; no radii. |
| Material | Dark plaster wall around a lit opening. The panel is the wall, the map is the room seen through the door. |
| Type | Ming-style serif (Noto Serif TC) for every card and number; the system sans only for the small method notes. |
| Controls | Text with a rule under it. The hour is a dimmer with a brass-coloured thumb. The station picker is a typed search over a list. |
| Station plates | Small square lamps with the station name, the same mark as the bulb. |
| Progress | The slate line at the top: finished steps as one line of text. |
| Focus ring | A lamp-coloured 2 px outline. |

## POSTER

The film's poster was not found [I]. Grammar borrowed from the mechanism: one small light in a large dark field, with the title set small beside it. Used for the first frame and the OG image.

## Award pass (compressed)

| Item | Decision |
|---|---|
| World object | The bulb / flashlight. It is the loader, the cursor, the beam walk, the station plates, the focus ring, and the bulb on the verdict card. |
| Loader | The bulb flickers on. |
| Cuts | Power cuts (hard black). |
| Accent | `#c8553d`, meaning "dark stretch", and nothing else. |
| Type switch | Serif cards ↔ sans notes. Display extreme: the verdict number at 88 px. |
| The visitor's verb | Hold the flashlight over the city, find home. |
| Triggers | Autoplay (bulb), hover / touch (beam), click (home), drag (hour), click (brighter route). |

## Coverage

- **Screened:** desktop 1280×800 and phone 375×812.
- **Reduced motion:** no flicker, no beam walk, no grain motion; the light colours are kept.
