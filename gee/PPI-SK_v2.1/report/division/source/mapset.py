import sys,json,numpy as np,warnings; warnings.filterwarnings('ignore')
import maps as M; from maps import *
sys.path.insert(0,'/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/tools'); import frpim_layer_atlas as A
f=lambda p,k:float(p.get(k) or 0)
PG=(257500,2595300,257500+118700*210/297,2714000)          # full page
TH=(276600,2595300,276600+118700*42/80,2714000)            # tall thumbnail 42x80
TB=(275200,2595300,275200+118700*56/104,2714000)           # 56x104
MINI=(293000,2575700,295400,2577300)
RXC={'BLANK_AREA_PLANTATION':'#E39A2D','SMC_DROUGHT_HARDY':'#1F6FA8','ANR_GAP_PLANTING':'#9CBF4B','SOIL_STABILISATION_FIRST':'#7A3B2E','FIRE_PROTECTION_FIRST':'#D7263D','HYDRO_COMPATIBLE_PLANTING':'#19B5AE','INVASIVE_CLEAR_THEN_PLANT':'#8E5BB5','ROCKY_MICROSITE':'#333333','PROTECT_DENSE':PROT,'NOT_PLANTABLE':EXCL}
SPC=lambda s:'#1F6FA8' if s.startswith('Drought') else '#E39A2D' if s.startswith('Medium') else '#7A3B2E' if s.startswith('Native gr') else '#8E5BB5' if s.startswith('Moist') else '#19B5AE' if s.startswith('Rip') else '#D9DCDC'
RAMP={'A':['#EEF4DC','#CBE0A6','#93C073','#4E9450','#17603A'],'B':['#FBE9DA','#F4C09A','#E48A58','#C04E32','#7C1F1F'],'C':['#E4EFF3','#B4D3E0','#74ABC9','#3A7CA8','#134B74'],'D':['#F1EFEA','#D3CEC3','#A79F92','#746C63','#3E3934'],'E':['#F8EFD9','#EAD09A','#D0A65A','#A07330','#5F4117'],'F':['#F2E8F2','#D9BCDD','#B787C0','#8A5199','#54246A'],'G':['#E8EBF3','#BFC9E0','#8C9CC6','#5768A3','#2B3A75']}
def cont(vals,ramp,brk=None,mask=None):
    v=np.array(vals,float); ok=np.isfinite(v)&(np.ones(len(v),bool) if mask is None else mask)
    b=np.quantile(v[ok],[.2,.4,.6,.8]) if brk is None else np.array(brk,float)
    k=np.searchsorted(b,v,side='right'); return [ramp[int(i)] if o else '#E2E5E5' for i,o in zip(k,ok)],b
rk=np.array([int(p['excluded'])==0 for p in P])
def g_div():
    for n,c in (('need',cneed()),('feas',cfeas()),('phase',cphase())):
        rmap(f'D_{n}.jpg',c,PG,1819,ss=3,q=88); rmap(f'D_{n}_in.jpg',c,MINI,300,ss=3)
def g_sat():
    no=[None]*len(P); rmap('D_sat.jpg',no,PG,1819,sat='green.jpg',ss=1,q=86); rmap('D_sat_in.jpg',no,MINI,200,sat='green.jpg',ss=1)
    rmap('T_phase.jpg',cphase(),TB,560,ss=3); rmap('T_need.jpg',cneed(),TB,560,ss=3); rmap('T_feas.jpg',cfeas(),TB,560,ss=3)
    rmap('T_rx.jpg',[RXC[p['intervention']] for p in P],TB,560,ss=3); rmap('T_sp.jpg',[SPC(p['species_group']) for p in P],TB,560,ss=3)
    rmap('T_smc.jpg',['#1F6FA8' if p['smc_required']=='yes' else '#DDE1E1' for p in P],TB,560,ss=3)
    st=['#D9DCDC' if not o or int(p['phase_map'])>2 else '#134B74' if f(p,'stability_p12')>.8 else '#E39A2D' if f(p,'stability_p12')>=.5 else '#D7263D' for p,o in zip(P,rk)]
    rmap('T_stab.jpg',st,(268000,2595300,268000+118700*84/130,2714000),900,ss=3)
BR={}
def g_rng(names):
    from shapely.geometry import box as bx
    for r in names:
        Rr=R[r].intersection(bx(0,2590000,9e6,9e6))
        b=fit(Rr.bounds,178/145,.04); s=r.replace(' ','')
        rmap(f'R_{s}_phase.jpg',cphase(),b,1400,only=r,lines=.30,ss=2,q=87)
        b=fit(Rr.bounds,87/68,.04)
        rmap(f'R_{s}_need.jpg',cneed(),b,720,only=r,ss=2); rmap(f'R_{s}_feas.jpg',cfeas(),b,720,only=r,ss=2)
LY=['A1','A2','A4','A5','A6','B1','B2','B3','B4','B5','C1','C2','C3','C4','C5','D1','D2','D3','D4','E1','E2','E3','F1','F2','F3']
def sv(l,p):
    try: return l['value'](p)
    except TypeError: return None
def g_lay(part):
    L=[l for l in A.LAYERS if l['kind']=='cont']; info={}
    for i,l in enumerate(L):
        if i%3!=part: continue
        try:
            v=[None if False else sv(l,p) for p in P]; v=[float(x) if x is not None else np.nan for x in v]
            br=l.get('breaks'); br=None if not isinstance(br,(list,tuple)) else br
            c,b=cont(v,RAMP[l['code'][0]],br); rmap(f"L_{l['code']}.jpg",c,TH,440,ss=3,q=88)
            info[l['code']]=dict(key=l['key'],title=l['title'],sub=l.get('sub',''),unit=l.get('unit',''),b=[float(x) for x in b],fmt=l.get('fmt','{:.2f}'),mn=float(np.nanmin(v)),mx=float(np.nanmax(v)),src=l.get('source') or l.get('src') or '')
        except Exception as e: print(l['code'],l['key'],repr(e)[:150])
    json.dump(info,open(OUT/f'lay{part}.json','w'))
def g_ind(part):
    keys=['N%d'%i for i in range(1,9)]+['F%d'%i for i in range(1,15)]
    for i,k in enumerate(keys):
        if i%2!=part: continue
        ramp=NEED if k[0]=='N' else FEAS
        c,_=cont([f(p,k) for p in P],ramp,[.2,.4,.6,.8]); rmap(f'I_{k}.jpg',c,TH,300,ss=3,q=88)
def g_site():
    import facts_geo as FG
    b=FG.bounds; rmap('S_sites.jpg',cphase(),b,1400,lines=.35,ss=2); 
if __name__=='__main__':
    a=sys.argv[1]; {'div':g_div,'sat':g_sat,'r1':lambda:g_rng(RN[:3]),'r2':lambda:g_rng(RN[3:]),'l0':lambda:g_lay(0),'l1':lambda:g_lay(1),'l2':lambda:g_lay(2),'i0':lambda:g_ind(0),'i1':lambda:g_ind(1),'site':g_site}[a](); print(a,'done')
