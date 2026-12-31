from pathlib import Path
import collections,hashlib,json
p=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
counts={};cases=[]
for seed in (42,1337):
 f=p/f'repeater_seed{seed}.log';groups=collections.defaultdict(list)
 for l in f.read_text().splitlines():
  if l.startswith('TICK_ROW,'):
   _,ss,scene,delay,t,event,lever,id,inp,out,ready,diag,queued=l.split(',')
   assert int(ss)==seed
   groups[scene,int(delay)].append(dict(t=int(t),event=event,id=int(id),inp=inp=='true',out=out=='true',ready=ready=='true',diag=diag=='true',queued=queued))
 assert set(groups)=={(name,d)for name in ('short_input','held_input','never_pressed')for d in (2,4,6,8)}|{(name,8)for name in ('replaced_before_due','diagonal_unloaded_at_due','diagonal_unloaded_at_schedule')}
 for (scene,delay),rows in groups.items():
  pp=[r for r in rows if r['event']=='after_scheduled_processing']
  if scene=='short_input':
   off=next(r for r in rows if r['event']=='lever_off_before_due');assert off['t']==1 and not off['inp'] and off['queued']==f'93:{delay}'
   for r in pp:assert not r['inp'] and r['out']==(delay<=r['t']<2*delay) and r['id']==(94 if r['out']else 93)
  elif scene=='held_input':
   for r in pp:assert r['inp'] and r['out']==(delay<=r['t']) and r['id']==(94 if r['out']else 93)
  elif scene=='never_pressed':
   assert all(not r['inp'] and not r['out'] and r['queued']=='-' for r in pp)
  elif scene=='replaced_before_due':
   assert all(r['id']==1 and not r['out'] and r['queued']=='-' for r in pp)
  elif scene=='diagonal_unloaded_at_due':
   e=next(r for r in rows if r['event']=='explicit_diagnostic_native_eviction');assert not e['ready'] and e['queued']==f'93:{delay}'
   assert all(not r['out'] and r['queued']=='-' for r in pp)
  elif scene=='diagonal_unloaded_at_schedule':
   assert all(not r['out'] and r['queued']=='-'for r in rows)
  else:raise AssertionError(scene)
  cases.append({'seed':seed,'scenario':scene,'delay':delay,'rows':len(rows)})
 counts[str(seed)]={'log_sha256':sha(f),'rows':sum(map(len,groups.values()))}
m=p/'modern_tick_container.log';lines=m.read_text();markers=['MODERN_ELIGIBILITY,10,20,true,1,10','MODERN_ELIGIBILITY_RESUME,21,2,0','MODERN_PACK_UNPACK,110,104,6,130,140,146,0','MODERN_BUDGET,200,1,1,201,0','MODERN_TICK_CONTAINER_PASS'];assert all(v in lines for v in markers)
out={'scope':'Root independent parse of prior native Beta lever/scheduled tick diagnostic logs, 30 scenario/delay/seed cases; native modern container markers only, no new runtime/client or ServerLevel proof.','sources':counts,'beta_cases':cases,'beta_total_rows':sum(r['rows']for r in counts.values()),'modern_log_sha256':sha(m),'modern_markers_verified':len(markers)}
(p/'ROOT_WRONG_WORLD_TICK_LOG_RECHECK.json').write_text(json.dumps(out,indent=2));print(out['sources'],out['beta_total_rows'],len(cases))
