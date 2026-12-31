"""Separate root raw initial-fill and density check against exact current native receipts."""
from pathlib import Path
import json,hashlib,struct,math,collections
p=Path(__file__).resolve().parent;s=p/'NATIVE_AXIS_HIGHER_LEVEL_BRIDGE_RECEIPT.json';r=json.loads(s.read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def parse(f):
 states={};meta=None
 for l in f.read_text().splitlines():
  z=l.split('[STDOUT]: ')[-1].split(',')
  if z[0]=='STATE':states[int(z[1])]=z[2].split(':')
  elif z[0]=='META':meta=z[1:]
 assert meta and states
 return states,meta
def count_state(ids,states):
 c=collections.Counter()
 for id in ids:
  t=states[id];assert len(t)==7
  c['air' if t[2]=='true' else 'water' if t[3]=='true' else 'lava' if t[4]=='true' else 'solid' if t[5]=='true' else 'other']+=1
 return dict(c)
def count_density(b):
 c=collections.Counter()
 for (v,)in struct.iter_unpack('>f',b):c['NaN'if math.isnan(v)else('+Inf'if v>0 else'-Inf')if math.isinf(v)else'positive'if v>0 else'negative'if v<0 else'zero']+=1
 return dict(c)
matches={};nbytes=0;arrays=0
for mode,rr in r['runs'].items():
 states,meta=parse(p/(mode+'.log'));assert meta==rr['meta'] and sha(p/(mode+'.log'))==rr['log_sha256']
 assert meta[:2]==['true','true'if mode=='on_exact'else'false']
 assert len(rr['rows'])==12
 for q in rr['rows']:
  id=q['id'];seed,x,z=map(int,id.split('_'));raw={}
  for ext,h in q['raw'].items():
   f=p/mode/(id+'.'+ext);g=p/(mode+'_cold')/f.name;v=f.read_bytes();assert sha(f)==h and g.read_bytes()==v;raw[ext]=v;arrays+=1;nbytes+=len(v)
  assert len(raw['density1'])==len(raw['density16'])==len(raw['base'])==384*4 and len(raw['fill'])==16*16*384*4
  assert raw['density1']==raw['density16'] and count_density(raw['density1'])==q['density1']==q['density16']
  off=((x%16)*16+(z%16))*384*4;anchor=raw['fill'][off:off+384*4]
  assert anchor==raw['base']
  for k,bb in [('base',raw['base']),('fill_anchor',anchor),('fill_chunk',raw['fill'])]:
   vals=[z[0]for z in struct.iter_unpack('>I',bb)];assert count_state(vals,states)==q[k]
  matches[mode,id]=q
assert arrays==96 and nbytes==9547776
high=[];finite=[]
for q in r['runs']['on_exact']['rows']:
 other=matches['off',q['id']]
 assert 'NaN'not in other['density1'] and other['fill_chunk'].get('solid',0)>0
 if q['category'].startswith('finite') or q['category']=='ordinary':
  finite.append(q['id']);assert q['raw']==other['raw'] and q['fill_chunk'].get('solid',0)>0
 else:
  assert q['density1']=={'NaN':320,'negative':64}and q['fill_chunk'].get('solid',0)==0
  high.append(q['id'])
assert len(finite)==3 and len(high)==9
o={'source_receipt_sha256':sha(s),'actual_raw_array_checks':arrays,'actual_raw_bytes':nbytes,'paired_anchor_count':12,'all_density_width1_width16_arrays_identical':True,'all_base_and_initial_fill_anchor_arrays_identical':True,'finite_controls_exact_toggle_raw_arrays':finite,'selected_nonfinite_cases_zero_solid_initial_chunk':high,'both_toggle_control_off_all_finite_and_positive_solid':True,'scope':'Independent raw actual pure native higher-density/initial ProtoChunk fill and base-column association within exact selected anchors, no universal necessity/sufficiency, surface/carver/FULL or actual client.'}
(p/'ROOT_AXIS_HIGHER_LEVEL_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
