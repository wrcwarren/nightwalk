"""Build data/addr.js: Taipei house numbers for typing your home address (data.gov.tw 155472).

Usage: python3 -I tools/addr.py addr.csv YYYY-MM-DD
One entry per road: [district, lane, alley, then number/lat/lon deltas]. lat/lon are *1e5 integers.
Loaded only when someone uses the address box; matching happens in the browser.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import twd97_to_wgs84
from cctv import load_addr


def main(src, date):
    idx, _ = load_addr(src)
    roads = {}
    for (d, road, lane, alley), tab in idx.items():
        row, pn, pa, po = [int(d), lane, alley], 0, 0, 0
        for n in sorted(tab):
            lat, lon = twd97_to_wgs84(*tab[n])
            a, o = round(lat * 1e5), round(lon * 1e5)
            row += [n - pn, a - pa, o - po]
            pn, pa, po = n, a, o
        roads.setdefault(road, []).append(row)
    pts = sum((len(r) - 3) // 3 for v in roads.values() for r in v)
    assert pts > 150000, pts
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'addr.js'), 'w', encoding='utf-8') as f:
        f.write('// 臺北市門牌位置數值資料 (data.gov.tw 155472), downloaded %s. road -> [[district, lane, alley, dNumber, dLat, dLon, ...]]\n' % date)
        f.write('const ADDR=' + json.dumps(roads, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(len(roads), 'roads', pts, 'numbers')


if __name__ == '__main__':
    main(*sys.argv[1:])
