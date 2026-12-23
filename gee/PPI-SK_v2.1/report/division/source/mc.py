import json,sys,time
src=open('/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/tools/frpim_score_local.py').read()
a="    for i, p in enumerate(ret):\n        lo, hi = int(pmin[i]), int(pmax[i])\n"; assert src.count(a)==1
src=src.replace(a,a+"        p['_nc']=[int(ncount[c][i]) for c in range(1,6)]\n")
g={'__name__':'x','__file__':'/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/tools/frpim_score_local.py'}; exec(compile(src,'s','exec'),g)
sd=sys.argv[1]; gj=json.load(open(f'../sd1/prep_SD{sd}.geojson')); t=time.time(); g['score'](gj['features'],None,None)
json.dump({f['properties']['block_id']:[f['properties']['_nc'],f['properties']['stability_p12']] for f in gj['features'] if '_nc' in f['properties']},open(f'mc{sd}.json','w')); print(sd,time.time()-t)
