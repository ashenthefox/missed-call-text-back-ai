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
 if tag=='META':assert q[1:]==['true','true','minecraft:jagged','392'];continue
 if tag=='LAYER_META':LM[int(q[1]),int(q[2])]=(d(q[3]),bytes.fromhex(q[4]));continue
 if tag=='PASS':continue
 k=tuple(map(int,q[1:5]));v=q[5:]
 if tag=='AXIS':A[k,int(v[0])]=v[1:]
 elif tag=='CORNER':C[k,int(v[0])]=v[1:]
 elif tag=='LERP':L[k,v[0]]=v[1:]
 elif tag=='RESULT':R[k]=v
assert len(G)==16 and len(LM)==8 and len(A)==1176 and len(C)==3136 and len(L)==2744 and len(R)==392
for freq,perms in LM.values():assert len(perms)==256 and sorted(perms)==list(range(256))
prior=P.parent/'modern_lerp_heldout_extension';prlog=prior/'forward.log'
assert set(s for s,x,z,i in R)=={17,-98765,87654321,-123456789}
far={-2950000,-2900000,-2850000,-2800000,2800000,2850000,2900000,2950000};small={-4,0,4}
points={(x,z) for x in far for z in small}|{(x,z) for x in far for z in far if abs(x)==abs(z)}|{(x,z) for x in small for z in small}
assert len(points)==49 and {(x,z) for s,x,z,i in R}==points
# native actual offset fields are read from same native layer: zero input axis gives exact constant; independent addition to all nonzero inputs.
off={(s,i,j):d(A[(s,0,0,i),j][1]) for s,i in LM for j in range(3)}
exceptions=[];controls=[];classes=collections.Counter();minprod=math.inf;maxprod=0
for k,r in sorted(R.items()):
 s,x,z,i=k;freq,perm=LM[s,i];fr=[];fd=[];fl=[];coords=[x*1500.0*freq,0.0,z*1500.0*freq]
 for j,coord in enumerate(coords):
  cb,ob,floor,frac,fade=A[k,j];assert dh(coord)==cb and dh(coord+off[s,i,j])==ob
  offset=d(ob);nn=min(2147483647,max(-2147483648,math.floor(offset)));assert int(floor)==nn;v=F(offset-nn);assert eq(v,frac)
  sm=F(F(F(v*v)*v)*F(F(v*F(F(v*6)-15))+10));assert eq(sm,fade);fr.append(v);fd.append(f(fade));fl.append(nn)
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
 def cls(v):
  if math.isfinite(v):return 'finite'
  if math.isnan(v):return 'NaN'
  return '+Inf' if v>0 else '-Inf'
 nonfinite_fade_axes=[j for j in range(3) if not math.isfinite(fd[j])]
 nonfinite_gradients=[j for j,v in enumerate(corn) if not math.isfinite(v)]
 nonfinite_operations=[]
 for stage in ['X00','X10','Y0','X01','X11','Y1','Z']:
  l=L[k,stage]
  nonfinite_operations.extend([stage+'_'+label for label,bits in zip(['sub','mul','add'],l[3:6]) if not math.isfinite(f(bits))])
 first_nonfinite=('gradient_'+','.join(map(str,nonfinite_gradients))) if nonfinite_gradients else ('fade_'+','.join(map(str,nonfinite_fade_axes))) if nonfinite_fade_axes else nonfinite_operations[0] if nonfinite_operations else 'none'
 kind='diagonal' if abs(x) in {abs(t) for t in far} and abs(z)==abs(x) else 'transposed_X' if x in far else 'ordinary'
 row={'seed':s,'x':x,'z':z,'layer':i,'kind':kind,'fade_classes':[cls(v) for v in fd],'scalar_class':cls(value),'scalar_bits':r[5],'nonfinite_gradients':nonfinite_gradients,'nonfinite_operations':nonfinite_operations,'first_nonfinite_observed_mirror_stage':first_nonfinite,'lerp_multiply_bits':{stage:L[k,stage][4] for stage in ['X00','X10','X01','X11','Y0','Y1','Z']}}
 (exceptions if not finite else controls).append(row)
allrows=exceptions+controls
summary=collections.Counter((e['kind'],e['first_nonfinite_observed_mirror_stage'],e['scalar_class']) for e in allrows)
r={'scope':'Separate signed X-distant and equal-magnitude diagonal actual native constituent scalars plus independent helper float32 arithmetic path reconstruction; no internal live stack instrumentation, universal, FULL or client claim. Source bytecode order groups corner gradients then fades followed by X00,X10,Y0,X01,X11,Y1,Z; groups may have independent nonfinite branches.','official_server_sha256':bytecode['official_server_sha256'],'source_bytecode_receipt_sha256':sha(source/'SOURCE_BYTECODE_RECEIPT.json'),'prior_receipt_sha256':sha(prior/'NATIVE_HELDOUT_LERP_EXTENSION_RECEIPT.json'),'native_log_sha256':sha(log),'native_layer_cases':len(R),'native_actual_corner_calls':len(C),'native_actual_lerp_calls':len(L),'native_fade_axes':len(A),'classification_counts':{f'all_fades_finite={a},scalar_finite={b}':n for (a,b),n in classes.items()},'grouped_counts':{'/'.join(k):n for k,n in sorted(summary.items())},'nonfinite_rows':exceptions,'finite_rows':controls}
print(json.dumps(r,indent=2,allow_nan=False))
