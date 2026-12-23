import openpyxl,json,re,fitz,os
from shapely.geometry import shape,Point
d=json.load(open('../pkg/FRPIM_v22_Sabarkantha_Division_Atlas_Data/01_blocks/FRPIM_v22_blocks_SBK_DIVISION_scored.geojson'));G={f['properties']['block_id']:f for f in d['features']}
wb=openpyxl.load_workbook('wl/out/Work_Lists_2027-28_All_Ranges.xlsx');n=bad=0;ids=set();T={}
for w in wb.worksheets[2:]:
    h=[c.value for c in w[1]];L=[];
    for r in w.iter_rows(min_row=2,values_only=True):
        q=dict(zip(h,r));f=G[q['Block ID']];p=f['properties'];n+=1;assert q['Block ID'] not in ids;ids.add(q['Block ID'])
        bad+=not shape(f['geometry']).buffer(1e-6).contains(Point(q['Longitude'],q['Latitude']));assert int(p['phase_map'])==q['Phase']<=2 and p['stability_p12']>.8 and abs(p['RPS']-q['Score'])<6e-4 and abs(p['net_plantable_ha']-q['Net plantable ha'])<.051
        if q['Listed']=='Yes': L.append(q)
    T[w.title]=(len(L),round(sum(G[q['Block ID']]['properties']['net_plantable_ha'] for q in L)),round(sum(G[q['Block ID']]['properties']['net_plantable_ha'] for q in L if q['Phase']==1)))
print(n,'rows, points outside their block:',bad,T,'total',sum(v[0] for v in T.values()),sum(v[1] for v in T.values()),sum(v[2] for v in T.values()))
s=wb['Suggested sites'];S=[r for r in s.iter_rows(min_row=2,values_only=True)];print('sites',len(S),round(sum(r[4] for r in S)),'min/max ha',min(r[4] for r in S),max(r[4] for r in S))
x=[i for r in S for i in r[13].split(', ')];assert len(x)==len(set(x))==sum(r[3] for r in S);print('site blocks with C or L:',sum('C6' in G[i]['properties']['field_check_reason'] for i in x))
from lxml import etree
import glob
for k in sorted(glob.glob('wl/out/*.kml')):
    t=etree.parse(k);print(k[21:],len(t.findall('.//{*}Placemark')),end='; ')
for k in glob.glob('wl/out/*.pdf'):
    t=''.join(p.get_text() for p in fitz.open(k))
    for w in [*filter(None,os.environ.get('FORBIDDEN_WORDS','').split(',')),'v2.2','None','nan','—']:
        if w in t: print(k,w)
