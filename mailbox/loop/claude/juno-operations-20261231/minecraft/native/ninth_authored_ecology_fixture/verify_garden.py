#!/usr/bin/env python3
import pathlib,csv,json,hashlib
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=P.parent/'ninth_stock_ecology_research/NATIVE_GRASS_STOCK_RECEIPT.json';assert sha(prior)=='308cd78035740158bad986c517ff2f132a936a2b239cba4ca03afe262a5c894f'
rows=[];trials=[];norm=[]
for seed in (42,1337):
 log=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['AUTHORED_GARDEN_FIXTURE_PASS',str(seed)] in log
 shade=[False,False];accepted=False;clock=0;local=3;total=0;seen=set();pending=None;wrote=False;trace=[];results=[];beforeCallback=[]
 for r in log:
  if not r or r[0]!='GARDEN_ROW':continue
  _,ss,scope,seq,tick,nativeclock,phase,event,zone,reason,expect,count,mcover,mlight,ucover,ulight,display,witness,dl,wl,local1,local2,reported=r
  seq,tick,nativeclock,zone,expect,count,mcover,mlight,ucover,ulight,display,witness,dl,wl,local1,local2=map(int,[seq,tick,nativeclock,zone,expect,count,mcover,mlight,ucover,ulight,display,witness,dl,wl,local1,local2])
  assert ss==str(seed) and scope=='AUTHORED_FICTION_FIXTURE' and seq==len(trace)
  if phase=='STOCK_MATCHED_PLOTS_AND_AUTHORED_INITIAL_STATE':assert seq==0 and pending is None
  elif phase=='PAIRED_MANUAL_LOCAL_STOCK_GRASS_CALLBACKS':
   assert pending is None;clock+=1;local=2
  elif phase=='DIAGNOSTIC_NATIVE_SOURCE_MARKER_CHANGED':
   assert pending is None and zone in (1,2) and reason in ('shade','open')
   x=reason=='shade';assert shade[zone-1]!=x;shade[zone-1]=x
  elif phase=='PREDICTION_BEFORE_AUTHORED_CALLBACK':
   assert pending is None
   if event in seen:expectedReason='duplicate_event'
   elif zone!=1:expectedReason='unmarked_plot_or_unrelated_action'
   elif shade[0]==accepted:expectedReason='unchanged_marked_state'
   else:expectedReason='marked_native_shade_changed'
   assert reason==expectedReason and expect==(7 if (shade[0] if reason=='marked_native_shade_changed' else accepted) else 5)
   pending=(event,zone,reason,expect);wrote=False
   if reason=='marked_native_shade_changed':beforeCallback.append((clock,display,expect))
  elif phase=='AUTHORED_EXPLICIT_NATIVE_DISPLAY_WRITE':
   assert pending==(event,zone,reason,expect) and reason=='marked_native_shade_changed' and not wrote and event not in seen
   seen.add(event);accepted=shade[0];total+=1;wrote=True
  elif phase=='OBSERVED_NATIVE_PLOT_READBACK':
   assert pending==(event,zone,reason,expect) and wrote==(reason=='marked_native_shade_changed')
   pending=None;results.append({'event':event,'reason':reason,'logical_tick':clock,'native_display':display,'native_witness':witness})
  elif phase=='VIEW_ONLY_READBACK':assert pending is None
  elif phase=='FIXTURE_COMPLETE':assert pending is None and total==2 and clock==5 and not accepted and seq==32
  else:raise AssertionError(phase)
  assert tick==clock and nativeclock==1000+clock and count==total
  assert [mcover,ucover]==[int(x) for x in shade] and [mlight,ulight]==[0 if x else 15 for x in shade]
  assert (display,witness,dl,wl,local1,local2)==(7 if accepted else 5,5,15,15,local,local)
  assert reported==str(accepted).lower()
  rows.append({'seed':seed,'sequence':seq,'logical_tick':clock,'actual_world_clock':nativeclock,'phase':phase,'event':event,'zone':zone,'reason':reason,'predicted_display':expect,'explicit_authored_transitions':total,'marked_native_cover':mcover,'marked_native_light':mlight,'unmarked_native_cover':ucover,'unmarked_native_light':ulight,'native_paired_display_meta':display,'native_witness_display_meta':witness,'native_display_lights':[dl,wl],'native_local_stock_grass_targets':[local1,local2],'authored_accepted_shade':accepted});trace.append(r[2:])
 assert len(trace)==33 and beforeCallback==[(3,5,7),(5,7,5)]
 assert [x['reason'] for x in results]==['unchanged_marked_state','unmarked_plot_or_unrelated_action','unmarked_plot_or_unrelated_action','marked_native_shade_changed','duplicate_event','unchanged_marked_state','unmarked_plot_or_unrelated_action','marked_native_shade_changed','duplicate_event']
 norm.append(trace);trials.append({'seed':seed,'explicit_local_stock_callbacks_each_display':5,'authored_transitions':total,'before_authored_callback_and_expected_native_return':beforeCallback,'events':results})
assert norm[0]==norm[1]
summary={'seeds':2,'native_readback_rows':len(rows),'actual_matched_local_manual_stock_callbacks_total':20,'explicit_authored_cross_plot_transitions_total':4,'rejected_unmarked_unrelated_duplicate_or_unchanged_events_total':14,'each_local_grass_target_equal_after_paired_ticks':True,'each_distant_display_light_15':True,'untouched_matched_display_stays_meta5':True,'marked_shade_then_no_callback_unchanged_before_explicit_transition':True,'marked_reversal_wait_unchanged_then_explicit_return':True,'normalized_trace_identical_across_seeds':True}
q={'scope':'AUTHORED_FICTION_FIXTURE. Actual native Beta1.7.3 source cover/light and distant wool indicator ID35 metadata, actual matched manual stock local grass callbacks, explicit fictional cross-plot controller reads selected source shade and writes indicator only. No stock remote connection, natural timing, consciousness, player, world save, client or gameplay. Explicit source changes and controller callbacks are diagnostic staged inputs.','prior_stock_receipt_sha256':sha(prior),'source_sha256':sha(P/'AuthoredBalanceGarden.java'),'verifier_sha256':sha(P/'verify_garden.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'source_display_distance_blocks':32,'summary':summary,'trials':trials,'rows':rows,'actual_gameplay_verified':False,'world_consciousness_verified':False}
(P/'NATIVE_AUTHORED_GARDEN_FIXTURE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
