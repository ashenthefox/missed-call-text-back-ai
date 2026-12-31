#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,struct,math,sys
import numpy as np
np.seterr(over='ignore',invalid='ignore')
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=P/'NATIVE_OPERAND_LEAF_RECEIPT.json';assert sha(q)=='455c6b16c7c6cb9281d73c68721ae90a931c87212904cc6f80c843c3e06817c8'
def log(n):return [l.split('[STDOUT]: ')[-1] for l in (P/f'{n}.log').read_text().splitlines() if l.split('[STDOUT]: ')[-1].startswith(('META,','LAYER_META,','LAYER,','AXIS,','CASE,')) or l.split('[STDOUT]: ')[-1]=='PASS']
L=log('jagged_noise');assert L[-1]=='PASS' and L[0].split(',')[1:4]==['true','true','minecraft:jagged']
f=np.float32
def fv(h):return np.array([int(h,16)],dtype='>u4').view('>f4')[0]
def dv(h):return struct.unpack('>d',bytes.fromhex(h))[0]
def bits(v):return f'{int(np.array([v],dtype=">f4").view(">u4")[0]):08x}'
def dbits(v):return struct.pack('>d',v).hex()
def fmt(h): 
 v=fv(h);return {'bits':h,'classification':'NaN' if np.isnan(v) else 'negative infinity' if np.isneginf(v) else 'positive infinity' if np.isposinf(v) else 'finite','finite_value':float(v) if np.isfinite(v) else None}
layers={};raw_layers={};axes={};cases={};axis_fade_holds=[]
for l in L[1:-1]:
 a=l.split(',');t=a[0]
 if t=='LAYER_META':
  _,i,cls,freq,amp=a;i=int(i);layers[i]={'class':cls,'frequency_bits':freq,'frequency':dv(freq),'amplitude':fmt(amp)}
 elif t=='LAYER':
  _,x,z,i,xx,yy,zz,val,vol,sa,va=a;x,z,i=map(int,[x,z,i]);raw_layers[x,z,i]={'case':[x,z],'layer':i,'scaled_coords_hex':[xx,yy,zz],'scalar':fmt(val),'volume':fmt(vol),'scalar_accumulator':fmt(sa),'volume_accumulator':fmt(va)}
 elif t=='AXIS':
  _,x,z,i,axis,w,o,floor,frac,fade=a;x,z,i,axis,floor=map(int,[x,z,i,axis,floor]);d=dv(o);expected_floor=min(2147483647,max(-2147483648,math.floor(d)));assert floor==expected_floor
  assert bits(f(d-floor))==frac
  t=fv(frac);p=f(f(f(t*t)*t)*f(f(t*f(f(t*f(6))-f(15)))+f(10)));assert bits(p)==fade,(x,z,i,axis,frac,bits(p),fade)
  assert w==raw_layers[x,z,i]['scaled_coords_hex'][axis]
  rec={'case':[x,z],'layer':i,'axis':axis,'native_wrap_value':dv(w),'native_offset_value':d,'native_int_floor':floor,'math_floor':math.floor(d),'native_fraction':fmt(frac),'native_smoothstep':fmt(fade),'independent_source_fraction_and_fade_bits_equal':True}
  axes[x,z,i,axis]=rec
  if not np.isfinite(fv(fade)):axis_fade_holds.append(rec)
 elif t=='CASE':
  _,x,z,sx,sy,sz,scalar,s2,uncached,vol,sa,va=a;x,z=map(int,[x,z]);assert len(set([scalar,s2,uncached,vol,sa,va]))==1
  assert [sx,sy,sz]==[dbits(x*1500.0),dbits(0.0),dbits(z*1500.0)]
  cases[x,z]={'x':x,'z':z,'scaled_coordinates':[dv(sx),dv(sy),dv(sz)],'native_direct_3d':fmt(scalar),'native_direct_2d':fmt(s2),'native_uncached_bound_leaf':fmt(uncached),'native_volume':fmt(vol),'native_constituent_recombined_scalar':fmt(sa),'native_constituent_recombined_volume':fmt(va)}
 else:raise ValueError(l)
assert len(layers)==32 and len(raw_layers)==192 and len(axes)==576 and len(cases)==6
for (x,z),c in cases.items():
 accum=f(0);n=[]
 for i in range(32):
  r=raw_layers[x,z,i];v=fv(r['scalar']['bits']);amp=fv(layers[i]['amplitude']['bits']);freq=layers[i]['frequency']
  assert r['scalar']['bits']==r['volume']['bits']
  assert r['scaled_coords_hex']==[dbits(x*1500.0*freq),dbits(0.0),dbits(z*1500.0*freq)]
  accum=f(accum+f(v*amp));assert bits(accum)==r['scalar_accumulator']['bits']==r['volume_accumulator']['bits']
  if not np.isfinite(v):n.append(i)
 assert bits(accum)==c['native_direct_3d']['bits'];c['nonfinite_layer_indices']=n
 assert n==([] if z==0 else [30,31])
 if z==0:assert c['native_direct_3d']['classification']=='finite'
 else:assert c['native_direct_3d']['bits']==('ff800000' if x==0 else 'ffc00000')
 if z==-3200000:
  old=np.fromfile(P/'operand_leaf/4.points','>u4').reshape(2,2);assert int(c['native_direct_3d']['bits'],16)==int(old[0 if x==0 else 1,1])
assert len(axis_fade_holds)==8 and all(r['axis']==2 and r['layer'] in (30,31) and r['native_int_floor']==-2147483648 and r['math_floor']<-2147483648 and r['native_fraction']['classification']=='finite' and r['native_smoothstep']['classification']=='negative infinity' for r in axis_fade_holds)
r={'scope':'Actual registered bound minecraft:jagged NoiseFunction, actual NoiseStack$Perlin 32 native layer instances. Fixed debug ON, ordinary Z0 and negative Z−3M/−3.2M, x0/x4; native direct get, uncached leaf, volume, native layer accumulation, native GradientNoise.wrap/Mth.floor/Mth.smoothstep and Perlin.sampleAndLerp invoked at source-derived actual layer coordinates. Independently recomputed exact float32 fade and float weighted layer-sum bits. The measured origin is layer30/31 integer-floor saturation and nonfinite smoothstep at tested coordinates; x4 opposite infinities sum NaN, x0 both negative infinity. No universal Farlands statement, no claim exact SIMD/internal runtime trace or rendered world. Native direct scalar and volume outputs bit-identical at six sampled positions.','parent_operand_leaf_receipt_sha256':sha(q),'official_server_jar_sha256':'18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a','source_sha256':sha(P/'JaggedNoiseProbe.java'),'source_helper_sha256':sha(P/'OperandChainProbe.java'),'verifier_sha256':sha(P/'verify_jagged.py'),'native_log_sha256':sha(P/'jagged_noise.log'),'layer_meta':layers,'cases':list(cases.values()),'layers':list(raw_layers.values()),'axis_intermediates':list(axes.values()),'nonfinite_fade_intermediates':axis_fade_holds,'source_route':'NoiseFunction$Sampler.sampleValue native Noise.get with x/z*scale; sampleVolume invokes native Noise.addToVolume. NoiseStack.get and addToVolume multiply each layer frequency/amp. GradientNoise.wrap returns original double when Farlands flag true. PerlinNoise.get offsets 0-80 call wrap/add offset/int floor/float fractional residue, 82-97 native sampleAndLerp. PerlinNoise.addToVolume offsets 64-103 similarly use Z wrap/floor/float residue/smoothstep, 118-175 X, 194-234 Y. Mth.floor(double) Math.floor→d2i; Mth.smoothstep float polynomial from exact bytecode.','cold':None}
if len(sys.argv)>1:
 assert L==log('jagged_noise_cold');r['cold']={'exact_canonical_log_rows':len(L),'cold_log_sha256':sha(P/'jagged_noise_cold.log')}
(P/'NATIVE_JAGGED_NOISE_INTERMEDIATE_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
for c in cases.values():print(c['x'],c['z'],c['native_direct_3d'],c['nonfinite_layer_indices'])
print('PASS',len(L),len(axis_fade_holds),'native nonfinite fades independently bit verified')
