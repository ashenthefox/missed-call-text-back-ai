from pathlib import Path
import collections,ctypes,json,math,struct,hashlib
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_HELDOUT_NOISE_RECEIPT.json';assert sha(s)=='fbdca62e7778cbcffc88ca0e755fd1a0c61ed458ba05f0b3d66170a7fc2843db'
plan=json.loads((p/'PLAN.json').read_text())
def log(name):
 return [a for l in (p/name).read_text().splitlines() for a in [l.split('[STDOUT]: ')[-1]] if a.startswith(('META,','LAYER_META,','LAYER,','CASE,','FINAL,')) or a=='PASS']
a=log('forward.log');b=log('reverse.log');assert len(a)==1536 and sorted(a)==sorted(b)
decode=lambda x:struct.unpack('>f',bytes.fromhex(x))[0]
double=lambda x:struct.unpack('>d',bytes.fromhex(x))[0]
f=lambda x:ctypes.c_float(x).value
same=lambda x,y:struct.pack('>f',x).hex()==y or math.isnan(x) and math.isnan(decode(y))
layers={};meta={};cases={};finals={};raw=0
for l in a:
 v=l.split(',');t=v[0]
 if t=='LAYER_META':
  _,seed,i,cls,freq,amp=v;meta[int(seed),int(i)]=decode(amp)
 elif t=='LAYER':
  _,seed,x,z,i,o,n,frac,fade,invalid,value,acc=v
  k=tuple(map(int,[seed,x,z,i]));num=double(o);real=math.floor(num);nati=min(2147483647,max(-2147483648,real));assert int(n)==nati
  tmp=f(num-nati);assert same(tmp,frac)
  fad=f(f(f(tmp*tmp)*tmp)*f(f(tmp*f(f(tmp*6)-15))+10));assert same(fad,fade)
  assert int(invalid)==(not math.isfinite(fad))
  layers[k]=(real!=nati,not math.isfinite(fad),not math.isfinite(decode(value)),value,acc)
 elif t=='CASE':
  _,seed,x,z,direct,vol=v;assert direct==vol;cases[int(seed),int(x),int(z)]=direct
 elif t=='FINAL':
  _,seed,x,z,w,nan,inf=v;k=tuple(map(int,[seed,x,z,w]));tag='_'.join(map(str,k));data=[]
  for suffix in ('density','states'):
   q=p/'forward'/f'{tag}.{suffix}';r=p/'reverse'/q.name
   a1=q.read_bytes();assert a1==r.read_bytes() and len(a1)==1536
   data.append(a1);raw+=len(a1)
  floats=struct.unpack('>384f',data[0]);states=collections.Counter(struct.unpack('>384I',data[1]));assert sum(map(math.isnan,floats))==int(nan) and sum(map(math.isinf,floats))==int(inf)
  assert set(states)<= {0,1,89,105}
  finals[k]=(data[0],data[1],int(nan),states[1])
assert (len(meta),len(layers),len(cases),len(finals),raw)==(64,1344,42,84,258048)
assert set(cases)=={(seed,x,z)for seed in plan['seed']for x in plan['x']for z in plan['z']}
exceptions=[];bad_without_sat=[];counts=collections.Counter();width_changes=[]
for k,out in cases.items():
 acc=f(0)
 for i in range(32):
  sat,bf,bl,value,stage=layers[*k,i]
  acc=f(acc+f(decode(value)*meta[k[0],i]));assert same(acc,stage)
  if bl and not bf:exceptions.append([*k,i])
  if bf and not bl:raise AssertionError('nonfinite fade with finite layer')
  if (bl or bf) and not sat:bad_without_sat.append([*k,i])
 assert same(acc,out)
 v=decode(out);counts['finite' if math.isfinite(v) else 'NaN' if math.isnan(v) else '+Inf' if v>0 else '-Inf']+=1
 a,b=finals[*k,1],finals[*k,2]; 
 if a!=b:width_changes.append(k)
 if abs(k[2])>=2850000:assert a[2:]==(320,0)
 else:assert a[2]==0
assert len(exceptions)==24 and not bad_without_sat and not width_changes
assert counts=={'finite':18,'+Inf':10,'-Inf':9,'NaN':5}
assert sorted(exceptions)==sorted([*k,(31 if abs(k[2])==2850000 else 30)]for k in cases if abs(k[2]) in (2850000,2900000))
out={'source_receipt_sha256':sha(s),'plan_sha256':sha(p/'PLAN.json'),'cold_log_rows':1536,'layer_arithmetic_recomputed':1344,'cold_raw_arrays':168,'cold_raw_bytes':raw,'stack_classes':dict(counts),'finite_fade_nonfinite_layer_exceptions':exceptions,'unsaturated_nonfinite':bad_without_sat,'width_change_cases':width_changes,'scope':'Stdlib independent native cold raw/log, float32 finite bits/NaN classification and prediction reconciliation. No universal endpoint or renderer.'}
(p/'ROOT_HELDOUT_INDEPENDENT_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='finite_fade_nonfinite_layer_exceptions'})
