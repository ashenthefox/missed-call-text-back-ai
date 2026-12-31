from pathlib import Path
import csv,json,hashlib
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_PASSIVE_PRESENCE_RECEIPT.json';d=json.loads(s.read_text());total=[0,0,0]
for seed in (42,1337):
 f=p/f'seed{seed}.log';assert sha(f)==d['native_logs'][f.name]
 lines=list(csv.reader(f.read_text().splitlines()))
 ent=next(x for x in d['native_entity'] if x['seed']==seed)
 er=[r for r in lines if r and r[0]=='PRESENCE_ENTITY'];assert len(er)==1 and list(map(float,er[0][4:]))==ent['native_position']+ent['native_bounding_box'];total[0]+=1
 q={(x['phase'],x['test']):x for x in d['native_spatial_queries'] if x['seed']==seed}
 for r in [x for x in lines if x and x[0]=='PRESENCE_QUERY']:
  a=q[(r[2],r[3])];assert list(map(float,r[4:10]))==a['native_query_aabb'];assert (r[10]=='true')==a['excluded_cow_from_generic_query']
  assert list(map(int,r[11:16]))==[a[k]for k in ('native_generic_count','native_cow_class_count','native_sheep_class_count','native_player_class_count','native_world_registered_entity_count')]
  b=ent['native_bounding_box'];c=a['native_query_aabb'];inside=all(min(c[i+3],b[i+3])-max(c[i],b[i])>0 for i in range(3))
  assert a['native_cow_class_count']==int(inside and a['phase']=='registered')
  assert a['native_generic_count']==(0 if a['excluded_cow_from_generic_query']else a['native_cow_class_count'])
  total[1]+=1
 events={x['phase']:x for x in d['native_listener_events'] if x['seed']==seed}
 payloads=[]
 for r in [x for x in lines if x and x[0]=='PRESENCE_EVENT']:
  a=events[r[2]];v=a['native_listener_payload']
  assert r[3]==a['native_dispatch_overload'] and int(r[4])==a['native_world_registered_entity_count']
  assert r[6]==v['synthetic_key'] and list(map(float,r[7:10]))==v['position'] and tuple(map(float,r[10:12]))==(v['volume'],v['pitch'])
  payloads.append(tuple(r[6:]));total[2]+=1
 assert len(set(payloads))==1 and {x['native_world_registered_entity_count'] for x in events.values()}=={0,1}
assert total==[2,20,8]
out={'source_sha256':sha(s),'actual_native_entities_checked':total[0],'actual_native_queries_checked':total[1],'actual_native_callbacks_checked':total[2],'scope':'Root independent raw native passive presence and event readback; AABB overlap rederived, explicit synthetic callback not actual sound/source. No live player or rendered gameplay.'}
(p/'ROOT_PASSIVE_PRESENCE_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
