# 夜歸路線亮不亮

Choose an MRT exit and the time you walk home, then tap your home on the map. The tool splits the route into three kinds of light: lit by street lamps, lit by shops still open at that hour, or dark. It counts the dark stretches and checks whether walking a little further gets you a brighter route.

- Coverage: the 士林, 劍潭, 芝山 and 明德 area of Taipei
- Live tool: https://wrcwarren.github.io/nightwalk/
- Specification: [SPEC.md](SPEC.md)

## How to use

1. Pick an exit from the dropdown, or tap one of the small squares on the map.
2. Drag 「幾點走回家」 (what time you walk home) anywhere from 21:00 to 03:00.
3. Tap your home on the map. You can also move the map so your home sits in the centre, then press 「用地圖正中央當作我家」 (use the map centre as my home).
4. Guess how many dark stretches there are (or skip). A torch beam then walks the route and the lamps across the city come on.
5. Press 「改走比較亮的路」 (take a brighter route) to compare. Copy the link or download the CSV.

## How it calculates

| Rule | Value |
|---|---|
| Lit by a lamp | a street lamp within 20 m |
| Lit by a shop | no lamp, but a shop open at that hour within 15 m |
| A dark stretch | 30 m or more in a row with neither |
| Shop hours | OSM `opening_hours` when present (about 7% of shops); otherwise estimated by type: convenience stores 24 h, restaurants until 21:00, fast food and drinks until 22:00, bars until 02:00, other shops until 21:30 |
| Walking speed | 80 m per minute |
| Brighter route | Dijkstra shortest path; each unlit metre costs 4 extra metres |

## Data

| Data | Source | Licence |
|---|---|---|
| Street lamps (13,049 lamps, TWD97 converted to WGS84) | [臺北市路燈位置分布圖](https://data.taipei/dataset/detail?id=262e80cf-579c-4bfb-ba73-31621bc84616), Taipei City Park and Street Lights Office | Open Government Data License v1 |
| Walkable roads, MRT exits, shops (2,058) and opening hours | © OpenStreetMap contributors | ODbL |

Downloaded 2026-12-08. All of the data is bundled in `data.js` (about 690 KB), so the page makes no external API calls.

## Updating the data

```bash
curl -o TaipeiLight.csv https://tppkl.blob.core.windows.net/blobfs/TaipeiLight.csv
```

Save this query as `ways.json`:

```bash
curl --data-urlencode 'data=[out:json][timeout:90];(way["highway"~"^(primary|secondary|tertiary|unclassified|residential|living_street|service|pedestrian|footway|path|steps|primary_link|secondary_link|tertiary_link|track|corridor)$"](25.080,121.510,25.115,121.540);node["railway"="subway_entrance"](25.080,121.510,25.115,121.540););out body;>;out skel qt;' https://overpass-api.de/api/interpreter -o ways.json
```

Save this query as `shops.json`:

```bash
curl --data-urlencode 'data=[out:json][timeout:90];(nwr["shop"](25.080,121.510,25.115,121.540);nwr["amenity"~"^(restaurant|fast_food|cafe|bar|pub|fuel|pharmacy|hospital|clinic|police|bank|atm|cinema|karaoke_box|internet_cafe)$"](25.080,121.510,25.115,121.540););out center tags;' https://overpass-api.de/api/interpreter -o shops.json
```

```bash
python3 -I tools/build.py TaipeiLight.csv ways.json shops.json 2026-12-08
```

`build.py` checks that the coordinate conversion and the lamp-to-road alignment are correct. The median distance from a lamp to the nearest road node should come out at about 13 m.

## Limitations

- OpenStreetMap does not list every shop, and 93% of shop hours are estimates.
- House porch lights, building lights and MRT station lighting are not in the data. Whether a shop is open today, or a lamp is working, can't be seen either.
- In this area, of the 55 km of road with no street lamp, only about 2 km has any shop within 15 m. Most unlit roads are park paths, riverside and hillside lanes, so shops change the result less than expected.
- The 20 m, 15 m and 30 m thresholds are this tool's own choices, not lighting regulations.
- Alleys in the OpenStreetMap road network may be incomplete.

## Visual direction

See [treatment.md](treatment.md): Edward Yang's 《牯嶺街少年殺人事件》. The map is fully dark; the only light comes from real street lamps (warm) and shops open at that hour (fluorescent), and a single torch beam walks the route.
