import sys,json,glob,os,re
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union
import shapely
from pyproj import Transformer
raw, sd2 = sys.argv[1], sys.argv[2]
T = Transformer.from_crs(4326, 32643, always_xy=True).transform
A = lambda g: shapely.ops.transform(T, g).area/1e4
dec = lambda s: re.sub(r'#U([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1),16)), s)
R = json.load(open(sd2+'/ranges.json')); B = json.load(open(sd2+'/blocks.json'))
print('block keys', list(B[0].keys()))
rg=[shape(r['outline']) if r['outline'].get('type')!='FeatureCollection' else unary_union([shape(f['geometry']) for f in r['outline']['features']]) for r in R]
def mk(b):
    polys=b['c'] if b['t']=='M' else [b['c']]
    ps=[]
    for p in polys:
        rings=[r for r in p if len(r)>=4]
        if rings: ps.append(Polygon(rings[0],rings[1:]).buffer(0))
    return unary_union(ps)
bl=[(b, mk(b)) for b in B]
from shapely.strtree import STRtree
tree=STRtree([g for _,g in bl])
plots={}
for f in sorted(glob.glob(raw+'/*.kml')):
    root=ET.fromstring(open(f,'rb').read())
    co=[x for x in root.iter() if x.tag.endswith('coordinates')][0].text
    g=Polygon([tuple(map(float,p.split(',')[:2])) for p in co.split()]).buffer(0)
    plots[dec(os.path.basename(f))]=g
res=[]
for k,g in plots.items():
    tot=A(g); byR={R[i]['name']:round(A(g.intersection(rg[i])),1) for i in range(4) if g.intersects(rg[i])}
    inB=0; beats={}; ph={}
    for j in tree.query(g):
        b,bg=bl[j]; a=A(g.intersection(bg)); 
        if a<0.01: continue
        inB+=a; beats[b['bt']]=beats.get(b['bt'],0)+a; ph[b['p']]=ph.get(b['p'],0)+a
    rr = {i: sum(A(g.intersection(bg)) for j in tree.query(g) for b,bg in [bl[j]] if b['r']==i) for i in range(4)}
    rmain=max(rr,key=rr.get)
    res.append(dict(file=k,ha=round(tot,2),range=R[rmain]['name'] if rr[rmain]>0 else None,rIdx=rmain if rr[rmain]>0 else None,inBlocks=round(inB,1),beat=max(beats,key=beats.get) if beats else None,phase={int(p):round(a,1) for p,a in sorted(ph.items())},byRangeOutline=byR))
for r in res: print(r)
ks=list(plots)
print('--- overlaps between plots')
for i in range(len(ks)):
    for j in range(i+1,len(ks)):
        a=A(plots[ks[i]].intersection(plots[ks[j]]))
        if a>0.05: print(round(a,2),'ha |',ks[i],'|',ks[j])
json.dump(res,open(os.path.dirname(raw)+'/located.json','w'),ensure_ascii=False,indent=1)
