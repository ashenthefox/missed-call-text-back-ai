#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=P/'NATIVE_INTERPOLATION_SUPPORT_RECEIPT.json';assert sha(q)=='59462b953090cfe0b00cfe031628854e024fcef7b8d0b5760fa9d48f563d407d'
def log(n):return [l.split('[STDOUT]: ')[-1] for l in (P/f'{n}.log').read_text().splitlines() if l.split('[STDOUT]: ')[-1].startswith(('META,','NODE,','HOLD,','GRAPH_END,')) or l.split('[STDOUT]: ')[-1]=='PASS']
L=log('operand_chain');assert L[0]=='META,20261230,-3200000,true,true,4,8,2,49,1' and L[-1]=='PASS'
rows=[];holds=[];files={};arr={}
def fmt(v):
 f=np.array([v],dtype='>u4').view('>f4')[0];return {'bits':f'{int(v):08x}','classification':'NaN' if np.isnan(f) else 'positive infinity' if np.isposinf(f) else 'negative infinity' if np.isneginf(f) else 'finite','finite_value':float(f) if np.isfinite(f) else None}
def read(p):
 p=P/'operand_chain'/p;files[p.name]={'sha256':sha(p),'bytes':p.stat().st_size};assert p.stat().st_size in [16,392]
 if len(sys.argv)>1:assert p.read_bytes()==(P/'operand_chain_cold'/p.name).read_bytes()
 return np.fromfile(p,'>u4')
for l in L[1:-2]:
 if l.startswith('HOLD,'):holds.append(l);continue
 assert l.startswith('NODE,')
 _,i,path,cl,depth,n0,n4,ch=l.split(',');i=int(i);a=read(f'{i}.lattice').reshape(2,49);point=read(f'{i}.points').reshape(2,2);arr[i]=a;n=~np.isfinite(a.view('>f4'));assert int(n[0].sum())==int(n0) and int(n[1].sum())==int(n4)
 pairs=[]
 for j,x in enumerate([0,4]):
  for k,y in enumerate([-64,0]):
   idx=(y+64)//8;pairs.append({'x':x,'y':y,'z':-3200000,'stepped_lattice':fmt(a[j,idx]),'independent_point':fmt(point[j,k]),'exact_bits_equal':bool(a[j,idx]==point[j,k])})
 rows.append({'index':i,'path':path,'class':cl,'depth':int(depth),'direct_reflected_child_count':int(ch),'x0_nonfinite':int(n0),'x4_nonfinite':int(n4),'x0_nonfinite_y':(np.where(n[0])[0]*8-64).tolist(),'x4_nonfinite_y':(np.where(n[1])[0]*8-64).tolist(),'selected_point_controls':pairs})
 if i==0:assert np.array_equal(a,np.fromfile(P/'support/-3200000_2x1.lattice','>u4').reshape(2,49))
for p in sorted((P/'operand_chain').glob('*')):
 if p.name not in files:read(p.name)
end=L[-2].split(',');assert end[0]=='GRAPH_END' and int(end[1])==len(rows)+len(holds) and int(end[3])==len(holds)
deep=[r for r in rows if r['x4_nonfinite']>0 and not any(s['path'].startswith(r['path']+'.') and s['depth']==r['depth']+1 and s['x4_nonfinite']>0 for s in rows)]
r={'scope':'Actual official native BinaryFunction child from InterpolatedFunction, independently sampled in fresh NoiseChunk contexts on exact measured expanded support lattice x0/x4, y−64..320 step8, z−3.2M, plus independent singleton point controls x0/x4 and y−64/0. Reflect direct DensityFunction and Holder-valued operands only; traversal follows nonfinite X4 nodes, depth cap12 and node cap48. Independent graph samples are not runtime stack, no claim hidden internal operation or universal overflow cause. Parent root lattice exact match.','parent_support_receipt_sha256':sha(q),'source_sha256':sha(P/'OperandChainProbe.java'),'verifier_sha256':sha(P/'verify_operand.py'),'graph_end':L[-2],'holds':holds,'nodes':rows,'terminal_nonfinite_under_sampled_direct_operand_graph':[r['path'] for r in deep],'raw_files':files,'cold':None}
if len(sys.argv)>1:
 assert L==log('operand_chain_cold');assert len(files)==len(list((P/'operand_chain_cold').glob('*')))
 r['cold']={'exact_files':len(files),'bytes':sum(f['bytes'] for f in files.values()),'canonical_log_rows':len(L)}
(P/'NATIVE_OPERAND_CHAIN_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
for r in rows:print(r['path'],r['class'].split('.')[-1],r['x0_nonfinite'],r['x4_nonfinite'],[(p['x'],p['y'],p['stepped_lattice']['classification'],p['independent_point']['classification']) for p in r['selected_point_controls']])
print('HOLDS',holds,'terminal',[r['path'] for r in deep])
