#!/usr/bin/env python3
"""Independent finite authored route assertions using actual native lever/block readback rows."""
import csv,json,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parent
N=['ENTRY','WEST','EAST','DEPOT']
TABLE={('ENTRY','LEFT'):'WEST',('ENTRY','RIGHT'):'EAST',('WEST','LEFT'):'DEPOT',('WEST','RIGHT'):'ENTRY',('EAST','LEFT'):'ENTRY',('EAST','RIGHT'):'DEPOT',('DEPOT','LEFT'):'WEST',('DEPOT','RIGHT'):'EAST'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
allrows=[]; normalized=[]; trials=[]
for seed in (42,1337):
 lines=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['AUTHORED_ROUTE_FIXTURE_PASS',str(seed),'4'] in lines
 reasons={(r[2],int(r[3])):r[4] for r in lines if r and r[0]=='ROUTE_REASON'}
 normalized.append([])
 for name in ('left_action','left_wait','right_action','right_wait'):
  current='ENTRY'; previous_tick=0; seen=set(); count=0; pending=None; wrote=False; lever=['69:5']*8; at20=None; results=[]; rows=[]
  for r in lines:
   if not (r and r[0]=='ROUTE_ROW' and r[2]==name):continue
   _,ss,scenario,scope,seq,tick,nativeclock,typ,event,node,act,inp,before,predicted,reported,num,markers,ls=r
   seq,tick,nativeclock,num=map(int,(seq,tick,nativeclock,num))
   assert ss==str(seed) and scope=='AUTHORED_FICTION_FIXTURE' and seq==len(rows) and tick>=previous_tick and nativeclock==1000+tick
   reason=reasons[name,seq]; marker=markers.split(';'); observed_levers=ls.split(';')
   if typ=='STOCK_MATCHED_SETUP':assert seq==0 and tick==0 and pending is None
   elif typ=='STOCK_CLOCK_ONLY_READBACK':assert pending is None and event=='-' and before==predicted==current
   elif typ in ('STOCK_NATIVE_LEVER_STAGED_NO_CONTROLLER','STOCK_NATIVE_LEVER_RELEASED'):
    i=2*N.index(node)+(act=='RIGHT');on=typ.endswith('CONTROLLER')
    assert pending is None and lever[i]==('69:5' if on else '69:13')
    lever[i]='69:13' if on else '69:5'
    assert before==predicted==current and inp==('ON' if on else 'OFF')
   elif typ=='PREDICTION_BEFORE_AUTHORED_CONTROLLER':
    assert pending is None and before==current
    if event in seen:exp='duplicate_id'
    elif node!=current:exp='inactive_node'
    elif act not in ('LEFT','RIGHT'):exp='invalid_action'
    elif lever[2*N.index(node)+(act=='RIGHT')]!='69:13':exp='unpowered_input'
    else:exp='valid_fresh_input'
    assert exp==reason
    nextnode=TABLE[node,act] if exp=='valid_fresh_input' else current
    assert predicted==nextnode
    pending=(event,node,act,inp,before,predicted,reason);wrote=False
   elif typ=='AUTHORED_EXPLICIT_NATIVE_MARKER_WRITE':
    assert pending==(event,node,act,inp,before,predicted,reason) and reason=='valid_fresh_input' and not wrote and event not in seen
    seen.add(event);count+=1;current=predicted;wrote=True
   elif typ=='OBSERVED_NATIVE_READBACK':
    assert pending==(event,node,act,inp,before,predicted,reason)
    assert wrote==(reason=='valid_fresh_input') and current==predicted
    results.append((tick,event,reason,before,predicted));pending=None
   elif typ=='VIEW_ONLY_READBACK':assert pending is None and before==predicted==current
   elif typ=='FIXTURE_COMPLETE':assert pending is None and before==predicted==current and lever==['69:5']*8
   else:raise AssertionError(typ)
   assert marker==['35:5' if n==current else '35:7' for n in N] and observed_levers==lever and reported==current and num==count
   previous_tick=tick
   if tick==20:at20=current
   rows.append({'seed':seed,'scenario':name,'sequence':seq,'logical_tick':tick,'native_clock':nativeclock,'type':typ,'event':event,'node':node,'action':act,'native_input':inp,'before':before,'prediction':predicted,'native_active_marker':current,'authored_writes':count,'native_markers':marker,'native_levers':observed_levers,'reason':reason})
   normalized[-1].append(r[2:])
  assert rows[-1]['type']=='FIXTURE_COMPLETE'
  expected={'left_action':('WEST','DEPOT',2,24),'left_wait':('ENTRY','ENTRY',0,24),'right_action':('EAST','ENTRY',2,21),'right_wait':('ENTRY','ENTRY',0,21)}[name]
  assert (at20,current,count,previous_tick)==expected
  if name=='left_action':assert [x[2] for x in results]==['valid_fresh_input','duplicate_id','inactive_node','invalid_action','unpowered_input','valid_fresh_input']
  elif name=='right_action':assert [x[2] for x in results]==['valid_fresh_input']*2
  else:assert not results
  trials.append({'seed':seed,'scenario':name,'at_equal_tick20':at20,'final':current,'explicit_authored_transitions':count,'last_tick':previous_tick,'controls':results});allrows.extend(rows)
assert normalized[0]==normalized[1]
assert len(allrows)==len({(r['seed'],r['scenario'],r['sequence']) for r in allrows})
summary={'seeds':2,'independent_disposable_world_fixtures':8,'matched_action_vs_no_action_pairs':4,'native_readback_rows':len(allrows),'valid_explicit_authored_transitions':8,'duplicate_inactive_invalid_unpowered_rejected_events':8,'matched_time_only_transitions':0,'stock_lever_callback_only_transitions':0,'predictions_before_explicit_transitions':8,'reverse_action_control_verified':True,'normalized_trace_equal_across_seeds':True}
report={'scope':'AUTHORED_FICTION_FIXTURE: controlled in-memory Beta1.7.3 native block ID/metadata and stock lever callback, with separately authored routing table and explicit marker writes. No client, player, account, world save, entity pursuit or gameplay verified. Clock calls and scheduled processing are diagnostic logical time, no wall-time measurement or full game tick. Marker state is actual native metadata readback, not rendered footage.','summary':summary,'official_client_jar_sha256':sha(P.parent/'client_prereqs/b1.7.3/client.jar'),'source_sha256':sha(P/'AuthoredRouteFixture.java'),'verifier_sha256':sha(P/'verify_route.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'table':[{'from':k[0],'action':k[1],'to':v} for k,v in TABLE.items()],'trials':trials,'rows':allrows,'actual_gameplay_verified':False,'person_presence_or_pursuit_verified':False}
(P/'NATIVE_AUTHORED_ROUTE_FIXTURE_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
print(summary)
