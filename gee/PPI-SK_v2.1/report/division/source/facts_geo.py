import maps as M,json
from shapely.geometry import shape
from shapely.ops import transform,unary_union
def geo(x):
    if isinstance(x,str): x=json.loads(x)
    if x.get('type')=='FeatureCollection' or 'features' in x: return unary_union([transform(M.T,shape(q['geometry'])).buffer(0) for q in x['features']])
    if x.get('type')=='Feature': x=x['geometry']
    return transform(M.T,shape(x)).buffer(0)
ws=json.load(open('/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/VanDrishti_SD2_Server/seed/works.json')); ws=ws if isinstance(ws,list) else list(ws.values())
sites=[(w['id'][-1],w['beat'],geo(w['geom'])) for w in ws]
u=unary_union([s[2] for s in sites]); bounds=M.fit(u.bounds,178/105,.10)
if __name__=='__main__': print(bounds,(bounds[2]-bounds[0])/1000,[(s[0],[round(v) for v in s[2].centroid.coords[0]]) for s in sites])
