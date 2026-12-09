"""Download OSM walkable roads, shops and the Taipei City boundary, tile by tile, with a resumable cache.

Usage: python3 -I tools/fetch_osm.py <out_dir>
Writes <out_dir>/tiles/<lat>_<lon>.json (roads + shops). The city boundary comes from Nominatim (see README).
"""
import json, os, sys, time, urllib.parse, urllib.request

URLS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
        'https://overpass.private.coffee/api/interpreter']  # rotate mirrors: the main one 502s under load
UA = 'nightwalk/0.2 (course project)'
S, W, N, E, STEP = 24.96, 121.45, 25.21, 121.67, 0.05  # Taipei City bbox
HW = ('primary|secondary|tertiary|unclassified|residential|living_street|service|pedestrian|footway|path|steps'
      '|primary_link|secondary_link|tertiary_link|track|corridor')
AM = 'restaurant|fast_food|cafe|bar|pub|fuel|pharmacy|hospital|clinic|police|bank|cinema|karaoke_box|internet_cafe'


def get(q, path, tries):
    for i in range(tries):
        try:
            req = urllib.request.Request(URLS[i % len(URLS)], urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': UA})
            body = urllib.request.urlopen(req, timeout=200).read()
            json.loads(body)  # only cache valid JSON
            open(path, 'wb').write(body)
            print('ok', os.path.basename(path), len(body) // 1024, 'KB', flush=True)
            return True
        except Exception as e:  # 429/502/504/timeouts/cut-off bodies: try the next mirror
            print('  retry', os.path.basename(path), i, str(e)[:60], flush=True)
            time.sleep(5 if i % len(URLS) < len(URLS) - 1 else 30)
    return False


def tile(out, lat, lon, step):
    """Fetch one tile; if it keeps failing (large responses get cut off), split it into four."""
    path = f'{out}/tiles/{lat:.4f}_{lon:.4f}_{step:.4f}.json' if step < STEP else f'{out}/tiles/{lat:.2f}_{lon:.2f}.json'
    if os.path.exists(path):
        return
    sub = step / 2
    split_before = any(os.path.exists(f'{out}/tiles/{lat + a:.4f}_{lon + b:.4f}_{sub:.4f}.json') for a in (0, sub) for b in (0, sub))
    b = f'{lat:.4f},{lon:.4f},{lat + step:.4f},{lon + step:.4f}'
    q = (f'[out:json][timeout:180];(way["highway"~"^({HW})$"]({b});)->.w;'
         f'(nwr["shop"]({b});nwr["amenity"~"^({AM})$"]({b}););out center tags;'
         f'.w out body;.w >;out skel qt;')
    if not split_before and get(q, path, 6):
        time.sleep(3)
        return
    if step < 0.01:
        print('GAVE UP', os.path.basename(path), '(rerun to retry)', flush=True)
        return
    print('split', os.path.basename(path), flush=True)
    for a in (0, sub):
        for c in (0, sub):
            tile(out, lat + a, lon + c, sub)


def main(out):
    os.makedirs(f'{out}/tiles', exist_ok=True)
    # boundary: fetched separately from Nominatim (boundary.geojson); Overpass kept cutting the large geom response
    for i in range(round((N - S) / STEP)):
        for j in range(round((E - W) / STEP)):
            tile(out, round(S + i * STEP, 2), round(W + j * STEP, 2), STEP)
    print('done', flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
