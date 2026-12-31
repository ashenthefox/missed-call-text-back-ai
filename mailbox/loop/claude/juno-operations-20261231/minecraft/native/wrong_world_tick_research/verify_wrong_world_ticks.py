#!/usr/bin/env python3
"""Independent actual Beta native scheduled bench traces and modern container/source checks."""
import pathlib,csv,json,hashlib,re,zipfile,collections
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
def flag(s):assert s in ('true','false');return s=='true'
beta=(P/'beta_fd.local.txt').read_text();block=(P/'blocks_schedule.local.txt').read_text();lever=(P/'lever.local.txt').read_text();modern=(P/'modern_ticks_bytecode.local.txt').read_text();ms=(P/'modern_diode_server.local.txt').read_text();bootstrap=(P/'modern_server_bootstrap.local.txt').read_text()
schedule=beta.split('public void c(int, int, int, int, int);',1)[1].split('public void g();',1)[0]
proc=beta.split('public boolean a(boolean);',1)[1].split('public void q(int, int, int);',1)[0]
assert 'bipush        8' in schedule and 'Method a:(IIIIII)Z' in schedule and 'InterfaceMethod java/util/Set.contains:' in schedule and 'Method ei.f:()J' in schedule
assert 'sipush        1000' in proc and 'bipush        8' in proc and proc.index('TreeSet.remove:')<proc.index('Method a:(IIIIII)Z')<proc.index('Method uu.a:(Lfd;IIILjava/util/Random;)V')
random=beta.split('protected void n();',1)[1].split('public boolean a(boolean);',1)[0]
assert 'bipush        9' in random and 'bipush        80' in random and 'Field uu.n:[Z' in random
rep=block.split('public class wo extends uu',1)[1].split('public class oi extends uu',1)[0]
assert 'Method fd.c:(IIIII)V' in rep and 'Field uu.bj:Luu;' in rep and 'Field uu.bi:Luu;' in rep
assert 'public boolean a(fd, int, int, int, gs);' in lever
ids=list(csv.reader((P/'block_identity.log').read_text().splitlines()));native_ids={int(r[1]):r[2:] for r in ids if r and r[0]=='BLOCK'}
assert native_ids[93]==native_ids[94]==['wo','false','10'] and native_ids[77]==['oi','true','20'] and native_ids[69][0]=='xr'
cases=[];rows=[];settle=[]
for seed in (42,1337):
 groups=collections.defaultdict(list)
 for r in csv.reader((P/f'repeater_seed{seed}.log').read_text().splitlines()):
  if not r:continue
  if r[0]=='SETTLE_ROW':
   _,s,d,n,left=r;assert int(s)==seed and 0<=int(d)<=3 and int(n)>=1 and int(left)>=0
   settle.append({'seed':seed,'delay_setting':int(d),'non_real_time_due_backlog_drain_calls_before_bench':int(n),'future_scheduled_entries_after_settle':int(left)})
  if r[0]!='TICK_ROW':continue
  _,s,case,d,t,event,lev,b,i,o,ready,diag,pending=r;s,d,t,lev,b=map(int,(s,d,t,lev,b));i,o,ready,diag=map(flag,(i,o,ready,diag));assert s==seed and d in (2,4,6,8) and lev in (0,8)
  assert i==(lev==8) and o==(b==94) and ready==diag
  q={'seed':s,'case':case,'delay_world_ticks':d,'native_clock_relative_tick':t,'event':event,'lever_powered':bool(lev),'repeater_or_replacement_block_id':b,'native_input_signal':i,'native_output_signal':o,'native_required_radius8_chunks_resident':ready,'diagonal_chunk_resident':diag,'target_scheduled_entries':pending}
  groups[case,d].append(q);rows.append(q)
 for (case,d),g in groups.items():
  if case in ('short_input','held_input','never_pressed'):
   expect=list(range(0 if case=='never_pressed' else 1,2*d+2))
   processed=[r for r in g if r['event']=='after_scheduled_processing'];assert [r['native_clock_relative_tick'] for r in processed]==expect
   for r in processed:
    t=r['native_clock_relative_tick'];held=case=='held_input';short=case=='short_input';on=(held and t>=d) or (short and d<=t<2*d)
    assert r['native_input_signal']==held and r['native_output_signal']==on and r['repeater_or_replacement_block_id']==(94 if on else 93)
    q='93:'+str(d) if (held or short) and t<d else ('94:'+str(2*d) if short and t<2*d else '-')
    assert r['target_scheduled_entries']==q and r['native_required_radius8_chunks_resident']
   if case!='never_pressed':assert g[0]['event']=='setup' and g[1]['event']=='lever_on' and g[1]['target_scheduled_entries']=='93:'+str(d)
   if case=='short_input':assert g[2]['event']=='lever_off_before_due' and not g[2]['native_input_signal'] and g[2]['target_scheduled_entries']=='93:'+str(d)
   cases.append({'seed':seed,'case':case,'delay_world_ticks':d,'rows':len(g),'output_on_ticks':[r['native_clock_relative_tick'] for r in processed if r['native_output_signal']]})
  elif case=='replaced_before_due':
   assert [(r['event'],r['repeater_or_replacement_block_id'],r['target_scheduled_entries']) for r in g]==[('lever_on',93,'93:8'),('stone_replacement',1,'93:8'),('after_scheduled_processing',1,'-')]
   cases.append({'seed':seed,'case':case,'delay_world_ticks':d,'rows':len(g),'stale_target_event_skipped':True})
  elif case=='diagonal_unloaded_at_due':
   assert [r['native_clock_relative_tick'] for r in g]==[0,1,1,8,9,16]
   assert [r['native_required_radius8_chunks_resident'] for r in g]==[True,True,False,False,True,True]
   assert [r['target_scheduled_entries'] for r in g]==['93:8','93:8','93:8','-','-','-'] and all(r['repeater_or_replacement_block_id']==93 and not r['native_output_signal'] for r in g)
   cases.append({'seed':seed,'case':case,'delay_world_ticks':d,'rows':len(g),'due_event_discarded_not_resumed':True,'explicit_diagnostic_private_queue_injection':True})
  elif case=='diagonal_unloaded_at_schedule':
   assert [r['native_required_radius8_chunks_resident'] for r in g]==[False,True] and all(r['target_scheduled_entries']=='-' and r['repeater_or_replacement_block_id']==93 for r in g)
   cases.append({'seed':seed,'case':case,'delay_world_ticks':d,'rows':len(g),'schedule_failed_missing_required_chunk':True,'explicit_diagnostic_private_queue_injection':True})
  else:raise AssertionError(case)
assert len(rows)==334 and len(cases)==30 and len(settle)==30
firstfail=(P/'repeater_initial_backlog_failure.log').read_text();assert 'short pulse timing at 2' in firstfail and 'TICK_ROW,42,short_input,2,2,after_scheduled_processing,0,93,false,false,true,true,93:2' in firstfail
# Exact modern native scheduler static semantics, not actual ServerLevel invocation.
assert 'Field tickCheck:Ljava/util/function/LongPredicate;' in modern and 'LongPredicate.test:(J)Z' in modern and 'Method net/minecraft/world/ticks/ScheduledTick.toSavedTick:(J)' in modern and 'Method net/minecraft/world/ticks/SavedTick.unpack:(JJ)' in modern
assert 'REF_invokeVirtual net/minecraft/server/level/ServerLevel.isPositionTickingWithEntitiesLoaded:(J)Z' in bootstrap
assert 'Method areEntitiesLoaded:(J)Z' in ms and 'ServerChunkCache.isPositionTicking:(J)Z' in ms and 'int 65536' in ms
assert 'Method isLocked:' in ms and 'Method shouldTurnOn:' in ms and 'Field POWERED:' in ms and 'VERY_HIGH' in ms and 'private void tickBlock(net.minecraft.core.BlockPos, net.minecraft.world.level.block.Block);' in ms
m=re.findall(r'MODERN_(?:ELIGIBILITY|ELIGIBILITY_RESUME|PACK_UNPACK|BUDGET)[^\n]+',(P/'modern_tick_container.log').read_text())
assert m==['MODERN_ELIGIBILITY,10,20,true,1,10','MODERN_ELIGIBILITY_RESUME,21,2,0','MODERN_PACK_UNPACK,110,104,6,130,140,146,0','MODERN_BUDGET,200,1,1,201,0'] and 'MODERN_TICK_CONTAINER_PASS' in (P/'modern_tick_container.log').read_text()
betaJar=D/'client_prereqs/b1.7.3/client.jar';modernJar=D/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(betaJar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
def classes(jar,names):
 with zipfile.ZipFile(jar) as z:return {k:h(z.read(k+'.class')) for k in names}
q={'scope':'Native Beta1.7.3 ordinary disposable Overworld lever/repeater block callbacks and scheduled tick processor with manually set native world clock, no player/game/client/real-time, plus exact modern26.3-pre2 native scheduler container controlled predicate/callback and static actual ServerLevel/DiodeBlock code, no ServerLevel invocation. No user world mutation, EULA or auth. Fictional anomaly not stock mechanic.','beta_client_sha256':sha(betaJar),'beta_class_hashes':classes(betaJar,['fd','wo','oi','xr','qy','ok','uu']),'modern_server_inner_jar_sha256':sha(modernJar),'modern_official_source_bundle_sha256':json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text())['source_bundle_sha256'],'modern_class_hashes':classes(modernJar,['net/minecraft/world/ticks/LevelTicks','net/minecraft/world/ticks/LevelChunkTicks','net/minecraft/world/ticks/ScheduledTick','net/minecraft/world/ticks/SavedTick','net/minecraft/world/level/block/DiodeBlock','net/minecraft/world/level/block/RepeaterBlock','net/minecraft/server/level/ServerLevel']),'beta_summary':{'seeds':[42,1337],'cases':len(cases),'observed_rows':len(rows),'short_input_delays':[2,4,6,8],'native_repeater_random_tick_flag':False,'native_button_random_tick_flag':True,'stock_scheduled_pass_budget':1000,'required_loaded_radius_blocks':8,'stock_random_tick_player_chunk_radius':9,'stock_random_draws_per_active_chunk':80,'initial_unsettled_backlog_failure_retained':True,'settle_records':settle},'beta_cases':cases,'beta_rows':rows,'modern_container_observations':{'resident_ineligible_tick_due10_pending_through20_resumed21':True,'native_relative_delay_pack_due110_at104_delay6_unpack140_due146':True,'test_budget1_due200_leftover_callback201':True,'duplicate_position_type_did_not_replace_due_time':True,'stock_server_block_and_fluid_budget_each':65536,'stock_eligibility_source':'ServerLevel.isPositionTickingWithEntitiesLoaded: areEntitiesLoaded && chunkSource.isPositionTicking','actual_modern_block_callback_source_only':'DiodeBlock tick returns if locked, else off→powered even when input gone, schedules turn-off if shouldTurnOn false; RepeaterBlock.getDelay state delay*2; ServerLevel.tickBlock requires current block state is scheduled block.'},'sources':{n:sha(P/n) for n in ('TickBlockIdentity.java','BetaNativeRepeaterTickProbe.java','ModernNativeScheduledTickContainerProbe.java','verify_wrong_world_ticks.py')},'logs':{n:sha(P/n) for n in ('block_identity.log','repeater_seed42.log','repeater_seed1337.log','repeater_initial_backlog_failure.log','modern_tick_container.log')},'gameplay_verified':False}
(P/'NATIVE_WRONG_WORLD_TICK_MECHANICS_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n')
with (P/'BETA_REPEATER_TICK_TIMELINE.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
print('BETA_CASES',len(cases),'NATIVE_ROWS',len(rows),'MODERN_CONTAINER_PASS',len(m))
