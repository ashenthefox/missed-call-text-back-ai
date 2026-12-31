from pathlib import Path
import json,hashlib,struct,math
from collections import Counter
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_DENSITY_SHAPE_GRID_RECEIPT.json';d=json.loads(s.read_text())
store={};total=0
for n,v in d['raw_files'].items():
 a=p/'forward'/n;b=p/'reverse'/n
 assert a.stat().st_size==v['bytes'] and sha(a)==v['sha256'] and a.read_bytes()==b.read_bytes()
 store[n]=a.read_bytes();total+=v['bytes']
assert len(store)==116 and total==178176
def metrics(b):
 i=struct.unpack('>384I',b);f=struct.unpack('>384f',b)
 c=Counter('nan'if math.isnan(v)else'inf'if math.isinf(v)else'positive_finite'if v>0 else'negative_finite'if v<0 else'zero_finite'for v in f)
 return {k:c[k]for k in ('nan','inf','positive_finite','negative_finite','zero_finite')}|{'nan_bits':sorted({f'{a:08x}'for a,b in zip(i,f)if math.isnan(b)})}
grid={}
for r in d['shape_rows']:
 z,x,y=r['z'],r['width_x'],r['width_z'];pre=f'{z}_{x}x{y}'
 m=metrics(store[pre+'.density'])
 assert all(r[k]==v for k,v in m.items())
 c=Counter(struct.unpack('>384I',store[pre+'.states']));assert {str(k):v for k,v in c.items()}==r['state_ids']
 grid[z,x,y]=(m['nan'],c[1])
for x in (1,2,4,8,16):
 for y in (1,2,4,8,16):
  assert grid[-3000000,x,y]==(320,0) and grid[-3200000,x,y]==((0,299)if x==1 else(320,0))
assert len(grid)==50
for r in d['graph_nodes']:
 i=r['index'];a=store[f'graph_{i}_1.density'];b=store[f'graph_{i}_16.density']
 assert metrics(a)==r['one_by_one'] and metrics(b)==r['sixteen_by_sixteen']
 assert sum(x!=y for x,y in zip(struct.unpack('>384I',a),struct.unpack('>384I',b)))==r['differing_raw_float_bits']
assert len(d['graph_nodes'])==8
out={'source_sha256':sha(s),'exact_native_raw_files_cold_equal':len(store),'raw_bytes_checked':total,'shape_cases':50,'graph_nodes':8,'far_anchor_x1_all_z_widths':{'nan':0,'stone':299},'far_anchor_x2_4_8_16_all_z':{'nan':320,'stone':0},'near_anchor_all_widths':{'nan':320,'stone':0},'scope':'Exact pure native sample shape and separately evaluated reflected expression on one seed/two positions, no universal cause or actual terrain render.'}
(p/'ROOT_DENSITY_SHAPE_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
