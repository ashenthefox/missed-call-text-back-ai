#!/usr/bin/env python3
import pathlib,csv,hashlib,json,zipfile,math
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(x,y,tol=.001):return abs(x-y)<=tol
def step(cur,desired,cap):
 d=(desired-cur+180)%360-180
 return cur+max(-cap,min(cap,d))
tests={
'east_capped':((4,0,0),(0,0),(30,30),3,True,True),
'west_full':((-4,0,0),(0,0),(180,180),1,True,True),
'north_wrap_shortest':((0,0,-4),(170,0),(30,30),1,True,True),
'south_unchanged':((0,0,4),(0,0),(30,30),1,True,True),
'above_full':((4,4,0),(0,0),(180,180),1,True,True),
'below_full':((4,-4,0),(0,0),(180,180),1,True,True),
'above_capped_pitch_repeated':((4,4,0),(0,0),(180,10),3,True,True),
'zero_cap_yaw_from_nonzero_pitch':((4,0,0),(15,12),(0,0),1,True,True),
'no_callback_control':((4,4,0),(15,12),(0,0),1,False,True),
'blocked_direct_method':((4,0,0),(0,0),(30,30),1,True,False),
'blocked_no_callback_control':((4,0,0),(0,0),(30,30),1,False,False),
'opened_direct_method':((4,0,0),(0,0),(30,30),1,True,True)}
rows=[];norm=[]
for seed in (42,1337):
 log=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['NATIVE_LOOK_ANGLE_PROBE_PASS',str(seed)] in log
 meta=[r for r in log if r and r[0]=='LOOK_METADATA'];assert len(meta)==1 and meta[0][:5]==['LOOK_METADATA',str(seed),'Cow','0','1'] and meta[0][5]==meta[0][6]
 preds=[r for r in log if r and r[0]=='LOOK_PRED']; actual=[r for r in log if r and r[0]=='LOOK_ACTUAL'];assert len(preds)==len(actual)==16
 nativeByTest={}
 current=None;prev=None;trace=[]
 for p,a in zip(preds,actual):
  _,ss,tag,i,dx,dy,dz,by,bp,ycap,pcap,desired,inner,ey,ep,called,visible,watchBefore=p
  _,ss2,tag2,j,yaw,pitch,vx,vy,vz,watchAfter,entities,players=a
  i,j=int(i),int(j);vals=map(float,[dx,dy,dz,by,bp,ycap,pcap,desired,inner,ey,ep,yaw,pitch,vx,vy,vz])
  dx,dy,dz,by,bp,ycap,pcap,desired,inner,ey,ep,yaw,pitch,vx,vy,vz=vals
  assert ss==ss2==str(seed) and tag==tag2 and i==j and watchBefore==watchAfter=='true' and entities==players=='0'
  position,initial,caps,repeat,invoke,vis=tests[tag];assert (dx,dy,dz)==position and (ycap,pcap)==caps and 0<=i<repeat
  assert called==str(invoke).lower() and visible==str(vis).lower()
  if i==0:assert (by,bp)==initial
  else:assert prev==(tag,i-1,by,bp)
  # Historical float-pi implementation, native eye heights equal.
  desiredExpected=math.degrees(math.atan2(dz,dx))-90
  innerExpected=math.degrees(math.atan2(dy,math.hypot(dx,dz)))
  assert close(desired,desiredExpected) and close(inner,innerExpected)
  predictedYaw=step(by,desired,ycap) if invoke else by
  predictedPitch=-step(bp,inner,pcap) if invoke else bp
  assert close(ey,predictedYaw) and close(ep,predictedPitch) and close(yaw,ey) and close(pitch,ep)
  ry,rp=math.radians(yaw),math.radians(pitch)
  assert all(close(v,x,.002) for v,x in zip((vx,vy,vz),(-math.sin(ry)*math.cos(rp),-math.sin(rp),math.cos(ry)*math.cos(rp))))
  assert close(math.sqrt(vx*vx+vy*vy+vz*vz),1,.002)
  nativeByTest.setdefault(tag,[]).append((yaw,pitch))
  rows.append({'seed':seed,'scenario':tag,'call_index':i,'target_delta':list(position),'native_before_yaw_pitch':[by,bp],'caps_yaw_pitch':list(caps),'source_derived_desired_yaw_inner_pitch':[desired,inner],'prediction_yaw_pitch':[ey,ep],'native_actual_yaw_pitch':[yaw,pitch],'native_look_vector':[vx,vy,vz],'explicit_direct_call':invoke,'native_eye_ray_visible':vis,'native_watch_and_path_target_unset':True,'native_registered_entities':0,'native_players':0});prev=(tag,i,yaw,pitch);trace.append((p[2:],a[2:]))
 assert set(nativeByTest)==set(tests) and all(len(nativeByTest[k])==x[3] for k,x in tests.items())
 assert nativeByTest['east_capped']==[(-30,-0.0),(-60,-0.0),(-90,-0.0)]
 assert all(close(v,x) for v,x in zip(nativeByTest['north_wrap_shortest'][0],(180,0)))
 assert nativeByTest['above_capped_pitch_repeated']==[(-90,-10),(-90,-0.0),(-90,-10)]
 assert nativeByTest['zero_cap_yaw_from_nonzero_pitch']==[(15,-12)] and nativeByTest['no_callback_control']==[(15,12)]
 assert nativeByTest['blocked_direct_method']==nativeByTest['opened_direct_method']==[(-30,-0.0)] and nativeByTest['blocked_no_callback_control']==[(0,0)]
 norm.append((meta[0][2:],trace))
assert norm[0]==norm[1]
jar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('ls.class','ii.class','bg.class','bx.class','fd.class','sn.class','in.class','bt.class')}
summary={'seeds':2,'actual_passive_native_cow_objects':4,'native_prediction_angle_and_direction_pairs':32,'explicit_direct_native_angle_invocations':28,'no_call_controls':4,'native_yaw_cap_and_shortest_wrap':True,'native_horizontal_vertical_direction_vector_verified':True,'native_blocked_visibility_direct_look_same_as_unblocked':True,'native_pitch_sign_quirk_repeated_and_zero_cap_verified':True,'native_watch_and_path_target_fields_unset_all_rows':True,'normalized_trace_identical_across_seeds':True}
q={'scope':'Actual stock exact Beta1.7.3 passive native Cow orientation helper ls.a(sn,float,float) explicitly invoked on separate controlled native Cow target using actual staged positions. Native eye-ray visibility and native look vector readback. No player, registered/spawned entities, passive AI ticking or autonomous target acquisition, surveillance, actual rendering/client, or harm. Native angle is state not a pixel or intent.','source_semantics':['Direct helper calculates atan2 from target x/z and living eye-height difference, normalizes delta to [-180,180), clamps delta to cap. Historical implementation applies post-step negation to pitch, not yaw. Demonstrated repeated above-target cap sign oscillation and zero-cap nonzero pitch flip are exact historical direct-helper behavior, not modern or universal AI claim.','Separate ls.e(sn) native eye-to-eye ray returns false for tested stone obstruction. Direct angle helper does not consult this visibility function; explicit call still rotates. No claim autonomous looking through walls.','Source idle ls.f_ has separate random target selection via closest-player call within8 and duration; direct helper alone does not assign private watch target or path target. This AI-selection path is source only and never executed here.','Native ls.ac() calls look vector from native yaw/pitch; actual vector readback matches angles with lookup-table tolerance.'],'summary':summary,'official_beta_jar_sha256':sha(jar),'source_class_hashes':classes,'source_sha256':sha(P/'NativeLookAngleProbe.java'),'verifier_sha256':sha(P/'verify_orientation.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'rows':rows,'actual_gameplay_verified':False,'actual_surveillance_or_person_presence_verified':False}
(P/'NATIVE_LOOK_ANGLE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
