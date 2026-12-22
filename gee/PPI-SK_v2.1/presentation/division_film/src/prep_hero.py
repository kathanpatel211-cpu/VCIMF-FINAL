# 10 m imagery around the hero block (native Sentinel-2 resolution), graded like the main drape
import rasterio,numpy as np,os
from rasterio.windows import from_bounds as wb
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter,map_coordinates
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
src=open('prep_img.py').read(); EX=2.6
B='/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/R/BH/'
c=(305952,2671967); R=3800
# window straddles 43RBH/43QBG (y 2690k) -> 43QBG covers it fully
B=B.replace('/R/BH/','/Q/BG/')
dem=np.fromfile('web/dem40.f32','float32').reshape(4096,2560)
g=np.arange(-R+5,R,10); E,N=np.meshgrid(c[0]+g,c[1]-g); d=map_coordinates(gaussian_filter(dem,.8),[(2729920-N)/40-.5,(E-254800)/40-.5],order=3)
def light(d,cell):
    z=d*EX; gy,gx=np.gradient(z,cell); a,e=np.radians(308),np.radians(27); return np.clip((-gx*np.sin(a)*np.cos(e)+gy*np.cos(a)*np.cos(e)+np.sin(e))/np.sqrt(gx**2+gy**2+1),0,1)
nl=light(d,10)
for n,p,sat,ex in(('green','2025/10/S2B_43QBG_20251013_1_L2A',1.35,3.3),('dry','2025/4/S2A_43QBG_20250423_0_L2A',1.28,2.3)):
    a=[]
    for b in('B04','B03','B02'):
        with rasterio.open(B+p+f'/{b}.tif') as s: a.append(s.read(1,window=wb(c[0]-R,c[1]-R,c[0]+R,c[1]+R,s.transform)))
    rgb=np.stack(a).astype('float32')[:,:760,:760]/10000; rgb=np.clip(rgb-np.array([.012,.022,.016])[:,None,None],0,None)*ex; lum=(rgb*np.array([.3,.55,.15])[:,None,None]).sum(0); rgb=np.clip(lum+(rgb-lum)*sat,0,None)
    if n=='green': rgb[2]*=.92
    else: rgb*=np.array([1.02,1,.95])[:,None,None]
    lb=gaussian_filter(lum,3); rgb*=np.clip(1+.55*(lum-lb)/(lb+.02),.6,1.6)
    q=rgb*(np.array([1.32,1.14,.90])[:,None,None]*nl*1.9+np.array([.36,.44,.60])[:,None,None]*.95); q=q*(1+q/1.6)/(1+q)
    Image.fromarray(np.moveaxis((np.clip(q,0,1)**(1/2.2)*255).astype('uint8'),0,2)).resize((2048,2048),3).save(f'web/hero_{n}.jpg',quality=95)
print('ok')
