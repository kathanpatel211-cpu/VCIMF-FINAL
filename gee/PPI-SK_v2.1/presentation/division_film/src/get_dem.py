import math,io,urllib.request,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
from scipy.ndimage import map_coordinates
def mos(z,lo0,la0,lo1,la1):
    n=2**z; X=lambda l:(l+180)/360*n; Y=lambda a:(1-math.asinh(math.tan(math.radians(a)))/math.pi)/2*n
    x0,x1,y0,y1=int(X(lo0)),int(X(lo1)),int(Y(la1)),int(Y(la0)); A=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),'float32')
    def g(t):
        x,y=t
        for k in range(4):
            try:
                a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=30).read())).convert('RGB')).astype('float32'); return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
            except Exception as e: pass
        print('fail',t); return t,np.zeros((256,256))
    with ThreadPoolExecutor(24) as ex:
        for (x,y),a in ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): A[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    return A,z,x0,y0
def res(A,z,x0,y0,E,N):
    lo,la=Transformer.from_crs(32643,4326,always_xy=True).transform(E,N); n=2**z
    px=((lo+180)/360*n-x0)*256-.5; py=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0)*256-.5
    return map_coordinates(A,[py,px],order=1,mode='nearest').astype('float32')
M=mos(12,72.5,23.15,73.7,24.72)
X0,Y0,X1,Y1=254000,2566000,358000,2730000
E,N=np.meshgrid(np.arange(X0+20,X1,40),np.arange(Y1-20,Y0,-40)); d=res(*M,E,N); np.save('dem40.npy',d); print(d.shape,d.min(),d.max())
M=mos(8,69,20,77.5,28); C=(306000,2648000); R=360000
E,N=np.meshgrid(np.arange(C[0]-R,C[0]+R,400),np.arange(C[1]+R,C[1]-R,-400)); d=res(*M,E,N); np.save('dem_reg.npy',d); print(d.shape,d.max())
