"""FRPIM v2.2 RUN 2a done locally: merge raw range pieces, convert the old C8 rule to G5, gap-fill by beat mean.
Same rules as RUN 2a in the Earth Engine script (beat mean, else the mean over all blocks, else 0.5).
usage: python3 frpim_prepare_local.py raw_blocks.geojson prepared_blocks.geojson"""
import json, re, sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from frpim_score_local import PARAMS

FILL = PARAMS + ['F5_opt', 'F5_pes']
src, out = sys.argv[1], sys.argv[2]
gj = json.load(open(src)); P = [f['properties'] for f in gj['features']]
for p in P:
    old = p.get('excluded_c8') or 0
    p['grassland_option'] = old if p.get('grassland_option') is None else p['grassland_option']
    p['excluded_c8'] = 0
    fr = p.get('constrained_frac') or 0
    p['net_plantable_ha'] = p['block_area_ha'] * (1 - fr) if int(p['excluded']) == 0 else 0
    p['constraint_reason'] = re.sub('(^|,)C8$', '', str(p.get('constraint_reason')))
    er = p.get('exclusion_reason')
    p['exclusion_reason'] = '' if 'C8' in str('' if er is None else er) else er
beat, allv = defaultdict(list), defaultdict(list)
for p in P:
    for k in FILL:
        if p.get(k) is not None:
            beat[(k, p['beat_id'])].append(float(p[k])); allv[k].append(float(p[k]))
null = defaultdict(int)
for p in P:
    log = []
    for k in FILL:
        if p.get(k) is None:
            b = beat.get((k, p['beat_id']))
            p[k] = sum(b) / len(b) if b else (sum(allv[k]) / len(allv[k]) if allv[k] else 0.5)
            log.append(k); null[k] += 1
    p['gapfilled'] = ','.join(log)
json.dump(gj, open(out, 'w'))
print('blocks', len(P), '| gap-filled values:', {k: v for k, v in null.items() if v})
