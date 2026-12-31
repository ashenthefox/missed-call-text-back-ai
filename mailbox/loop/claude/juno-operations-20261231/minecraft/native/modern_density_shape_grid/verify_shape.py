#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,collections,sys
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent/'modern_column_chunk_bridge'; Q=B/'NATIVE_DENSITY_VOLUME_ISOLATION_RECEIPT.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Q)=='b161dae7b3d7bb2fdbdfa79ecc51cdeade02fdc706f3731cf0442a17d5ac051c'
plan=json.loads((P/'PLAN.json').read_text());W=plan['width_x'];Z=plan['anchor_z'];D=P/'forward';C=P/'reverse'
def log(path):
 lines=[l.split('[STDOUT]: ')[-1] for l in path.read_text().splitlines()];return [l for l in lines if l.startswith(('META,','ROW,','NODE,','GRAPH_END,')) or l=='PASS']
L=log(P/'forward.log');assert L[-1]=='PASS'
assert sum(x.startswith('ROW,') for x in L)==50
shape={};graph=[];files={};raws={}
def raw(name):
 p=D/name;assert p.stat().st_size==1536;a=np.fromfile(p,'>u4');files[name]={'sha256':sha(p),'bytes':p.stat().st_size}
 if len(sys.argv)>1:assert p.read_bytes()==(C/name).read_bytes()
 return a
def metrics(d):
 n=d.view('>f4');finite=np.isfinite(n);nan=np.isnan(n);a={'nan':int(nan.sum()),'inf':int(np.isinf(n).sum()),'positive_finite':int((finite&(n>0)).sum()),'negative_finite':int((finite&(n<0)).sum()),'zero_finite':int((finite&(n==0)).sum()),'nan_bits':[f'{int(v):08x}' for v in np.unique(d[nan])]}
 assert sum(a[k] for k in ['nan','inf','positive_finite','negative_finite','zero_finite'])==384
 return a
for line in L:
 if line.startswith('ROW,'):
  _,tag,nn=line.split(',');z,dims=tag.split('_');z=int(z);wx,wz=map(int,dims.split('x'));assert z in Z and wx in W and wz in W
  a=raw(tag+'.density');s=raw(tag+'.states');m=metrics(a);assert m['nan']==int(nn);raws[z,wx,wz]=(a,s)
  assert set(np.unique(s))<={0,1,89,105};assert (s==1).sum()==m['positive_finite']
  shape[z,wx,wz]={'z':z,'width_x':wx,'width_z':wz,**m,'state_ids':{str(int(v)):int(n) for v,n in zip(*np.unique(s,return_counts=True))}}
 elif line.startswith('NODE,'):
  _,i,path,cl,d,n1,n16,ch=line.split(',');i=int(i);one,wide=raw(f'graph_{i}_1.density'),raw(f'graph_{i}_16.density');m1,m16=metrics(one),metrics(wide);assert m1['nan']==int(n1) and m16['nan']==int(n16)
  graph.append({'index':i,'path':path,'class':cl,'depth':int(d),'direct_reflected_child_count':int(ch),'one_by_one':m1,'sixteen_by_sixteen':m16,'differing_raw_float_bits':int((one!=wide).sum())})
assert len(shape)==50 and len(graph)>0 and len(graph)<=48
assert len({p.name for p in D.glob('*')})==len(files)
for z in Z:
 for w in [1,16]:
  for suffix,i in [('density',0),('states',1)]:
   x=np.fromfile(B/'volume_isolation'/f'{z}_{w}_empty.{suffix}','>u4');assert np.array_equal(x,raws[z,w,w][i])
for z in Z:
 for wx in W:
  for wz in W:
   a,s=raws[z,wx,wz];p=shape[z,wx,wz]
   p['density_bits_differences_vs_1x1']=int((a!=raws[z,1,1][0]).sum());p['state_id_differences_vs_1x1']=int((s!=raws[z,1,1][1]).sum())
   p['density_bits_differences_vs_16x16']=int((a!=raws[z,16,16][0]).sum());p['state_id_differences_vs_16x16']=int((s!=raws[z,16,16][1]).sum())
target=P/'NATIVE_DENSITY_SHAPE_GRID_RECEIPT.json'
r={'scope':'Pure native sampleVolume fixed flags, seed, coordinate, Y range, Beardifier.EMPTY, Blender.empty; 50 tested horizontal shape cases. Graph nodes independently sampled; not profiler trace, not proof of first executed operation, no game/world/render claim.','parent_volume_receipt_sha256':sha(Q),'source_sha256':sha(P/'DensityShapeGrid.java'),'plan_sha256':sha(P/'PLAN.json'),'verifier_sha256':sha(P/'verify_shape.py'),'raw_files':files,'shape_rows':list(shape.values()),'graph_nodes':graph,'graph_end_line':next(l for l in L if l.startswith('GRAPH_END,')),'cold_reverse':None}
if len(sys.argv)>1:
 assert sorted(L)==sorted(log(P/'reverse.log'));assert len(list(C.glob('*')))==len(files)
 r['cold_reverse']={'exact_raw_files':len(files),'exact_bytes':sum(x['bytes'] for x in files.values()),'exact_canonical_log_rows':len(L)}
target.write_text(json.dumps(r,indent=2)+'\n')
for z in Z:
 print('NAN MATRIX',z, 'X rows / Z cols')
 for wx in W:print(wx,[shape[z,wx,wz]['nan'] for wz in W])
 print('STATE SOLID MATRIX')
 for wx in W:print(wx,[shape[z,wx,wz]['state_ids'].get('1',0) for wz in W])
for n in graph:print(n['path'],n['class'].split('$')[-1],n['one_by_one']['nan'],n['sixteen_by_sixteen']['nan'],n['direct_reflected_child_count'])
