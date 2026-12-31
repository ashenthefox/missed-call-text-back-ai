#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=P/'NATIVE_DENSITY_SHAPE_GRID_RECEIPT.json';assert sha(q)=='1bc24dd01dfcc939e22eac35c7649078918991033a6dc4a097f6e224e6dc3f18'
def log(n):return [l.split('[STDOUT]: ')[-1] for l in (P/f'{n}.log').read_text().splitlines() if l.split('[STDOUT]: ')[-1].startswith(('META,','LATTICE,')) or l.split('[STDOUT]: ')[-1]=='PASS']
L=log('support');assert L==log('support_cold') and L[0]=='META,4,8,net.minecraft.world.level.levelgen.densityfunction.op.BinaryFunction' and L[-1]=='PASS'
f=np.float32
def lerp(t,a,b):return f(a+f(t*f(b-a)))
cases=[];count=0;nbytes=0
for l in L[1:-1]:
 _,tag,nx,ny,nz,x,y,z,dx,dy,dz=l.split(',');nx,ny,nz,x,y,z,dx,dy,dz=map(int,[nx,ny,nz,x,y,z,dx,dy,dz]);files={}
 for suffix in ['lattice','interpolated']:
  s=P/'support'/f'{tag}.{suffix}';c=P/'support_cold'/s.name;assert s.read_bytes()==c.read_bytes();files[suffix]={'sha256':sha(s),'bytes':s.stat().st_size,'path':str(s.relative_to(P))};count+=1;nbytes+=s.stat().st_size
 a=np.fromfile(P/files['lattice']['path'],'>f4').reshape(nx,ny,nz);b=np.fromfile(P/files['interpolated']['path'],'>u4');pred=[];ix=min(1,nx-1);iz=min(1,nz-1)
 # Exact independent float32 evaluation of source's corner lerp order at aligned anchor.
 for j in range(48):
  l0=lerp(f(0),a[0,j,0],a[0,j,iz]);u0=lerp(f(0),a[0,j+1,0],a[0,j+1,iz]);l1=lerp(f(0),a[ix,j,0],a[ix,j,iz]);u1=lerp(f(0),a[ix,j+1,0],a[ix,j+1,iz]);low=lerp(f(0),l0,l1);up=lerp(f(0),u0,u1);inc=f(f(up-low)*f(1/8));val=f(low+f(inc*f(0)))
  for k in range(8):pred.append(val);val=f(val+inc)
 pred=np.array(pred,dtype='>f4').view('>u4');assert np.array_equal(b,pred)
 nan=np.isnan(b.view('>f4'));cols=[]
 for jx in range(nx):
  for jz in range(nz):
   col=a[jx,:,jz];ys=(np.where(np.isnan(col))[0]*dy+y).tolist();assert len(ys) in [0,39]
   if ys:assert ys==list(range(-56,249,8))
   cols.append({'x':x+jx*dx,'z':z+jz*dz,'support_nan_count':len(ys),'support_nan_y':ys,'support_infinite':int(np.isinf(col).sum()),'support_nan_bits':[f'{int(v):08x}' for v in np.unique(col.view('>u4')[np.isnan(col)])]})
 expected=320 if z==-3000000 or nx==2 else 0;assert int(nan.sum())==expected
 if z==-3200000:
  w=1 if nx==1 else 16;old=np.fromfile(P/'forward'/f'graph_6_{w}.density','>u4');assert np.array_equal(old,b)
 cases.append({'tag':tag,'lattice_shape':[nx,ny,nz],'support_origin':[x,y,z],'support_step':[dx,dy,dz],'columns':cols,'interpolated_nan_count':int(nan.sum()),'interpolated_nan_bits':[f'{int(v):08x}' for v in np.unique(b[nan])],'independent_source_arithmetic_exact_bits':True,'parent_graph_exact_match':z==-3200000,'files':files})
r={'scope':'Exact native InterpolatedFunction expanded support lattice manually constructed from official sampleWithBlockStep bytecode, child separately bound/evaluated over that support in native NoiseChunk, native interpolated anchor sampled separately. Independently reproduced all 384 output float bits with measured corner values and exact source float32 lerp + vertical increment order (not patched runtime or execution trace). At aligned x0 anchor, expanding requested X width from1 to2 introduces x4 nonfinite support; Mth.lerp(0,a,b) evaluates a +0*(b-a), nan propagates even at zero X fraction. Origin of NaN upstream inside child remains unproven.','parent_shape_receipt_sha256':sha(q),'source_sha256':sha(P/'InterpolationSupportProbe.java'),'verifier_sha256':sha(P/'verify_support.py'),'cell_size_xz':4,'cell_size_y':8,'cold_exact_files':count,'cold_exact_bytes':nbytes,'cold_exact_log_rows':len(L),'cases':cases}
(P/'NATIVE_INTERPOLATION_SUPPORT_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS',count,nbytes,'all exact raw and independent arithmetic bits')
