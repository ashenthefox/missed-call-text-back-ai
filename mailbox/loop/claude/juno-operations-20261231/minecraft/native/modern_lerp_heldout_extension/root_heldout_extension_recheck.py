"""Independent all helper float-bit arithmetic reconstruction. No live internal stack instrumentation."""
from pathlib import Path
import json,math,struct,hashlib,collections
from fractions import Fraction
p=Path(__file__).resolve().parent;log=p/'forward.log';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()

def f(s):return struct.unpack('>f',bytes.fromhex(s))[0]
def d(s):return struct.unpack('>d',bytes.fromhex(s))[0]
def f32(v):
 try:return struct.pack('>f',v).hex()
 except OverflowError:return '7f800000'if v>0 else 'ff800000'
def eq(v,raw):return f32(v)==raw or math.isnan(v)and math.isnan(f(raw))
lerp={};corners=collections.defaultdict(dict);axes=collections.defaultdict(dict);results={}
for line in log.read_text().splitlines():
 z=line.split('[STDOUT]: ')[-1].split(',');kind=z[0]
 if kind not in {'LERP','CORNER','AXIS','RESULT'}:continue
 k=tuple(map(int,z[1:5]))
 if kind=='LERP':
  stage=z[5];assert (k,stage)not in lerp;lerp[k,stage]=z[6:]
 elif kind=='CORNER':corners[k][int(z[5])]=z[-1]
 elif kind=='AXIS':axes[k][int(z[5])]=z[-1]
 else:assert k not in results;results[k]=z[5:]
assert len(lerp)==2184 and len(results)==312 and sum(map(len,corners.values()))==2496 and sum(map(len,axes.values()))==936
stages=['X00','X10','X01','X11','Y0','Y1','Z'];counts=collections.Counter();exception=[];counterexamples=[];perseed=collections.defaultdict(collections.Counter);nonfinite_fade_paths=collections.Counter()
for k,v in sorted(results.items()):
 assert set(corners[k])==set(range(8)) and set(axes[k])=={0,1,2}
 for stage in stages:
  t,a,b,delta,prod,out,actual,dbl=lerp[k,stage]
  tf,af,bf=f(t),f(a),f(b)
  assert eq(bf-af,delta) and eq(tf*f(delta),prod) and eq(af+f(prod),out) and (actual==out or math.isnan(f(actual))and math.isnan(f(out)))
  assert tf*f(delta)==d(dbl) or math.isnan(tf*f(delta))and math.isnan(d(dbl))
 final=lerp[k,'Z'];assert final[6]==v[2] and v[2]==v[3]==v[4]==v[5]
 finite_fades=all(math.isfinite(f(x))for x in axes[k].values());finite_out=math.isfinite(f(v[5]));cls=f'fades_finite={finite_fades};scalar_finite={finite_out}'
 counts[cls]+=1;perseed[k[0]][cls]+=1
 if not finite_fades:
  first=[st for st in stages if not math.isfinite(f(lerp[k,st][6]))]
  nonfinite_fade_paths[(tuple(i for i,a in axes[k].items()if not math.isfinite(f(a))),tuple(first))]+=1
 if finite_fades and not finite_out:
  early=all(math.isfinite(f(x))for x in corners[k].values())and all(math.isfinite(f(x))for stage in stages[:-1]for x in lerp[k,stage][:7])and all(math.isfinite(f(x))for x in final[:4])
  if early:
   exact=Fraction(f(final[0]))*Fraction(f(final[3]));maxf=Fraction(f('7f7fffff'));threshold=maxf+Fraction(2**103);match=abs(exact)>threshold and final[4] in ('7f800000','ff800000') and final[4]==final[6] and (exact>0)==(final[4]=='7f800000')
  else:match=False
  if match:
   exception.append({'seed':k[0],'x':k[1],'z':k[2],'layer':k[3],'exact_product_numerator':str(exact.numerator),'exact_product_denominator':str(exact.denominator),'ratio_abs_product_to_max_f32':float(abs(exact)/maxf),'actual_final_bits':final[6]})
  else:counterexamples.append({'coords':k,'all_prior_finite':early,'final_operands':final})
assert len(counts)>=2
expectedseeds={17,-98765,123456789,9223372036854775807};assert set(perseed)==expectedseeds
assert all(sum(v.values())==78 for v in perseed.values())
assert len(exception)+len(counterexamples)==counts['fades_finite=True;scalar_finite=False']
o={'forward_native_log_sha256':sha(log),'actual_cases':len(results),'native_lerp_bit_reconstruction_checks':len(lerp),'new_seed_count':len(perseed),'per_seed_classification':{str(k):dict(v)for k,v in perseed.items()},'classification':dict(counts),'matching_finite_fade_overflow_cases':len(exception),'counterexamples':counterexamples,'nonfinite_fade_path_counts':{str(k):v for k,v in nonfinite_fade_paths.items()},'min_ratio_product_max_f32':min((v['ratio_abs_product_to_max_f32']for v in exception),default=None),'max_ratio_product_max_f32':max((v['ratio_abs_product_to_max_f32']for v in exception),default=None),'case_rows':exception,'scope':'Independent root exact float32 rounded helper-bit arithmetic and rational product verification of separate predeclared forward native layer grid; explicitly records falsifiers, no live method stack instrumentation, world/client or universal cause.'}
(p/'ROOT_HELDOUT_LERP_EXTENSION_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print({k:v for k,v in o.items()if k!='case_rows'})
