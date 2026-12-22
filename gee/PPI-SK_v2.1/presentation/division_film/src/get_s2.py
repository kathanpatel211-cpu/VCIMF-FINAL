import rasterio,numpy as np,os,sys
from rasterio.windows import from_bounds as wb
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='1',GDAL_CACHEMAX='512')
B='/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/'
X0,Y0,X1,Y1=254000,2566000,358000,2730000; RES=20
W,H=(X1-X0)//RES,(Y1-Y0)//RES
sc={'green':('S2B','20251013'),'dry':('S2A','20250423')}
def rd(a):
    d,t,b=a; sat,date=sc[d]
    for suf in ('0','1'):
        sid=f'{sat}_{t}_{date}_{suf}_L2A'; u=f'{B}43/{t[2]}/{t[3:]}/{date[:4]}/{int(date[4:6])}/{sid}/{b}.tif'
        try:
            with rasterio.open(u) as s:
                l,bo,r,to=s.bounds; x0,x1,y0,y1=max(l,X0),min(r,X1),max(bo,Y0),min(to,Y1)
                if x0>=x1 or y0>=y1: return a,None,None
                w,h=int((x1-x0)/RES),int((y1-y0)/RES)
                z=s.read(1,window=wb(x0,y0,x1,y1,s.transform),out_shape=(h,w),resampling=rasterio.enums.Resampling.average)
                if (z==0).mean()>0.4: continue
                return a,(int((x0-X0)/RES),int((Y1-y1)/RES)),z
        except Exception as e: print(sid,b,str(e)[:80],flush=True)
    return a,None,None
d=sys.argv[1]; out=np.zeros((4,H,W),'uint16')
jobs=[(d,t,b) for b in ['B04','B03','B02','B08'] for t in ['43QBF','43QBG','43RBH','43QCF','43QCG','43RCH']]
with ThreadPoolExecutor(8) as ex:
    for (d,t,b),o,z in ex.map(rd,jobs):
        if z is None: print('none',t,b); continue
        k=['B04','B03','B02','B08'].index(b); s=out[k,o[1]:o[1]+z.shape[0],o[0]:o[0]+z.shape[1]]; m=(s==0); s[m]=z[m]; print(d,t,b,z.shape,flush=True)
np.save(f's2_{d}.npy',out); print('done',d,[np.percentile(o[o>0],[1,50,99]) for o in out],(out[0]==0).mean())
