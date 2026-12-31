#!/usr/bin/env python3
"""Independent stdlib binary32 reconstruction of actual stock native helper operands; not native internal stack instrumentation."""
from pathlib import Path
import hashlib,json,struct,math,ctypes,collections,zipfile,re,sys
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();F=lambda x:ctypes.c_float(x).value;f=lambda s:struct.unpack('>f',bytes.fromhex(s))[0];d=lambda s:struct.unpack('>d',bytes.fromhex(s))[0];fh=lambda x:struct.pack('>f',x).hex();dh=lambda x:struct.pack('>d',x).hex();eq=lambda x,s:fh(x)==s or math.isnan(x) and math.isnan(f(s))
source=P/'source_bytecode';bytecode=json.loads((source/'SOURCE_BYTECODE_RECEIPT.json').read_text());jar=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(jar)==bytecode['official_server_sha256']=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
with zipfile.ZipFile(jar) as z:
 for c,v in bytecode['classes'].items():assert hashlib.sha256(z.read(c.replace('.','/')+'.class')).hexdigest()==v['class_sha256'] and sha(source/(c.split('.')[-1]+'.selected.javap.txt'))==v['selected_bytecode_sha256']
mt=(source/'Mth.selected.javap.txt').read_text();pcode=(source/'PerlinNoise.selected.javap.txt').read_text();gcode=(source/'GradientNoise.selected.javap.txt').read_text();dot=(source/'GradientNoise$Gradient.selected.javap.txt').read_text()
assert re.search(r'public static float lerp\(float, float, float\);\s+Code:\s+0: fload_1\s+1: fload_0\s+2: fload_2\s+3: fload_1\s+4: fsub\s+5: fmul\s+6: fadd\s+7: freturn',mt)
assert pcode.count('Method gradDot:(IFFF)F')==8 and pcode.count('Method net/minecraft/util/Mth.smoothstep:(F)F')==3 and 'Method net/minecraft/util/Mth.lerp3:(FFFFFFFFFFF)F' in pcode
assert 'Method net/minecraft/util/Mth.floor:(D)I' in pcode and 'DEBUG_ENABLE_FARLANDS' in gcode and 'Field perms:[B' in gcode and dot.count('fmul')==3 and dot.count('fadd')==2
assert re.search(r'public static int floor\(double\);[\s\S]*Math.floor:\(D\)D[\s\S]*d2i',mt)
# Actual native helper logs, exact raw bits; compare cold canonical rows ignoring deliberate reversed order.
def canon(q):
 out=[]
 for ln in q.read_text().splitlines():
  v=ln.split('[STDOUT]: ')[-1]
  if v.startswith(('GRAD,','META,','LAYER_META,','AXIS,','CORNER,','LERP,','RESULT,')) or v=='PASS':out.append(v)
 return out
log=Path(sys.argv[1]) if len(sys.argv)>1 else P/'forward.log';lines=canon(log);assert lines[-1]=='PASS';cold=Path(sys.argv[2]) if len(sys.argv)>2 else None
if cold:assert sorted(lines)==sorted(canon(cold))
G={};LM={};A={};C={};L={};R={}
for ln in lines:
 q=ln.split(',');tag=q[0]
 if tag=='GRAD':G[int(q[1])]=list(map(int,q[2:]));continue
 if tag=='META':assert q[1:]==['true','true','minecraft:jagged','84'];continue
 if tag=='LAYER_META':LM[int(q[1]),int(q[2])]=(d(q[3]),bytes.fromhex(q[4]));continue
 if tag=='PASS':continue
 k=tuple(map(int,q[1:5]));v=q[5:]
 if tag=='AXIS':A[k,int(v[0])]=v[1:]
 elif tag=='CORNER':C[k,int(v[0])]=v[1:]
 elif tag=='LERP':L[k,v[0]]=v[1:]
 elif tag=='RESULT':R[k]=v
assert len(G)==16 and len(LM)==4 and len(A)==252 and len(C)==672 and len(L)==588 and len(R)==84
for freq,perms in LM.values():assert len(perms)==256 and sorted(perms)==list(range(256))
# Reconcile exact previous held-out native scalar, Z offset/floor/residue/fade and invalid-axis count, not new inferred identity.
prior=P.parent/'modern_heldout_noise_falsification';prlog=prior/'forward.log';pr={}
for ln in prlog.read_text().splitlines():
 q=ln.split('[STDOUT]: ')[-1].split(',')
 if q[0]=='LAYER' and int(q[4]) in [30,31]:pr[tuple(map(int,q[1:5]))]=q[5:]
assert set(pr)==set(R)
# native actual offset fields are read from same native layer: zero input axis gives exact constant; independent addition to all nonzero inputs.
off={(s,i,j):d(A[(s,0,0,i),j][1]) for s,i in LM for j in range(3)}
exceptions=[];controls=[];classes=collections.Counter();minprod=math.inf;maxprod=0
for k,r in sorted(R.items()):
 s,x,z,i=k;freq,perm=LM[s,i];fr=[];fd=[];fl=[];coords=[x*1500.0*freq,0.0,z*1500.0*freq]
 for j,coord in enumerate(coords):
  cb,ob,floor,frac,fade=A[k,j];assert dh(coord)==cb and dh(coord+off[s,i,j])==ob
  offset=d(ob);nn=min(2147483647,max(-2147483648,math.floor(offset)));assert int(floor)==nn;v=F(offset-nn);assert eq(v,frac)
  sm=F(F(F(v*v)*v)*F(F(v*F(F(v*6)-15))+10));assert eq(sm,fade);fr.append(v);fd.append(f(fade));fl.append(nn)
 assert A[k,2][1:]==pr[k][:4] and sum(not math.isfinite(v) for v in fd)==int(pr[k][4]) and r[5]==pr[k][5]
 def per(v):return perm[v&255]
 p0,p1=per(fl[0]),per(fl[0]+1);xy=[per(p0+fl[1]),per(p1+fl[1]),per(p0+fl[1]+1),per(p1+fl[1]+1)];corn=[]
 for cz in range(2):
  for cy in range(2):
   for cx in range(2):
    j=cz*4+cy*2+cx;v=C[k,j];px,py,pz,hash,gi,gx,gy=map(int,v[:7]);assert (px,py,pz)==(cx,cy,cz);hh=per(xy[cy*2+cx]+fl[2]+cz);assert hash==hh and gi==(hh&15);gc=G[gi];assert [gx,gy]==gc[:2]
    fx,fy,fz=[F(fr[a]-b) for a,b in enumerate([cx,cy,cz])];tx,ty,tz=[F(a*b) for a,b in zip(gc,[fx,fy,fz])];partial=F(tx+ty);out=F(partial+tz);expected=[fx,fy,fz,tx,ty,tz,partial,out,out];assert all(eq(a,b) for a,b in zip(expected,v[7:]));corn.append(f(v[-1]))
 def lerp(stage,t,a,b):
  v=L[k,stage];assert eq(t,v[0]) and eq(a,v[1]) and eq(b,v[2]);delta=F(b-a);product=F(t*delta);res=F(a+product);assert eq(delta,v[3]) and eq(product,v[4]) and eq(res,v[5]) and eq(res,v[6]);assert dh(t*delta)==v[7] or math.isnan(t*delta) and math.isnan(d(v[7]));return f(v[6])
 x00=lerp('X00',fd[0],corn[0],corn[1]);x10=lerp('X10',fd[0],corn[2],corn[3]);x01=lerp('X01',fd[0],corn[4],corn[5]);x11=lerp('X11',fd[0],corn[6],corn[7]);lo=lerp('Y0',fd[1],x00,x10);hi=lerp('Y1',fd[1],x01,x11);value=lerp('Z',fd[2],lo,hi);assert eq(lo,r[0]) and eq(hi,r[1]) and eq(value,r[2]) and r[3]==r[4]==r[5] and eq(value,r[5]);assert (r[6]=='true')==math.isfinite(fd[2]) and (r[7]=='true')==math.isfinite(value)
 finite_fades=all(math.isfinite(v) for v in fd);finite=math.isfinite(value);classes[(finite_fades,finite)]+=1
 if finite_fades and not finite:
  zlerp=L[k,'Z'];delta,prod,res=[f(v) for v in zlerp[3:6]];prod64=d(zlerp[7]);assert all(math.isfinite(v) for v in corn+[x00,x10,x01,x11,lo,hi,delta]);assert all(math.isfinite(f(v)) for stage in ['X00','X10','X01','X11','Y0','Y1'] for v in L[k,stage][:7]);assert math.isinf(prod) and math.isinf(res) and math.isinf(value) and math.isfinite(prod64) and abs(prod64)>3.4028234663852886e38 and math.copysign(1,prod)==math.copysign(1,value)
  minprod=min(minprod,abs(prod64));maxprod=max(maxprod,abs(prod64));exceptions.append({'seed':s,'x':x,'z':z,'layer':i,'native_fade_z_bits':fh(fd[2]),'fade_z':fd[2],'lower_xy_native':lo,'upper_xy_native':hi,'finite_delta':delta,'mirror_float_product_bits':zlerp[4],'finite_double_product':prod64,'native_final_lerp_bits':zlerp[6],'native_scalar_bits':r[5],'first_nonfinite_stage':'final Z lerp multiply (bytecode fsub→fmul→fadd, mirrored internal operation and independently called native helper)','all_8_corners_and_first_6_native_lerps_finite':True})
 else:controls.append({'seed':s,'x':x,'z':z,'layer':i,'all_fades_finite':finite_fades,'native_scalar_bits':r[5],'first_nonfinite_lerp_stages':[t for t in ['X00','X10','Y0','X01','X11','Y1','Z'] if not math.isfinite(f(L[k,t][6]))]})
assert len(exceptions)==24 and len(controls)==60 and {e['layer'] for e in exceptions}=={30,31} and all((e['layer']==30 and abs(e['z'])==2900000)or(e['layer']==31 and abs(e['z'])==2850000) for e in exceptions)
assert classes[(True,False)]==24 and classes[(False,True)]==0
r={'scope':'Bounded actual native sampleAndLerp/scalar and decomposed native helper invocations plus independently reconstructed binary32 operands. No patched game, live runtime stack instrumentation, world/server/client/FULL, universal claim. In exact finite-fade exceptions the first nonfinite operation in reconstructed bytecode path is final Z lerp multiplication, actual independently invoked native helper returns same infinity.','official_server_sha256':bytecode['official_server_sha256'],'source_bytecode_receipt_sha256':sha(source/'SOURCE_BYTECODE_RECEIPT.json'),'prior_heldout_receipt_sha256':sha(prior/'NATIVE_HELDOUT_NOISE_RECEIPT.json'),'prior_native_log_sha256':sha(prlog),'native_log_sha256':sha(log),'native_layer_cases':84,'native_actual_corner_calls':672,'native_actual_lerp_calls':588,'native_fade_axes':252,'finite_fade_exception_count':24,'finite_fade_exception_positive_infinity':sum(e['native_scalar_bits']=='7f800000' for e in exceptions),'finite_fade_exception_negative_infinity':sum(e['native_scalar_bits']=='ff800000' for e in exceptions),'classification_counts':{f'all_fades_finite={a},scalar_finite={b}':n for (a,b),n in classes.items()},'finite_fade_exception_min_abs_exact_double_product':minprod,'finite_fade_exception_max_abs_exact_double_product':maxprod,'float32_max':3.4028234663852886e38,'exceptions':exceptions,'controls':controls}
print(json.dumps(r,indent=2))
