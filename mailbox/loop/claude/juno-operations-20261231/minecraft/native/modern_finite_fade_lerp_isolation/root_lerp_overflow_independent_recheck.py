"""Independent all helper float-bit arithmetic reconstruction. No live internal stack instrumentation."""
from pathlib import Path
import json,math,struct,hashlib,collections
from fractions import Fraction
p=Path(__file__).resolve().parent;src=p/'NATIVE_FINITE_FADE_LERP_RECEIPT.json';r=json.loads(src.read_text());log=p/'forward.log';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(log)==r['native_log_sha256']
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
assert len(lerp)==588 and len(results)==84 and sum(map(len,corners.values()))==672 and sum(map(len,axes.values()))==252
stages=['X00','X10','X01','X11','Y0','Y1','Z'];counts=collections.Counter();exceptions=[]
for k,v in results.items():
 assert set(corners[k])==set(range(8)) and set(axes[k])=={0,1,2}
 for stage in stages:
  t,a,b,delta,prod,out,actual,dbl=lerp[k,stage]
  tf,af,bf=f(t),f(a),f(b)
  assert eq(bf-af,delta) and eq(tf*f(delta),prod) and eq(af+f(prod),out) and (actual==out or math.isnan(f(actual))and math.isnan(f(out)))
  assert tf*f(delta)==d(dbl) or math.isnan(tf*f(delta))and math.isnan(d(dbl))
 final=lerp[k,'Z'];assert final[6]==v[2] and v[2]==v[3]==v[4]==v[5]
 finite_fades=all(math.isfinite(f(x))for x in axes[k].values());finite_out=math.isfinite(f(v[5]));counts[finite_fades,finite_out]+=1
 if finite_fades and not finite_out:
  assert all(math.isfinite(f(x))for x in corners[k].values())
  assert all(math.isfinite(f(x))for stage in stages[:-1]for x in lerp[k,stage][:7])
  assert all(math.isfinite(f(x))for x in final[:4])
  exact=Fraction(f(final[0]))*Fraction(f(final[3]));maxf=Fraction(f('7f7fffff'));threshold=maxf+Fraction(2**103)
  assert abs(exact)>threshold and f(final[4]) in (math.inf,-math.inf) and final[4]==final[6]
  assert (exact>0)==(final[4]=='7f800000')
  exceptions.append({'seed':k[0],'x':k[1],'z':k[2],'layer':k[3],'exact_product_numerator':str(exact.numerator),'exact_product_denominator':str(exact.denominator),'absolute_product_over_max_f32':float(abs(exact)/maxf),'native_final_bits':final[6]})
assert counts=={(True,False):24,(True,True):48,(False,False):12} and len(exceptions)==24
assert {(z['seed'],z['x'],z['z'],z['layer'])for z in exceptions}=={(z['seed'],z['x'],z['z'],z['layer'])for z in r['exceptions']}
o={'source_receipt_sha256':sha(src),'native_log_sha256':sha(log),'actual_native_lerp_calls_rechecked':588,'native_corner_results_checked_finite_in_exceptions':24*8,'prior_native_layer_cases':84,'finite_fade_nonfinite_cases':24,'product_overflow_exact_fraction_cases':24,'min_abs_product_over_max_f32':min(z['absolute_product_over_max_f32']for z in exceptions),'max_abs_product_over_max_f32':max(z['absolute_product_over_max_f32']for z in exceptions),'exceptions':exceptions,'scope':'Separate root stdlib bit/rounding and exact rational product reconstruction of actual logged native helper operands. It agrees with the actual native final helper/scalar; not patched internal stack instrumentation, universal cause, live world or actual client.'}
(p/'ROOT_FINITE_FADE_OVERFLOW_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print({k:v for k,v in o.items()if k!='exceptions'})
