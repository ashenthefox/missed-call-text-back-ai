from pathlib import Path
import hashlib,json,struct,math
from collections import Counter
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
chain=p/'NATIVE_OPERAND_CHAIN_RECEIPT.json';leaf=p/'NATIVE_OPERAND_LEAF_RECEIPT.json'
d=json.loads(chain.read_text());v=json.loads(leaf.read_text());assert v['parent_operand_receipt_sha256']==sha(chain)
def kind(i):
 x=struct.unpack('>f',struct.pack('>I',i))[0]
 return 'NaN'if math.isnan(x)else('negative infinity'if x<0 else'positive infinity')if math.isinf(x)else 'finite'
def read(f,n):
 b=f.read_bytes();assert len(b)==n*4;return struct.unpack('>'+str(n)+'I',b)
total=0;nodes=0
for source,data,folder,cold in [(chain,d,'operand_chain','operand_chain_cold'),(leaf,v,'operand_leaf','operand_leaf_cold')]:
 for file,m in data['raw_files'].items():
  f=p/folder/file;g=p/cold/file
  assert f.stat().st_size==m['bytes'] and sha(f)==m['sha256'] and f.read_bytes()==g.read_bytes();total+=m['bytes']
 for r in data['nodes']:
  i=r['index'];lat=read(p/folder/f'{i}.lattice',98);pts=read(p/folder/f'{i}.points',4)
  if folder=='operand_chain':
   assert [sum(kind(x)!='finite'for x in lat[:49]),sum(kind(x)!='finite'for x in lat[49:])]==[r['x0_nonfinite'],r['x4_nonfinite']]
   assert [j*8-64 for j,x in enumerate(lat[:49])if kind(x)!='finite']==r['x0_nonfinite_y']
   assert [j*8-64 for j,x in enumerate(lat[49:])if kind(x)!='finite']==r['x4_nonfinite_y']
   rr=r['selected_point_controls'];key='independent_point'
  else:
   rr=r['point_controls'];key='singleton_point'
   for q,z in zip((lat[:49],lat[49:]),r['lattice_x_counts']):
    assert Counter(f'{i:08x}'for i in q)=={x['bits']:x['count']for x in z['values']}
  assert len(rr)==4
  for j,x in enumerate(rr):
   la=lat[(0 if x['x']==0 else 49)+(x['y']+64)//8]
   assert x['stepped_lattice']['bits']==f'{la:08x}' and x[key]['bits']==f'{pts[j]:08x}'
  nodes+=1
assert nodes==44 and total==17952
noise=next(r for r in v['nodes']if r['class'].endswith('NoiseFunction'))
assert noise['lattice_x_counts'][0]['values']==[{'bits':'ff800000','classification':'negative infinity','finite_value':None,'count':49}]
assert noise['lattice_x_counts'][1]['values']==[{'bits':'ffc00000','classification':'NaN','finite_value':None,'count':49}]
o={'chain_source_sha256':sha(chain),'leaf_source_sha256':sha(leaf),'exact_cold_raw_files_checked':len(d['raw_files'])+len(v['raw_files']),'raw_bytes_checked':total,'reflected_nodes_checked':nodes,'measured_noise_leaf_classes':{'x0':'negative infinity ff800000','x4':'NaN ffc00000'},'scope':'Independent raw exact finite/nonfinite classifications and point/stepped lattice joins. Separate reflected native leaf evaluations, not actual runtime stack, internal arithmetic origin or rendered client.'}
(p/'ROOT_OPERAND_LEAF_RECHECK.json').write_text(json.dumps(o,indent=2));print(o)
