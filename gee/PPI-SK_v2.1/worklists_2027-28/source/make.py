# seven range work lists: PDF pages, one workbook, one KML per range
import sys,os,zipfile;sys.path[:0]=['.','wl']
from select_ import *
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as CL
from html import escape as E_
from pathlib import Path;M.OUT=Path('out/wl').resolve();B,S=run();os.makedirs('out/wl',exist_ok=True)
RS={'BLANK_AREA_PLANTATION':'Blank-area plantation','SMC_DROUGHT_HARDY':'SMC, hardy species','ANR_GAP_PLANTING':'ANR, gap planting','SOIL_STABILISATION_FIRST':'Soil first','HYDRO_COMPATIBLE_PLANTING':'Wet-site planting','INVASIVE_CLEAR_THEN_PLANT':'Clear invasives','FIRE_PROTECTION_FIRST':'Fire protection first','ROCKY_MICROSITE':'Rocky microsites'}
o_=lambda c:sorted(c,key='CPGLWD'.index)
def sps(s): return 'Drought-hardy' if s.startswith('Drought') else 'Medium' if s.startswith('Medium') else 'Moist' if s.startswith('Moist') else 'Riverside' if s.startswith('Rip') else 'Grasses first'
CK={'C':'<b>C</b> Some cultivation is seen inside the block. Settle rights and claims first.','P':'<b>P</b> A public database marks it as protected area. Check the notified boundary.','G':'<b>G</b> It may be natural grassland. If so, keep it as grass.','L':'<b>L</b> It touches a CAMPA plot. Only a CAMPA work can go there.','W':'<b>W</b> Water may stand here.','D':'<b>D</b> Soil depth is uncertain. Dig a pit.'}
gps=lambda b:f'<a href="https://maps.google.com/?q={b["lat"]:.5f},{b["lon"]:.5f}">{b["lat"]:.5f}, {b["lon"]:.5f}</a>'
hal='style="paint-order:stroke;stroke:#fff;stroke-width:1.1;stroke-linejoin:round"'
chip=lambda p:f'<span style="display:inline-block;width:4mm;height:3.3mm;background:{PHASE[p-1]};color:#fff;font:700 7pt/3.3mm A;text-align:center">{p}</span>'
fn=lambda r:nm(r).replace(' ','_')
CS='''.wl td{white-space:nowrap;padding:.75mm 1mm;font-size:7.9pt;line-height:10pt;vertical-align:middle}.wl th{padding:.9mm 1mm;font-size:7.7pt;line-height:9.6pt}.wl a{color:inherit;text-decoration:none}.wl .bt td{padding-top:2.2mm;font-weight:640;font-size:9pt;border-bottom:.25mm solid #15191B}.bx{display:inline-block;width:3mm;height:3mm;border:.25mm solid #15191B}.kf{border-top:.3mm solid #15191B;padding-top:1.6mm}.kf b{display:block;font:640 21pt/23pt A;font-stretch:82%}.kf span{font:410 8.2pt/11pt A;color:#59636A}'''
def pdf(r):
    L_=[b for b in B if b['range']==r and not b['why']];al=[b for b in B if b['range']==r];s=S[r];pg=[];W,H=178,172
    Z=[b for b in L_ if b['g'].centroid.y>2590000];bb=unary_union([b['g'].envelope for b in Z]).bounds;b_=M.fit(bb,W/H,.05);out=len(L_)-len(Z)
    col=['#DDE2E2']*len(M.P)
    for b in L_: col[b['i']]=PHASE[b['ph']-1]
    M.rmap(f'{fn(r)}.jpg',col,b_,1900,only=r)
    X=lambda q:((q.x-b_[0])/(b_[2]-b_[0])*W,(b_[3]-q.y)/(b_[3]-b_[1])*H);o=[f'<image href="wl/{fn(r)}.jpg" width="{W}" height="{H}"/>'];lab=[];pts=[]
    for t in s: o.append(f'<path d="{M.path(t["g"].buffer(15),b_,W,H)}" fill="none" stroke="#fff" stroke-width="1"/><path d="{M.path(t["g"].buffer(15),b_,W,H)}" fill="none" stroke="{INK}" stroke-width=".45"/>')
    for t in s:
        x,y=X(t['g'].centroid);k0=max(3.2,(t['g'].bounds[2]-t['g'].bounds[0])/(b_[2]-b_[0])*W/2+2.6);best=None
        for a in range(0,360,30):
            for k in (k0,k0+3,k0+6):
                u,v=x+math.cos(math.radians(a))*k,y+math.sin(math.radians(a))*k
                if not(4<u<W-4 and 4<v<H-4): continue
                c=sum(20 for p,q in pts if math.hypot(p-u,q-v)<5.4)+k*.3+sum(6 for w in s if w is not t and math.hypot(X(w['g'].centroid)[0]-u,X(w['g'].centroid)[1]-v)<4)
                if best is None or c<best[0]: best=(c,u,v)
        _,u,v=best;pts.append((u,v));lab+=[L(x,y,u,v,INK,.25),f'<circle cx="{u:.2f}" cy="{v:.2f}" r="2.45" fill="{INK}" stroke="#fff" stroke-width=".35"/>',T(u,v+1.05,t['no'],8.2,'middle','#fff',680)]
    G_=defaultdict(list)
    for b in Z: G_[b['beat']].append(b)
    bl=[]
    for n,(bt,q) in enumerate(sorted(G_.items(),key=lambda z:-len(z[1]))):
        if bt=='Beat not recorded': continue
        x,y=X(unary_union([b['g'] for b in q]).centroid);w=len(bt)*1.35;best=None
        for dy in (0,-4,4,-8,8,-12,12,-16,16):
            for dx in (0,-10,10,-18,18):
                u,v=x+dx,y+dy
                if not(w/2+1<u<W-w/2-1 and 4<v<H-3): continue
                c=(abs(dx)+abs(dy))*.5+sum(40 for a,e,h in bl if abs(a-u)<(w+h)/2 and abs(e-v)<3.6)+sum(40 for a,e in pts if abs(a-u)<w/2+3 and abs(e-1-v+1.6)<4)
                if best is None or c<best[0]: best=(c,u,v)
        if best and best[0]<34: _,u,v=best;bl.append((u,v,w));lab.append(T(u,v,bt,7.6,'middle',INK,600,ex=hal))
    km=5 if (b_[2]-b_[0])>14000 else 2;kw=km*1000/(b_[2]-b_[0])*W;lab+=[Rc(1.5,H-9,kw+13,8,'rgba(255,255,255,.85)'),L(3,H-3,3+kw,H-3,INK,.4),T(3,H-4.6,f'{km} km',7.6),f'<path d="M{kw+10} {H-8}l1.6 5-1.6-1.1-1.6 1.1z" fill="{INK}"/>']
    nh=sum(b['net'] for b in L_);n1_=sum(b['net'] for b in L_ if b['ph']==1);wh=Counter(b['why'] for b in al if b['why'])
    st=lambda a,b:f'<div class="kf"><b>{a}</b><span>{b}</span></div>'
    pg.append(f'''<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:4mm"><div><p style="font:600 10pt/13pt A;color:{AC};margin:0">Work list 2027-28</p><h1 style="font-size:30pt;line-height:32pt;font-stretch:82%;margin:0">{nm(r)} Range</h1></div><p style="font:420 8.6pt/12pt A;color:{GR};text-align:right;margin:0">Sabarkantha Forest Division<br>{'Sub-division 2' if r in SD2 else 'Sub-division 1'}, December 2026</p></div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);column-gap:6mm;margin-bottom:4mm">{st(n0(nh)+' ha','can be planted on the listed blocks')}{st(n0(n1_)+' ha','of it is Phase 1, the first to restore')}{st(n0(len(L_)),f'blocks in {len({b["beat"] for b in L_})} beats')}{st(len(s),f'suggested sites, {n0(sum(t["net"] for t in s))} ha together')}</div>
{svg(W,H,*o,*lab)}
<div style="display:flex;justify-content:space-between;margin-top:2mm">{legend([(PHASE[0],'Phase 1'),(PHASE[1],'Phase 2'),('#DDE2E2','other forest, not in this list')])}<span style="font:420 8pt/11pt A;color:{GR}">Black outlines with numbers: suggested sites{f'. {out} listed blocks 20 km further south are not on the map' if out else ''}</span></div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);column-gap:6mm;margin-top:4mm;font:410 8.5pt/11.6pt A">'''+''.join(f'<div class="kf"><p style="margin:0"><b style="display:inline;font:640 8.5pt/11.6pt A">{a}</b> {t}</p></div>' for a,t in (('1. Choose.','Start with the suggested sites, or pick blocks from the beat lists.'),('2. Go and see.','Tap a GPS point to open it on the phone. Read the check letters first.'),('3. Ask.','Was it forest before? Who uses it now? Is the soil deep enough?'),('4. Upload.','Walk the boundary, make the KML, and test it in VanDrishti.')))+'</div>')
    rows=[[f'<b>{t["no"]}</b>',t['beat'],str(t['n']),f'{t["net"]:.0f}',f'{100*t["p1"]/t["net"]:.0f} %',RS[t['rx']],sps(t['sp'])+(', mixed' if t['nsp']>1 else ''),f'{t["smc"]} of {t["n"]}',gps(t),' '.join(o_(t['code'])) or 'none','<i class="bx"></i>'] for t in s]
    bt=defaultdict(lambda:[0,0.,0.])
    for b in L_: bt[b['beat']][0]+=1;bt[b['beat']][b['ph']]+=b['net']
    br=sorted(bt.items(),key=lambda z:-(z[1][1]+z[1][2]));half=len(br) if len(br)<=10 else (len(br)+1)//2
    tb=lambda q:table(['Beat','Blocks','Phase 1, ha','Phase 2, ha','Total, ha'],[[a,str(v[0]),n0(v[1]),n0(v[2]),f'<b>{n0(v[1]+v[2])}</b>'] for a,v in q],(1,2,3,4))
    nl='; '.join(f'{v} {k}' if k in('already proposed by the range','under 3 ha') else f'{v} on CAMPA land' if k=='CAMPA land' else f'{v} that may be recently planted' for k,v in wh.most_common())
    pg.append('<h2 style="margin-bottom:1mm">Suggested sites</h2><p style="font:410 9pt/12.8pt A;color:#3C464B;margin:0 0 2mm;width:165mm">Each site joins neighbouring blocks of one beat that need the same treatment. Blocks with signs of cultivation or CAMPA land were left out of the sites. The best sites come first. SMC counts the blocks that need soil and moisture works.</p><div class="wl">'+table(['Site','Beat','Blocks','Net ha','Phase 1','Treatment','Species group','SMC','GPS, centre','Check','Seen'],rows,(2,3,4),False,[5,13,6,6.5,7,17,12.5,6.5,16.5,6,4])+'</div>'+
      '<h3 style="margin-top:5mm">All listed land, by beat</h3><div class="wl" style="display:grid;grid-template-columns:'+('1fr 1fr;column-gap:8mm' if half<len(br) else '1fr')+f'"><div>{tb(br[:half])}</div>'+(f'<div>{tb(br[half:])}</div>' if half<len(br) else '')+'</div>'+
      f'<div class="g2" style="margin-top:5mm;font:410 8.5pt/11.8pt A;column-gap:8mm"><div><h3 style="margin:0 0 1mm">What the check letters mean</h3>'+''.join(f'<p style="margin:0 0 .6mm">{CK[k]}</p>' for k in 'CPGLWD' if any(k in b['code'] for b in L_))+f'</div><div><h3 style="margin:0 0 1mm">Species groups</h3><p style="margin:0 0 .6mm"><b>Medium</b> teak, dhavdo, timru, khakhro, neem, sadad</p><p style="margin:0 0 .6mm"><b>Drought-hardy</b> khair, ber, desi babul, guggal, hingor</p><p style="margin:0 0 .6mm"><b>Moist</b> mahudo, bamboo, jambu, karanj, amla</p><p style="margin:0 0 .6mm"><b>Riverside</b> arjun, jambu, karanj</p><p style="margin:0 0 1.6mm"><b>Grasses first</b> native grasses and shrubs, then khair and ber</p><p style="margin:0;color:{GR}">Left out of this list, though high in priority: {nl or "none"}.</p></div></div>')
    # block tables: every block of a suggested site, then the best others, ten or more for a beat
    ln=[];shown=0
    for a,_ in br:
        q=sorted([b for b in L_ if b['beat']==a],key=lambda b:(b['ph'],-b['rps']));keep=[b for b in q if b['site']];rest=[b for b in q if not b['site']][:max(0,10-len(keep))];q2=sorted(keep+rest,key=lambda b:(b['ph'],-b['rps']));shown+=len(q2)
        ln.append(('h',a,len(q2),len(q)));ln+=[('b',b) for b in q2]
    pp=[];cur=[];u=0.;CAP=236.
    for i,x in enumerate(ln):
        h_=7.9 if x[0]=='h' else 5.22
        if u+h_+(16 if x[0]=='h' else 0)>CAP-(17 if not pp else 0):
            pp.append(cur);cur=[];u=0.
            if x[0]=='b': hh=[y for y in ln[:i] if y[0]=='h'][-1];cur.append(('h',hh[1]+', continued',None,None));u=7.9
        cur.append(x);u+=h_
    pp.append(cur)
    hd=['','Site','Block','Phase','Score','Net ha','Treatment','Species','SMC','GPS','Check','Note'];wd=[3,4,13.5,5.5,6,5.5,16.5,11.5,4.5,17.5,6,7]
    for k,c in enumerate(pp):
        t='<table><colgroup>'+''.join(f'<col style="width:{w}%">' for w in wd)+'</colgroup><thead><tr>'+''.join(f'<th{" class=r" if j in(4,5) else ""}>{h}</th>' for j,h in enumerate(hd))+'</tr></thead><tbody>'
        for x in c:
            if x[0]=='h': t+=f'<tr class="bt"><td colspan="12">{x[1]}'+(f' <span style="font-weight:420;font-size:8pt;color:{GR}">{"all "+str(x[3]) if x[2]==x[3] else "the first "+str(x[2])+" of "+str(x[3])} listed blocks</span>' if x[2] else '')+'</td></tr>'
            else:
                b=x[1];v=['<i class="bx"></i>',f'<b>{b["site"]}</b>' if b['site'] else '',b['id'][4:],chip(b['ph']),f'{b["rps"]:.3f}',f'{b["net"]:.1f}',RS[b['rx']],sps(b['sp']),b['smc'],gps(b),' '.join(o_(b['code'])),''];t+='<tr>'+''.join(f'<td{" class=r" if j in(4,5) else ""}>{z}</td>' for j,z in enumerate(v))+'</tr>'
        pg.append((f'<h2 style="margin-bottom:1mm">Blocks, beat by beat</h2><p style="font:410 9pt/12.8pt A;color:#3C464B;margin:0 0 1mm">The best blocks of each beat, in order: ten for a beat, or more where its sites need them. A number under Site means that the block belongs to that suggested site. The workbook has all {len(L_)} listed blocks.</p>' if k==0 else '')+f'<div class="wl">{t}</tbody></table></div>')
    # first block page has a heading: keep it inside the page
    N=len(pg);h=''.join(f'<section class="pg" id="pg{i+1}"><div class="b">{x}</div><div class="rh"><span>{"" if i==0 else nm(r)+" Range"}</span></div><div class="ft"><span>Work list 2027-28, {nm(r)} Range. For field selection. Not a sanction.</span><b>{i+1} of {N}</b></div></section>' for i,x in enumerate(pg))
    open(f'out/wl_{fn(r)}.html','w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Work list 2027-28, {nm(r)} Range</title><style>{CSS}{CS}</style></head><body>{h}</body></html>');print(nm(r),N,'pages, blocks printed',shown,'of',len(L_))
def book():
    wb=openpyxl.Workbook();w=wb.active;w.title='Read me';hf=Font(bold=True,color='FFFFFF');hd=PatternFill('solid',fgColor='15191B');P1=PatternFill('solid',fgColor='F6C9CF');P2=PatternFill('solid',fgColor='FCD9CC');wr=Alignment(wrap_text=True,vertical='top')
    T_=[('Work lists 2027-28, Sabarkantha Forest Division',),('All Phase 1 and 2 blocks that keep their priority in more than 80 % of the 500 test runs. One sheet for each range, and one for the suggested sites.',),('This is a list for field selection. It is not a sanction. Rights, claims and the notified protected area boundary must be checked on the ground.',),(),('Column','Meaning'),('Listed','Yes: offered for selection. No: the next column says why not.'),('Site','Number of the suggested site that the block belongs to. Blank: none.'),('Score','Restoration Priority Score. Compare it only within one sub-division.'),('Net plantable ha','Block area without roads, drains, rock and similar parts.'),('Latitude, Longitude','A point inside the block, WGS 84, decimal degrees.')]+[('Check '+k,re.sub('<b>.</b> ','',v)) for k,v in CK.items()]
    for x in T_: w.append(list(x))
    w['A1'].font=Font(bold=True,size=15);w.column_dimensions['A'].width=24;w.column_dimensions['B'].width=95
    for c in w[5]: c.font=hf;c.fill=hd
    for i in (2,3): w.merge_cells(start_row=i,start_column=1,end_row=i,end_column=2);w.cell(i,1).alignment=wr;w.row_dimensions[i].height=32
    def sheet(n,H,rows,wd,ln,pc=None):
        w=wb.create_sheet(n);w.append(H)
        for c in w[1]: c.font=hf;c.fill=hd;c.alignment=Alignment(wrap_text=True,vertical='center')
        for r_ in rows: w.append(r_)
        for i,a in enumerate(wd): w.column_dimensions[CL(i+1)].width=a
        for q in w.iter_rows(min_row=2):
            q[ln].hyperlink=q[ln].value;q[ln].value='Open map';q[ln].font=Font(color='1F6FA8',underline='single')
            if pc is not None: q[pc].fill=P1 if q[pc].value==1 else P2
            for c in q:
                if isinstance(c.value,float): c.number_format='0.000' if H[c.column-1]=='Score' else '0.00000' if H[c.column-1] in('Latitude','Longitude') else '0.0'
        w.freeze_panes='D2';w.auto_filter.ref=w.dimensions;w.row_dimensions[1].height=32;w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr=openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True);w.print_title_rows='1:1'
    u=lambda b:f'https://maps.google.com/?q={b["lat"]},{b["lon"]}'
    sheet('Suggested sites',['Range','Site','Beat','Blocks','Net plantable ha','Phase 1 ha','Treatment','Species group','Blocks that need SMC','Latitude','Longitude','Map','Check','Block IDs'],[[nm(r),t['no'],t['beat'],t['n'],round(t['net'],1),round(t['p1'],1),RXN.get(t['rx'],t['rx']),t['sp'],t['smc'],t['lat'],t['lon'],u(t),' '.join(o_(t['code'])),', '.join(b['id'] for b in t['blocks'])] for r in SD2+SD1 for t in S[r]],[16,6,18,8,11,10,30,48,11,11,11,11,10,80],11)
    for r in SD2+SD1:
        q=sorted([b for b in B if b['range']==r],key=lambda b:(b['why']!='',b['ph'],-b['rps']))
        sheet(nm(r),['Block ID','Beat','Phase','Listed','Why not listed','Site','Score','Need','Feasibility','Net plantable ha','Canopy %','Treatment','Species group','SMC needed','Stability %','Latitude','Longitude','Map','Check','Visited on','Suitable? (Yes/No)','Field note'],[[b['id'],b['beat'],b['ph'],'No' if b['why'] else 'Yes',b['why'],b['site'] or None,round(b['rps'],3),round(f(b['p'],'RNI'),3),round(f(b['p'],'RFI'),3),round(b['net'],1),round(f(b['p'],'canopy_pct'),1),RXN.get(b['rx'],b['rx']),b['sp'],b['smc'],round(100*b['st']),b['lat'],b['lon'],u(b),' '.join(o_(b['code'])),None,None,None] for b in q],[20,18,7,8,26,6,8,8,10,10,9,30,48,9,10,11,11,11,10,12,12,30],17,2)
    wb.save('wl/out/Work_Lists_2027-28_All_Ranges.xlsx')
def kml(r):
    c=lambda g:''.join('<Polygon><outerBoundaryIs><LinearRing><coordinates>'+' '.join('%.6f,%.6f'%INV.transform(*q[:2]) for q in p.exterior.coords)+'</coordinates></LinearRing></outerBoundaryIs>'+''.join('<innerBoundaryIs><LinearRing><coordinates>'+' '.join('%.6f,%.6f'%INV.transform(*q[:2]) for q in h.coords)+'</coordinates></LinearRing></innerBoundaryIs>' for h in p.interiors)+'</Polygon>' for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon')
    k=lambda h,a:a+h[5:7]+h[3:5]+h[1:3]
    o=[f'<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Work list 2027-28, {nm(r)} Range</name>']
    for i in(1,2): o.append(f'<Style id="p{i}"><LineStyle><color>ffffffff</color><width>1</width></LineStyle><PolyStyle><color>{k(PHASE[i-1],"8c")}</color></PolyStyle></Style>')
    o.append('<Style id="s"><LineStyle><color>ff00ffff</color><width>3</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle><IconStyle><scale>1.1</scale></IconStyle></Style><Folder><name>Suggested sites</name>')
    for t in S[r]: o.append(f'<Placemark><name>Site {t["no"]}, {E_(t["beat"])}</name><styleUrl>#s</styleUrl><description>{t["net"]:.0f} ha net, {t["n"]} blocks. {RXN.get(t["rx"],t["rx"])}. {E_(t["sp"])}. Check: {" ".join(o_(t["code"])) or "none"}</description><MultiGeometry><Point><coordinates>{t["lon"]},{t["lat"]}</coordinates></Point>{c(t["g"])}</MultiGeometry></Placemark>')
    o.append('</Folder>');L_=[b for b in B if b['range']==r and not b['why']]
    for a in sorted({b['beat'] for b in L_}):
        o.append(f'<Folder><name>{E_(a)}</name>')
        for b in sorted([b for b in L_ if b['beat']==a],key=lambda b:(b['ph'],-b['rps'])): o.append(f'<Placemark><name>{b["id"]}</name><styleUrl>#p{b["ph"]}</styleUrl><description>Phase {b["ph"]}, score {b["rps"]:.3f}, {b["net"]:.1f} ha net. {RXN.get(b["rx"],b["rx"])}. {E_(b["sp"])}. SMC: {b["smc"]}. Check: {" ".join(o_(b["code"])) or "none"}</description><MultiGeometry>{c(b["g"])}</MultiGeometry></Placemark>')
        o.append('</Folder>')
    open(f'wl/out/Work_List_2027-28_{fn(r)}.kml','w').write(''.join(o)+'</Document></kml>')
for r in SD2+SD1: pdf(r);kml(r)
book()
with zipfile.ZipFile('wl/out/Work_Lists_2027-28_KML.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r in SD2+SD1: z.write(f'wl/out/Work_List_2027-28_{fn(r)}.kml',f'Work_List_2027-28_{fn(r)}.kml')
