from pathlib import Path
from collections import Counter,defaultdict
import json,hashlib,struct
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_MODERN_EXPANDED_COLUMN_RECEIPT.json';d=json.loads(s.read_text())
assert sha(p/'MODERN_GRID_PLAN.json')==d['plan_sha256'] and sha(p/'grid.tsv')==d['grid_sha256']
reg={int(k):v['category']for k,v in d['native_encountered_state_registry'].items()}
assert reg=={0:'air',1:'solid',89:'water',105:'lava',8667:'solid',11211:'solid'}
def metrics(seq,y):
 c=Counter(reg[x] for x in seq); ys=[i+y for i,x in enumerate(seq)if reg[x]=='solid']
 return {k:c[k]for k in ('air','water','lava','solid','other')}|{'solid_min_y':min(ys)if ys else None,'solid_max_y':max(ys)if ys else None}
key=lambda r:(r['seed'],r['dimension'],r['x'],r['z'])
data={};totalbytes=0
for r in d['native_rows']:
 ident=(r['condition'],*key(r));assert ident not in data
 f=p/r['raw_file'];b=f.read_bytes();assert sha(f)==r['raw_sha256'] and len(b)==4*r['dimension_height'];a=struct.unpack('>'+str(r['dimension_height'])+'I',b);totalbytes+=len(b)
 assert {str(k):v for k,v in Counter(a).items()}==r['raw_id_counts']
 mi=r['dimension_min_y'];lo=r['native_returned_min_y']-mi;hi=lo+r['native_returned_height'];assert 0<=lo<hi<=len(a)
 full=metrics(a,mi);act=metrics(a[lo:hi],mi+lo)
 for z,q in [(full,r['full_dimension_metrics']),(act,r['active_noise_metrics'])]:
  assert all(q[k]==v for k,v in z.items() if k not in ('solid_min_y','solid_max_y'))
  for k in ('solid_min_y','solid_max_y'):
   assert q[k]==z[k]
 assert len(a)-len(a[lo:hi])==r['native_accessor_padding_air_count'] and all(x==0 for x in a[:lo]+a[hi:])
 data[ident]=(a,r)
assert len(data)==3120 and totalbytes==3727360
diffcount=0;changed=0;totals=defaultdict(Counter)
for r in d['paired_rows']:
 k=key(r);a,ra=data['debug_control',*k];b,rb=data['farlands_debug',*k]
 c=sum(x!=y for x,y in zip(a,b));assert len(a)==len(b) and c==r['raw_state_change_count'] and (c==0)==r['raw_exact_equal']
 assert ra['raw_sha256']==r['control_raw_sha256'] and rb['raw_sha256']==r['farlands_raw_sha256']
 diffcount+=c;changed+=bool(c)
 sa=ra['active_noise_metrics']['solid'];sb=rb['active_noise_metrics']['solid']
 z=totals[r['dimension']];z['pairs']+=1;z['changed']+=bool(c);z['solid_to_zero']+=sa>0 and sb==0;z['zero_to_solid']+=sa==0 and sb>0
assert (len(d['paired_rows']),changed,diffcount)==(1560,866,76512)
assert [totals[k]['solid_to_zero']for k in ('overworld','the_nether','the_end')]==[351,192,97]
assert totals['the_end']['zero_to_solid']==67
r=[x for x in d['paired_rows']if x['seed']==20261230 and x['dimension']=='overworld' and x['axis']=='NEG_Z' and x['radius'] in (3000000,3200000)]
r=sorted(r,key=lambda t:t['radius']);assert [x['native_farlands_active']['solid']for x in r]==[0,299] and [x['native_control_active']['solid']for x in r]==[121,217]
out={'source_sha256':sha(s),'native_columns_checked':3120,'exact_raw_bytes_checked':totalbytes,'paired_coordinates':1560,'changed_pairs':changed,'equal_pairs':1560-changed,'changed_state_positions':diffcount,'by_dimension':{k:dict(v) for k,v in totals.items()},'seed20261230_negative_z_reappearance':[0,299],'scope':'Independent big-endian uint32 raw sample check on matched debug master toggle-only base columns. Native active interval and fallback distinguished, no full generation, view, or universal endpoint.'}
(p/'ROOT_MODERN_EXPANDED_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
