"""Map engine: block data over shaded relief, from the scored division block table."""
import json,sys,numpy as np
from pathlib import Path
from PIL import Image
from shapely.geometry import shape,box
from shapely.ops import transform,unary_union
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import from_bounds
import pickle
sys.path.insert(0,'/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/tools')
Image.MAX_IMAGE_PIXELS=None
HERE=Path(__file__).parent; F2=HERE.parent/'film2/web'; OUT=HERE/'maps'; OUT.mkdir(exist_ok=True)
EXT=(254800,2729920-8192*20,357200,2729920)
T=Transformer.from_crs(4326,32643,always_xy=True).transform; TI=Transformer.from_crs(32643,4326,always_xy=True).transform
RN=['Poshina','Rdf Poshina','Rdf Khedbrahma','Vadali','Dholwani','Raigadh','Vijaynagar']
NAME={'Rdf Poshina':'RDF Poshina','Rdf Khedbrahma':'RDF Khedbrahma'}; nm=lambda r:NAME.get(r,r)
def load():
    c=HERE/'blocks.pkl'
    if c.exists(): return pickle.load(open(c,'rb'))
    d=json.load(open(HERE.parent/'pkg/FRPIM_v22_Sabarkantha_Division_Atlas_Data/01_blocks/FRPIM_v22_blocks_SBK_DIVISION_scored.geojson'))
    G=[transform(T,shape(f['geometry'])).buffer(0) for f in d['features']]; P=[f['properties'] for f in d['features']]
    R={r:unary_union([g.buffer(6) for g,p in zip(G,P) if p['range']==r]).buffer(-6).simplify(12) for r in RN}
    pickle.dump((G,P,R),open(c,'wb')); return G,P,R
G,P,R=load()
B=(min(g.bounds[0] for g in G),min(g.bounds[1] for g in G),max(g.bounds[2] for g in G),max(g.bounds[3] for g in G))
hexrgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
NEED=['#FBE3D3','#F6B795','#E8744F','#C8313A','#7E0F2A']; FEAS=['#DCE9EA','#A9CDD3','#5FA3B8','#24719B','#0D3F6B']
PHASE=['#D7263D','#F46535','#FCB041','#FDDD6F','#F5EDB8']; PROT='#2D8B64'; EXCL='#AEB6B8'
def base(name,b,w,h):
    im=_im(name); W,H=im.size; sx=W/(EXT[2]-EXT[0]); sy=H/(EXT[3]-EXT[1])
    q=((b[0]-EXT[0])*sx,(EXT[3]-b[3])*sy,(b[2]-EXT[0])*sx,(EXT[3]-b[1])*sy)
    pad=im.transform((w,h),Image.EXTENT,q,Image.BICUBIC); a=np.asarray(pad,float)/255
    return a
_c={}
def _im(n):
    if n not in _c: _c[n]=Image.open(F2/n).convert('L' if 'relief' in n else 'RGB'); _c[n].load()
    return _c[n]
def edge_fade(b,w,h):
    x=np.linspace(b[0],b[2],w); y=np.linspace(b[3],b[1],h); f=lambda v,a,c:np.clip(np.minimum(v-a,c-v)/6000,0,1)
    return (f(x,EXT[0],EXT[2])[None]*f(y,EXT[1],EXT[3])[:,None])
def rmap(out,colors,b,w,paper='#FFFFFF',strength=.55,only=None,sat=None,ss=2,lines=0,q=90,ghost='#D3D8D8',land=.30):
    """colors: list of hex/None per block. b: bounds. only: range name drawn in colour, others ghosted."""
    h=round(w*(b[3]-b[1])/(b[2]-b[0])); pc=hexrgb(paper)
    rel=base('relief.jpg',b,w,h); fd=edge_fade(b,w,h); rel=np.where(fd>0,rel,.52); 
    if sat: 
        img=base(sat,b,w,h)
    else:
        img=pc[None,None]*(1-land*np.clip(.62-rel,-.35,.6)*fd)[...,None]
    img=np.clip(img,0,1)
    W,H=w*ss,h*ss; tr=from_bounds(*b,W,H); bx=box(*b)
    sh=[(g,i+1) for i,g in enumerate(G) if colors[i] is not None and g.intersects(bx)]
    if sh:
        ids=rasterize(sh,(H,W),transform=tr,fill=0,dtype='int32')
        lut=np.zeros((len(G)+1,4)); gh=hexrgb(ghost)
        for g,i in sh:
            lut[i,:3]=hexrgb(colors[i-1]) if (only is None or P[i-1]['range']==only) else gh; lut[i,3]=1
        a=lut[ids]
        if lines:
            e=np.zeros((H,W),bool); e[:,1:]|=ids[:,1:]!=ids[:,:-1]; e[1:]|=ids[1:]!=ids[:-1]; e&=ids>0
            a[e,:3]=a[e,:3]*(1-lines)+lines
        a=a.reshape(h,ss,w,ss,4); al=a[...,3].mean((1,3)); c=(a[...,:3]*a[...,3:]).sum((1,3))/np.maximum(a[...,3].sum((1,3)),1e-6)[...,None]
        m=1+strength*(rel-.60); c=np.clip(c*m[...,None],0,1)
        img=img*(1-al[...,None])+c*al[...,None]
    Image.fromarray((np.clip(img,0,1)*255+.5).astype('uint8')).save(OUT/out,quality=q,subsampling=0); return w,h
def fit(b,asp,pad=.04):
    """expand bounds to aspect w/h"""
    w,h=(b[2]-b[0])*(1+2*pad),(b[3]-b[1])*(1+2*pad); cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    if w/h<asp: w=h*asp
    else: h=w/asp
    return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)
def path(geom,b,w,h,tol=0):
    if tol: geom=geom.simplify(tol)
    sx=w/(b[2]-b[0]); sy=h/(b[3]-b[1]); o=[]
    for g in (geom.geoms if hasattr(geom,'geoms') else [geom]):
        if g.geom_type!='Polygon' or not g.intersects(box(*b)): continue
        for r in [g.exterior,*g.interiors]:
            o.append('M'+'L'.join(f'{(x-b[0])*sx:.2f} {(b[3]-y)*sy:.2f}' for x,y in r.coords[:-1])+'Z')
    return ''.join(o)
pm=[int(p['phase_map']) for p in P]
def cphase(): return [(PHASE+[PROT,EXCL])[k-1] for k in pm]
def cneed(): return [(NEED+[PROT,EXCL])[int(p['need_map'])-1] for p in P]
def cfeas(): return [(FEAS+[PROT,EXCL])[int(p['feas_map'])-1] for p in P]
if __name__=='__main__':
    print('bounds',B,(B[2]-B[0])/1000,(B[3]-B[1])/1000,TI(B[0],B[1]),TI(B[2],B[3]))
    for r in RN: b=R[r].bounds; print(r,[round(x) for x in b],round((b[2]-b[0])/1000,1),round((b[3]-b[1])/1000,1),TI(*b[:2]),TI(*b[2:]))
    b=fit(B,210/297); rmap('t_phase.jpg',cphase(),b,1240)
    rmap('t_feas.jpg',cfeas(),b,1240); rmap('t_need.jpg',cneed(),b,1240)
    b2=fit(R['Raigadh'].bounds,1.1); rmap('t_rai.jpg',cphase(),b2,1240,only='Raigadh',lines=.35)
