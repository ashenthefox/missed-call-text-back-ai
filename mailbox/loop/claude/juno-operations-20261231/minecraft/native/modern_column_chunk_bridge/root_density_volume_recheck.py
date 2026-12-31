from pathlib import Path
import json,hashlib,struct,math
from collections import Counter
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_DENSITY_VOLUME_ISOLATION_RECEIPT.json';d=json.loads(s.read_text())
prior=p/'NATIVE_COLUMN_CHUNK_BRIDGE_RECEIPT.json';assert sha(prior)==d['parent_bridge_receipt_sha256']
arr={};z=0
for r in d['rows']:
 k=(r['z'],r['width_x_and_z'],r['beardifier']);state=p/r['files']['states']['file'];den=p/r['files']['density']['file']
 for f,n in [(state,'states'),(den,'density')]:assert sha(f)==r['files'][n]['sha256'] and f.stat().st_size==r['files'][n]['bytes'];z+=f.stat().st_size
 b=den.read_bytes();ints=struct.unpack('>384I',b);floats=struct.unpack('>384f',b)
 c=Counter('nan'if math.isnan(v)else'infinity'if math.isinf(v)else 'positive_finite'if v>0 else 'negative_finite'if v<0 else 'zero_finite'for v in floats)
 for name in ('nan','infinity','positive_finite','negative_finite','zero_finite'):assert c[name]==r[name]
 assert sorted({f'{i:08x}'for i,f in zip(ints,floats)if math.isnan(f)})==r['nan_raw_bits_hex']
 vals=struct.unpack('>384I',state.read_bytes());assert {str(k):v for k,v in Counter(vals).items()}==r['state_ids']
 base=(p/'farlands_debug'/f"0_{r['z']}_base_local0.states").read_bytes()
 fill=(p/'farlands_debug'/f"0_{r['z']}_fill.states").read_bytes()[:1536]
 assert sum(a!=b for a,b in zip(vals,struct.unpack('>384I',base)))==r['base_state_id_differences']
 assert sum(a!=b for a,b in zip(vals,struct.unpack('>384I',fill)))==r['fill_state_id_differences']
 if r['width_x_and_z']==1:assert state.read_bytes()==base
 else:assert state.read_bytes()==fill
 arr[k]=(den.read_bytes(),state.read_bytes(),c)
assert len(arr)==8 and z==24576
for x in (-3000000,-3200000):
 for w in (1,16):assert arr[x,w,'null']==arr[x,w,'empty']
for b in ('null','empty'):
 assert arr[-3200000,1,b][2]['positive_finite']==299 and arr[-3200000,1,b][2]['nan']==0
 assert arr[-3200000,16,b][2]['nan']==320 and arr[-3200000,16,b][2]['negative_finite']==64
 assert arr[-3000000,1,b]==arr[-3000000,16,b]
out={'source_sha256':sha(s),'bridge_sha256':sha(prior),'native_float_and_state_raw_files_checked':16,'exact_bytes_checked':z,'controlled_cases':8,'null_empty_exact_matches':4,'far_anchor_width1_positive_finite':299,'far_anchor_width16_nan':320,'root_scope':'Independent raw IEEE754 classification and state-ID comparison against exact prior same-anchor base/fill. Width difference sufficient under actual controlled fixture; internal origin/general applicability and visible client not proven.'}
(p/'ROOT_DENSITY_VOLUME_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
