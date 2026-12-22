import json,numpy as np,mapbox_earcut as ec,rasterio.features as rf
from rasterio.transform import from_bounds
from shapely.geometry import shape,Polygon
from shapely.ops import transform,unary_union
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
from PIL import Image
T=Transformer.from_crs(4326,32643,always_xy=True).transform
C=(306000.,2648000.); EXT=(254800,2565320+760,357200,2729920)
EXT=(254800,2729920-8192*20,357200,2729920)
F=json.load(open('../pkg/FRPIM_v22_Sabarkantha_Division_Atlas_Data/01_blocks/FRPIM_v22_blocks_SBK_DIVISION_scored.geojson'))['features']
dem=np.fromfile('web/dem40.f32','float32').reshape(4096,2560) if __import__('os').path.exists('web/dem40.f32') else np.load('dem40.npy')[2:4098,20:2580]
def z(x,y): return map_coordinates(dem,[(EXT[3]-np.asarray(y))/40-.5,(np.asarray(x)-EXT[0])/40-.5],order=1,mode='nearest')
RG=['Poshina','Rdf Poshina','Rdf Khedbrahma','Vadali','Dholwani','Raigadh','Vijaynagar']
pos=[];idx=[];bid=[];nor=[];top=[]; meta=[]; geoms=[]; nv=0
for i,f in enumerate(F):
    p=f['properties']; g=transform(T,shape(f['geometry'])).buffer(0); g=g.simplify(9)
    if g.is_empty or g.area==0: g=transform(T,shape(f['geometry'])).buffer(5)
    geoms.append(g); parts=[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>400]
    bx=p['block_id'].split('_'); cx,cy=float(bx[1]),float(bx[2]); 
    b=g.bounds; c=((b[0]+b[2])/2,(b[1]+b[3])/2)
    for q in parts:
        rings=[np.array(r.coords)[:-1,:2] for r in [q.exterior,*q.interiors] if len(r.coords)>3]
        V=np.vstack(rings); ends=np.cumsum([len(r) for r in rings]).astype('uint32'); tri=ec.triangulate_float64(V,ends).reshape(-1,3)
        zz=z(V[:,0],V[:,1])
        a=V[tri]; u=a[:,1]-a[:,0]; w=a[:,2]-a[:,0]; s=u[:,0]*w[:,1]-u[:,1]*w[:,0]; tri[s<0]=tri[s<0][:,::-1]
        pos.append(np.c_[V-C,zz]); nor.append(np.tile([0,0,1],(len(V),1))); top.append(np.ones(len(V))); bid.append(np.full(len(V),i)); idx.append(tri+nv); nv+=len(V)
        for r in rings:
            if Polygon(r).area==0: continue
            n=len(r); r2=np.roll(r,-1,0); e=r2-r; L=np.hypot(*e.T)+1e-6; nn=np.c_[e[:,1]/L,-e[:,0]/L,np.zeros(n)]
            if not Polygon(r).exterior.is_ccw: pass
            z1,z2=z(r[:,0],r[:,1]),z(r2[:,0],r2[:,1])
            v=np.stack([np.c_[r-C,z1],np.c_[r2-C,z2],np.c_[r2-C,z2],np.c_[r-C,z1]],1).reshape(-1,3)
            ccw=Polygon(r).exterior.is_ccw; sg=1 if ccw else -1
            pos.append(v); nor.append(np.repeat(nn*sg,4,0)); top.append(np.tile([0,0,1,1],n)); bid.append(np.full(4*n,i))
            k=np.arange(n)[:,None]*4+nv; idx.append(np.vstack([k+[0,1,2],k+[0,2,3]])); nv+=4*n
    meta.append((c[0]-C[0],c[1]-C[1],p))
np.vstack(pos).astype('float32').tofile('web/b_pos.f32'); np.vstack(nor).astype('float32').tofile('web/b_nor.f32')
np.concatenate(top).astype('float32').tofile('web/b_top.f32'); np.concatenate(bid).astype('float32').tofile('web/b_id.f32'); np.vstack(idx).astype('uint32').tofile('web/b_idx.u32')
rows=[]
for x,y,p in meta:
    rows.append([round(x,1),round(y,1),round(float(z([x+C[0]],[y+C[1]])[0]),1),p['phase_code'] or (6 if p['priority_class']=='PROTECTED' else 7),max(p['need_class'],0),max(p['feasibility_class'],0),RG.index(p['range']),round(p['RNI'],4),round(p['RFI'],4),round(p['net_plantable_ha'],2),round(p['stability_p12'],3),p['rx_code']])
json.dump(dict(cols='x y z ph nc fc r rni rfi net st rx'.split(),rows=rows,hero=[i for i,f in enumerate(F) if f['properties']['block_id']=='SBK_305952_2671967'][0]),open('web/blocks.json','w'),separators=(',',':'))
print('verts',nv,'tris',sum(len(i) for i in idx))
# rasters
W,H=2560,4096; tr=from_bounds(*EXT,W,H)
idr=rf.rasterize([(g,i+1) for i,g in enumerate(geoms) if not g.is_empty],(H,W),transform=tr,dtype='int32'); m=idr>0
sdf=edt(m)-edt(~m); rngr=np.zeros((H,W),'uint8'); rngr[m]=np.array([0]+[r[6]+1 for r in rows])[idr[m]]
e=np.zeros((H,W),bool); e[:-1]|=idr[:-1]!=idr[1:]; e[:,:-1]|=idr[:,:-1]!=idr[:,1:]; gd=edt(~e)
im=np.stack([np.clip(sdf*6+128,0,255),np.clip(gd*40,0,255),rngr*30],2).astype('uint8'); Image.fromarray(im).save('web/mask.png')
sh=np.load('dem40.npy')[2:4098,20:2580]; rel=np.asarray(Image.open('web/relief.jpg').convert('L')).astype('float32')/255 if __import__('os').path.exists('web/relief.jpg') else np.ones((H,W))
P=[f['properties'] for f in F]
def cm(stops,v):
    s=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in stops],float); q=np.clip(v,0,1)*(len(s)-1); i=np.minimum(q.astype(int),len(s)-2); return s[i]*(1-(q-i))[...,None]+s[i+1]*(q-i)[...,None]
def lay(name,v,stops,lo=2,hi=98):
    v=np.array([np.nan if x is None else x for x in v],float); a,b=np.nanpercentile(v,[lo,hi]); q=np.nan_to_num((v-a)/(b-a+1e-9),nan=.5); col=cm(stops,q); L=np.vstack([[0,0,0],col])[idr]*np.clip(.55+.55*rel,0,1.1)[...,None]
    Image.fromarray(np.dstack([np.clip(L,0,255),m*255]).astype('uint8')).resize((1280,2048),2).save(f'web/L_{name}.png'); print(name,a,b)
lay('canopy',[p['canopy_pct'] for p in P],['#e8dfc8','#b9c98a','#4f8f45','#0d4a2a'])
lay('trend',[-(p['N3_raw'] or 0) for p in P],['#b4532a','#e8b478','#f1ede2','#8fbfa0','#2f7a5e'])
lay('biomass',[p['N5_raw'] for p in P],['#efe6d2','#d3a85c','#7d7a35','#2b4a22'])
lay('slope',[p['F5_raw_slope'] for p in P],['#f2efe8','#c9bfae','#8c7a68','#3d322c'])
lay('water',[p['F3_raw'] for p in P],['#d9a066','#efe3c4','#7fb8c9','#1f5f8b'])
lay('soil',[p['F8_raw'] for p in P],['#5a3422','#a5683c','#d9a878','#f0dfc4'])
lay('people',[p['F14'] for p in P],['#7a2048','#c9506a','#e9b0a0','#f3ece4'])
lay('fire',[p['fire_years'] for p in P],['#33302e','#a03a1c','#f08a24'],0,100)
b=np.zeros((4,8192,5120),'float32'); d=np.load('s2_dry_m.npy')[:,4:8196,40:5160].astype('float32')/10000
fc=np.stack([d[3]*2.0,d[0]*2.6,d[1]*3.0]); fc=np.clip(fc,0,1)**.8; fc=(fc[:,::2,::2]*255); fc=np.moveaxis(fc,0,2)*np.clip(.6+.5*rel,0,1.1)[...,None]
Image.fromarray(np.dstack([np.clip(fc,0,255),m*255]).astype('uint8')).resize((1280,2048),2).save('web/L_s2.png')
gn=np.load('s2_green_m.npy')[:,4:8196,40:5160].astype('float32')/10000; nd=(gn[3]-gn[0])/(gn[3]+gn[0]+1e-3); 
