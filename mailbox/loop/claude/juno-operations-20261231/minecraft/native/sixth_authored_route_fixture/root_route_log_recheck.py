from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;s=P/'NATIVE_AUTHORED_ROUTE_FIXTURE_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keys=['seed','scenario','sequence','logical_tick','native_clock','type','event','node','action','native_input','before','prediction','native_active_marker','authored_writes','native_markers','native_levers']
total=0
for seed in (42,1337):
 f=P/f'seed{seed}.log';assert sha(f)==d['native_logs'][f.name];lines=f.read_text().splitlines()
 raw=[l.split(',')[1:]for l in lines if l.startswith('ROUTE_ROW,')]
 reasons={tuple(l.split(',')[1:4]):l.split(',',4)[4]for l in lines if l.startswith('ROUTE_REASON,')}
 rs=[r for r in d['rows']if r['seed']==seed];assert len(raw)==len(rs)==54
 indexed={(x['scenario'],str(x['sequence'])):x for x in rs};assert len(indexed)==54
 for v in raw:
  x=indexed[v[1],v[3]]
  assert v[2]=='AUTHORED_FICTION_FIXTURE';a=v[:2]+v[3:]
  want=[';'.join(x[k])if isinstance(x[k],list)else str(x[k])for k in keys]
  assert a==want and reasons[str(seed),x['scenario'],str(x['sequence'])]==x['reason']
  assert x['native_clock']==1000+x['logical_tick'] and sum(y=='35:5'for y in x['native_markers'])==1 and all(y in ('35:5','35:7')for y in x['native_markers'])
  assert all(y in ('69:5','69:13')for y in x['native_levers'])
 total+=len(rs)
assert total==108
for r in d['trials']:
 if r['scenario'].endswith('wait'):assert r['at_equal_tick20']==r['final']=='ENTRY' and r['explicit_authored_transitions']==0
 elif r['scenario']=='left_action':assert r['at_equal_tick20']=='WEST' and r['final']=='DEPOT' and r['explicit_authored_transitions']==2
 elif r['scenario']=='right_action':assert r['at_equal_tick20']=='EAST' and r['final']=='ENTRY' and r['explicit_authored_transitions']==2
assert not d['actual_gameplay_verified']and not d['person_presence_or_pursuit_verified']
o={'scope':'Root independent exact 108 recorded native marker+lever rows, reason lines and logical time, explicitly AUTHORED fixture only. Not actual player, natural route behavior, real time or client.','source_sha256':sha(s),'rows':108,'seeds':2,'trials':8,'matched_action_no_action_pairs':4,'explicit_authored_transitions':8,'actual_client_verified':False}
(P/'ROOT_AUTHORED_ROUTE_LOG_RECHECK.json').write_text(json.dumps(o,indent=2));print(o)
