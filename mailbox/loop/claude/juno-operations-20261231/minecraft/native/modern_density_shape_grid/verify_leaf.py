#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,zipfile
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=P/'NATIVE_OPERAND_CHAIN_RECEIPT.json';assert sha(q)=='0b4e3bbe7fc836ccb1ad448602742a1fd62f6fd2e930ed0e599121f75cd7ec36'
jar=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(jar)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
def path(v,keys):
 for k in keys.split('.'):v=v[k]
 return v
with zipfile.ZipFile(jar) as j:
 base='data/minecraft/worldgen/density_function/overworld/'
 fin=j.read(base+'final_density.json');sl=j.read(base+'sloped_cheese.json')
 range_node=path(json.loads(fin),'left.left.input.input.left.input.second.second')
 assert range_node['type']=='minecraft:range_choice' and range_node['input']=='minecraft:overworld/sloped_cheese'
 node=path(json.loads(sl),'input.left.left.input.left.right')
 assert node['type']=='minecraft:cache'
 noise=path(node,'input.right.input');assert noise=={'type':'minecraft:noise','noise':'minecraft:jagged','xz_scale':1500.0,'y_scale':0.0}
def log(n):return [l.split('[STDOUT]: ')[-1] for l in (P/f'{n}.log').read_text().splitlines() if l.split('[STDOUT]: ')[-1].startswith(('NODE,','HOLD,','GRAPH_END,')) or l.split('[STDOUT]: ')[-1]=='PASS']
L=log('operand_leaf');assert L==log('operand_leaf_cold') and L[-2]=='GRAPH_END,6,0,0' and L[-1]=='PASS'
def fmt(bits):
 d=np.array([bits],dtype='>u4').view('>f4')[0];return {'bits':f'{int(bits):08x}','classification':'NaN' if np.isnan(d) else 'negative infinity' if np.isneginf(d) else 'positive infinity' if np.isposinf(d) else 'finite','finite_value':float(d) if np.isfinite(d) else None}
rows=[];files={};total=0
for l in L[:-2]:
 _,i,node_path,cl,depth,n0,n4,ch=l.split(',');i=int(i);arrays=[]
 for suf,shape in [('lattice',(2,49)),('points',(2,2))]:
  p=P/'operand_leaf'/f'{i}.{suf}';c=P/'operand_leaf_cold'/p.name;assert p.read_bytes()==c.read_bytes();files[p.name]={'sha256':sha(p),'bytes':p.stat().st_size};total+=p.stat().st_size
  arrays.append(np.fromfile(p,'>u4').reshape(shape))
 a,b=arrays;nf=~np.isfinite(a.view('>f4'));assert nf[0].sum()==int(n0) and nf[1].sum()==int(n4)
 if i==0:assert np.array_equal(a,np.fromfile(P/'operand_chain/35.lattice','>u4').reshape(2,49))
 if i in [0,1,3,4]:assert set(map(int,a[0]))=={0xff800000} and set(map(int,a[1]))=={0xffc00000}
 if i==2:assert np.isfinite(a.view('>f4')).all()
 if i==5:assert np.all(a==0)
 samples=[]
 for j,x in enumerate([0,4]):
  for k,y in enumerate([-64,0]):
   v=a[j,(y+64)//8];p=b[j,k];assert v==p
   samples.append({'x':x,'y':y,'z':-3200000,'stepped_lattice':fmt(v),'singleton_point':fmt(p),'exact_bits_equal':True})
 counts=[]
 for j,x in enumerate([0,4]):
  unique,n=np.unique(a[j],return_counts=True);counts.append({'x':x,'values':[dict(fmt(v),count=int(k)) for v,k in zip(unique,n)]})
 rows.append({'index':i,'path':node_path,'class':cl,'depth':int(depth),'reflected_child_count':int(ch),'lattice_x_counts':counts,'point_controls':samples})
assert len(files)==len(list((P/'operand_leaf').glob('*')))==len(list((P/'operand_leaf_cold').glob('*')))==12
r={'scope':'Targeted extension from previously measured cache node 35, actual native individual density-function binding/sampling, exact support lattice x0/x4 and Y−64..320 step8 plus singleton point controls Y−64/0. Source-mapped native NoiseFunction jagged leaf first directly measured nonfinite in this bounded path; not runtime stack or proof of internal arithmetic producing infinities/NaN. Shared shift constants deduplicated, no claim all shift operands separately sampled. Parent cache array exact. No game/client or terrain rendering.','parent_operand_receipt_sha256':sha(q),'official_server_jar_sha256':sha(jar),'source_sha256':sha(P/'OperandLeafProbe.java'),'source_helper_sha256':sha(P/'OperandChainProbe.java'),'verifier_sha256':sha(P/'verify_leaf.py'),'source_data_hashes':{'final_density.json':hashlib.sha256(fin).hexdigest(),'sloped_cheese.json':hashlib.sha256(sl).hexdigest()},'source_noise_function':noise,'raw_files':files,'nodes':rows,'cold_exact_files':len(files),'cold_exact_bytes':total,'cold_exact_log_rows':len(L),'holds':[]}
(P/'NATIVE_OPERAND_LEAF_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS',len(files),total)
