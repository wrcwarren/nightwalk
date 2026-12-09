"""Build data/cctv.js: Taipei police CCTV positions, geocoded locally against Taipei's house-number points.

Usage: python3 -I tools/cctv.py cctv.csv addr.csv YYYY-MM-DD
  cctv.csv  臺北市政府警察局錄影監視系統設置區位 (data.gov.tw 130094): addresses only, no coordinates
  addr.csv  臺北市門牌位置數值資料 (data.gov.tw 155472): every house number with TWD97 x/y
A camera address is matched by house number, else by its lane or alley mouth, else as the
crossing of two roads. Unmatched addresses (parks, embankments, "...底") are dropped and counted.
"""
import csv, json, math, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import twd97_to_wgs84

FW = str.maketrans('０１２３４５６７８９', '0123456789')
CN = '〇一二三四五六七八九十'
PRECINCT = {'松山': '010', '信義': '020', '大安': '030', '中山': '040', '中正第一': '050', '中正第二': '050', '大同': '060',
            '萬華': '070', '文山第一': '080', '文山第二': '080', '南港': '090', '內湖': '100', '士林': '110', '北投': '120'}
DIRS = {'北': 0, '東北': 1, '北東': 1, '東': 2, '東南': 3, '南': 4, '西南': 5, '西': 6, '西北': 7, '北北西': 7}  # 8 = not given
ROAD = re.compile(r'([一-鿿]{1,8}?(?:路|街|大道)(?:[一二三四五六七八九十]段)?)')


def num(s):
    m = re.match(r'(\d+)', s.translate(FW))
    return int(m.group(1)) if m else None


def norm(s):
    s = s.translate(FW)
    return re.sub(r'(\d)段', lambda m: CN[int(m.group(1))] + '段', s)


def load_addr(path):
    idx = defaultdict(dict)    # (dist, road, lane, alley) -> {number: (x, y)}
    pts = defaultdict(list)    # (dist, road) -> [(x, y)] for crossings
    with open(path, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            n = num(r['號'])
            if n is None or not r['橫座標']:
                continue
            d, road = r['鄉鎮市區代碼'][-3:], norm(r['街路段'])
            lane, alley = num(r['巷']) or 0, num(r['弄']) or 0
            x, y = float(r['橫座標']), float(r['縱座標'])
            idx[(d, road, lane, alley)].setdefault(n, (x, y))
            if not lane:
                pts[(d, road)].append((x, y))
    return idx, pts


def nearest(tab, n):
    k = min(tab, key=lambda v: abs(v - n))
    return tab[k] if abs(k - n) <= 40 else None


def part(idx, d, s):
    m = ROAD.search(s)
    if not m:
        return None, None
    road, rest = m.group(1), s[m.end():]
    lane = re.match(r'(\d+)巷', rest)
    after = rest[lane.end():] if lane else rest
    alley = re.match(r'(\d+)弄', after)
    after = after[alley.end():] if alley else after
    no = re.match(r'(\d+)(?:之\d+)?號', after)
    L, A = int(lane.group(1)) if lane else 0, int(alley.group(1)) if alley else 0
    for dd in [d] + [v for v in set(PRECINCT.values()) if v != d]:
        if no and (dd, road, L, A) in idx:
            return road, nearest(idx[(dd, road, L, A)], int(no.group(1)))
        if A and (dd, road, L, 0) in idx:        # alley mouth: alley number is the lane's house number
            return road, nearest(idx[(dd, road, L, 0)], A)
        if L and (dd, road, 0, 0) in idx:        # lane mouth: lane number is the road's house number
            return road, nearest(idx[(dd, road, 0, 0)], L)
        if not (no or L or A):
            return road, None
    return road, None


def crossing(pts, d, a, b):
    A, B = pts.get((d, a)), pts.get((d, b))
    if not A or not B:
        return None
    grid = defaultdict(list)
    for p in B:
        grid[(int(p[0] // 80), int(p[1] // 80))].append(p)
    best, bd = None, 120.0      # roads must come within 120 m of each other
    for p in A:
        gx, gy = int(p[0] // 80), int(p[1] // 80)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for q in grid.get((gx + dx, gy + dy), ()):
                    dd = math.hypot(p[0] - q[0], p[1] - q[1])
                    if dd < bd:
                        best, bd = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), dd
    return best


def main(cctv_csv, addr_csv, date):
    idx, pts = load_addr(addr_csv)
    out, meta, dirs, miss = [], [], [], 0
    with open(cctv_csv, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        d = PRECINCT[r['所屬單位'].split()[0].replace('分局', '')]
        full = norm(r['安裝地址'])
        main_ = re.sub(r'[(（].*?[)）]', '', full)
        hit = None
        for s in [main_, full] + re.findall(r'[(（](.*?)[)）]', full):
            parts = re.split(r'與|及|、|和', s)
            roads = []
            for p in parts:
                road, xy = part(idx, d, p)
                if xy:
                    hit = xy
                    break
                if road:
                    roads.append(road)
            if not hit and len(roads) >= 2:
                hit = crossing(pts, d, roads[0], roads[1])
            if not hit and len(parts) == 1:       # "A路B街口" written without 與
                rs = ROAD.findall(s)
                if len(rs) >= 2:
                    hit = crossing(pts, d, rs[0], rs[1])
            if hit:
                break
        if not hit:
            miss += 1
            continue
        lat, lon = twd97_to_wgs84(*hit)
        out += [round(lat * 1e5) - 2490000, round(lon * 1e5) - 12140000]
        dirs.append(str(DIRS.get(r['攝影方向'].strip(), 8)))
        meta.append('|'.join([r['安裝地址'].strip().replace('|', ' '), r['攝影方向'].strip(), r['所屬單位'].split()[-1]]))
    n = len(out) // 2
    print(n, 'placed,', miss, 'not placed of', len(rows))
    assert n > 0.75 * len(rows), 'geocoding rate too low'
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'cctv.js'), 'w', encoding='utf-8') as f:
        f.write('// 臺北市政府警察局錄影監視系統設置區位 (data.gov.tw 130094), placed with 臺北市門牌位置數值資料 (155472), downloaded %s\n' % date)
        f.write('// pairs of (lat*1e5-2490000, lon*1e5-12140000); text per camera is in cctvinfo.js\nconst CCTV=' + json.dumps(out, separators=(',', ':')) + ';\n')
        f.write('const CCTV_D="' + ''.join(dirs) + '";  // facing: 0 north, clockwise in 45 degree steps, 8 not given\n')
    with open(os.path.join(here, '..', 'data', 'cctvinfo.js'), 'w', encoding='utf-8') as f:  # loaded on the first camera tap
        f.write('const CCTV_M=' + json.dumps(meta, ensure_ascii=False, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
