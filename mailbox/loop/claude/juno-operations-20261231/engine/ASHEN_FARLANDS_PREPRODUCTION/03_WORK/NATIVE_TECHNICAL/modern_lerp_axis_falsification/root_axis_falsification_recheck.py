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
assert len(lerp)==2744 and len(results)==392 and sum(map(len,corners.values()))==3136 and sum(map(len,axes.values()))==1176
# Exact verified Mth.lerp3 native bytecode evaluation order; separate from logging order.
stages=['X00','X10','Y0','X01','X11','Y1','Z'];counts=collections.Counter();firstops=collections.Counter();perseed=collections.defaultdict(collections.Counter);finite_case_rows=[];other=[]
for k,v in sorted(results.items()):
 assert set(corners[k])==set(range(8)) and set(axes[k])=={0,1,2}
 for stage in stages:
  t,a,b,delta,prod,out,actual,dbl=lerp[k,stage]
  tf,af,bf=f(t),f(a),f(b)
  assert eq(bf-af,delta) and eq(tf*f(delta),prod) and eq(af+f(prod),out) and (actual==out or math.isnan(f(actual))and math.isnan(f(out)))
  assert tf*f(delta)==d(dbl) or math.isnan(tf*f(delta))and math.isnan(d(dbl))
 final=lerp[k,'Z'];assert final[6]==v[2] and v[2]==v[3]==v[4]==v[5]
 finite_fades=all(math.isfinite(f(x))for x in axes[k].values());finite_out=math.isfinite(f(v[5]));cls=f'fades_finite={finite_fades};scalar_finite={finite_out}';counts[cls]+=1;perseed[k[0]][cls]+=1
 if finite_fades and not finite_out:
  if any(not math.isfinite(f(x))for x in corners[k].values()):first='nonfinite_corner';values={}
  else:
   first=None
   for stage in stages:
    row=lerp[k,stage]
    for j,op in ((3,'subtraction'),(4,'multiplication'),(5,'addition')):
     if not math.isfinite(f(row[j])):
      first=f'{stage}:{op}';values={'operand_t_bits':row[0],'lower_bits':row[1],'upper_bits':row[2],'delta_bits':row[3],'product_bits':row[4],'sum_bits':row[5],'actual_native_lerp_bits':row[6]};break
    if first:break
   assert first
  firstops[first]+=1
  finite_case_rows.append({'seed':k[0],'x':k[1],'z':k[2],'layer':k[3],'first_reconstructed_nonfinite_operation':first,'native_scalar_bits':v[5],**values})
 else:other.append({'seed':k[0],'x':k[1],'z':k[2],'layer':k[3],'classification':cls,'native_scalar_bits':v[5]})
assert len(finite_case_rows)==counts['fades_finite=True;scalar_finite=False']
o={'forward_log_sha256':sha(log),'actual_layer_cases':len(results),'native_lerp_bit_reconstruction_checks':len(lerp),'finite_fade_nonfinite_cases':len(finite_case_rows),'classification':dict(counts),'first_reconstructed_operations':dict(firstops),'finite_case_rows':finite_case_rows,'other_cases':other,'per_seed':{str(k):dict(v)for k,v in perseed.items()},'universal_final_z_only_counterexamples':sum(n for k,n in firstops.items()if k!='Z:multiplication'),'scope':'Independent struct-rounded helper arithmetic matching logged actual native outputs, source-native Mth.lerp3 evaluation order, bounded transposed X/diagonal cases. Internal local operations reconstructed, not runtime stack instrumentation or universal mechanism.'}
(p/'ROOT_AXIS_LERP_FALSIFICATION_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print({k:v for k,v in o.items()if k not in ('finite_case_rows','other_cases')})
