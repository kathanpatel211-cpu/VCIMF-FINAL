import json,re,fitz
m=json.load(open('out/meta.json'));toc=m['toc'] if isinstance(m,dict) else m
d=fitz.open('out/raw.pdf')
import html
o=[];prev=0
for l,no,t,p,*_ in toc:
    l=min(l,prev+1);prev=l;t=html.unescape(re.sub('<[^>]+>',' ',t));o.append([l,f'{no}  {t}'.strip(),int(p)])
d.set_toc(o)
d.set_metadata({'title':'Satellite-Guided Forest Restoration Planning for Sabarkantha Forest Division: Project Report','author':'Sabarkantha Forest Division, Gujarat Forest Department','subject':'Forest Restoration Priority and Intervention Model (FRPIM), seven ranges','keywords':'forest restoration, Sabarkantha, FRPIM, VanDrishti','creator':'','producer':''})
d.set_page_labels([])
a='out/FRPIM_Project_Report_Sabarkantha_Division.pdf';d.save(a,garbage=4,deflate=True,use_objstms=1)
b=a.replace('.pdf','_phone.pdf');e=fitz.open('out/raw_lite.pdf');e.set_toc(o);e.set_metadata(d.metadata);e.save(b,garbage=4,deflate=True,use_objstms=1)
import os
print([round(os.path.getsize(x)/1e6,1) for x in (a,b)],len(d),{(round(p.rect.width*.3528),round(p.rect.height*.3528)) for p in d})
t='\n'.join(p.get_text() for p in d)
for w in ['undefined','NaN','??']:
    for i in [x.start() for x in re.finditer(re.escape(w),t)][:3]: print(w,'|',repr(t[max(0,i-40):i+40]))
print('? uses',set(re.findall(r'(?:page|Figure|Table|Section) \?',t)))
print('links',sum(len(p.get_links()) for p in d),'toc',len(o),d.get_toc()[:4],{f[3] for p in d for f in p.get_fonts()})
bad=[(p.number+1) for p in d for l in p.get_links() if l['kind']==fitz.LINK_GOTO and l['page']<0];print('bad',bad)
