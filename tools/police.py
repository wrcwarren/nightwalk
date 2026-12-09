"""Build data/police.js from the National Police Agency station list (data.gov.tw dataset 5958).

Usage: python3 -I tools/police.py PoliceAddress1_XXXXXXX.csv YYYY-MM-DD
Keeps 分局, 分駐所 and 派出所 inside the area the stations' 1.2 km circles can reach
(Taipei City plus the New Taipei edge), converted from TWD97 to WGS84.
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import twd97_to_wgs84

S, W, N, E = 24.95, 121.44, 25.22, 121.68  # Taipei City box with a margin for border stations


def main(src, date):
    out = []
    with open(src, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            name = r['中文單位名稱'].strip()
            if not name.endswith(('派出所', '分駐所', '分局')):
                continue
            try:
                lat, lon = twd97_to_wgs84(float(r['POINT_X']), float(r['POINT_Y']))
            except ValueError:
                continue
            if not (S <= lat <= N and W <= lon <= E):
                continue
            city = r['地址'][:3]
            out.append([name if city == '臺北市' else city + name, round(lat, 6), round(lon, 6),
                        r['電話'].strip().replace(' ', '-'), r['地址'].strip()])
    assert len(out) > 80, len(out)
    assert any(o[0] == '中山一派出所' for o in out)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'police.js'), 'w', encoding='utf-8') as f:
        f.write('// 各縣(市)警察(分)局暨所屬分駐(派出)所地址資料, NPA via data.gov.tw (dataset 5958), downloaded %s\n' % date)
        f.write('const POLICE=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(len(out), 'stations')


if __name__ == '__main__':
    main(*sys.argv[1:])
