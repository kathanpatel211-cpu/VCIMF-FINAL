import numpy as np
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter,shift
Image.MAX_IMAGE_PIXELS=None
X0,Y0,X1,Y1=254000,2566000,358000,2730000
EX=2.6
d=np.load('dem40.npy'); d=gaussian_filter(d,0.7)
def light(d,cell,az,el,steps):
    z=d*EX; gy,gx=np.gradient(z,cell); n=np.sqrt(gx**2+gy**2+1)
    a,e=np.radians(az),np.radians(el); L=(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e))
    nl=np.clip((-gx*L[0]+gy*L[1]+L[2])/n,0,1)
    # soft cast shadow by marching toward the sun
    sh=np.zeros_like(z); 
    for k in steps:
        dx,dy=np.sin(a)*k,-np.cos(a)*k
        s=np.roll(z,(-int(round(dy)),-int(round(dx))),(0,1))
        sh=np.maximum(sh,(s-z)/(k*cell)-np.tan(e))
    sh=np.clip(1-sh/0.10,0,1)
    ao=np.clip(1-np.maximum(0,gaussian_filter(z,14)-z)/520-np.maximum(0,gaussian_filter(z,4)-z)/300,0.35,1)
    return nl,gaussian_filter(sh,0.8),ao
# regional
r=np.load('reg.npy').astype('float32')/255; m=r.max(0)==0
for i in range(3): r[i][m]=np.median(r[i][~m])
dg=np.load('dem_reg.npy'); 
def L2(d,cell):
    global EX; z=d*3.2; gy,gx=np.gradient(z,cell); n=np.sqrt(gx**2+gy**2+1); a,e=np.radians(308),np.radians(32)
    return np.clip((-gx*np.sin(a)*np.cos(e)+gy*np.cos(a)*np.cos(e)+np.sin(e))/n/np.sin(e),.3,1.8)
sd=zoom(L2(dg,400),2,order=1); r=r**1.5; lum=r.mean(0); r=np.clip(lum+(r-lum)*1.3,0,1)*sd[None]*1.55; r=r/(1+r*.35); r=np.clip(r,0,1)**(1/1.75)
Image.fromarray((np.moveaxis(r,0,2)*255).astype('uint8')).save('web/region.jpg',quality=92)

Image.open('web/region.jpg').resize((1024,1024)).save('pv_reg.png')
