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
nl,sh,ao=light(d,40,308,27,[1,2,3,4,6,8,11,15,20,26,34,44,56,70])
up=lambda a:zoom(a,2,order=1)
NL,SH,AO=up(nl),up(sh),up(ao)
def grade(f,sat,exp,tint):
    b=np.load(f).astype('float32')
    rgb=b[:3]/10000
    dark=np.array([0.012,0.022,0.016])[:,None,None]
    rgb=np.clip(rgb-dark,0,None)*exp
    lum=(rgb*np.array([.3,.55,.15])[:,None,None]).sum(0)
    rgb=np.clip(lum+(rgb-lum)*sat,0,None)*np.array(tint)[:,None,None]
    # local contrast
    lb=gaussian_filter(lum,3); rgb*=np.clip(1+0.55*(lum-lb)/(lb+.02),.6,1.6)
    return rgb
def bake(rgb,k=1.0):
    sun=np.array([1.32,1.14,.90])[:,None,None]*(NL*SH)[None]*1.9; sky=np.array([.36,.44,.60])[:,None,None]*AO[None]
    c=rgb*(sun+sky)*k
    c=c*(1+c/1.6)/(1+c)         # filmic shoulder
    return (np.clip(c,0,1)**(1/2.2)*255).astype('uint8')
def save(c,n,q=93): Image.fromarray(np.moveaxis(c,0,2)).save('web/'+n,quality=q,subsampling=0); print(n,c.shape)
g=grade('s2_green_m.npy',1.35,3.3,(1.0,1.0,.92)); dr=grade('s2_dry_m.npy',1.28,2.3,(1.02,1.0,.95))
G=bake(g); D=bake(dr)
cx=slice(40,5160)              # 5120 wide -> GL safe
cy=slice(4,8196)
save(G[:,cy,cx],'green.jpg'); save(D[:,cy,cx],'dry.jpg')
print('extent',X0+40*20,X0+5160*20,Y1-4*20,Y1-8196*20)
rel=np.clip(0.18+0.95*NL*SH*AO**.5,0,1); Image.fromarray((np.clip(rel,0,1)[cy,cx]*255).astype('uint8')).resize((2560,4096),3).save('web/relief.jpg',quality=92)
# DEM for mesh, 40 m grid cropped to the same extent: float16-ish png pair
dd=d[2:4098,20:2580]; print('dem crop',dd.shape,dd.min(),dd.max()); dd.astype('float32').tofile('web/dem40.f32')
for n in ('green','dry'): Image.open(f'web/{n}.jpg').resize((640,1024)).save(f'pv_{n}.png')
