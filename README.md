# 夜歸路線亮不亮

Pick a Taipei MRT station and the time you leave it, then tap your home on the map. The tool sorts every part of the walk into one of three kinds of light:

- lit by a street lamp
- lit by a shop still open at that hour
- dark

It counts the dark stretches and checks whether a slightly longer walk is brighter.

- **Coverage:** all 74 MRT stations inside Taipei City, 1.2 km around each
- **Live tool:** https://wrcwarren.github.io/nightwalk/
- **Specification:** [SPEC.md](SPEC.md)
- **Visual treatment:** [treatment.md](treatment.md)

## How to use

The page opens on a cover that loops until you press the lit 「進入 ENTER」 sign. The title at the top left, or 「Home」 in the breadcrumb, goes back to the cover.

1. Type a station name, or pick a district and then a station. The camera flies down to that station. The breadcrumb, the 「←」 back buttons and Esc go back a level.
2. Set the time you leave the station (21:00–03:00) and press 「就這個時間」 ("this time").
3. Tap your home. On a desktop, a torch beam under the mouse shows the streets. You can also press 「用地圖正中央當作我家」 ("use the centre of the map as my home").
4. Guess how many dark stretches there are, or skip the guess. The camera then follows a light along the route.
5. Drag 「換個時間看」 ("try another time") to see the same walk at a later hour. Press 「改走比較亮的路，走一遍」 ("take the brighter route") to walk the brighter route and see the extra metres and minutes. The shortest route stays as a grey dashed line.
6. Press 「將這條路線記起來」 ("remember this route"). The route is kept in this browser. 「已存路線」 ("saved routes") at the top right lists the saved routes. Pick one to walk it again, or delete it.

Below the light mix: one line naming the police station nearest your home (straight-line). Open it for the address, the station's phone number and a button that calls 110.

Under 「沿路的守護」 ("guardians along the way"): police cameras within 25 m of the route, 24-hour shops and police stations within 60 m (listed by how far along the route they are), and the nearest police station with a 110 call inside. Tap a camera, a 24-hour shop or a police station on the map for what it is (camera address, direction and owning police station; police address and phone). 「地圖圖層」 ("map layers") at the bottom right turns cameras and help points on and off; on a phone it folds into one button.

「傳給家人：我要回家了」 shares a message with the route link and your expected arrival time (the phone's share sheet, or copied to the clipboard). The link contains your home position.

The time step notes that last trains pass each station around midnight and links to Taipei Metro for the exact time; per-station last-train data is only published as PDFs or behind an API key.

On a phone the map fills the screen and the panel is a sheet you can drag (or tap its handle) between three heights; each step rests showing only its main control, and the map keeps what matters above the sheet.

To set your home, type a landmark such as 台大醫院 or 關渡宮 (matched in the browser against `data/places.js`; if it lies outside this station's circle the page offers the nearest station instead) or its address (matched in the browser against Taipei's house-number points in `data/addr.js`, built with `python3 -I tools/addr.py addr.csv 2026-12-09`; nothing is sent anywhere), or drag the map until the crosshair sits on it and press 「家在準心這裡」 ("home is at the crosshair"). Tapping the map only moves that spot under the crosshair, which makes it easy on a phone.

Sound: soft night music generated in the browser (open chords, a few music-box notes, a distant city hum), loud on the cover and a quiet bed inside, plus small cues for clicks, camera moves and the result. Browsers only allow sound after a first click; 「打開夜晚的聲音」 on the cover starts it. The speaker button at the top right turns all sound off.

「怎麼算的・資料來源」 ("how it's calculated, data sources") is at the bottom of the side panel.

## How it calculates

| Rule | Value |
|---|---|
| Lit by a lamp | A street lamp within 20 m |
| Lit by a shop | No lamp, but a shop open at that hour within 15 m |
| A dark stretch | 30 m or more in a row with neither |
| Outside Taipei City | Marked "no data" (no lamp data), not dark |
| Shop hours | OSM `opening_hours` where tagged. Otherwise estimated by type: convenience stores 24 h, restaurants until 21:00, fast food and drinks until 22:00, bars until 02:00, other shops until 21:30 |
| Exit | The exit nearest your home by walking distance; tap another exit to switch |
| Walking speed | 80 m per minute |
| Brighter route | Dijkstra with each unlit metre costing 4 extra metres |

## Data

| Data | Source | Licence |
|---|---|---|
| Street lamps, converted from TWD97 to WGS84 | [臺北市路燈位置分布圖](https://data.taipei/dataset/detail?id=262e80cf-579c-4bfb-ba73-31621bc84616) (Taipei City street lamp locations), Taipei City Park and Street Lights Office | Open Government Data License v1 |
| MRT exits | [臺北捷運車站出入口座標](https://data.taipei/dataset/detail?id=cfa4778c-62c1-497b-b704-756231de348b) (Taipei MRT station exit coordinates) | Open Government Data License v1 |
| Walkable roads, shops, opening hours | © OpenStreetMap contributors (Overpass API) | ODbL |
| Police stations, converted from TWD97 to WGS84 | [各縣(市)警察(分)局暨所屬分駐(派出)所地址資料](https://data.gov.tw/dataset/5958) (National Police Agency), downloaded 2026-12-09; built with `python3 -I tools/police.py PoliceAddress1_XXXXXXX.csv 2026-12-09` into `data/police.js` | Open Government Data License v1 |
| Police CCTV (12,802 of 15,416 placed) | [臺北市政府警察局錄影監視系統設置區位](https://data.gov.tw/dataset/130094), addresses only; placed by house number, lane mouth or road crossing against [臺北市門牌位置數值資料](https://data.gov.tw/dataset/155472) with `python3 -I tools/cctv.py cctv.csv addr.csv 2026-12-09` into `data/cctv.js` (points and facing) and `data/cctvinfo.js` (address, facing and police station, loaded on the first tap) | Open Government Data License v1 |
| Landmarks (13,121 named places) | [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass: named hospitals, schools, temples, parks, stations, museums, malls and the like in the Taipei bbox; `python3 -I tools/places.py places.json 2026-12-09` writes `data/places.js`, loaded on the first lookup | ODbL |
| Taipei City boundary | © OpenStreetMap contributors (Nominatim) | ODbL |

All data was downloaded on 2026-12-08.

The data files are:

- `data/stations.js`: the station list, exits, districts and city outline. Loaded with the page.
- `data/lamps.js`: all 145,919 lamps packed as base64 (position, district, lamp type, high wattage), drawn by a WebGL layer on a [MapLibre GL JS](https://maplibre.org/) map with no base tiles. Loaded with the page.
- `data/s/<n>.js`: one file per station, holding that station's roads, lamps and shops. A station's file is loaded only when the station is picked.

The station files are loaded with `<script>` tags, so the page also works when opened straight from disk (`file://`).

## Updating the data

1. Download the street lamps:

   ```bash
   curl -o TaipeiLight.csv https://tppkl.blob.core.windows.net/blobfs/TaipeiLight.csv
   ```

2. Download the MRT exits from the data.taipei page above. The file is in Big5, so convert it to UTF-8 and save it as `exits.csv`:

   ```bash
   iconv -f BIG5 -t UTF-8 exits_big5.csv > exits.csv
   ```

3. Download the Taipei City boundary from Nominatim:

   ```bash
   curl -o boundary.geojson 'https://nominatim.openstreetmap.org/search?q=臺北市&countrycodes=tw&polygon_geojson=1&format=geojson&limit=1'
   ```

4. Download roads and shops from Overpass as 25 tiles. The script caches each tile, switches between mirrors, and splits a tile into quarters when its response keeps getting cut off. Run it again to fill in any tile that failed:

   ```bash
   python3 -I tools/fetch_osm.py osm
   ```

5. Build the station files:

   ```bash
   python3 -I tools/build.py TaipeiLight.csv exits.csv boundary.geojson osm/tiles 2026-12-08
   ```

`build.py` runs some self-checks before it builds:

- the TWD97 conversion
- the opening-hours parser
- that 臺北車站 falls inside the city boundary and 板橋 falls outside it

## Limitations

- OpenStreetMap does not list every shop, and about 93% of shop hours are estimates.
- Porch lights, building lights and the lighting of the MRT stations themselves are not in the data. The data also can't show whether a shop is open today or a lamp is working.
- Around 士林, 55 km of road has no street lamp. Only about 2 km of that has a shop within 15 m. Most unlit roads are park paths, riverside lanes and hillside lanes, so shops change the result less than you might expect.
- The 20 m, 15 m and 30 m thresholds are this tool's own choices, not lighting regulations.
- Alleys in the OpenStreetMap road network may be incomplete.
- There is lamp data only for Taipei City. Walks that cross into New Taipei show those parts as "no data".
