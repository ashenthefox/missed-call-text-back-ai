#!/usr/bin/env python3
"""Posthoc exact run-length decomposition of the discovered native reappearance pair + farther no-solid control."""
import pathlib,hashlib,json,itertools
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=P/'NATIVE_MODERN_EXPANDED_COLUMN_RECEIPT.json';assert sha(parent)=='ffa5113675101d598a72c651c14d9081ee52a9eaa62033d32677c4ebb8579e47'
q=json.loads(parent.read_text());rows=[]
for r in q['native_rows']:
 if r['seed']!=20261230 or r['dimension']!='overworld' or r['x']!=0 or r['z'] not in (-3000000,-3200000,-12550824):continue
 p=P/r['raw_file'];assert sha(p)==r['raw_sha256'];a=np.fromfile(p,dtype='>u4');assert len(a)==r['dimension_height']==384
 y=r['dimension_min_y'];runs=[]
 for k,g in itertools.groupby(a):
  n=len(list(g));id=int(k);runs.append({'state_id':id,'block':q['native_encountered_state_registry'][str(id)]['block'],'from_y':y,'to_y_inclusive':y+n-1,'count':n});y+=n
 assert y==320 and sum(x['count'] for x in runs)==384
 rows.append({'condition':r['condition'],'seed':r['seed'],'dimension':r['dimension'],'x':r['x'],'z':r['z'],'raw_file':r['raw_file'],'raw_sha256':r['raw_sha256'],'native_active_metrics':r['active_noise_metrics'],'exact_vertical_state_runs':runs})
assert len(rows)==6
d={r['condition']:{} for r in rows}
for r in rows:d[r['condition']][r['z']]=r['native_active_metrics']['solid']
assert d['farlands_debug']=={-3000000:0,-3200000:299,-12550824:0} and d['debug_control']=={-3000000:121,-3200000:217,-12550824:127}
out={'scope':'Posthoc exact vertical state runs for discovered native matched-flag base-column counterexample; isolated axis coordinates only; no claim intervening columns, rendered terrain, visual endpoint or traversal.','parent_receipt_sha256':sha(parent),'source_sha256':sha(P/'derive_reappearance_runs.py'),'rows':rows}
(P/'NATIVE_MODERN_REAPPEARANCE_RUNS_ADDENDUM.json').write_text(json.dumps(out,indent=2)+'\n')
