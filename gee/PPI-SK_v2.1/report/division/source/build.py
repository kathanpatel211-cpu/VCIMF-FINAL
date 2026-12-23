import sys,json,re,os,subprocess
from lib import *
import lib
def run(old):
    d=Doc();d.pgs={};d.oldtoc=old.get('toc',[]);d.oldfl=old.get('fl',[]);d.old=old.get('ids',{});op=old.get('pg',{})
    d.pg=lambda k:op.get(k,'?')
    import p1,p2,p3
    p1.front(d);p1.contents(d,1);p1.abstract(d);p1.intro(d);p1.lit(d);p2.method(d);p3.method2(d)
    try:
        import p4;p4.rest(d)
    except ModuleNotFoundError as e: print(e)
    cur=None;toc=[]
    for t in d.toc:
        if t[0]==1:cur=t[1]
        toc.append([*t,cur])
    pg={t[1]:t[3] for t in toc};pg.update(d.pgs)
    return d,dict(toc=toc,fl=d.fl,ids=d.ids,pg=pg)
o={}
for i in range(3): d,o=run(o)
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Satellite-Guided Forest Restoration Planning, Sabarkantha Forest Division</title><style>'+CSS+'</style></head><body>'+''.join(d.pages)+'</body></html>'
open('out/report.html','w').write(html);json.dump(o,open('out/meta.json','w'));print(len(d.pages),'pages',len(html)//1024,'KB', '? left' if '>?<' in html else '')
