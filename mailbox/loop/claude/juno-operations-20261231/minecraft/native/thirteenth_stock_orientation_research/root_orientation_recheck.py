from pathlib import Path
import json,csv,math,hashlib
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_LOOK_ANGLE_RECEIPT.json';d=json.loads(s.read_text())
def eq(a,b):return len(a)==len(b) and all(abs(x-y)<1e-3 for x,y in zip(a,b))
def limit(now,goal,cap):
 delta=(goal-now+180)%360-180
 return now+max(-cap,min(cap,delta))
cnt=0
for seed in (42,1337):
 f=p/f'seed{seed}.log';assert sha(f)==d['native_logs'][f.name]
 ls=list(csv.reader(f.read_text().splitlines()))
 pr={(r[2],int(r[3])):r for r in ls if r and r[0]=='LOOK_PRED'}
 ac={(r[2],int(r[3])):r for r in ls if r and r[0]=='LOOK_ACTUAL'}
 assert set(pr)==set(ac) and len(pr)==16
 for x in (x for x in d['rows'] if x['seed']==seed):
  k=x['scenario'],x['call_index'];r=pr[k];a=ac[k]
  assert eq(list(map(float,r[4:7])),x['target_delta'])
  now=list(map(float,r[7:9]));caps=list(map(float,r[9:11]));assert eq(now,x['native_before_yaw_pitch']) and eq(caps,x['caps_yaw_pitch'])
  dx,dy,dz=x['target_delta'];go=[math.degrees(math.atan2(dz,dx))-90,math.degrees(math.atan2(dy,math.hypot(dx,dz)))]
  assert eq(go,x['source_derived_desired_yaw_inner_pitch'])
  expected=[limit(now[0],go[0],caps[0]),-limit(now[1],go[1],caps[1])] if x['explicit_direct_call'] else now
  assert eq(expected,x['prediction_yaw_pitch']) and eq(expected,list(map(float,a[4:6]))) and eq(expected,x['native_actual_yaw_pitch'])
  assert eq(list(map(float,a[6:9])),x['native_look_vector']) and abs(sum(v*v for v in x['native_look_vector'])-1)<.001
  assert x['native_eye_ray_visible']==(r[16]=='true') and x['explicit_direct_call']==(r[15]=='true')
  assert a[9:]==['true','0','0']
  cnt+=1
 by={x['scenario']:x for x in d['rows'] if x['seed']==seed and x['call_index']==0}
 b,o,n=[by[q]for q in ('blocked_direct_method','opened_direct_method','blocked_no_callback_control')]
 assert not b['native_eye_ray_visible'] and o['native_eye_ray_visible'] and not n['native_eye_ray_visible']
 assert b['native_actual_yaw_pitch']==o['native_actual_yaw_pitch'] and n['native_actual_yaw_pitch']==[0,0]
assert cnt==32
out={'source_sha256':sha(s),'actual_native_angle_pair_rows_checked':cnt,'explicit_calls':28,'no_calls':4,'root_rederived_wrap_cap_pitch':True,'matched_blocked_opened_direction':True,'scope':'Root independent raw log and angle math check; direct helper only, no autonomous AI, actual player, surveillance, or renderer.'}
(p/'ROOT_LOOK_ANGLE_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
