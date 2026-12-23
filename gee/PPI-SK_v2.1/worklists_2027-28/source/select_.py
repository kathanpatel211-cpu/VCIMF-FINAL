# choose the blocks and the suggested sites for each range
import sys;sys.path.insert(0,'.')
from lib import *
import maps as M,facts_geo as FG,json
from collections import defaultdict,Counter
from shapely.geometry import shape
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
import pyproj
INV=pyproj.Transformer.from_crs(32643,4326,always_xy=True)
CP=[(k['name'],transform(M.T,shape(k['geom'])).buffer(0)) for k in json.load(open('/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/sd2/campa.json'))]
def ll(pt): x,y=INV.transform(pt.x,pt.y);return round(y,5),round(x,5)
def run():
    B=[]
    for i,(g,p) in enumerate(zip(M.G,M.P)):
        if int(p['phase_map'])>2 or f(p,'stability_p12')<=.8: continue
        w=str(p['field_check_reason']);ca=max(g.intersection(u).area for _,u in CP)/g.area;si=max(g.intersection(x[2]).area for x in FG.sites)/g.area
        c=[k for k,t in (('C',"C6 cult"),('P','G2 prot'),('G','G5 grass'),('W','G4 water'),('D','G3 soil')) if t in w]+(['L'] if ca>.01 else [])
        why='recently planted?' if p['recent_plantation_flag']=='yes' else 'already proposed by the range' if si>.2 else 'CAMPA land' if ca>.2 else 'under 3 ha' if f(p,'net_plantable_ha')<3 else ''
        q=g.centroid if g.contains(g.centroid) else g.representative_point();la,lo=ll(q)
        B.append(dict(i=i,g=g,p=p,id=p['block_id'],range=p['range'],beat='Beat not recorded' if p['beat']=='Unassigned' else p['beat'],ph=int(p['phase_map']),rps=f(p,'RPS'),net=f(p,'net_plantable_ha'),rx=p['intervention'],sp=p['species_group'],smc=p['smc_required'],st=f(p,'stability_p12'),lat=la,lon=lo,code=c,why=why,site=0))
    S={}
    for r in SD2+SD1:
        L=[b for b in B if b['range']==r and not b['why']];ok=[b for b in L if 'C' not in b['code'] and 'L' not in b['code']];tr=STRtree([b['g'] for b in ok]);nb={}
        for k,b in enumerate(ok): nb[k]=[int(j) for j in tr.query(b['g'].buffer(2)) if j!=k and ok[j]['beat']==b['beat'] and ok[j]['rx']==b['rx'] and ok[j]['g'].buffer(2).intersection(b['g']).area>200]
        key=lambda k:(ok[k]['ph'],-ok[k]['rps']);used=set();C=[]
        for k in sorted(nb,key=key):
            if k in used: continue
            s=[k];net=ok[k]['net']
            while net<40:
                fr=sorted({j for a in s for j in nb[a] if j not in used and j not in s and net+ok[j]['net']<=50},key=lambda j:(key(j)[0],-sum(j in nb[a] for a in s),-ok[j]['rps']))
                if not fr: break
                s.append(fr[0]);net+=ok[fr[0]]['net']
            if net>=15: used|=set(s);C.append((net,s))
        def score(c): n,s=c;return sum(ok[k]['net'] for k in s if ok[k]['ph']==1)/n+sum(ok[k]['rps']*ok[k]['net'] for k in s)/n
        C.sort(key=score,reverse=True);best={};pick=[]
        for c in C:
            b=ok[c[1][0]]['beat']
            if b not in best: best[b]=c;pick.append(c)
        pick=pick[:12];n=Counter(ok[c[1][0]]['beat'] for c in pick)
        for c in C:
            b=ok[c[1][0]]['beat']
            if len(pick)<12 and c not in pick and n[b]<3: pick.append(c);n[b]+=1
        pick.sort(key=score,reverse=True);out=[]
        for no,(net,s) in enumerate(pick,1):
            bs=[ok[k] for k in s];u=unary_union([b['g'] for b in bs]);q=u.centroid if u.contains(u.centroid) else u.representative_point();la,lo=ll(q)
            for b in bs: b['site']=no
            out.append(dict(no=no,beat=bs[0]['beat'],n=len(bs),net=net,p1=sum(b['net'] for b in bs if b['ph']==1),rx=bs[0]['rx'],sp=Counter(b['sp'] for b in bs).most_common(1)[0][0],nsp=len({b['sp'] for b in bs}),smc=sum(b['smc']=='yes' for b in bs),lat=la,lon=lo,g=u,code=sorted({c for b in bs for c in b['code']}),blocks=bs))
        S[r]=out
    return B,S
if __name__=='__main__':
    B,S=run()
    for r in SD2+SD1:
        b=[x for x in B if x['range']==r];l=[x for x in b if not x['why']];print(r,len(b),'listed',len(l),round(sum(x['net'] for x in l)),Counter(x['why'] for x in b if x['why']),'sites',len(S[r]),round(sum(s['net'] for s in S[r])),[(s['beat'],s['n'],round(s['net']),round(s['p1']),s['rx'][:6],''.join(s['code'])) for s in S[r]])
