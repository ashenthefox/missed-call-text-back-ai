"""Independent saved raw array stage transitions and exact parent initial-fill binding; no FULL/client."""
from pathlib import Path
import json,hashlib,struct,collections,csv
p=Path(__file__).resolve().parent;parent=p.parent/'modern_axis_higher_level_bridge';s=parent/'NATIVE_AXIS_HIGHER_LEVEL_BRIDGE_RECEIPT.json';pr=json.loads(s.read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
plan=list(csv.DictReader((p/'PLAN.tsv').open(),delimiter='\t'));assert len(plan)==7
def registry(f):
 states={};meta=None;rows={}
 for l in f.read_text().splitlines():
  z=l.split('[STDOUT]: ')[-1].split(',')
  if z[0]=='STATE':states[int(z[1])]=z[2].split(':')
  elif z[0]=='META':meta=z[1:]
  elif z[0]=='ANCHOR':rows[z[1]]=z[2:]
 assert meta and states and len(rows)==7
 return states,meta,rows
def classes(st):
 out={}
 for k,s in st.items():
  assert len(s)==7
  out[k]='air' if s[2]=='true' else 'water' if s[3]=='true' else 'lava' if s[4]=='true' else 'solid' if s[5]=='true' else 'other'
 return out
def vals(b):return tuple(v[0]for v in struct.iter_unpack('>I',b))
def trans(a,b,cls):
 changed=collections.Counter((x,y)for x,y in zip(a,b)if x!=y)
 return {'raw_changes':sum(changed.values()),'solid_added':sum(n for (x,y),n in changed.items()if cls[x]!='solid'and cls[y]=='solid'),'solid_removed':sum(n for (x,y),n in changed.items()if cls[x]=='solid'and cls[y]!='solid')}
o={};total=0;bytes_checked=0
for mode,parentmode in [('on','on_exact'),('off','off')]:
 st,meta,rows=registry(p/(mode+'.log'));st2,m2,r2=registry(p/(mode+'_cold.log'));assert (st,meta,rows)==(st2,m2,r2)
 assert meta[:2]==['true','true'if mode=='on'else'false']
 cls=classes(st);pr0={q['id']:q for q in pr['runs'][parentmode]['rows']}
 for z in plan:
  id=z['seed']+'_'+z['x']+'_'+z['z'];a=rows[id];q=pr0[id]
  assert a[-3:]==[q['actual_layer30_bits'],q['actual_layer31_bits'],q['native_jagged_stack_bits']]and z['category']==q['category']
  raw={}
  for phase in ('fill','surface','carvers'):
   f=p/mode/(id+'.'+phase);g=p/(mode+'_cold')/f.name;raw[phase]=f.read_bytes();assert len(raw[phase])==98304*4 and g.read_bytes()==raw[phase];total+=1;bytes_checked+=len(raw[phase])
  assert sha(p/mode/(id+'.fill'))==q['raw']['fill'] and raw['fill']==(parent/parentmode/(id+'.fill')).read_bytes()
  vv={k:vals(b)for k,b in raw.items()};counts={k:dict(collections.Counter(cls[x]for x in v))for k,v in vv.items()}
  d={'phase_counts':counts,'fill_surface':trans(vv['fill'],vv['surface'],cls),'surface_carvers':trans(vv['surface'],vv['carvers'],cls),'raw_sha':{k:hashlib.sha256(b).hexdigest()for k,b in raw.items()},'category':q['category']}
  o.setdefault(id,{})[mode]=d
assert total==42 and bytes_checked==16515072
for id,r in o.items():
 a,b=r['on'],r['off']
 if not a['category'].startswith('finite')and a['category']!='ordinary':
  assert len(set(a['raw_sha'].values()))==1 and all(c.get('solid',0)==0 for c in a['phase_counts'].values())
  assert b['phase_counts']['fill'].get('solid',0)>0
 else:assert a['raw_sha']==b['raw_sha']
out={'prior_higher_source_sha256':sha(s),'actual_stage_arrays':total,'raw_forward_bytes':bytes_checked,'all_cold_arrays_exact':True,'all14_initial_fill_arrays_exact_parent':True,'paired_anchor_count':7,'on_selected_nonfinite_zero_solid_all_three_phases':sum(not q['on']['category'].startswith('finite')and q['on']['category']!='ordinary'for q in o.values()),'rows':o,'scope':'Independent raw initial fill/surface/carver arrays, selected exact anchors and isolated null WorldGenRegion carvers. No features/light/FULL/world/client or universal implication.'}
(p/'ROOT_AXIS_SURFACE_CARVER_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='rows'})
