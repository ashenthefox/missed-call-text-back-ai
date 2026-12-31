#!/usr/bin/env python3
import hashlib,json,collections,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; G=P.parent/'modern_expanded_column_sweep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=G/'NATIVE_MODERN_EXPANDED_COLUMN_RECEIPT.json';assert sha(parent)=='ffa5113675101d598a72c651c14d9081ee52a9eaa62033d32677c4ebb8579e47'
official=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(official)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
plan=json.loads((P/'PLAN.json').read_text());assert plan['seed']==20261230 and plan['chunk_origins']==[[0,-3000000],[0,-3200000]]
H=384;Y=np.arange(-64,320); stages=['fill','surface','carvers'];conds=plan['conditions']
def metrics(a,meta):
 masks={k:np.isin(a,[i for i,m in meta.items() if m['category']==k]) for k in ['air','water','lava','solid','other']}
 assert np.all(sum(m.astype(np.int8) for m in masks.values())==1)
 top=np.where(masks['solid'],Y,-65).max(axis=-1);low=np.where(masks['solid'],Y,320).min(axis=-1)
 d={k:int(v.sum()) for k,v in masks.items()}
 d['solid_min_y']=int(low.min()) if d['solid'] else None;d['solid_max_y']=int(top.max()) if d['solid'] else None
 if a.ndim==3:d['columns_without_solid']=int((top==-65).sum());d['column_count']=256
 d['native_fluid_nonempty']=int(np.isin(a,[i for i,m in meta.items() if not m['fluid_empty']]).sum())
 return d
def move(a,b,meta):
 delta=a!=b
 return {'state_id_differences':int(delta.sum()),'category_differences':int(sum((np.isin(a,[i for i,m in meta.items() if m['category']==k]) & ~np.isin(b,[i for i,m in meta.items() if m['category']==k])).sum() for k in ['air','water','lava','solid','other'])),'y_differences':[int(y) for y in Y[np.any(delta,axis=(0,1)) if a.ndim==3 else delta]]}
def runs(a,meta):
 starts=np.r_[0,np.where(a[1:]!=a[:-1])[0]+1];ends=np.r_[starts[1:],len(a)]
 return [{'id':int(a[i]),'block':meta[int(a[i])]['block'],'category':meta[int(a[i])]['category'],'y0':int(i-64),'y1':int(j-65)} for i,j in zip(starts,ends)]
def process(cond,root):
 logs=(root/f'{cond}.log').read_text().splitlines();meta={};rows={};lines=[l.split('[STDOUT]: ')[-1] for l in logs if l.split('[STDOUT]: ')[-1].startswith(('META,','ROW,','STATE,','PASS'))]
 assert lines[-1]=='PASS'
 for l in lines:
  if l.startswith('META,'):
   data=l.split(',');assert data[1:4]==['20261230','true',str(cond=='farlands_debug').lower()] and data[5:7]==['-64','384']
  elif l.startswith('STATE,'):
   _,i,s=l.split(',',2);block,air,water,lava,solid,empty=s.rsplit(':',5)
   assert all(v in ('true','false') for v in [air,water,lava,solid,empty])
   meta[int(i)]={'block':block,'category':'air' if air=='true' else 'water' if water=='true' else 'lava' if lava=='true' else 'solid' if solid=='true' else 'other','fluid_empty':empty=='true'}
  elif l.startswith('ROW,'):
   _,stage,x,z,n,h=l.split(',');rows[(stage,int(x),int(z))]=(int(n),h)
 assert len(rows)==10
 arrays={};sources={}
 for (stage,x,z),(n,h) in rows.items():
  p=root/cond/f'{x}_{z}_{stage}.states';assert p.stat().st_size==n and sha(p)==h
  a=np.fromfile(p,dtype='>u4').reshape((16,16,H) if stage in stages else (H,));assert set(map(int,np.unique(a)))<=set(meta)
  arrays[stage,x,z]=a;sources[p.name]={'sha256':h,'bytes':n}
 return arrays,meta,sources,sorted(lines)
allm={};allarr={};alllogs={};allsources={}
for cond in conds:
 a,m,s,l=process(cond,P);allarr[cond]=a;alllogs[cond]=l;allsources[cond]=s
 for i,v in m.items():assert i not in allm or allm[i]==v;allm[i]=v
rows=[];pair=[]
for cond in conds:
 a=allarr[cond]
 for x,z in plan['chunk_origins']:
  p=G/cond/f'20261230_overworld_{x}_{z}.states'
  anchor=a['base_local0',x,z];assert p.read_bytes()==anchor.tobytes()
  case={'condition':cond,'x':x,'z':z,'parent_anchor_match':True,'parent_anchor_sha256':sha(p),'chunks':{},'columns':{}}
  for stage in stages:case['chunks'][stage]=metrics(a[stage,x,z],allm)
  case['chunk_transitions']={s+'→'+t:move(a[s,x,z],a[t,x,z],allm) for s,t in zip(stages,stages[1:])}
  for k in [0,8]:
   cols={'base':a[f'base_local{k}',x,z],**{s:a[s,x,z][k,k,:] for s in stages}}
   case['columns'][str(k)]={'world_x':x+k,'world_z':z+k,'metrics':{s:metrics(v,allm) for s,v in cols.items()},'runs':{s:runs(v,allm) for s,v in cols.items()},'transitions':{s+'→'+t:move(cols[s],cols[t],allm) for s,t in zip(cols,list(cols)[1:])}}
  rows.append(case)
for x,z in plan['chunk_origins']:
 for s in stages:pair.append({'x':x,'z':z,'stage':s,'off_to_on':move(allarr[conds[0]][s,x,z],allarr[conds[1]][s,x,z],allm)})
base={'scope':'Actual direct native getBaseColumn, noise doFill, buildSurface, generateCarvers in isolated ProtoChunk; no structures, features, lighting or loaded world. Anchor local(0,0) matches frozen raw parent; local(8,8) is separate interior control. No rendering or traversal claim. Native solid state predicate, other nonfluid categories separate.','official_server_class_sha256':sha(official),'parent_receipt_sha256':sha(parent),'plan_sha256':sha(P/'PLAN.json'),'source_sha256':sha(P/'ModernChunkBridge.java'),'verifier_sha256':sha(P/'verify_bridge.py'),'sources':allsources,'state_flags':allm,'rows':rows,'paired_stage_differences':pair}
if len(sys.argv)>1:
 C=Path(sys.argv[1]);cl={}
 for cond in conds:
  a,m,s,l=process(cond,C);assert s==allsources[cond] and l==alllogs[cond]
  assert all(np.array_equal(a[k],allarr[cond][k]) for k in a);cl[cond]={'raw_files_equal':len(a),'raw_bytes_equal':sum(x.nbytes for x in a.values()),'canonical_log_rows_equal':len(l)}
 base['cold_reverse_replay']=cl
(P/'NATIVE_COLUMN_CHUNK_BRIDGE_RECEIPT.json').write_text(json.dumps(base,indent=2)+'\n')
for r in rows:
 print(r['condition'],r['z'],'anchor',[(s,m['solid'],m['air'],m['water'],m['lava'],m['solid_max_y']) for s,m in r['columns']['0']['metrics'].items()],'chunk',[(s,m['solid'],m['columns_without_solid']) for s,m in r['chunks'].items()])
