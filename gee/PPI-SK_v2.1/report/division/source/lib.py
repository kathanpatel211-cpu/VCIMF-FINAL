import json,re,math,numpy as np
from collections import Counter,defaultdict
import maps as M
from maps import P,G,R,RN,nm,NEED,FEAS,PHASE,PROT,EXCL,path
from mapset import PG,TB,RXC,RAMP,rk
f=lambda p,k:float(p.get(k) or 0)
INK='#15191B';GR='#59636A';LT='#D3D9DB';AC='#B5121B';BL='#1F6FA8';PALE='#EFF2F2';STU='#E8EBE9'
CLS=['Phase 1','Phase 2','Phase 3','Phase 4','Phase 5','Protected','Excluded'];CC=PHASE+[PROT,EXCL]
n0=lambda x:f'{x:,.0f}'; n1=lambda x:f'{x:,.1f}'
SD1=['Dholwani','Raigadh','Vijaynagar'];SD2=['Poshina','Rdf Poshina','Rdf Khedbrahma','Vadali']
def agg(sel):
    a=[p for p in P if sel(p)];r=[p for p in a if int(p['excluded'])==0];g=[p for p in r if int(p['phase_map'])<=2]
    st=np.array([f(p,'stability_p12') for p in g]);d=dict(n=len(a),ha=sum(f(p,'block_area_ha') for p in a),rk=len(r),net=sum(f(p,'net_plantable_ha') for p in r),p12=sum(f(p,'net_plantable_ha') for p in g),n12=len(g),rob=int((st>.8).sum()),robp=100*(st>.8).mean(),can=np.mean([f(p,'canopy_pct') for p in a]),smc=sum(p['smc_required']=='yes' for p in a),beats=len({(p['range'],p['beat']) for p in a}))
    d['sh']=100*d['p12']/d['net'];d['ph']=[sum(f(p,'net_plantable_ha' if k<6 else 'block_area_ha') for p in a if int(p['phase_map'])==k) for k in range(1,8)]
    d['gr']=[sum(f(p,'block_area_ha') for p in a if int(p['phase_map'])==k) for k in range(1,8)];d['nb']=[sum(int(p['phase_map'])==k for p in a) for k in range(1,8)]
    t=defaultdict(float)
    for p in r:t[p['intervention']]+=f(p,'net_plantable_ha')
    d['rx']=dict(sorted(t.items(),key=lambda x:-x[1]));b=defaultdict(float)
    for p in g:b[(p['range'],p['beat'])]+=f(p,'net_plantable_ha')
    d['bt']=sorted(b.items(),key=lambda x:-x[1]);return d
DV=agg(lambda p:1);A1=agg(lambda p:p['range'] in SD1);A2=agg(lambda p:p['range'] in SD2);AR={r:agg(lambda p,r=r:p['range']==r) for r in RN}
HB=[p for p in P if p['block_id']=='SBK_305952_2671967'][0];HG=[g for p,g in zip(P,G) if p['block_id']=='SBK_305952_2671967'][0]
RXN={'BLANK_AREA_PLANTATION':'Blank-area plantation','SMC_DROUGHT_HARDY':'SMC with drought-hardy planting','ANR_GAP_PLANTING':'ANR with gap planting','SOIL_STABILISATION_FIRST':'Soil stabilisation first','FIRE_PROTECTION_FIRST':'Fire protection first','HYDRO_COMPATIBLE_PLANTING':'Hydro-compatible planting','INVASIVE_CLEAR_THEN_PLANT':'Clear invasives, then plant','ROCKY_MICROSITE':'Rocky-microsite planting'}
# ---------------------------------------------------------------- page system
CSS="""
@font-face{font-family:A;src:url(f/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:A;src:url(f/archivo-latin-ext-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%;unicode-range:U+0100-02AF,U+1E00-1EFF,U+20AD-20CF}
@font-face{font-family:A;font-style:italic;src:url(f/archivo-latin-standard-italic.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:S;src:url(f/source-serif-4-latin-standard-normal.woff2);font-weight:200 900}
@font-face{font-family:S;font-style:italic;src:url(f/source-serif-4-latin-standard-italic.woff2);font-weight:200 900}
@font-face{font-family:S;src:url(f/source-serif-4-greek-standard-normal.woff2);font-weight:200 900;unicode-range:U+0370-03FF}
@font-face{font-family:GU;src:url(f/noto-sans-gujarati-gujarati-standard-normal.woff2);font-weight:100 900}
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact}body{font:400 10.4pt/15.2pt S,GU,serif;color:#15191B;font-feature-settings:'kern','liga';font-optical-sizing:auto}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page;background:#fff}
.b{position:absolute;left:16mm;right:16mm;top:22mm;bottom:20mm}
.rh,.ft{position:absolute;left:16mm;right:16mm;font:430 7.4pt/10pt A;color:#59636A;display:flex;justify-content:space-between}.rh{top:10.5mm}.ft{bottom:9.5mm}.ft b{font-weight:640;color:#15191B;font-size:8.4pt}
.g{display:grid;grid-template-columns:118mm 1fr;column-gap:9mm;align-items:start}.g2{display:grid;grid-template-columns:1fr 1fr;column-gap:7mm;align-items:start}
.g3{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:5mm;align-items:start}
h1,h2,h3,h4{font-family:A;font-weight:640;font-stretch:88%;text-wrap:balance}
h2{font-size:18.5pt;line-height:21pt;margin-bottom:4mm;letter-spacing:-.01em}h2 i{font-style:normal;color:#B5121B;margin-right:2.6mm;font-weight:640}
h3{font-size:11.2pt;line-height:14pt;margin:4.2mm 0 1.3mm}h4{font-size:8.8pt;line-height:12pt;margin:0 0 .8mm;font-stretch:96%}
p{margin-bottom:2.5mm;text-wrap:pretty}p.lead{font-size:13.2pt;line-height:18.8pt;margin-bottom:4.5mm;font-weight:380}
.sd{font:410 8.8pt/12.8pt A;color:#3C464B;border-top:.5mm solid #B5121B;padding-top:2.2mm;margin-bottom:6mm}.sd h4{color:#B5121B}.sd p{margin-bottom:1.6mm}.sd.k{border-color:#15191B}.sd.k h4{color:#15191B}
ul,ol{padding-left:4.4mm;margin-bottom:2.6mm}li{margin-bottom:1.3mm;padding-left:.8mm}li::marker{color:#B5121B;font-family:A;font-weight:640;font-size:.92em}
table{border-collapse:collapse;width:100%;font:420 8.5pt/11.5pt A;font-variant-numeric:tabular-nums lining-nums;margin-bottom:3mm}
th{font-weight:640;text-align:left;vertical-align:bottom;border-bottom:.35mm solid #15191B;padding:1mm 1.6mm 1.2mm 0}td{border-bottom:.15mm solid #D3D9DB;padding:1.05mm 1.6mm 1.05mm 0;vertical-align:top}
th.r,td.r{text-align:right;padding-right:0;padding-left:1.6mm}tr.t td{font-weight:660;border-bottom:.35mm solid #15191B;border-top:.35mm solid #15191B}tr.s td{font-weight:640;padding-top:2.2mm}
td b{font-weight:640}.sw{display:inline-block;width:2.6mm;height:2.6mm;margin-right:1.6mm;vertical-align:-.25mm}
.tc,.fc{font:410 8.3pt/11.6pt A;color:#3C464B;margin-bottom:1.8mm}.fc{margin-top:1.8mm;margin-bottom:4mm}.tc b,.fc b{color:#15191B;font-weight:660}
img{display:block;width:100%}svg{font-family:A}svg:not(svg svg){display:block;width:100%;overflow:visible}.g+h2,p+h2,ul+h2,table+h2,.fc+h2{margin-top:7mm}
.fig{break-inside:avoid}.st{background:#E8EBE9}.eq{font:400 12.4pt/18pt S;margin:3mm 0 3.6mm;padding-left:5mm;border-left:.5mm solid #B5121B}.eq small{display:block;font:410 7.9pt/11pt A;color:#59636A;margin-top:.8mm}
sub,sup{font-size:.68em;line-height:0}.big{font:600 34pt/34pt A;font-stretch:80%;letter-spacing:-.02em;font-variant-numeric:lining-nums}.big+span,.lab{font:420 8.3pt/11.4pt A;color:#3C464B;display:block;margin-top:1.4mm}
.op{color:#fff}.op img.bg,.cv img.bg,.full img.bg{position:absolute;inset:0;width:210mm;height:297mm;object-fit:cover}
.dt{position:absolute;width:4.2mm;height:4.2mm;border-radius:50%;background:#D7263D;border:.3mm solid #fff;color:#fff;font:700 7pt/3.6mm A;text-align:center;box-sizing:border-box}.dl{list-style:none;margin:0;padding:0}.dl li{position:relative;padding-left:6.4mm;font:410 8.6pt/11.8pt A;color:#15191B;margin:0 0 1.7mm;text-indent:0}.dl li::before{content:none}.dl .dt{left:0;top:0}.sm ul{margin:0}.sm li{font:410 8.7pt/11.8pt A;margin-bottom:1mm}.op .n{position:absolute;left:16mm;font:560 9.4pt/12pt A}.op h1{position:absolute;left:15.4mm;right:16mm;font:620 50pt/50pt A;font-stretch:82%;letter-spacing:-.02em}.op .x{position:absolute;left:16mm;width:92mm;font:410 11.2pt/16pt S}.op .c{position:absolute;right:16mm;width:54mm;font:420 7.6pt/10.8pt A}
.op.dk{color:#15191B}a{color:inherit;text-decoration:none}.lg{display:flex;flex-wrap:wrap;gap:1mm 4mm;font:420 7.8pt/10.5pt A;color:#3C464B}
.full .ov{position:absolute}.pt{display:grid;grid-template-columns:repeat(4,1fr);gap:4.5mm 3.4mm}.pt h4{font-size:8pt;line-height:9.8pt;margin-top:1.4mm}.pt p{font:400 7pt/9pt A;color:#59636A;margin:0 0 1mm}
"""
class Doc:
    def __init__(s,toc=None): s.pages=[];s.toc=[];s.fl=[];s.old=toc or {};s.ch='';s.c=Counter();s.ids={}
    def no(s): return len(s.pages)+1
    def add(s,html,cls='',plain=False):
        n=s.no();hd='' if plain else f'<div class="rh"><span>{s.ch}</span></div><div class="ft"><span>Satellite-Guided Forest Restoration Planning, Sabarkantha Forest Division</span><b>{n}</b></div>'
        s.pages.append(f'<section class="pg {cls}" id="pg{n}">{html}{hd}</section>')
    def body(s,html): s.add(f'<div class="b">{html}</div>')
    def h(s,no,title,lvl=2,big=True):
        s.toc.append((lvl,no,title,s.no()));return f'<h2 id="s{no}"><i>{no}</i>{title}</h2>' if big else f'<h3 id="s{no}">{no} {title}</h3>'
    def cap(s,kind,key,text,cls=None):
        c={'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8}.get(s.cn,s.cn);s.c[(kind,c)]+=1;lab=f'{kind} {c}.{s.c[(kind,c)]}';s.ids[key]=lab;short=re.sub('<[^>]+>','',text).split('. ')[0].rstrip('.')
        
        if len(short)>46:
            q=re.split(r'(?<=.{18})[:,;] | \(',short);short=q[0]
        s.fl.append((kind,lab,short,s.no()));return f'<p class="{cls or ("tc" if kind=="Table" else "fc")}"><b>{lab}.</b> {text}</p>'
    def fig(s,key,inner,text): return f'<div class="fig">{inner}{s.cap("Figure",key,text)}</div>'
    def tab(s,key,text,inner): return f'{s.cap("Table",key,text)}{inner}'
    def r(s,key): return s.ids.get(key) or s.old.get(key,'?')
def side(h,*ps,k=''): return f'<div class="sd {k}"><h4>{h}</h4>'+''.join(f'<p>{p}</p>' for p in ps)+'</div>'
def g(l,r): return f'<div class="g"><div>{l}</div><div>{r}</div></div>'
def ps(*a): return ''.join(f'<p>{x}</p>' for x in a)
def ul(*a,t='ul'): return f'<{t}>'+''.join(f'<li>{x}</li>' for x in a)+f'</{t}>'
def table(head,rows,right=(),total=False,w=None):
    c=lambda i:' class="r"' if i in right else ''
    cg='' if not w else '<colgroup>'+''.join(f'<col style="width:{x}%">' for x in w)+'</colgroup>'
    o=f'<table>{cg}<thead><tr>'+''.join(f'<th{c(i)}>{h}</th>' for i,h in enumerate(head))+'</tr></thead><tbody>'
    for j,r in enumerate(rows): o+=('<tr class="t">' if total and j==len(rows)-1 else '<tr>')+''.join(f'<td{c(i)}>{x}</td>' for i,x in enumerate(r))+'</tr>'
    return o+'</tbody></table>'
sw=lambda c:f'<span class="sw" style="background:{c}"></span>'
def legend(items): return '<div class="lg">'+''.join(f'<span>{sw(c)}{t}</span>' for c,t in items)+'</div>'
# ---------------------------------------------------------------- svg (mm units)
PT=.3528
def T(x,y,s,sz=7.8,a='start',c=INK,w=430,rot=None,ex=''): return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz*PT:.3f}" text-anchor="{a}" fill="{c}" font-weight="{w}"{f" transform=\"rotate({rot} {x:.2f} {y:.2f})\"" if rot is not None else ""} {ex}>{s}</text>'
def Rc(x,y,w,h,c,ex=''): return f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(w,0):.2f}" height="{max(h,0):.2f}" fill="{c}" {ex}/>'
def L(x1,y1,x2,y2,c=LT,w=.15,ex=''): return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" {ex}/>'
def svg(w,h,*b): return f'<svg viewBox="0 0 {w} {h}" style="aspect-ratio:{w}/{h}">'+''.join(b)+'</svg>'
def hbars(items,w,lab=48,row=6.6,bar=3.6,fmt=n0,mx=None,note=None):
    mx=mx or max(v for _,v,_ in items);o=[];W=w-lab-(note or 16)
    for i,(t,v,c) in enumerate(items):
        y=i*row;o+=[T(0,y+bar*.5+1.05,t,8),Rc(lab,y+.2,max(W*v/mx,.35),bar,c),T(lab+W*v/mx+1.4,y+bar*.5+1.05,fmt(v),8,w=600)]
    return svg(w,len(items)*row,*o)
def stack(vals,x,y,w,h,cols,gap=.35,lab=None,tot=None,tc=None):
    t=tot or sum(vals);o=[];cx=x
    for i,(v,c) in enumerate(zip(vals,cols)):
        ww=w*v/t
        if ww>0: o.append(Rc(cx,y,max(ww-gap,.1),h,c))
        if lab and ww>lab: o.append(T(cx+ww/2-gap/2,y+h/2+1,n0(v),7.2,'middle',(tc[i] if tc else INK if i in(2,3,4,6) else '#fff'),560))
        cx+=ww
    return ''.join(o)
def hist(vals,lo,hi,n,x,y,w,h,col,brk=None,cols=None,mx=None):
    H,E=np.histogram(vals,n,(lo,hi));m=mx or H.max();o=[];bw=w/n
    for i,v in enumerate(H):
        c=col if cols is None else cols[int(np.searchsorted(brk,(E[i]+E[i+1])/2))]
        o.append(Rc(x+i*bw,y+h-h*v/m,bw-.18,h*v/m,c))
    o.append(L(x,y+h,x+w,y+h,INK,.25));return ''.join(o),m
def pmm(X,Y,b=PG,W=210,H=297): return (X-b[0])/(b[2]-b[0])*W,(b[3]-Y)/(b[3]-b[1])*H
def setcn(d,c): d.cn=c;return ''
