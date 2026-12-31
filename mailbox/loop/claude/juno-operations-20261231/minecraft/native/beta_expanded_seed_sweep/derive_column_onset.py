#!/usr/bin/env python3
"""Exact first sampled solid top column in continuous 176x16 onset strips; not analytic overflow onset."""
import pathlib,hashlib,json,collections
import numpy as np
P=pathlib.Path(__file__).resolve().parent;prior=P/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(prior)=='1bb260a63bfff1b75a79618dda9450e357dc9759ca4547ccecb2be82db05b80d'
q=json.loads(prior.read_text());solid=[int(k) for k,v in q['native_id_material_flags'].items() if v.split(':')[1]=='true']
rows=[]
for seedAxis in q['per_seed_axis']:
 seed,axis=seedAxis['seed'],seedAxis['axis'];r=[r for r in q['rows'] if r['seed']==seed and r['axis']==axis and r['phase']=='ONSET_WINDOW'];assert len(r)==11
 strip={}
 for x in r:
  p=P/x['raw_file'];assert sha(p)==x['raw_sha256'];a=np.fromfile(p,np.uint8).reshape(16,16,128)
  top=np.where(np.isin(a,solid),np.arange(128)[None,None,:],-1).max(axis=2)
  for lx in range(16):
   for lz in range(16):
    wx=x['cx']*16+lx;wz=x['cz']*16+lz
    along,transverse=(wx,wz) if axis.endswith('X') else (wz,wx)
    assert (along,transverse) not in strip and 0<=transverse<16;strip[along,transverse]=int(top[lx,lz])
 alongs=sorted({a for a,t in strip},key=abs)
 assert len(alongs)==176 and len(strip)==2816 and all(abs(y-x)==1 for x,y in zip(alongs,alongs[1:]))
 first={}
 for threshold in (120,127):
  a=next((a for a in alongs if any(strip[a,t]>=threshold for t in range(16))),None);assert a is not None
  ti=[t for t in range(16) if strip[a,t]>=threshold]
  before=alongs[alongs.index(a)-1];assert not any(strip[before,t]>=threshold for t in range(16))
  first[str(threshold)]={'first_axis_coordinate':a,'any_tall_transverse_coordinates':ti,'before_axis_coordinate':before,'before_max_solid_top':max(strip[before,t] for t in range(16)),'first_max_solid_top':max(strip[a,t] for t in range(16))}
 assert first['120']['first_axis_coordinate']==first['127']['first_axis_coordinate']
 rows.append({'seed':seed,'axis':axis,'strip_axis_range_inclusive':[min(alongs),max(alongs)],'perpendicular_range_inclusive':[0,15],'first_sampled':first,'axis_profile_max_top':[{'axis_coordinate':a,'max_solid_top':max(strip[a,t] for t in range(16)),'columns_ge120':sum(strip[a,t]>=120 for t in range(16)),'columns_at127':sum(strip[a,t]==127 for t in range(16))} for a in alongs]})
dist=collections.Counter(r['first_sampled']['120']['first_axis_coordinate'] for r in rows)
assert dist=={12550821:14,12550825:2,-12550825:15,-12550831:1}
out={'scope':'Independent exact native raw strip analysis; continuous 11 chunks by 16 perpendicular columns on each sampled signed axis and seed. First solid top≥120 or y127 among this sampled strip only, not analytic overflow threshold or visual onset, not universal outside sampled strips/seeds.','prior_expanded_receipt_sha256':sha(prior),'source_sha256':sha(P/'derive_column_onset.py'),'seed_axis_strips':32,'axis_block_positions_per_strip':176,'native_columns_reanalyzed':32*176*16,'first_threshold_counts':dict(sorted(dist.items())),'rows':rows}
(P/'NATIVE_BETA_COLUMN_ONSET_ADDENDUM.json').write_text(json.dumps(out,indent=2)+'\n');print(out['first_threshold_counts'])
