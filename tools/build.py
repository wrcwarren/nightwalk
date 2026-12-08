"""Build data.js for 夜歸路線亮不亮.

Usage: python3 -I tools/build.py <TaipeiLight.csv> <overpass ways.json> <overpass shops.json> <YYYY-MM-DD>
  TaipeiLight.csv : https://tppkl.blob.core.windows.net/blobfs/TaipeiLight.csv (data.taipei 臺北市路燈位置分布圖)
  ways.json       : Overpass result for walkable highways + subway_entrance in BBOX (see README)
  shops.json      : Overpass result for shop=* and evening amenities in BBOX, `out center tags` (see README)
"""
import csv, json, math, re, sys

BBOX = (25.080, 121.510, 25.115, 121.540)  # S, W, N, E — 士林・劍潭・芝山・明德
STATIONS = {'劍潭': (25.0848, 121.5251), '士林': (25.0935, 121.5262), '芝山': (25.1030, 121.5225),
            '明德': (25.1098, 121.5190), '石牌': (25.1144, 121.5156)}


def twd97_to_wgs84(x, y):
    # TM2 inverse, GRS80, central meridian 121E, k0 0.9999, false easting 250000
    a, b = 6378137.0, 6356752.314245
    lon0, k0, dx = math.radians(121), 0.9999, 250000
    e = math.sqrt(1 - b * b / a / a)
    x -= dx
    M = y / k0
    mu = M / (a * (1 - e**2 / 4 - 3 * e**4 / 64 - 5 * e**6 / 256))
    e1 = (1 - math.sqrt(1 - e * e)) / (1 + math.sqrt(1 - e * e))
    fp = (mu + (3 * e1 / 2 - 27 * e1**3 / 32) * math.sin(2 * mu) + (21 * e1**2 / 16 - 55 * e1**4 / 32) * math.sin(4 * mu)
          + (151 * e1**3 / 96) * math.sin(6 * mu) + (1097 * e1**4 / 512) * math.sin(8 * mu))
    e2 = (e * a / b) ** 2
    C1 = e2 * math.cos(fp) ** 2
    T1 = math.tan(fp) ** 2
    R1 = a * (1 - e * e) / (1 - e * e * math.sin(fp) ** 2) ** 1.5
    N1 = a / math.sqrt(1 - e * e * math.sin(fp) ** 2)
    D = x / (N1 * k0)
    lat = fp - (N1 * math.tan(fp) / R1) * (D * D / 2 - (5 + 3 * T1 + 10 * C1 - 4 * C1 * C1 - 9 * e2) * D**4 / 24
                                          + (61 + 90 * T1 + 298 * C1 + 45 * T1 * T1 - 252 * e2 - 3 * C1 * C1) * D**6 / 720)
    lon = lon0 + (D - (1 + 2 * T1 + C1) * D**3 / 6 + (5 - 2 * C1 + 28 * T1 - 3 * C1 * C1 + 8 * e2 + 24 * T1 * T1) * D**5 / 120) / math.cos(fp)
    return math.degrees(lat), math.degrees(lon)


# Estimated hours (minutes from midnight; close may pass 1440) when OSM has no opening_hours.
# shortcut: one range per type, no weekday rules — fine for a "late evening" question, upgrade if users need weekends.
GUESS = {
    'convenience': (0, 1440), 'police': (0, 1440), 'hospital': (0, 1440), 'internet_cafe': (0, 1440), 'fuel': (420, 1380),
    'bar': (1080, 1560), 'pub': (1080, 1560), 'karaoke_box': (660, 1800), 'cinema': (600, 1440),
    'restaurant': (660, 1260), 'fast_food': (600, 1320), 'cafe': (480, 1140), 'beverages': (600, 1320),
    'bakery': (420, 1260), 'deli': (600, 1260), 'pharmacy': (540, 1320), 'clinic': (540, 1260), 'bank': (540, 930),
}
OTHER = (600, 1290)  # most other shops: 10:00–21:30


def parse_hours(v):
    """opening_hours → (open, close) taking the widest same-day range; None if unparseable. shortcut: ignores weekdays."""
    v = v.strip()
    if v == '24/7':
        return (0, 1440)
    rs = re.findall(r'(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})', v)
    if not rs:
        return None
    best = None
    for h1, m1, h2, m2 in rs:
        o, c = int(h1) * 60 + int(m1), int(h2) * 60 + int(m2)
        if c <= o:
            c += 1440
        best = (o, c) if best is None else (min(best[0], o), max(best[1], c))
    return best


def inside(lat, lon, m=0.002):
    return BBOX[0] - m <= lat <= BBOX[2] + m and BBOX[1] - m <= lon <= BBOX[3] + m


def q(v):  # 1e-5 deg ≈ 1 m
    return round(v * 1e5)


def main(lamp_csv, ways_json, shops_json, date):
    assert parse_hours('24/7') == (0, 1440)
    assert parse_hours('Mo-Su 10:30-22:00') == (630, 1320)
    assert parse_hours('Mo-Sa 18:00-02:00; Su off') == (1080, 1560)
    assert parse_hours('open') is None

    # self-check: on the central meridian at the equator; alignment with OSM roads is checked below
    la, lo = twd97_to_wgs84(250000, 0)
    assert abs(la) < 1e-9 and abs(lo - 121) < 1e-9, (la, lo)

    lamps = []
    with open(lamp_csv, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f, skipinitialspace=True):
            try:
                lat, lon = twd97_to_wgs84(float(r['TWD97X']), float(r['TWD97Y']))
            except (ValueError, KeyError):
                continue
            if inside(lat, lon):
                lamps += [q(lat), q(lon)]

    d = json.load(open(ways_json, encoding='utf-8'))
    nodes = {e['id']: (e['lat'], e['lon']) for e in d['elements'] if e['type'] == 'node'}
    idx, N, W, names = {}, [], [], {}
    for e in d['elements']:
        if e['type'] != 'way':
            continue
        if e.get('tags', {}).get('access') in ('private', 'no'):
            continue
        seq = []
        for nid in e['nodes']:
            if nid not in nodes:
                continue
            if nid not in idx:
                idx[nid] = len(N) // 2
                N += [q(nodes[nid][0]), q(nodes[nid][1])]
            seq.append(idx[nid])
        if len(seq) > 1:
            W.append(seq)
            t = e.get('tags', {})
            if t.get('name') and t.get('highway') in ('primary', 'secondary', 'tertiary'):
                mid = seq[len(seq) // 2]
                if len(seq) > names.get(t['name'], (0,))[0]:
                    names[t['name']] = (len(seq), N[mid * 2] / 1e5, N[mid * 2 + 1] / 1e5)

    # self-check: lamps should sit on roads — median distance to nearest road node well under 25 m
    grid = {}
    for i in range(0, len(N), 2):
        grid.setdefault((N[i] // 50, N[i + 1] // 50), []).append((N[i], N[i + 1]))
    ds = []
    for i in range(0, min(len(lamps), 4000), 2):
        a, b = lamps[i], lamps[i + 1]
        best = min((math.hypot(a - p, (b - r) * 0.905) for gx in (-1, 0, 1) for gy in (-1, 0, 1)
                    for p, r in grid.get((a // 50 + gx, b // 50 + gy), [])), default=999)
        ds.append(best)
    ds.sort()
    print('lamp→road node median m:', ds[len(ds) // 2])
    assert ds[len(ds) // 2] < 25

    exits, seen = [], set()
    for e in d['elements']:
        t = e.get('tags', {})
        if e['type'] != 'node' or t.get('railway') != 'subway_entrance':
            continue
        st = min(STATIONS, key=lambda s: (STATIONS[s][0] - e['lat'])**2 + (STATIONS[s][1] - e['lon'])**2)
        name = f"{st}站 {t.get('ref', '?')} 號出口"
        if name in seen:
            continue
        seen.add(name)
        exits.append([round(e['lat'], 6), round(e['lon'], 6), name])
    exits.sort(key=lambda x: (-x[0]))

    # shops: [lat, lon, kind(1=convenience,0=other), open, close, known(1=from OSM opening_hours)]
    shops, known = [], 0
    for e in json.load(open(shops_json, encoding='utf-8'))['elements']:
        t = e.get('tags', {})
        lat, lon = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon'])
        if not inside(lat, lon, 0):
            continue
        typ = t.get('shop') or t.get('amenity')
        h = parse_hours(t.get('opening_hours', ''))
        k = h is not None
        h = h or GUESS.get(typ, OTHER)
        known += k
        shops += [q(lat), q(lon), int(typ == 'convenience'), h[0], h[1], int(k)]

    out = ('// 夜歸路線亮不亮 資料檔（自動產生，勿手改）\n'
           '// 路燈：臺北市政府工務局公園路燈工程管理處「臺北市路燈位置分布圖」，政府資料開放授權條款第 1 版\n'
           '// 道路、捷運出口、店家：© OpenStreetMap 貢獻者，ODbL\n'
           f'const AREA={json.dumps({"bbox": BBOX, "date": date, "name": "士林・劍潭・芝山・明德"}, ensure_ascii=False)};\n'
           f'const LAMPS={json.dumps(lamps, separators=(",", ":"))};\n'
           f'const NODES={json.dumps(N, separators=(",", ":"))};\n'
           f'const WAYS={json.dumps(W, separators=(",", ":"))};\n'
           f'const NAMES={json.dumps([[v[1], v[2], k] for k, v in names.items()], ensure_ascii=False, separators=(",", ":"))};\n'
           f'const SHOPS={json.dumps(shops, separators=(",", ":"))};\n'
           f'const EXITS={json.dumps(exits, ensure_ascii=False, separators=(",", ":"))};\n')
    open('data.js', 'w', encoding='utf-8').write(out)
    print(f'shops {len(shops)//6} ({known} with OSM hours), lamps {len(lamps)//2}, nodes {len(N)//2}, ways {len(W)}, exits {len(exits)}, {len(out)//1024} KB')


if __name__ == '__main__':
    main(*sys.argv[1:5])
