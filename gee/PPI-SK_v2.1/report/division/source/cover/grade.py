# regrade the saved linear render without rendering again
import re,numpy as np
s=open('cov/eye.py').read();SC=14.;OUT='cov/cover.png'
from scipy.ndimage import gaussian_filter
from PIL import Image
O=np.load(OUT+'.npy').astype('f4');C=O[...,:3];al=O[...,3:]
C=C+.10*np.stack([gaussian_filter(np.maximum(C[...,q]-.8,0)*al[...,0],2*SC) for q in range(3)],-1)
def tm(x): x=np.maximum(x,0);return x*(1+x/6.5)/(1+x*.62)*1.22
G=tm(C*.90);Y=(G*np.array([.3,.59,.11],'f4')).sum(-1,keepdims=True);G=Y+(G-Y)*.98;C=np.where(al>.999,G,C)
H,W=C.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype('f4');rr=np.hypot(xx/SC-105,yy/SC-185)
C=C+(np.exp(-np.clip(rr-103,0,None)/26)*.010)[...,None]*np.array([.5,1,.75],'f4')*(1-al)
C=np.clip(C,0,1)**(1/2.2);C=np.clip(C+np.random.default_rng(1).normal(size=C.shape[:2]).astype('f4')[...,None]*.004,0,1)
im=Image.fromarray((C*255+.5).astype('u1'));im.resize((2520,3564),3).save('out/img/cover.jpg',quality=88,subsampling=0)
