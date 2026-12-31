#!/usr/bin/env python3
import pathlib,csv,json,hashlib,zipfile,math
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[];events=[];entity=[];norm=[]
def truth(x):assert x in ('true','false');return x=='true'
def intersects(a,b):return all(a[i+3]>b[i] and a[i]<b[i+3] for i in range(3))
for seed in (42,1337):
 log=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['NATIVE_PASSIVE_PRESENCE_PROBE_PASS',str(seed)] in log
 e=[r for r in log if r and r[0]=='PRESENCE_ENTITY'];assert len(e)==1
 _,ss,typ,eid,x,y,z,*box=e[0];box=list(map(float,box))
 assert ss==str(seed) and typ=='Cow' and eid=='0' and list(map(float,(x,y,z)))==[8.5,110,8.5] and box==[8.05,110,8.05,8.95,111.3,8.95]
 entity.append({'seed':seed,'native_registry_type':typ,'native_runtime_id':int(eid),'native_position':[8.5,110,8.5],'native_bounding_box':box})
 qr=[r for r in log if r and r[0]=='PRESENCE_QUERY'];assert len(qr)==10
 expected=[('unregistered','near'),('unregistered','matched_far'),('registered','near'),('registered','matched_far'),('registered','broad'),('registered','exclude_self'),('registered','x_exact_touch'),('registered','x_overlap_0_01'),('registered','y_exact_touch'),('registered','y_overlap_0_01')]
 for r,phaseTag in zip(qr,expected):
  _,ss,phase,tag,*tail=r;coords=list(map(float,tail[:6]));exclude,anyCount,cowCount,sheepCount,playerCount,total,anyCow,cowFound=tail[6:]
  assert ss==str(seed) and (phase,tag)==phaseTag
  exclude,anyCow,cowFound=map(truth,(exclude,anyCow,cowFound))
  anyCount,cowCount,sheepCount,playerCount,total=map(int,(anyCount,cowCount,sheepCount,playerCount,total))
  expectedCows=int(phase=='registered' and intersects(box,coords))
  assert cowCount==expectedCows and anyCount==(0 if exclude else expectedCows) and anyCow==bool(anyCount) and cowFound==bool(cowCount)
  assert sheepCount==playerCount==0 and total==int(phase=='registered') and exclude==(tag=='exclude_self')
  if tag=='near' or tag=='exclude_self':assert coords==[7,109,7,10,113,10]
  if tag=='matched_far':assert coords==[39,109,7,42,113,10]
  if tag=='broad':assert coords==[7,109,7,42,113,10]
  if tag=='x_exact_touch':assert coords[0]==box[3] and not intersects(coords,box)
  if tag=='x_overlap_0_01':assert math.isclose(coords[0],box[3]-.01) and intersects(coords,box)
  if tag=='y_exact_touch':assert coords[1]==box[4] and not intersects(coords,box)
  if tag=='y_overlap_0_01':assert math.isclose(coords[1],box[4]-.01) and intersects(coords,box)
  rows.append({'seed':seed,'phase':phase,'test':tag,'native_query_aabb':coords,'excluded_cow_from_generic_query':exclude,'native_generic_count':anyCount,'native_cow_class_count':cowCount,'native_sheep_class_count':sheepCount,'native_player_class_count':playerCount,'native_world_registered_entity_count':total,'generic_contains_exact_native_cow':anyCow,'class_contains_exact_native_cow':cowFound})
 er=[r for r in log if r and r[0]=='PRESENCE_EVENT'];assert len(er)==4
 phases=[('unregistered_coordinate','COORDINATE_OVERLOAD',0),('unregistered_native_entity_overload','ENTITY_OVERLOAD',0),('registered_native_entity_overload','ENTITY_OVERLOAD',1),('registered_coordinate','COORDINATE_OVERLOAD',1)]
 for r,exp in zip(er,phases):
  _,ss,phase,overload,total,added,*payload=r
  assert ss==str(seed) and (phase,overload,int(total))==exp and int(added)==int(total)
  assert payload==['fixture.presence_marker','8.500000','110.000000','8.500000','1.00','1.00']
  events.append({'seed':seed,'phase':phase,'native_dispatch_overload':overload,'native_world_registered_entity_count':int(total),'native_entity_added_listener_callbacks':int(added),'native_listener_payload':{'synthetic_key':payload[0],'position':list(map(float,payload[1:4])),'volume':float(payload[4]),'pitch':float(payload[5])},'actual_audio_playback':False})
 norm.append(([r[2:] for r in qr],[r[2:] for r in er],e[0][2:]))
assert norm[0]==norm[1]
jar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('fd.class','lm.class','eq.class','pm.class','bx.class','sn.class','jc.class')}
summary={'seeds':2,'actual_native_passive_cow_objects':2,'actual_native_chunk_insertions':2,'native_spatial_query_rows':20,'native_event_listener_callbacks':8,'same_native_listener_payload_when_no_registered_entity':True,'same_native_listener_payload_after_registration':True,'exact_bound_touch_zero_and_0_01_overlap_one':True,'matched_far_region_empty':True,'actual_native_player_class_count_zero_all_tests':True,'normalized_traces_identical':True}
q={'scope':'Actual stock Beta1.7.3 native passive cow object construction and insertion into loaded native chunk of disposable ordinary memory world. Native bounded generic/class entity queries and native sound-dispatch listener callback, synthetic key only, explicit staged dispatch, no audio file/playback, natural animal sound, source inference, animal AI/world ticking, real player/client or harm. Listener records tuple not entity identity. No actual rendered imagery.','source_semantics':['fd.b(sn) inserts non-player into loaded chunk and native global entity list, forwards add callback. fd.a(sn) is separate queue operation not used.','fd.b(sn,eq) generic query scans loaded chunk range padded by2 and excludes specified entity; fd.a(Class,eq) class query distinct, no excluded entity parameter. Exact tested AABB faces touching produce zero; positive 0.01-block overlap produces one.','fd.a(sn,key,volume,pitch) sends pm sound listener key and entity x,y−height offset,z, volume,pitch; coordinate overload sends same tuple with supplied coordinates. No registered-membership check in either dispatch branch, no entity identity in listener callback. Explicit synthetic dispatch performed both before and after actual native registration, no asset playback.'],'summary':summary,'official_beta_jar_sha256':sha(jar),'source_class_hashes':classes,'source_sha256':sha(P/'NativePassivePresenceProbe.java'),'verifier_sha256':sha(P/'verify_presence.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'native_entity':entity,'native_spatial_queries':rows,'native_listener_events':events,'actual_player_presence_or_absence_in_live_world_verified':False,'actual_gameplay_verified':False}
(P/'NATIVE_PASSIVE_PRESENCE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
