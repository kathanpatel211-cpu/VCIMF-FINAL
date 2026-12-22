import json,urllib.request,re,os,numpy as np,rasterio
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_bounds
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='1')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; C=(306000,2648000); R=360000; N=3600
tiles=[]
for z,cols in ((42,'STUVWXYZ'),(43,'ABCDEF')):
    pass
# list MGRS squares present under zone 42/43 bands Q,R
def pre(p):
    x=urllib.request.urlopen(f'{B}?list-type=2&prefix={p}&delimiter=/',timeout=30).read().decode(); return re.findall(r'<Prefix>([^<]+/)</Prefix>',x)
al=[p for z in(42,43) for b in 'QR' for p in pre(f'sentinel-s2-l2a-cogs/{z}/{b}/') if p.count('/')==4]
def cand(p):
    best=None
    for m in (11,10):
        try: x=pre(f'{p}2025/{m}/')
        except Exception: continue
        for q in x:
            s=q.split('/')[-2]
            if s=='%d'%m: continue
            try: j=json.load(urllib.request.urlopen(f'{B}{q}{s}.json',timeout=30))
            except Exception: continue
            bb=j['bbox']
            if bb[2]<69.2 or bb[0]>77 or bb[3]<20.2 or bb[1]>27.4: return None
            pr=j['properties']; sc=pr['eo:cloud_cover']+3*(pr.get('s2:nodata_pixel_percentage') or 0)
            if best is None or sc<best[0]: best=(sc,q,s)
            if sc<0.05: return best
    return best
with ThreadPoolExecutor(32) as ex: S=[c for c in ex.map(cand,al) if c]
print(len(S),'tiles',max(s[0] for s in S),flush=True)
T=from_bounds(C[0]-R,C[1]-R,C[0]+R,C[1]+R,N,N); out=np.zeros((3,N,N),'uint8')
def rd(c):
    try:
        with rasterio.open(f'/vsicurl/{B}{c[1]}TCI.tif',overview_level=3) as s:
            a=s.read(); tr=s.transform; crs=s.crs
        from rasterio.warp import reproject
        o=np.zeros((3,N,N),'uint8'); reproject(a,o,src_transform=tr,src_crs=crs,dst_transform=T,dst_crs='EPSG:32643',src_nodata=0,dst_nodata=0,resampling=rasterio.enums.Resampling.bilinear); return o
    except Exception as e: print(c[2],str(e)[:90]); return None
S=[c for c in S if c[0]<4 or c[0]<60 and c[0]>=0]; S.sort()
import pickle; pickle.dump(S,open('S.pkl','wb'))

from PIL import Image
from pyproj import Transformer
from scipy.ndimage import gaussian_filter,map_coordinates
bm=np.asarray(Image.open('npm/three-globe-2.45.7/package/example/img/earth-blue-marble.jpg').convert('RGB')).astype('float32')
g=np.linspace(-R,R,N//4); E,Nn=np.meshgrid(C[0]+g,C[1]-g); lo,la=Transformer.from_crs(32643,4326,always_xy=True).transform(E,Nn)
py,px=(90-la)/180*bm.shape[0]-.5,(lo+180)/360*bm.shape[1]-.5
b=np.stack([map_coordinates(bm[...,k],[py,px],order=1) for k in range(3)]); b=np.stack([np.kron(gaussian_filter(x,6),np.ones((4,4))) for x in b])
acc=np.zeros((3,N,N),'float32'); wt=np.zeros((N,N),'float32')
from scipy.ndimage import distance_transform_edt as edt
with ThreadPoolExecutor(4) as ex:
    for c,o in zip(S,ex.map(rd,S)):
        if o is None: continue
        m=o.max(0)>0
        if m.sum()<2000: continue
        ys,xs=np.where(m); sl=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1)); mm=m[sl]; t=o[(slice(None),)+sl].astype('float32'); q=b[(slice(None),)+sl]
        med=np.median(t[:,mm],axis=1); tgt=q[:,mm].mean(1); f=np.clip((tgt/ med)**.75,.4,2.2); lum=(f.mean()); f=lum*.4+f*.6
        w=np.clip(edt(np.pad(mm,1))[1:-1,1:-1]/45,0,1)**2+1e-4; w=w*mm*np.exp(-c[0]/6)
        acc[(slice(None),)+sl]+=t*f[:,None,None]*w; wt[sl]+=w
out=np.where(wt>1e-7,acc/np.maximum(wt,1e-7),0); gap=wt<=1e-7
low=np.stack([gaussian_filter(np.where(gap,b[k],out[k]),25) for k in range(3)])
for k in range(3): out[k][gap]=(b[k]*.5+low[k]*.5)[gap]
np.save('reg.npy',np.clip(out,1,255).astype('uint8')); print('done',gap.mean())
