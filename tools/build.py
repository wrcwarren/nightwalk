"""Build the per-station data for 夜歸路線亮不亮.

Usage:
  python3 -I tools/build.py <TaipeiLight.csv> <exits.csv (UTF-8)> <boundary.geojson> <tiles dir> <YYYY-MM-DD>

Inputs (see README for download commands):
  TaipeiLight.csv  data.taipei 臺北市路燈位置分布圖 (TWD97)
  exits.csv        data.taipei 臺北捷運車站出入口座標, converted from Big5 to UTF-8
  boundary.geojson Nominatim polygon of 臺北市
  tiles/           Overpass tiles from tools/fetch_osm.py (roads + shops)

Writes:
  data/stations.js   station index, exits, districts, city outline
  data/lamps.js      every lamp in the city, packed (for the city-wide night view)
  data/s/<id>.js     one file per station: roads, lamps, shops within RADIUS, loaded on demand
"""
import base64, csv, glob, json, math, os, re, statistics, struct, sys

RADIUS = 1200          # metres around a station: a 15-minute walk
KEEP = RADIUS + 250    # roads are kept a little past the radius so routes don't dead-end at the edge
KY = 110540


def twd97_to_wgs84(x, y):
    # TM2 inverse, GRS80, central meridian 121E, k0 0.9999, false easting 250000
    a, b = 6378137.0, 6356752.314245
    lon0, k0 = math.radians(121), 0.9999
    e = math.sqrt(1 - b * b / a / a)
    x -= 250000
    mu = y / k0 / (a * (1 - e**2 / 4 - 3 * e**4 / 64 - 5 * e**6 / 256))
    e1 = (1 - math.sqrt(1 - e * e)) / (1 + math.sqrt(1 - e * e))
    fp = (mu + (3 * e1 / 2 - 27 * e1**3 / 32) * math.sin(2 * mu) + (21 * e1**2 / 16 - 55 * e1**4 / 32) * math.sin(4 * mu)
          + (151 * e1**3 / 96) * math.sin(6 * mu) + (1097 * e1**4 / 512) * math.sin(8 * mu))
    e2 = (e * a / b) ** 2
    C1, T1 = e2 * math.cos(fp) ** 2, math.tan(fp) ** 2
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
    """opening_hours → (open, close), widest same-day range; None if unparseable. shortcut: ignores weekdays."""
    v = v.strip()
    if v == '24/7':
        return (0, 1440)
    best = None
    for h1, m1, h2, m2 in re.findall(r'(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})', v):
        o, c = int(h1) * 60 + int(m1), int(h2) * 60 + int(m2)
        if c <= o:
            c += 1440
        best = (o, c) if best is None else (min(best[0], o), max(best[1], c))
    return best


def in_poly(lat, lon, ring):
    inside, j = False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


class Grid:
    def __init__(self, pts, cell=300):
        self.cell, self.g = cell, {}
        for k, (la, lo) in pts.items():
            self.g.setdefault(self.key(la, lo), []).append(k)

    def key(self, la, lo):
        return (int(la * KY // self.cell), int(lo * KY // self.cell))

    def near(self, la, lo, r):
        a, b = self.key(la, lo)
        n = int(r // self.cell) + 1
        for i in range(a - n, a + n + 1):
            for j in range(b - n, b + n + 1):
                yield from self.g.get((i, j), ())


def main(lamp_csv, exits_csv, boundary, tiles, date):
    la, lo = twd97_to_wgs84(250000, 0)
    assert abs(la) < 1e-9 and abs(lo - 121) < 1e-9
    assert parse_hours('24/7') == (0, 1440) and parse_hours('Mo-Sa 18:00-02:00; Su off') == (1080, 1560)
    assert parse_hours('open') is None

    ring = json.load(open(boundary))['features'][0]['geometry']['coordinates'][0]  # [lon, lat]
    assert in_poly(25.0478, 121.5170, ring) and not in_poly(25.0120, 121.4650, ring)  # 臺北車站 in, 板橋 out

    lamps, info, dists = {}, {}, []
    with open(lamp_csv, encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.DictReader(f, skipinitialspace=True)):
            try:
                lamps[i] = twd97_to_wgs84(float(r['TWD97X']), float(r['TWD97Y']))
            except (ValueError, KeyError):
                continue
            d = r['Dist'].strip()
            if d not in dists:
                dists.append(d)
            kind = {'LED燈': 0, '鈉光燈': 1}.get(r['LightKind1'].strip(), 2)
            try:
                bright = float(r['LightWatt1']) >= 140  # main-road fittings
            except ValueError:
                bright = False
            info[i] = (d, kind, bright)
    # the 12 districts, biggest first; stray labels ('' / 新店 / 汐止) count as "other"
    count = {d: sum(1 for v in info.values() if v[0] == d) for d in dists}
    districts = [d for d in sorted(dists, key=lambda d: -count[d]) if count[d] > 1000]
    assert len(districts) == 12, districts

    nodes, ways, shops = {}, {}, {}
    for p in sorted(glob.glob(f'{tiles}/*.json')):
        for e in json.load(open(p, encoding='utf-8'))['elements']:
            t = e.get('tags', {})
            if e['type'] == 'node' and 'lat' in e:
                nodes[e['id']] = (e['lat'], e['lon'])
            if e['type'] == 'way' and 'highway' in t and 'nodes' in e:
                if t.get('access') not in ('private', 'no'):
                    ways[e['id']] = (e['nodes'], t.get('name') if t.get('highway') in ('primary', 'secondary', 'tertiary') else None)
            elif ('shop' in t or 'amenity' in t) and 'highway' not in t:
                lat, lon = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon'])
                typ = t.get('shop') or t.get('amenity')
                h = parse_hours(t.get('opening_hours', ''))
                shops[(e['type'], e['id'])] = (lat, lon, int(typ == 'convenience'), *(h or GUESS.get(typ, OTHER)), int(h is not None))
    print(f'lamps {len(lamps)}, nodes {len(nodes)}, ways {len(ways)}, shops {len(shops)}', flush=True)

    # stations from the official exit list
    st = {}
    for r in csv.DictReader(open(exits_csv, encoding='utf-8-sig')):
        nm = r['出入口名稱'].strip()
        name = '台北車站' if nm.startswith('台北車站') else re.match(r'^(.+?)站', nm).group(1) + '站'
        ref = re.sub(r'^.*?(出口|車站)', '', nm) or ('' if r['出入口編號'] == '0' else r['出入口編號'])  # single-exit stations are numbered 0
        st.setdefault(name, []).append((round(float(r['緯度']), 6), round(float(r['經度']), 6), ref))
    stations = []
    for name, ex in st.items():
        cla, clo = sum(e[0] for e in ex) / len(ex), sum(e[1] for e in ex) / len(ex)
        if in_poly(cla, clo, ring):
            stations.append((name, cla, clo, ex))
    stations.sort(key=lambda s: s[0])
    print('stations in 臺北市:', len(stations), flush=True)

    gn, gl, gs = Grid(nodes), Grid(lamps), Grid({k: v[:2] for k, v in shops.items()})
    node_ways = {}
    for wid, (ns, _) in ways.items():
        for n in ns:
            node_ways.setdefault(n, set()).add(wid)

    os.makedirs('data/s', exist_ok=True)
    index, total = [], 0
    for sid, (name, cla, clo, ex) in enumerate(stations):
        kx = 111320 * math.cos(math.radians(cla))
        dist = lambda la, lo: math.hypot((la - cla) * KY, (lo - clo) * kx)
        keep = {n for n in gn.near(cla, clo, KEEP) if dist(*nodes[n]) <= KEEP}
        wids = {w for n in keep for w in node_ways.get(n, ())}
        idx, N, W, X, T = {}, [], [], [], {}
        for w in sorted(wids):
            seq = []
            for n in ways[w][0] + [None]:
                if n is not None and n in keep:
                    if n not in idx:
                        idx[n] = len(N) // 2
                        la, lo = nodes[n]
                        N += [round((la - cla) * 1e5), round((lo - clo) * 1e5)]
                        if not in_poly(la, lo, ring):
                            X.append(idx[n])
                    seq.append(idx[n])
                else:  # split the way where it leaves the kept area
                    if len(seq) > 1:
                        W.append(seq)
                    seq = []
            nm = ways[w][1]
            inside = [n for n in ways[w][0] if n in keep]
            if nm and len(inside) > T.get(nm, (0,))[0]:
                la, lo = nodes[inside[len(inside) // 2]]
                T[nm] = (len(inside), round((la - cla) * 1e5), round((lo - clo) * 1e5))
        L = []
        for k in gl.near(cla, clo, KEEP):
            la, lo = lamps[k]
            if dist(la, lo) <= KEEP:
                L += [round((la - cla) * 1e5), round((lo - clo) * 1e5)]
        S = []
        for k in gs.near(cla, clo, KEEP):
            la, lo, cv, o, c, kn = shops[k]
            if dist(la, lo) <= KEEP:
                S += [round((la - cla) * 1e5), round((lo - clo) * 1e5), cv, o, c, kn]
        body = json.dumps({'N': N, 'W': W, 'L': L, 'S': S, 'X': X,
                           'T': [[v[1], v[2], k] for k, v in T.items()]}, ensure_ascii=False, separators=(',', ':'))
        open(f'data/s/{sid}.js', 'w', encoding='utf-8').write(f'NW.load({sid},{body});\n')
        total += len(body)
        near = [info[k][0] for k in gl.near(cla, clo, 400) if dist(*lamps[k]) <= 400 and info[k][0] in districts]
        di = districts.index(max(set(near), key=near.count)) if near else -1
        index.append([name, round(cla, 6), round(clo, 6), [list(e) for e in ex], len(L) // 2, len(S) // 6, len(X), di])
        print(f'  {sid:3d} {name:8s} nodes {len(N)//2:6d} lamps {len(L)//2:5d} shops {len(S)//6:4d} outside {len(X):5d} {len(body)//1024} KB', flush=True)

    city = [[round(la, 5), round(lo, 5)] for lo, la in ring]
    dlist = []
    for d in districts:
        pts = [lamps[k] for k, v in info.items() if v[0] == d]
        dlist.append([d + '區', round(statistics.median(p[0] for p in pts), 5), round(statistics.median(p[1] for p in pts), 5)])

    # every lamp, packed: uint16 lat/lon over the bbox (~0.4 m steps) + one attribute byte
    keys = sorted(lamps)
    S_, N_ = min(lamps[k][0] for k in keys), max(lamps[k][0] for k in keys)
    W_, E_ = min(lamps[k][1] for k in keys), max(lamps[k][1] for k in keys)
    pos, att = bytearray(), bytearray()
    for k in keys:
        la, lo = lamps[k]
        pos += struct.pack('<HH', round((la - S_) / (N_ - S_) * 65535), round((lo - W_) / (E_ - W_) * 65535))
        d, kind, bright = info[k]
        att.append((districts.index(d) if d in districts else 12) | kind << 4 | bright << 6)
    assert len(pos) == 4 * len(att)
    open('data/lamps.js', 'w', encoding='utf-8').write(
        '// 臺北市路燈（自動產生）：臺北市政府工務局公園路燈工程管理處〈臺北市路燈位置分布圖〉，政府資料開放授權條款第 1 版\n'
        f'const LAMPS={json.dumps({"n": len(att), "box": [S_, W_, N_, E_], "pos": base64.b64encode(pos).decode(), "att": base64.b64encode(att).decode()})};\n')

    open('data/stations.js', 'w', encoding='utf-8').write(
        '// 夜歸路線亮不亮 站點索引（自動產生，勿手改）\n'
        '// 路燈：臺北市政府工務局公園路燈工程管理處；捷運出口：data.taipei 臺北捷運車站出入口座標；道路、店家、市界：© OpenStreetMap 貢獻者 ODbL\n'
        f'const META={json.dumps({"date": date, "radius": RADIUS}, ensure_ascii=False)};\n'
        f'const STATIONS={json.dumps(index, ensure_ascii=False, separators=(",", ":"))};\n'
        f'const CITY={json.dumps(city, separators=(",", ":"))};\n'
        f'const DISTRICTS={json.dumps(dlist, ensure_ascii=False, separators=(",", ":"))};\n')
    print(f'{len(index)} stations, {total / 1048576:.1f} MB of station data', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:6])
