#!/usr/bin/env python3
"""Independent trace audit: explicit authored schedule insertion and true native stock callbacks, never gameplay."""
import pathlib,csv,json,hashlib,collections,zipfile
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def flag(v):assert v in ('true','false');return v=='true'
prior=D/'wrong_world_tick_research/NATIVE_WRONG_WORLD_TICK_MECHANICS_RECEIPT.json'
assert sha(prior)=='471a0e4661357471a9cf06dc68e1e77ed5faeb3418e75ba49bd5c8d264a003b9'
source=P/'AuthoredDiscardedSignalFixture.java'
text=source.read_text()
assert text.count('f.w.c(AX,Y,Z,93,DELAY)')==1 and text.index('consumed.add(c.id)')<text.index('f.w.c(AX,Y,Z,93,DELAY)') and 'AUTHORED_EXPLICIT_INJECT_NEW_NATIVE_SCHEDULE' in text
scenario_names=['never_input_reload','ordinary_pulse_then_reload','reload_before_old_due','replacement_not_discard','marked_two_fresh_discards','witness_calibration_separate']
allrows=[];summary=[];tickets=[];metas=[]
for seed in (42,1337):
 groups=collections.defaultdict(list);met={}
 for r in csv.reader((P/f'seed{seed}.log').read_text().splitlines()):
  if not r:continue
  if r[0]=='FIXTURE_META':
   _,s,scenario,label,x,bx,y,z,lz,d,settle,remaining,base=r
   assert int(s)==seed and label=='AUTHORED_FICTION_FIXTURE' and scenario not in met and list(map(int,(x,bx,y,z,lz,d,base)))==[8,12,110,8,9,8,1000] and int(settle)>=1 and int(remaining)>=0
   met[scenario]={'seed':seed,'scenario':scenario,'actual_marked_repeater_xyz':[8,110,8],'actual_witness_repeater_xyz':[12,110,8],'lever_z':9,'native_delay_world_ticks':8,'native_clock_base':1000,'initial_due_backlog_drain_calls':int(settle),'remaining_future_queue_entries_before_bench':int(remaining)}
   metas.append(met[scenario]);continue
  if r[0]!='FIXTURE_ROW':continue
  _,s,scenario,label,t,event,ticket,aid,bid,am,bm,ai,ao,bi,bo,ar,br,diag,ap,bp,inj,proof,wt,status=r
  t,aid,bid,am,bm,inj,proof,wt=map(int,(t,aid,bid,am,bm,inj,proof,wt));ai,ao,bi,bo,ar,br,diag=map(flag,(ai,ao,bi,bo,ar,br,diag))
  assert int(s)==seed and label=='AUTHORED_FICTION_FIXTURE' and scenario in met and ai==bool(am&8) and bi==bool(bm&8) and ao==(aid==94) and bo==(bid==94) and ar==br==diag and am in (5,13) and bm in (5,13)
  a={'scope':'AUTHORED_FICTION_FIXTURE','seed':seed,'scenario':scenario,'native_world_tick_relative':t,'event':event,'ticket_id':ticket,'marked_native_block_id':aid,'witness_native_block_id':bid,'marked_lever_metadata':am,'witness_lever_metadata':bm,'marked_native_input_signal':ai,'marked_native_output_signal':ao,'witness_native_input_signal':bi,'witness_native_output_signal':bo,'marked_required_chunks_resident':ar,'witness_required_chunks_resident':br,'diagonal_chunk_resident':diag,'marked_native_pending':ap,'witness_native_pending':bp,'authored_injections_total':inj,'verified_stock_discards_total':proof,'witness_native_lever_toggles':wt,'controller_status':status}
  groups[scenario].append(a);allrows.append(a)
 assert list(met)==scenario_names and 'AUTHORED_FIXTURE_PASS,'+str(seed)+',6' in (P/f'seed{seed}.log').read_text()
 for name,g in groups.items():
  assert g[0]['event']=='STOCK_MATCHED_BENCH_SETUP' and g[-1]['event']=='FIXTURE_COMPLETE'
  previnj=prevproof=0;triggers={};armed={};injected={};ons={};offs={};prev=None
  for r in g:
   t=r['native_world_tick_relative'];event=r['event'];ticket=r['ticket_id']
   if prev:assert t>=prev['native_world_tick_relative']
   if name!='witness_calibration_separate':assert r['witness_native_block_id']==93 and not r['witness_native_input_signal'] and not r['witness_native_output_signal'] and r['witness_native_pending']=='-' and r['witness_native_lever_toggles']==0
   assert r['authored_injections_total']==previnj+(event=='AUTHORED_EXPLICIT_INJECT_NEW_NATIVE_SCHEDULE')
   assert r['verified_stock_discards_total']==prevproof+(event=='AUTHORED_RULE_ARMED_FROM_VERIFIED_STOCK_DISCARD')
   previnj=r['authored_injections_total'];prevproof=r['verified_stock_discards_total']
   if event=='STOCK_MARKED_LEVER_ON':
    assert ticket not in triggers and ticket!='-' and r['marked_native_input_signal'] and r['marked_native_block_id']==93 and r['marked_native_pending']==f'93:{t+8}'
    triggers[ticket]=t
   elif event=='STOCK_MARKED_LEVER_OFF':
    assert ticket in triggers and not r['marked_native_input_signal'] and r['marked_native_pending']==f'93:{triggers[ticket]+8}' and t==triggers[ticket]+1
   elif event=='AUTHORED_RULE_ARMED_FROM_VERIFIED_STOCK_DISCARD':
    assert ticket in triggers and ticket not in armed and t==triggers[ticket]+8 and prev and prev['event']=='STOCK_SCHEDULED_PROCESS_AFTER' and prev['native_world_tick_relative']==t
    earlier=next(x for x in reversed(g[:g.index(r)-1]) if x['event']=='DIAGNOSTIC_EXPLICIT_NATIVE_NEIGHBOR_EVICTION')
    assert earlier['marked_native_pending']==f'93:{t}' and not earlier['marked_required_chunks_resident']
    assert not r['marked_required_chunks_resident'] and r['marked_native_block_id']==93 and not r['marked_native_input_signal'] and not r['marked_native_output_signal'] and r['marked_native_pending']=='-' and r['controller_status']=='ARMED:'+ticket
    armed[ticket]=t
   elif event=='AUTHORED_EXPLICIT_INJECT_NEW_NATIVE_SCHEDULE':
    assert ticket in armed and ticket not in injected and prev and prev['event']=='DIAGNOSTIC_ACTUAL_NATIVE_NEIGHBOR_RELOAD' and prev['native_world_tick_relative']==t
    assert prev['controller_status']=='ARMED:'+ticket and prev['marked_native_pending']=='-' and r['marked_required_chunks_resident'] and not r['marked_native_output_signal'] and not r['marked_native_input_signal'] and r['marked_native_pending']==f'93:{t+8}' and r['controller_status']=='REPLAY_ACTIVE:'+ticket
    injected[ticket]=t
   elif event=='AUTHORED_REPLAY_NATIVE_ON_CALLBACK':
    assert ticket in injected and ticket not in ons and t==injected[ticket]+8 and prev and prev['event']=='STOCK_SCHEDULED_PROCESS_AFTER' and prev['native_world_tick_relative']==t
    assert r['marked_native_block_id']==94 and r['marked_native_output_signal'] and not r['marked_native_input_signal'] and r['marked_native_pending']==f'94:{t+8}'
    ons[ticket]=t
   elif event=='AUTHORED_REPLAY_NATIVE_OFF_CALLBACK':
    assert ticket in ons and ticket not in offs and t==ons[ticket]+8 and r['marked_native_block_id']==93 and not r['marked_native_output_signal'] and r['marked_native_pending']=='-' and r['controller_status']=='IDLE'
    offs[ticket]=t
   prev=r
  assert set(armed)==set(injected)==set(ons)==set(offs)
  actual_marked_on=[r['native_world_tick_relative'] for r in g if r['event']=='STOCK_SCHEDULED_PROCESS_AFTER' and r['marked_native_output_signal']]
  actual_witness_on=[r['native_world_tick_relative'] for r in g if r['event']=='STOCK_SCHEDULED_PROCESS_AFTER' and r['witness_native_output_signal']]
  assert g[-1]['controller_status']=='IDLE' and g[-1]['marked_native_pending']==g[-1]['witness_native_pending']=='-'
  if name=='marked_two_fresh_discards':
   assert list(triggers.values())==[0,36] and list(armed.values())==[8,44] and list(injected.values())==[9,45] and list(ons.values())==[17,53] and list(offs.values())==[25,61]
   assert actual_marked_on==list(range(17,25))+list(range(53,61)) and not actual_witness_on
   noops=[r for r in g if r['event']=='AUTHORED_RELOAD_NOOP_NO_UNCONSUMED_DISCARD'];assert [r['native_world_tick_relative'] for r in noops]==[27,64] and [r['authored_injections_total'] for r in noops]==[1,2] and all(r['marked_native_pending']=='-' and not r['marked_native_output_signal'] for r in noops)
   dup=[r for r in g if r['event']=='AUTHORED_DUPLICATE_RELOAD_CALLBACK_NOOP'];assert len(dup)==1 and dup[0]['native_world_tick_relative']==9 and dup[0]['authored_injections_total']==1 and dup[0]['marked_native_pending']=='93:17'
  else:
   assert not injected and not armed
   if name in ('ordinary_pulse_then_reload','reload_before_old_due'):assert actual_marked_on==list(range(8,16))
   elif name=='replacement_not_discard':assert not actual_marked_on and g[-1]['marked_native_block_id']==1
   elif name=='never_input_reload':assert not actual_marked_on and not triggers
   elif name=='witness_calibration_separate':assert not actual_marked_on and actual_witness_on==list(range(8,16)) and g[-1]['witness_native_lever_toggles']==2
   else:raise AssertionError(name)
  for ticket,t in injected.items():tickets.append({'seed':seed,'scenario':name,'ticket_id':ticket,'stock_trigger_tick':triggers[ticket],'observed_stock_discard_tick':armed[ticket],'controlled_reload_and_explicit_new_authored_schedule_tick':t,'native_output_on_tick':ons[ticket],'native_output_off_tick':offs[ticket],'one_injection_only':True})
  summary.append({'seed':seed,'scenario':name,'kind':'AUTHORED_POSITIVE' if name=='marked_two_fresh_discards' else ('SEPARATE_CALIBRATION' if name=='witness_calibration_separate' else 'NEGATIVE_CONTROL'),'rows':len(g),'native_marked_output_on_ticks':actual_marked_on,'native_witness_output_on_ticks':actual_witness_on,'authored_injections':len(injected),'verified_stock_discard_proofs':len(armed),'witness_toggles':g[-1]['witness_native_lever_toggles'],'passed':True})
assert len(summary)==12 and len(tickets)==4 and sum(r['authored_injections'] for r in summary)==4
jar=D/'client_prereqs/b1.7.3/client.jar';assert sha(jar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
with zipfile.ZipFile(jar) as z:classhash={c:hashlib.sha256(z.read(c+'.class')).hexdigest() for c in ('fd','wo','xr','qy','ok','uu')}
report={'scope':'AUTHORED_FICTION_FIXTURE; separately authored story controller explicitly schedules NEW native Beta1.7.3 events after observed stock discard. Actual official native in-memory block ID/signal/scheduler readback, manual world clock, explicit diagnostic neighbor queue eviction/reload. Not stock vanilla rule, actual player/client/rendered footage, real-time timing, user world, natural unloading or world save. No login/EULA.','prior_stock_controls_unchanged_sha256':sha(prior),'beta_client_sha256':sha(jar),'exact_native_class_hashes':classhash,'source_sha256':sha(source),'verifier_sha256':sha(P/'verify_authored_fixture.py'),'log_sha256':{str(seed):sha(P/f'seed{seed}.log') for seed in (42,1337)},'summary':{'seeds':[42,1337],'scenarios':len(summary),'positive_scenarios':2,'negative_controls':8,'separate_witness_calibrations':2,'observed_rows':len(allrows),'explicit_authored_new_schedule_injections':len(tickets),'genuine_stock_discard_proofs':len(tickets),'story_witness_output_events':0,'story_witness_input_events':0,'consumed_reload_extra_injections':0,'all_passed':True},'bench_meta':metas,'scenario_results':summary,'authored_tickets':tickets,'rows':allrows,'actual_native_gameplay_verified':False,'actual_rendered_visibility_verified':False}
(P/'NATIVE_AUTHORED_DISCARDED_SIGNAL_FIXTURE_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
with (P/'AUTHORED_FIXTURE_TIMELINE.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(allrows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(allrows)
print(json.dumps(report['summary'],indent=2))
