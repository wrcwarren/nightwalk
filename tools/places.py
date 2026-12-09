"""Named landmarks in Taipei from an OpenStreetMap Overpass result -> data/places.js (loaded on the first lookup).

Usage: python3 -I tools/places.py places.json 2026-12-09
PLACES: "name|other names" per place, rank first (0 = most likely meant); PLACE_LL: (lat*1e5-2490000, lon*1e5-12140000) pairs.
"""
import json, math, os, sys

# what someone is likely to mean by a bare name: big public places before small shops and artworks
RANK = {'hospital': 0, 'university': 0, 'railway': 0, 'museum': 0, 'attraction': 0, 'townhall': 0, 'stadium': 0, 'mall': 0, 'department_store': 0,
        'place_of_worship': 1, 'park': 1, 'school': 1, 'college': 1, 'library': 1, 'police': 1, 'theatre': 1, 'marketplace': 1, 'government': 1, 'temple': 1,
        'historic': 1, 'garden': 1, 'sports_centre': 1, 'hotel': 2, 'clinic': 2, 'supermarket': 2, 'post_office': 2, 'community_centre': 2}
KEYS = ('amenity', 'tourism', 'leisure', 'historic', 'shop', 'railway', 'office', 'building')


def kind(t):
    for k in KEYS:
        if k in t:
            return 'historic' if k == 'historic' else 'railway' if k == 'railway' else t[k]
    return ''


def main(src, date):
    seen, out = {}, []
    for e in json.load(open(src, encoding='utf-8'))['elements']:
        t = e.get('tags', {})
        la, lo = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon'])
        names = [t['name']] + [n.strip() for k in ('short_name', 'alt_name', 'official_name', 'name:zh') for n in t.get(k, '').split(';')]
        names = list(dict.fromkeys(n for n in names if n))
        r = RANK.get(kind(t), 3)
        key = names[0]
        near = [i for i in seen.get(key, []) if math.hypot((out[i][1] - la) * 111000, (out[i][2] - lo) * 101000) < 250]
        if near:  # the same place mapped twice (a node and its building): keep the better ranked
            i = near[0]
            if r < out[i][0]:
                out[i] = (r, la, lo, names)
            continue
        seen.setdefault(key, []).append(len(out))
        out.append((r, la, lo, names))
    names = [str(r) + '|'.join(n) for r, _, _, n in out]
    ll = []
    for _, la, lo, _ in out:
        ll += [round(la * 1e5) - 2490000, round(lo * 1e5) - 12140000]
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'places.js'), 'w', encoding='utf-8') as f:
        f.write('// 臺北市一帶有名字的地標 © OpenStreetMap contributors (ODbL), downloaded %s\n' % date)
        f.write('const PLACES=' + json.dumps(names, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('const PLACE_LL=' + json.dumps(ll, separators=(',', ':')) + ';\n')
    print(len(out), 'places')


if __name__ == '__main__':
    main(*sys.argv[1:3])
