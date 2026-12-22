"""Adds the CAMPA_FINAL KMLs (kml_final/, 45 plots, then kml_extra/, 11 Raigadh plots) to the 30 Sub-division 2 plots (campa_sd2_30.json),
keeping CAMPA-01..30 unchanged, and writes ../campa.json.  Run from portal/sd2/campa_src:
    python add_campa_final.py
(The CAMPA_FINAL zip also held 'CAMPA sub division 2.zip'; its 31 KMLs are identical to kml/ and are not repeated.)"""
import glob, json, os, re, zipfile
import xml.etree.ElementTree as ET
import shapely, shapely.ops
from shapely.geometry import Polygon, shape, mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
T = Transformer.from_crs(4326, 32643, always_xy=True).transform
A = lambda g: shapely.ops.transform(T, g).area / 1e4
B = json.load(open('../blocks.json')); R = json.load(open('../ranges.json'))
def mk(b):
    polys = b['c'] if b['t'] == 'M' else [b['c']]
    return unary_union([Polygon(p[0], p[1:]).buffer(0) for p in polys if len(p[0]) >= 4])
bl = [(b, mk(b)) for b in B]; tree = STRtree([g for _, g in bl])
rg = [shape(r['outline']) if r['outline'].get('type') != 'FeatureCollection' else unary_union([shape(f['geometry']) for f in r['outline']['features']]) for r in R]
def parse(f):
    data = open(f, 'rb').read()
    if data[:2] == b'PK':
        z = zipfile.ZipFile(f); data = z.read([n for n in z.namelist() if n.endswith('.kml')][0])
    out = []
    for el in ET.fromstring(data).iter():
        if el.tag.endswith('Polygon'):
            rings = [[tuple(map(float, p.split(',')[:2])) for p in [x for x in r.iter() if x.tag.endswith('coordinates')][0].text.split()]
                     for r in el.iter() if r.tag.endswith('LinearRing')]
            out.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]).buffer(0))
    return unary_union(out)
# file -> (name, stated ha, year, note)
M = {
 'Chandvasa 2027-28 for Campa CA 40 Ha..kml': ('Chandvasa', 40, '2027-28', 'CA'),
 'Itavadi Campa CA 2026-27 Ha. 46.00.kml': ('Itavadi', 46, '2026-27', 'CA'),
 'Kanadar 3.1849.kml': ('Kanadar 3.18 ha', 3.1849, '', ''),
 'Kanadar 5.4275.kml': ('Kanadar 5.43 ha', 5.4275, '', ''),
 'Kanadar. 6.2760 Ha (1).kml': ('Kanadar 6.28 ha', 6.276, '', ''),
 'Nana baval he-20 Campa.kml': ('Nana Baval 20 ha', 20, '', 'Mostly overlaps CAMPA-23 Nana Baval'),
 'Vasai 4.9875.kml': ('Vasai 4.99 ha', 4.9875, '', ''),
 'Vasai 6.476.kml': ('Vasai 6.48 ha', 6.476, '', ''),
 'Vasai 8.3045.kml': ('Vasai 8.30 ha', 8.3045, '', ''),
 '5.41.10 Kala.kmz': ('Kala 5.41 ha', 5.411, '', ''),
 '9.36.40 Kala.kmz': ('Kala 9.36 ha', 9.364, '', ''),
 '4.7340 Ha. CA Proposal kml.kml': ('CA proposal 4.73 ha', 4.734, '', 'CA proposal'),
 '4.8960 Ha. CA Proposal kml.kml': ('CA proposal 4.90 ha', 4.896, '', 'CA proposal'),
 # kml_extra/ (new_campa, Dec 2026): all in Raigadh
 'a adahathrol campa ha. 15 2027.28.kml': ('Adahathrol', 15, '2027-28', ''),
 'a chandarani campa ha.20 2027.28.kml': ('Chandarani', 20, '2027-28', ''),
 'a hamirgadh campa ha.30 2027.28.kml': ('Hamirgadh', 30, '2027-28', ''),
 'a nadari campa ha.10 2027.28.kml': ('Nadari', 10, '2027-28', ''),
 'a punasan campa ha.20 2027.28.kml': ('Punasan', 20, '2027-28', ''),
 'hathrol campa ha.25 2027.28 .kml': ('Hathrol', 25, '2027-28', ''),
 'hunj campa ha.25 2027.28.kml': ('Hunj', 25, '2027-28', ''),
 'kadoli.kml': ('Kadoli', None, '', ''),
 'khapareta campa.kml': ('Khapareta', None, '', ''),
 'pethapur campa ha.20 2026.27 (1).kml': ('Pethapur', 20, '2026-27', ''),
 'sadha campa ha.25 2027.28 .kml': ('Sadha', 25, '2027-28', ''),
}
old = json.load(open('campa_sd2_30.json')); allnew = []
for batch in ['kml_final', 'kml_extra']:   # each batch numbered after the previous one, so ids stay stable
 new = []
 for f in sorted(glob.glob(batch + '/*')):
     fn = os.path.basename(f); g = parse(f)
     g = shapely.set_precision(g.simplify(0.000005), 0.000001)
     rr, bt = {}, {}
     for j in tree.query(g):
         b, bg = bl[j]; a = A(g.intersection(bg))
         if a > 0: rr[b['r']] = rr.get(b['r'], 0) + a; bt[b['bt']] = bt.get(b['bt'], 0) + a
     if rr: r = max(rr, key=rr.get); beat = max(bt, key=bt.get); outside = ''
     else:
         d = [shapely.ops.transform(T, g).distance(shapely.ops.transform(T, x)) for x in rg]; r = d.index(min(d)); beat = None
         outside = 'Just outside the FRPIM forest blocks, %d m from the %s range boundary' % (round(min(d), -1) or 10, R[r]['name'])
     if fn in M: nm, st, yr, note = M[fn]
     else:   # small "<x> Ha CA Proposal" / "Golwada (x)" files: the figure in the file name is not the mapped area
         x = re.search(r'(\d+\.\d+)', fn).group(1)
         nm, st, yr, note = '%s CA, %s ha proposal' % (beat, x), (1.0 if 'CA 1.00' in fn else None), '', 'CA proposal; file name gives %s ha' % x
     note = '; '.join(t for t in [note, outside[:1].lower() + outside[1:] if note else outside] if t)
     new.append(dict(name=nm, gu='', r=r, beat=beat, stated=st, ha=round(A(g), 2), year=yr, note=note, file=fn, geom=mapping(g)))
 new.sort(key=lambda p: (p['r'], p['name']))
 for i, p in enumerate(new): p['id'] = 'CAMPA-%02d' % (len(old) + len(allnew) + i + 1)
 allnew += new
new = allnew
K = ['id', 'name', 'gu', 'r', 'beat', 'stated', 'ha', 'year', 'note', 'file', 'geom']
allp = old + [{k: p[k] for k in K} for p in new]
s = json.dumps(allp, ensure_ascii=False, separators=(',', ':')); s = re.sub(r'(\d+\.\d{6})\d+', r'\1', s)
open('../campa.json', 'w').write(s)
print(len(allp), 'plots', round(sum(p['ha'] for p in allp), 1), 'ha', len(s), 'bytes')
for p in new: print(p['id'], R[p['r']]['name'], '|', p['name'], '|', p['beat'], '|', p['stated'], p['ha'], '|', p['note'])
by = {}
for p in allp: by[R[p['r']]['name']] = [by.get(R[p['r']]['name'], [0, 0])[0] + 1, round(by.get(R[p['r']]['name'], [0, 0])[1] + p['ha'], 1)]
print(by)
