import maps as M,json,numpy as np
from collections import Counter,defaultdict
from shapely.geometry import shape
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
G,P=M.G,M.P; f=lambda p,k:float(p.get(k) or 0)
mc={**json.load(open('mc1.json')),**json.load(open('mc2.json'))}
d=[abs(mc[p['block_id']][1]-f(p,'stability_p12')) for p in P if p['block_id'] in mc and int(p['excluded'])==0]; print('mc check',len(d),max(d))
for sd in (1,2,0):
    c=defaultdict(lambda:[0,0.])
    for p in P:
        if int(p['excluded'])==0 and (sd==0 or p['subdivision'][-1]==str(sd)): x=c[(p['need_class'],p['feasibility_class'])]; x[0]+=1; x[1]+=f(p,'net_plantable_ha')
    print(sd,[[ (c[(n,k)][0],round(c[(n,k)][1])) for k in range(1,6)] for n in range(5,0,-1)])
def geo(x):
    if isinstance(x,str): x=json.loads(x)
    if x.get('type')=='FeatureCollection': return unary_union([transform(M.T,shape(q['geometry'])).buffer(0) for q in x['features']])
    if x.get('type')=='Feature': x=x['geometry']
    return transform(M.T,shape(x)).buffer(0)
tree=STRtree(G)
def over(g):
    o=Counter()
    for i in tree.query(g): 
        a=G[i].intersection(g).area/1e4
        if a>0: o[int(P[i]['phase_map'])]+=a; o['rx_'+P[i]['intervention']]+=a
    return o
ws=json.load(open('/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/VanDrishti_SD2_Server/seed/works.json')); ws=ws if isinstance(ws,list) else list(ws.values())
hero=[g for g,p in zip(G,P) if p['block_id']=='SBK_305952_2671967'][0]
tot=Counter()
for w in ws:
    g=geo(w['geom']); o=over(g); A=g.area/1e4; tot.update({k:v for k,v in o.items() if isinstance(k,int)}); tot['A']+=A
    print(w['id'],w['beat'],w['verdict'],round(A,2),'p12',round(100*(o[1]+o[2])/A,1),'p45',round(100*(o[4]+o[5])/A,1),'pe',round(100*(o[6]+o[7])/A,1),'hero',round(g.intersection(hero).area/hero.area,2),w.get('reasons'))
print(tot, 100*(tot[1]+tot[2])/tot['A'])
C=json.load(open('/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/sd2/campa.json')); t=Counter()
for c in C:
    g=transform(M.T,shape(c['geom'])).buffer(0); o=over(g); t['A']+=g.area/1e4; t.update({k:v for k,v in o.items() if isinstance(k,int)})
print('campa',{k:round(v,1) for k,v in t.items()})
ar=np.array([f(p,'block_area_ha') for p in P]); print('area hist',[(lo,int(((ar>=lo)&(ar<lo+1)).sum())) for lo in range(2,11)],ar.min(),ar.max(),ar.mean(), 'full>=9.9',(ar>=9.9).sum())
import itertools
for s in ('1','2'):
    q=[p for p in P if p['subdivision'][-1]==s and int(p['excluded'])]; print(s,Counter(p['exclusion_reason'] for p in q))
b=Counter(); bn=Counter()
for p in P:
    if int(p['phase_map'])<=2: b[(p['range'],p['beat'])]+=f(p,'net_plantable_ha')
print(b.most_common(24)); print('flags', {k:Counter(p[k] for p in P) for k in ['recent_plantation_flag','waterlogging_flag','protected_area_flag','grassland_option']})
