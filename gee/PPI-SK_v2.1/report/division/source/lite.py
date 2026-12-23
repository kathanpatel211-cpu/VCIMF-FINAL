# smaller pictures for the phone copy
from PIL import Image;import glob,os
from concurrent.futures import ThreadPoolExecutor
h=open('out/report.html').read();os.makedirs('out/imgl',exist_ok=True)
def f(p):
    if 'img/'+os.path.basename(p) not in h: return
    i=Image.open(p);q='out/imgl/'+os.path.basename(p);s=.62 if max(i.size)>900 else 1
    if i.width*s<620: s=min(1,620/i.width)
    if s<1:i=i.resize((round(i.width*s),round(i.height*s)),3)
    i.save(q,**({'quality':74} if p.endswith('jpg') else {'optimize':True}))
list(ThreadPoolExecutor(4).map(f,glob.glob('out/img/*.*')))
open('out/report_lite.html','w').write(h.replace('img/','imgl/'))
