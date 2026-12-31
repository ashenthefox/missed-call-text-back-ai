#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,struct,math,sys,collections
import numpy as np
np.seterr(over='ignore',invalid='ignore')
P=Path(__file__).resolve().parent;G=P.parent/'modern_density_shape_grid';Q=G/'NATIVE_JAGGED_NOISE_INTERMEDIATE_RECEIPT.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Q)=='e6f76ad9f6d8475e9994c2a2e066e31a0e7aad0052553bebd6410f3e6dd1599b'
plan=json.loads((P/'PLAN.json').read_text())
def log(n):return [l.split('[STDOUT]: ')[-1] for l in (P/f'{n}.log').read_text().splitlines() if l.split('[STDOUT]: ')[-1].startswith(('META,','LAYER_META,','LAYER,','CASE,','FINAL,')) or l.split('[STDOUT]: ')[-1]=='PASS']
L=log('forward');assert L[0]=='META,true,true,minecraft:jagged,1500,0,42' and L[-1]=='PASS'
f=np.float32
def fv(h):return np.array([int(h,16)],dtype='>u4').view('>f4')[0]
def dv(h):return struct.unpack('>d',bytes.fromhex(h))[0]
def bits(v):return f'{int(np.array([v],dtype=">f4").view(">u4")[0]):08x}'
def fmt(h):
 v=fv(h);return {'bits':h,'classification':'NaN' if np.isnan(v) else 'negative infinity' if np.isneginf(v) else 'positive infinity' if np.isposinf(v) else 'finite','finite_value':float(v) if np.isfinite(v) else None}
metadata={};layers={};cases={};raw={};finals={}
for l in L[1:-1]:
 a=l.split(',');t=a[0]
 if t=='LAYER_META':
  _,seed,i,cl,freq,amp=a;metadata[int(seed),int(i)]={'class':cl,'frequency_bits':freq,'amplitude':fmt(amp)}
 elif t=='LAYER':
  _,seed,x,z,i,o,intfloor,frac,fade,invalid,val,acc=a;seed,x,z,i,intfloor,invalid=map(int,[seed,x,z,i,intfloor,invalid]);d=dv(o);floor=math.floor(d);assert min(2147483647,max(-2147483648,floor))==intfloor;assert bits(f(d-intfloor))==frac
  t=fv(frac);p=f(f(f(t*t)*t)*f(f(t*f(f(t*f(6))-f(15)))+f(10)));assert bits(p)==fade
  assert invalid==int(not np.isfinite(fv(fade))) # X/Y controls all finite
  layers[seed,x,z,i]={'seed':seed,'x':x,'z':z,'layer':i,'offset_z':d,'mathematical_floor':floor,'native_int_floor':intfloor,'saturated':floor!=intfloor,'fraction_z':fmt(frac),'fade_z':fmt(fade),'invalid_axis_count':invalid,'layer_scalar':fmt(val),'scalar_stack_accumulator':fmt(acc)}
 elif t=='CASE':
  _,seed,x,z,direct,leaf=a;seed,x,z=map(int,[seed,x,z]);cases[seed,x,z]={'seed':seed,'x':x,'z':z,'jagged_scalar':fmt(direct),'jagged_singleton_native_volume':fmt(leaf),'ordinary_control':z==0,'scalar_volume_exact_bits_equal':direct==leaf}
 elif t=='FINAL':
  _,seed,x,z,w,nan,inf=a;seed,x,z,w,nan,inf=map(int,[seed,x,z,w,nan,inf]);tag=f'{seed}_{x}_{z}_{w}';arr={}
  for suf in ['density','states']:
   p=P/'forward'/f'{tag}.{suf}';assert p.stat().st_size==1536;raw[p.name]={'sha256':sha(p),'bytes':p.stat().st_size}
   if len(sys.argv)>1:assert p.read_bytes()==(P/'reverse'/p.name).read_bytes()
   arr[suf]=np.fromfile(p,'>u4')
  d=arr['density'].view('>f4');s=arr['states'];assert np.isnan(d).sum()==nan and np.isinf(d).sum()==inf
  counts={str(int(v)):int(k) for v,k in zip(*np.unique(s,return_counts=True))}
  finals[seed,x,z,w]={'seed':seed,'x':x,'z':z,'width_x':w,'nan':nan,'infinity':inf,'finite_positive':int((np.isfinite(d)&(d>0)).sum()),'finite_negative':int((np.isfinite(d)&(d<0)).sum()),'finite_zero':int((np.isfinite(d)&(d==0)).sum()),'native_state_ids':counts,'known_stone_count':counts.get('1',0),'unknown_state_ids':sorted(set(counts)-{'0','1','89','105'}),'density_file':tag+'.density','state_file':tag+'.states'}
 else:raise ValueError(l)
expected={(seed,x,z) for seed in plan['seed'] for x in plan['x'] for z in plan['z']};assert set(cases)==expected and len(metadata)==64 and len(layers)==42*32 and len(finals)==84 and len(raw)==168
pred_ex=[];saturation_finite=[];case_ex=[];width_changes=[];whole_layer_classes=collections.Counter()
for key,c in cases.items():
 accum=f(0);c['saturated_layers']=[];c['nonfinite_fade_layers']=[];c['nonfinite_native_layers']=[]
 for i in range(32):
  r=layers[*key,i];v=fv(r['layer_scalar']['bits']);amp=fv(metadata[key[0],i]['amplitude']['bits']);accum=f(accum+f(v*amp));assert bits(accum)==r['scalar_stack_accumulator']['bits']
  bad_fade=r['invalid_axis_count']>0;bad_layer=not np.isfinite(v)
  if r['saturated']:c['saturated_layers'].append(i)
  if bad_fade:c['nonfinite_fade_layers'].append(i)
  if bad_layer:c['nonfinite_native_layers'].append(i)
  if r['saturated'] and not bad_fade:saturation_finite.append([*key,i])
  if (bad_fade!=bad_layer) or (not r['saturated'] and (bad_fade or bad_layer)):pred_ex.append({'case':key,'layer':i,'saturated':r['saturated'],'nonfinite_fade':bad_fade,'nonfinite_layer':bad_layer})
 assert bits(accum)==c['jagged_scalar']['bits']
 whole_layer_classes[c['jagged_scalar']['classification']]+=1
 if not c['scalar_volume_exact_bits_equal']:case_ex.append({'case':key,'scalar':c['jagged_scalar'],'volume':c['jagged_singleton_native_volume']})
 d1=finals[*key,1];d2=finals[*key,2];a=np.fromfile(P/'forward'/d1['state_file'],'>u4');b=np.fromfile(P/'forward'/d2['state_file'],'>u4');f1=np.fromfile(P/'forward'/d1['density_file'],'>u4');f2=np.fromfile(P/'forward'/d2['density_file'],'>u4')
 c['final_widths']=[d1,d2];c['final_width_transition']={'different_state_ids':int((a!=b).sum()),'different_density_bits':int((f1!=f2).sum())}
 if c['final_width_transition']['different_state_ids'] or c['final_width_transition']['different_density_bits']:width_changes.append({'case':key,**c['final_width_transition']})
 if c['ordinary_control']:assert not c['nonfinite_native_layers'] and c['jagged_scalar']['classification']=='finite'
r={'scope':'Finite held-out source experiment, 2 seeds, signed Z grid and X−4/0/4. Native registered jagged actual scalar and singleton volume;32 actual layer native samples; source-derived native floor/fraction/fade verification; isolated actual pure finalDensity widths1/2 and aquifer state IDs. No generated chunks or client, no universal threshold. Layer nonfinite prediction explicitly tested and exceptions retained. FinalDensity branch/interpolation outputs measured separately, not predicted directly from jagged scalar.','parent_jagged_receipt_sha256':sha(Q),'plan_sha256':sha(P/'PLAN.json'),'source_sha256':sha(P/'HeldOutNoiseProbe.java'),'verifier_sha256':sha(P/'verify_heldout.py'),'source_helpers_sha256':{n:sha(G/n) for n in ['JaggedNoiseProbe.java','OperandChainProbe.java']},'cases':list(cases.values()),'layer_metadata':list(dict(seed=s,index=i,**v) for (s,i),v in metadata.items()),'layers':list(layers.values()),'raw_files':raw,'predictions':{'layer_prediction_exceptions':pred_ex,'floor_saturated_but_fade_finite':saturation_finite,'scalar_vs_singleton_volume_bit_exceptions':case_ex,'jagged_scalar_class_counts':dict(whole_layer_classes),'final_width_changed_cases':width_changes},'cold':None}
if len(sys.argv)>1:
 assert sorted(L)==sorted(log('reverse'));assert len(raw)==len(list((P/'reverse').glob('*')))
 r['cold']={'exact_raw_files':len(raw),'exact_bytes':sum(v['bytes'] for v in raw.values()),'exact_canonical_log_rows':len(L)}
(P/'NATIVE_HELDOUT_NOISE_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
for c in cases.values():
 print(c['seed'],c['x'],c['z'],c['jagged_scalar']['classification'],c['saturated_layers'],c['nonfinite_fade_layers'],[(d['width_x'],d['nan'],d['known_stone_count']) for d in c['final_widths']],c['final_width_transition']['different_state_ids'])
print('SUMMARY',dict(whole_layer_classes),'layer exceptions',len(pred_ex),'saturated finite',len(saturation_finite),'scalar volume exact exceptions',len(case_ex),'width changes',len(width_changes))
