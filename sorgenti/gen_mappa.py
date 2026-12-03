# Crea mappa.js: confine vero della Lombardia, confini delle province, laghi e fiumi (semplificati).
# Dati: openpolis/geojson-italy (regioni, province) e Natural Earth 10m (laghi, fiumi).
# Uso: python3 gen_mappa.py cartella-con-i-geojson   (serve shapely)
import json, sys, os
from shapely.geometry import shape, box, MultiPolygon, Polygon
from shapely.ops import unary_union
D = sys.argv[1]
ld = lambda n: json.load(open(os.path.join(D, n)))
R = lambda c: [round(c[1], 4), round(c[0], 4)]  # [lat, lon]

reg = next(shape(f['geometry']) for f in ld('limits_IT_regions.geojson')['features'] if f['properties']['reg_name'] == 'Lombardia')
polys = sorted(reg.geoms if isinstance(reg, MultiPolygon) else [reg], key=lambda p: -p.area)
confini = [[R(c) for c in p.simplify(0.003).exterior.coords] for p in polys if p.area > 0.0005 or p.distance(polys[0]) > 0.01]

provs = [shape(f['geometry']) for f in ld('limits_IT_provinces.geojson')['features'] if f['properties']['reg_name'] == 'Lombardia']
interni = unary_union([p.boundary for p in provs]).difference(reg.boundary.buffer(0.004)).simplify(0.004)
province = [[R(c) for c in l.coords] for l in getattr(interni, 'geoms', [interni]) if l.length > 0.02]

B = box(8.3, 44.5, 11.6, 46.8)
LAGHI = [  # file, nome in Natural Earth, nome vero (in Natural Earth il Maggiore è chiamato per sbaglio «Lago di Como»)
 ('ne_10m_lakes.json', 'Lago di Como', 'Lago Maggiore', lambda g: g.bounds[2] < 9),
 ('ne_10m_lakes_europe.json', 'Lago di Como', 'Lago di Como', None),
 ('ne_10m_lakes.json', 'Lago di Garda', 'Lago di Garda', None),
 ('ne_10m_lakes_europe.json', "Lago d' Iseo", "Lago d'Iseo", None),
 ('ne_10m_lakes_europe.json', 'Lago di Lugano - Ceresio', 'Lago di Lugano', None)]
laghi = []
for fn, n, vero, ok in LAGHI:
    for f in ld(fn)['features']:
        g = shape(f['geometry'])
        if f['properties'].get('name') == n and g.intersects(B) and (ok is None or ok(g)):
            for p in (g.geoms if hasattr(g, 'geoms') else [g]):
                laghi.append([R(c) for c in p.simplify(0.0015).exterior.coords])

acqua = unary_union([Polygon([(c[1], c[0]) for c in l]) for l in laghi]).buffer(0.002)
FIUMI = {'Po', 'Ticino', 'Adda', 'Oglio', 'Mincio'}
fiumi = []
for fn in ['ne_10m_rivers_lake_centerlines.json', 'ne_10m_rivers_europe.json']:
    for f in ld(fn)['features']:
        if f['properties'].get('name') not in FIUMI: continue
        g = shape(f['geometry']).intersection(box(8.4, 44.6, 11.5, 46.7)).difference(acqua)  # non dentro i laghi
        for l in getattr(g, 'geoms', [g]):
            if l.is_empty or l.length < 0.03: continue
            fiumi.append([R(c) for c in l.simplify(0.003).coords])

out = '// creato da gen_mappa.py: confine vero della Lombardia, province, laghi e fiumi\n'
out += 'const CONFINI=' + json.dumps(confini, separators=(',', ':')) + ';\nconst CONFINE=CONFINI[0];\n'
out += 'const PROVINCE=' + json.dumps(province, separators=(',', ':')) + ';\n'
out += 'const LAGHI=' + json.dumps(laghi, separators=(',', ':')) + ';\n'
out += 'const FIUMI=' + json.dumps(fiumi, separators=(',', ':')) + ';\n'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mappa.js'), 'w').write(out)
print(len(out), 'byte', len(confini), 'confini', len(province), 'province', len(laghi), 'laghi', len(fiumi), 'fiumi')
