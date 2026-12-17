"""Builds campa.json (CAMPA land bank plots, Sub-division 2) for the VanDrishti portal."""
import sys,json,glob,os,re
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, mapping
import shapely, shapely.ops
from pyproj import Transformer
raw, located, out = sys.argv[1:4]
T=Transformer.from_crs(4326,32643,always_xy=True).transform
dec=lambda s: re.sub(r'#U([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1),16)), s)
loc={d['file']:d for d in json.load(open(located))}
# file -> (display name, Gujarati, stated ha, year, note)
META={
 'ઉમ્બોરા 2027_28 હે -100.kml':('Umbora','ઉમ્બોરા',100,'2027-28',''),
 'કોલંદ 30 હે એડવાન્સ.kml':('Kolanda','કોલંદ',30,'','Advance work'),
 'ચોલીયા સને 2027.28 કેમ્પા હે 20 ca.kml':('Choliya','ચોલીયા',20,'2027-28','CA'),
 'છોછર સને 2027.28 કેમ્પા હે.15 ca.kml':('Chhochhar','છોછર',15,'2027-28','CA'),
 'દેમતી કેમ્પા હે ૨૦ સને ૨૦૨૭ ૨૮.kml':('Demti','દેમતી',20,'2027-28',''),
 'નાના બાવળ 2027_28 હે -35.kml':('Nana Baval','નાના બાવળ',35,'2027-28',''),
 'બાવળ કાઠિયા 2027_28 હે-25.kml':('Baval Kathiya','બાવળ કાઠિયા',25,'2027-28',''),
 'મીઠીવેડી હે ૨૦ સને ૨૦૨૭_૨૮.kml':('Mithivedi','મીઠીવેડી',20,'2027-28',''),
 'મોટા બાવળ હે -25 2027_28.kml':('Mota Baval','મોટા બાવળ',25,'2027-28',''),
 'સને 202728 હે.15.kml':('Unnamed plot','',15,'2027-28','Village not named in the file'),
 'ajavas he.100.kml':('Ajavas','',100,'',''),
 'bara he.25 campa plot 2027_28.kml':('Bara','',25,'2027-28',''),
 'bedi he.45 cempa.kml':('Bedi','',45,'',''),
 'campa ca land bank goral 25he. kup no 7 2027-28.kml':('Goral, Kup 7','',25,'2027-28','CA land bank'),
 'campa ca land bank ruvach 2027-28 hec -15 cup -1.kml':('Ruvach, Kup 1','',15,'2027-28','CA land bank'),
 'campa ca land bank vasai 2027-28 he-30 kup no-3 & 4.kml':('Vasai, Kup 3 & 4','',30,'2027-28','CA land bank'),
 'campa ca land bank vasai he-25 kup no -4 & 5.kml':('Vasai, Kup 4 & 5','',25,'2027-28','CA land bank'),
 'chandarana he.25 kempa 2026-27.kml':('Chandarana','',25,'2026-27',''),
 'chandraana.kml':('Chandarana (larger plot)','',None,'',''),
 'dharoi he 20.kml':('Dharoi','',20,'',''),
 'dikthali 90.00 ha..kml':('Digthali','દિગથલી',90,'',''),
 'fagol campa he 30 2027_28.kml':('Fagol','',30,'2027-28',''),
 'golvada campa he 40 2027_28.kml':('Golvada','',40,'2027-28',''),
 'jotasan 30h ca...kml':('Jotasan','',30,'','CA'),
 'kalikankar.kml':('Kalikankar','',None,'2027-28',''),
 'mamapipala he. 55 campa.kml':('Mamana Pipla','',55,'',''),
 'mamapipla.kml':('Mamana Pipla (second plot)','',None,'',''),
 'matarvada 20 h. ca.kml':('Matarvada','',20,'','CA'),
 'petachapra 25.00 ha..kml':('Petachapra','',25,'',''),
 'songadh.kml':('Songadh','સોનગઢ',None,'2027-28',''),
}
SKIP={'campa ca land bank goral 25he. kup no 7 2027-28 (1).kml'}  # identical copy
plots=[]
for f in sorted(glob.glob(raw+'/*.kml')):
    fn=dec(os.path.basename(f))
    if fn in SKIP: continue
    co=[x for x in ET.fromstring(open(f,'rb').read()).iter() if x.tag.endswith('coordinates')][0].text
    g=Polygon([tuple(map(float,p.split(',')[:2])) for p in co.split()]).buffer(0)
    g=shapely.set_precision(g.simplify(0.000005),0.000001)
    nm,gu,st,yr,note=META[fn]; L=loc[fn]
    plots.append(dict(name=nm,gu=gu,stated=st,year=yr,note=note,file=fn,r=L['rIdx'],beat=L['beat'],ha=round(shapely.ops.transform(T,g).area/1e4,2),geom=mapping(g)))
plots.sort(key=lambda p:(p['r'],p['name']))
for i,p in enumerate(plots): p['id']='CAMPA-%02d'%(i+1)
plots=[{k:p[k] for k in ['id','name','gu','r','beat','stated','ha','year','note','file','geom']} for p in plots]
s=json.dumps(plots,ensure_ascii=False,separators=(',',':'))
s=re.sub(r'(\d+\.\d{6})\d+',r'\1',s)
open(out,'w').write(s)
print(len(plots),'plots',len(s),'bytes', round(sum(p['ha'] for p in plots),1),'ha')
for p in plots: print(p['id'],p['r'],p['name'],p['beat'],p['stated'],p['ha'])
