"""Turn the open boundary files into the two small files the project needs.

Input (downloaded once into a cache outside the repo, see README):
    geoBoundaries India ADM1 (states) and ADM2 (districts), simplified GeoJSON, ODbL 1.0.

Output:
    data/districts.csv            one row per district: name, state, latitude and longitude of its centre
    site/data/india_states.json   a light outline of every state for drawing the map (GeoJSON)

Usage:  python3 tools/make_geo.py <geo_cache_dir>
"""
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# geoBoundaries spells a few states differently from the outbreak reports.
STATE_NAMES = {
    'Andaman & Nicobar': 'Andaman and Nicobar Islands',
    'Jammu & Kashmir': 'Jammu and Kashmir',
}

# Districts whose centre point falls inside a neighbouring state's outline, or that the boundary
# file draws inside another state. Their state is set by hand.
FIXED_STATE = {
    'Kamrup Metropolitan': 'Assam',
    'Uttar Dinajpur': 'West Bengal',
    'Phek': 'Nagaland',
    'Dadra & Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'Yanam': 'Puducherry',
    'Mahe': 'Puducherry',
}
SKIP = {'DATA NOT AVAILABLE'}


def rings(geom):
    """Every outer ring of a Polygon or MultiPolygon."""
    polys = [geom['coordinates']] if geom['type'] == 'Polygon' else geom['coordinates']
    return [p[0] for p in polys if p]


def area_centroid(ring):
    """Signed area and centroid of one ring (shoelace formula)."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if abs(a) < 1e-12:
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        return 0.0, (sum(xs) / len(xs), sum(ys) / len(ys))
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def centre(geom):
    """Centre of the largest piece, so a district with islands is not placed in the sea."""
    return max((area_centroid(r) for r in rings(geom)), key=lambda t: t[0])[1]


def inside(pt, ring):
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def thin(ring, step):
    """Drop points closer than `step` degrees to the last kept point. Crude, and enough for a backdrop."""
    out = [ring[0]]
    for p in ring[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= step:
            out.append(p)
    if out[-1] != out[0]:
        out.append(out[0])
    return [[round(x, 3), round(y, 3)] for x, y in out]


def main(cache):
    adm1 = json.load(open(os.path.join(cache, 'india_adm1_simplified.geojson')))['features']
    adm2 = json.load(open(os.path.join(cache, 'india_adm2_simplified.geojson')))['features']

    states = []
    for f in adm1:
        name = f['properties']['shapeName']
        name = STATE_NAMES.get(name, name)
        rs = rings(f['geometry'])
        xs = [p[0] for r in rs for p in r]
        ys = [p[1] for r in rs for p in r]
        states.append({'name': name, 'rings': rs, 'box': (min(xs), min(ys), max(xs), max(ys)),
                       'centre': centre(f['geometry'])})

    rows = []
    for f in adm2:
        if f['properties']['shapeName'] in SKIP:
            continue
        c = centre(f['geometry'])
        state = FIXED_STATE.get(f['properties']['shapeName'], '')
        if state:
            rows.append({'district': f['properties']['shapeName'], 'state': state,
                         'lat': round(c[1], 4), 'lon': round(c[0], 4)})
            continue
        for s in states:
            b = s['box']
            if b[0] <= c[0] <= b[2] and b[1] <= c[1] <= b[3] and any(inside(c, r) for r in s['rings']):
                state = s['name']
                break
        if not state:                                       # centre fell just outside every outline: take the nearest
            state = min(states, key=lambda s: (s['centre'][0] - c[0]) ** 2 + (s['centre'][1] - c[1]) ** 2)['name']
        rows.append({'district': f['properties']['shapeName'], 'state': state,
                     'lat': round(c[1], 4), 'lon': round(c[0], 4)})
    rows.sort(key=lambda r: (r['state'], r['district']))
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'data', 'districts.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['state', 'district', 'lat', 'lon'])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(ROOT, 'data', 'states.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['state', 'lat', 'lon'])
        for s in sorted(states, key=lambda s: s['name']):
            w.writerow([s['name'], round(s['centre'][1], 4), round(s['centre'][0], 4)])

    feats = []
    for s in states:
        polys = []
        for r in s['rings']:
            area = area_centroid(r)[0]
            if area < 0.01 and len(s['rings']) > 1:         # skip specks of islands, keep small states whole
                continue
            t = thin(r, 0.03)
            if len(t) >= 4:
                polys.append([t])
        feats.append({'type': 'Feature', 'properties': {'name': s['name']},
                      'geometry': {'type': 'MultiPolygon', 'coordinates': polys}})
    os.makedirs(os.path.join(ROOT, 'site', 'data'), exist_ok=True)
    out = os.path.join(ROOT, 'site', 'data', 'india_states.json')
    with open(out, 'w') as fh:
        json.dump({'type': 'FeatureCollection', 'features': feats}, fh, separators=(',', ':'))
    print(len(rows), 'districts;', len(states), 'states;', os.path.getsize(out) // 1024, 'KB outline')


if __name__ == '__main__':
    main(sys.argv[1])
