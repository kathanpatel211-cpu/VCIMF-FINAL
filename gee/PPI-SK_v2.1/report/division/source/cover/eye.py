# The cover: an iris of 10,015 trees, one for each forest block. Units: mm on the page.
import json,sys,math,numpy as np,numba as nb
from numba import njit,prange
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
SC=float(sys.argv[1]) if len(sys.argv)>1 else 5; SPP=int(sys.argv[2]) if len(sys.argv)>2 else 4; OUT=sys.argv[3] if len(sys.argv)>3 else 'cov/t.png'
DARK='dark' in sys.argv
B=json.load(open('w3/blocks.json'));c={k:i for i,k in enumerate(B['cols'])};R_=np.array([[float(x) for x in r] for r in B['rows']])
print(len(R_))
PW,PH=210.,297.; CX,CY=105.,185.; R0,R1=31.5,101.5
rg=np.random.default_rng(7)
N=len(R_)
ph=R_[:,c['ph']].astype(int);rng=R_[:,c['r']].astype(int);rps=.6*R_[:,c['rni']]+.4*R_[:,c['rfi']];net=R_[:,c['net']]
print('phases',np.bincount(ph),'ranges',np.bincount(rng))
# positions: sunflower spiral with equal area for each block
i=np.arange(N)+.5;r=np.sqrt(R0**2+(R1**2-R0**2)*i/N);th=(i*math.pi*(3-math.sqrt(5)))%(2*math.pi)
sp=math.sqrt(math.pi*(R1**2-R0**2)/N);print('spacing',sp)
# ring noise, periodic in angle, drawn out along the radius: the fibres of an iris
def pn(t,f,s):
    g=np.random.default_rng(s).normal(size=f);x=t/(2*math.pi)*f;k=np.floor(x).astype(int);u=x-k;u=u*u*(3-2*u);return g[k%f]*(1-u)+g[(k+1)%f]*u
key=r+5.2*pn(th,17,1)+3.6*pn(th,46,2)+2.6*pn(th,120,3)+rg.normal(size=N)*2.1
# each range owns an arc whose width follows its number of blocks
order=[0,1,6,4,5,3,2];cnt=np.bincount(rng,minlength=7)
own=np.empty(N,int);start=-math.pi/2-math.pi*1682/N
thj=(th+.035*pn((r-R0)/(R1-R0)*2*math.pi*.98,9,5)-start)%(2*math.pi);o=np.argsort(thj);k=0;arcs=[]
for g in order: own[o[k:k+cnt[g]]]=g;arcs.append((g,thj[o[k]]+start,thj[o[k+cnt[g]-1]]+start));k+=cnt[g]

rank=np.array([0,0,1,2,3,4,6,5])  # stones (excluded) before the dense forest, which forms the dark outer ring
blk=np.empty(N,int)
json.dump([(int(a),float(b),float(e)) for a,b,e in arcs],open('cov/arcs.json','w'))
if 'arcs' in sys.argv: sys.exit()
for g in order:
    q=np.where(own==g)[0];q=q[np.argsort(key[q])];b=np.where(rng==g)[0];b=b[np.lexsort((-rps[b],rank[ph[b]]))];blk[q]=b
assert len(set(blk))==N
P_=ph[blk];nt=np.where(np.isin(ph,[6,7]),7.9,net)[blk]
x=r*np.cos(th);y=r*np.sin(th)
cr=sp*(.31+.27*np.sqrt(np.clip(nt,1.5,10)/10))*np.exp(rg.normal(size=N)*.13)
x+=rg.normal(size=N)*.30;y+=rg.normal(size=N)*.30
PAL=np.array([[0,0,0],[158,10,28],[205,62,18],[222,128,20],[222,176,52],[176,174,104],[18,72,45],[84,84,82]],float)/255
lin=lambda c:c**2.2
W=R1+9.;S=max(SC,8.);n=int(2*W*S)
g1=(np.arange(n)+.5)/S-W
def base(r_):
    z=np.interp(r_,[0,R0-.8,R0,R0+5,R0+15,R0+40,R1-6,R1+.2,R1+1.0,500],[-26,-26,2.5,4.6,6.6,4.6,2.4,1.2,-30,-30]);return z
@njit(parallel=True,cache=True)
def ground(n,S,W,rr,zz,fib,nf,fo):
    H=np.empty((n,n),np.float32)
    for j in prange(n):
        for i in range(n):
            X=(i+.5)/S-W;Y=(j+.5)/S-W;r=math.sqrt(X*X+Y*Y);a=math.atan2(Y,X)/(2*math.pi)*nf%nf
            k=int(r/.05);k=min(k,len(zz)-2);z=zz[k]+(zz[k+1]-zz[k])*(r/.05-k)
            m=int(a);f=a-m;q=int(min(max((r-30)/8.,0),10));z+=fib[q,m%nf]*(1-f)+fib[q,(m+1)%nf]*f+fo[min(int(a/nf*3600),3599)]*min(max((r-31.)/14.,0),1)*min(max((102.5-r)/30.,.15),1) if z>-5 else 0
            H[j,i]=z
    return H
rr=np.arange(0,200,.05);fib=gaussian_filter(np.random.default_rng(4).normal(size=(11,900)),(1.2,.8),mode='wrap')*.9
tt=(np.arange(3600)+.5)/3600*2*math.pi
_f=lambda t:2.1*pn(t,17,1)+1.5*pn(t,46,2)+.9*pn(t,120,3)
fo=_f(tt)
def fold(t,r_): return _f(t%(2*math.pi))*np.clip((r_-31)/14,0,1)*np.clip((R1+1-r_)/30,.15,1)
H=ground(n,S,W,rr,base(rr),fib,900,fo)
own_=np.full((n,n),-1,np.int32);bri=np.ones((n,n),np.float32)
zb=base(r)+fold(th,r)
@njit(cache=True)
def plant(H,own_,bri,n,S,W,x,y,zb,cr,P,seed):
    np.random.seed(seed)
    for t in range(len(x)):
        st=P[t]==7;c=cr[t];nb_=5 if st else 34
        cz=zb[t]+(.05*c if st else c*(1.05+.5*np.random.random()));tilt=np.random.random()*6.283
        for b in range(nb_):
            if st:
                a=np.random.random()*6.283;d=c*.6*math.sqrt(np.random.random());bx=x[t]+d*math.cos(a);by=y[t]+d*math.sin(a);bz=cz;br=c*(.3+.35*np.random.random());sq=.75
            else:
                u=(b+.5)/nb_;el=math.acos(1-u*1.05);a=b*2.39996+tilt+np.random.random()*.5;d=.70*c*(.9+.2*np.random.random());bx=x[t]+d*math.sin(el)*math.cos(a);by=y[t]+d*math.sin(el)*math.sin(a);bz=cz+d*math.cos(el)*.95;br=c*(.30+.14*np.random.random());sq=1.
            v=.80+.42*np.random.random();i0=max(int((bx-br+W)*S),0);i1=min(int((bx+br+W)*S)+1,n-1);j0=max(int((by-br+W)*S),0);j1=min(int((by+br+W)*S)+1,n-1)
            for j in range(j0,j1+1):
                for i in range(i0,i1+1):
                    dx=(i+.5)/S-W-bx;dy=(j+.5)/S-W-by;q=br*br-dx*dx-dy*dy
                    if q>0:
                        z=bz+sq*math.sqrt(q)
                        if z>H[j,i]: H[j,i]=z;own_[j,i]=t;bri[j,i]=v
plant(H,own_,bri,n,S,W,x,y,zb,cr,P_,3)
lf=np.random.default_rng(5).normal(size=(n,n)).astype('f4');lf=gaussian_filter(lf,max(.7,S*.045));lf/=lf.std()
H=np.where(own_>=0,H+lf*.085,H+lf*.02).astype('f4')
tv=rg.normal(size=N)
A=lin(PAL)[P_]*np.exp(tv*.16)[:,None]
hue=rg.normal(size=N);A[:,1]*=np.exp(hue*.20);A[:,0]*=np.exp(-np.maximum(hue,0)*.05)
A=np.clip(A,0,.95).astype('f4')
zoff=-6.
# the pupil: the division itself, every block at its true place
xx=R_[:,0];yy=R_[:,1];pn_=int(2*R0*S);PU=np.zeros((pn_,pn_,3),'f4');ql,qh=np.percentile(yy,[.6,100]);mxs=(2*R0*.80)/(qh-ql);cxm=(xx.max()+xx.min())/2;cym=(ql+qh)/2
GL=lin(np.array([[0,0,0],[255,38,52],[255,104,48],[255,176,60],[255,216,96],[240,226,170],[38,190,120],[92,104,110]],float)/255)
half=316.23*mxs*S/2
for a_,b_,p_ in zip(xx,yy,ph):
    u=(a_-cxm)*mxs*S+pn_/2;v_=-(b_-cym)*mxs*S+pn_/2;PU[int(round(v_-half)):max(int(round(v_+half)),int(round(v_-half))+1),int(round(u-half)):max(int(round(u+half)),int(round(u-half))+1)]=GL[p_]*(.35 if p_==7 else 1)
PU=PU*.95+sum(k*np.stack([gaussian_filter(PU[...,q],s_*S) for q in range(3)],-1) for k,s_ in((.7,.35),(.5,1.2),(.45,4)))
PU+=lin(np.array([10,20,24.])/255)
gy_,gx_=np.mgrid[0:pn_,0:pn_];gx_=(gx_+.5)/pn_*2-1;gy_=(gy_+.5)/pn_*2-1;rq=np.hypot(gx_,gy_);aq=np.cos(np.arctan2(gy_,gx_)-math.radians(-128))
cres=np.exp(-((rq-.86)/.055)**2)*np.clip((aq-.80)/.2,0,1)**2.2
PU+=(cres[...,None]*np.array([.10,.135,.15])).astype('f4')
el=math.radians(31);az=math.radians(-128)
sun=(math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))
@njit(cache=True,inline='always')
def samp(H,n,S,W,X,Y):
    i=int((X+W)*S);j=int((Y+W)*S)
    if i<0 or j<0 or i>=n or j>=n: return -30.
    return H[j,i]
@njit(cache=True,inline='always')
def bil(H,n,S,W,X,Y):
    u=(X+W)*S-.5;v=(Y+W)*S-.5;i=int(math.floor(u));j=int(math.floor(v))
    if i<0 or j<0 or i>=n-1 or j>=n-1: return -30.
    f=u-i;g=v-j;return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
@njit(cache=True)
def vis(H,n,S,W,X,Y,Z,dx,dy,dz,mx,st):
    t=st*(.6+.6*np.random.random())
    while t<mx:
        z=Z+dz*t
        if z>20.: return 1.
        if samp(H,n,S,W,X+dx*t,Y+dy*t)>z: return 0.
        t+=st*(1+t*.10)
    return 1.
@njit(parallel=True,cache=True)
def render(H,own_,bri,A,PU,pn_,n,S,W,PWp,PHp,SC,CX,CY,sun,SPP,R0,R1,bg,D,P):
    O=np.zeros((PHp,PWp,4),np.float32)
    for jj in prange(PHp):
        np.random.seed(jj*7919+1)
        for ii in range(PWp):
            a0=a1=a2=a3=0.
            for s in range(SPP):
                px=(ii+np.random.random())/SC-CX;py=(jj+np.random.random())/SC-CY;zr=5.
                r=math.sqrt(px*px+py*py)
                if r>R1+7: 
                    f=9;
                kx=px/(D-zr);ky=py/(D-zr);z=20.;hit=False
                X=Y=0.
                if r<R1+7:
                    while z>-6.:
                        X=kx*(D-z);Y=ky*(D-z);h=samp(H,n,S,W,X,Y)
                        if h>=z: hit=True;break
                        z-=.07 if z-h<1. else .2
                if hit:
                    lo=z;hi=z+.2
                    for _ in range(6):
                        m=(lo+hi)/2;X=kx*(D-m);Y=ky*(D-m)
                        if bil(H,n,S,W,X,Y)>=m: lo=m
                        else: hi=m
                    z=lo;X=kx*(D-z);Y=ky*(D-z);e=1./S
                    gx=(bil(H,n,S,W,X+e,Y)-bil(H,n,S,W,X-e,Y))/(2*e);gy=(bil(H,n,S,W,X,Y+e)-bil(H,n,S,W,X,Y-e))/(2*e)
                    gm=math.sqrt(gx*gx+gy*gy);
                    if gm>2.2: gx*=2.2/gm;gy*=2.2/gm
                    l=1/math.sqrt(1+gx*gx+gy*gy);nx=-gx*l;ny=-gy*l;nz=l
                    i=min(max(int((X+W)*S),0),n-1);j=min(max(int((Y+W)*S),0),n-1);o=own_[j,i];b=bri[j,i]
                    rr_=math.sqrt(X*X+Y*Y)
                    if o>=0: c0=A[o,0]*b;c1=A[o,1]*b;c2=A[o,2]*b
                    else: c0,c1,c2=.055,.030,.018
                    if rr_<R0+.4 and o<0: c0*=.3;c1*=.3;c2*=.3
                    jx=sun[0]+(np.random.random()-.5)*.09;jy=sun[1]+(np.random.random()-.5)*.09
                    ndl=nx*sun[0]+ny*sun[1]+nz*sun[2];wr=max((ndl+.18)/1.18,0.)
                    v=vis(H,n,S,W,X,Y,z+.05,jx,jy,sun[2],24.,.09) if wr>0 else 0.
                    ao=0.
                    for q in range(3):
                        u1=np.random.random();ph=6.2832*np.random.random();sr=math.sqrt(u1);dz=math.sqrt(1-u1)*.96+.04
                        ao+=vis(H,n,S,W,X,Y,z+.05,sr*math.cos(ph),sr*math.sin(ph),dz,7.,.14)
                    ao/=3
                    L0=3.6*wr*v;edge=1-.62*min(max((rr_-81)/21.,0),1)**1.6-.35*min(max((40-rr_)/8.,0),1);sh=1.10-.0021*(X*.62+Y*.79);L0*=edge*sh;ao=ao**1.25*edge;k0=L0*1.0+ao*.50+.02;k1=L0*.90+ao*.60+.02;k2=L0*.74+ao*.80+.02
                    # light through the leaves
                    k0+=.10*v;k1+=.07*v
                    a0+=c0*k0;a1+=c1*k1;a2+=c2*k2;a3+=1
                else:
                    X=kx*(D+16);Y=ky*(D+16);u=int((X/R0*.97+1)*pn_/2);w=int((Y/R0*.97+1)*pn_/2)
                    if r<R0+3:
                        if 0<=u<pn_ and 0<=w<pn_: a0+=PU[w,u,0];a1+=PU[w,u,1];a2+=PU[w,u,2]
                        a3+=1
                    else:
                        # the page, with the shadow of the disc
                        a0+=bg[0];a1+=bg[1];a2+=bg[2]
            O[jj,ii,0]=a0/SPP;O[jj,ii,1]=a1/SPP;O[jj,ii,2]=a2/SPP;O[jj,ii,3]=a3/SPP
    return O
bg=lin(np.array([9,18,17.] if DARK else [240,238,232.])/255)
import time;t=time.time()
O=render(H,own_,bri,A,PU,pn_,n,S,W,int(PW*SC),int(PH*SC),SC,CX,CY,sun,SPP,R0,R1,bg,340.,P_)
print('render',round(time.time()-t));np.save(OUT+'.npy',O.astype('f2'))
C=O[...,:3];al=O[...,3:]
if not DARK:
    m=np.pad(al[...,0],((0,0),(0,0)));s1=gaussian_filter(np.roll(m,(int(5*SC),int(4*SC)),(0,1)),6*SC);s2=gaussian_filter(np.roll(m,(int(1*SC),int(.8*SC)),(0,1)),1.2*SC)
    C=C*(1-(1-al)*np.clip(.62*s1+.35*s2,0,.8)[...,None])
C=C+.10*np.stack([gaussian_filter(np.maximum(C[...,q]-.8,0)*al[...,0],2*SC) for q in range(3)],-1)
def tm(x): x=np.maximum(x,0);return x*(1+x/6.5)/(1+x*.62)*1.22
G=tm(C*.80);Y_=(G*np.array([.3,.59,.11])).sum(-1,keepdims=True);G=Y_+(G-Y_)*.90;C=np.where(al>.999,G,C)
C=np.clip(C,0,1)**(1/2.2)
C=np.clip(C+np.random.default_rng(1).normal(size=C.shape[:2])[...,None]*.004,0,1)
Image.fromarray((C*255+.5).astype('u1')).save(OUT,quality=92)
