# treatment: 夜歸路線亮不亮 (v3)

## Why v3

v2 borrowed 楊德昌《牯嶺街少年殺人事件》: fixed wide frames, hard power-cut edits, a flashlight cursor. The user's verdict was that it read like a slide deck:

- The navigation was lost. Once a station was picked, there was no way back.
- The 100+ station dots were too small to hit.
- There was no visible light and no lit street.
- There was no motion.

Fixed frames were the wrong mechanism for a tool whose whole subject is *where the light is in a moving city*. v3 re-casts the film.

## Mode

A guided tool in three scenes: city → district → station. Each scene has one obvious next action, and a way back is always on screen:

- the breadcrumb;
- 「← 回到臺北市全圖」 / 「← 換一站」;
- Esc.

The cinema budget goes into the light itself (every one of the 145,919 lamps is drawn), the camera between scenes, and the walk home.

## Logline

Someone who gets off the MRT late at night wants to walk home where there is light. A street map only shows roads, so they can't see which stretches are dark. Flying down into their own neighbourhood of lamps, they watch the walk home drawn in light and see exactly where it goes dark.

## Audience arc

- **Arrives believing:** "The way home is fine; it is lit."
- **Leaves knowing:** "At 1 a.m. there is one dark stretch, 72 m, right outside the exit, and a brighter route costs 120 m more."

## Casting

| Director / film | Mechanism for this problem | Risk / wrong for |
|---|---|---|
| **Michael Mann《Collateral》(2004)** ✔ | Night aerials over a city made only of its own lights: the grid of streets read as lines of sodium and LED, the camera moving through it. | Thriller energy. Kept out of the copy, the colour and the pace: no red alarms, the camera eases. |
| 楊德昌《牯嶺街少年殺人事件》 | Fixed frames, a held flashlight, power cuts. | Tried in v2. Static, and the tool read as slides. Set aside. |
| 侯孝賢／李屏賓《海上花》 | One lamp, one window, an interior. | It has no street. Set aside. |

**Competitor test:** the frame is built from this city's real lamp records (position, LED or sodium type, wattage). Another product would have nothing to draw.

## Mechanisms

These are interpretations [I] of night-aerial cinematography, not sourced shot analysis.

1. **The city switches on.**
   - The first shot is black. The districts' lamps ignite one district at a time, each lamp flickering as it comes on.
   - Meanwhile the camera eases from a top-down view to a 58° oblique.
   - The title card holds, then the letterbox opens.
   - Skippable by any key or tap.
2. **Light is the map.**
   - There are no base tiles. Every street lamp is an additive point of light in its real colour: LED warm white, sodium orange, other cool white. Lamps of 140 W or more are drawn larger.
   - Streets are drawn only by the light they get: lamp-lit lines glow warm, shop-lit lines glow green-white, dark lines barely show.
3. **Aerial descent between scenes.**
   - Each scene change is a camera move, never a cut: city at 42° → district fly-in → station at 55°, which lands on its 1.2 km circle with everything outside dimmed.
   - Going back flies back out.
4. **The walk.**
   - After the guess, the frame letterboxes and the camera drops to 64° behind a moving light, which walks the route from the exit to home.
   - The route draws itself behind the light. A caption gives metres and the current light (路燈下／店家光／暗).
   - Then the camera rises to show the whole route. Skippable.
5. **Time is a dimmer.** Dragging the hour later switches off shop-lit streets as their shops close.

## Lead: the light on the walk home

1. The city igniting.
2. The district seen from above.
3. The neighbourhood inside its 1.2 km circle.
4. The light walking home.
5. The finished route as lamp, shop and dark segments.
6. The same route at a later hour, with shop light gone.

## GRADE

**Unmeasured.** The colour comes from the data (the lamp types), not from stills.

| Item | Value |
|---|---|
| Ground | `#030304`: night, with no base map. |
| Lamps | LED `(1, .83, .58)`, sodium `(1, .5, .15)`, other `(.92, .95, 1)`. Additive, with exposure falling as the camera descends so that streets don't blow out. |
| Shop light | Green-white. |
| Accent | Red, used only for dark stretches on the route. |
| Banned | Gradients, glass, purple. |

## ART / UI map

| Element | Treatment |
|---|---|
| Panel | One dark panel on the left (a bottom sheet on phones) holding one step at a time; 1 px rules; no radii. |
| Navigation | Breadcrumb in the masthead (臺北市 › 大安區 › 台電大樓站 › 23:00 出站 › 家); back buttons at the top of each panel. |
| Targets | 12 district buttons, then 2 to 11 station buttons per district, each a full-width tile. The map labels can also be clicked; station markers grow only inside the chosen district. |
| Type | Noto Serif TC for titles and numbers; system sans for notes. |
| Legend | Bottom right: lamp, shop, dark, dark on the route. |

## Coverage

- **Screened:**
  - desktop 1280×800: intro, city, district, station, home, guess, walk, result, back, Esc;
  - phone 375×812: intro, district, station, hash link, walk, result.
- **Reduced motion:** no intro animation and no walk; the lamps are lit at once and the route appears directly.
- **No WebGL:** a message explains that the map needs WebGL.
