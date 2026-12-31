#!/usr/bin/env python3
"""Independent authored two-bin controller audit using actual native ItemStack NBT and scoreboard saved state."""
import pathlib,json,hashlib,csv,re,gzip,io,struct
P=pathlib.Path(__file__).resolve().parent;D=P.parent;ROOT=P/'native_authored_ledger'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class NBT:
 def __init__(self,b):self.f=io.BytesIO(b);self.nodes=0
 def take(self,n):
  assert 0<=n<=2_000_000;b=self.f.read(n);assert len(b)==n;return b
 def num(self,f):return struct.unpack('>'+f,self.take(struct.calcsize('>'+f)))[0]
 def s(self):return self.take(self.num('H')).decode()
 def val(self,t,d=0):
  self.nodes+=1;assert d<50 and self.nodes<50000
  if 1<=t<=6:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.take(self.num('i'))
  if t==8:return self.s()
  if t==9:
   k=self.num('B');n=self.num('i');assert 0<=n<=50000;return [self.val(k,d+1) for _ in range(n)]
  if t==10:
   x={}
   while k:=self.num('B'):
    n=self.s();assert n not in x;x[n]=self.val(k,d+1)
   return x
  if t in (11,12):
   n=self.num('i');assert 0<=n<=50000;return [self.num('i' if t==11 else 'q') for _ in range(n)]
  raise AssertionError(t)
 def read(self):
  assert self.num('B')==10;self.s();q=self.val(10);assert not self.f.read(1);return q
def nbt(p):
 with gzip.open(p,'rb') as f:b=f.read(2_000_001)
 assert len(b)<=2_000_000;return NBT(b).read()
def item(a):return (a['id'],a['count']) if a else ('minecraft:air',0)
prior=D/'fifth_scoreboard_research/NATIVE_SCORE_HOLDER_ARCHIVE_RECEIPT.json';assert sha(prior)=='e76a1452d71f2b457f81dbda6e4c9fdadaa6fbab8e6ac777da4e4183560b9144'
logs=(P/'native_authored_ledger.log').read_text();assert 'AUTHORED_STOREHOUSE_LEDGER_FIXTURE_PASS' in logs and 'LEDGER_NATIVE_REGISTRIES,154,154' in logs
allrows=[];results=[];normalized=[]
for run in ('run1','run2'):
 active=None;used=set();completed=set();seen=set();score=0;bins=(('minecraft:air',0),('minecraft:air',0));incrows=[];controls=[];norm=[]
 lines=[r for r in csv.reader(logs.splitlines()) if r and r[0]=='LEDGER_ROW' and r[1]==run]
 files=sorted((ROOT/run/'event_records').glob('*.dat'));assert len(lines)==len(files)==40
 for i,(r,p) in enumerate(zip(lines,files)):
  _,rr,seq,scope,action,activeReported,requested,event,reason,aid,ac,bid,bc,condition,sc,ctrl,inc,done,entities,players=r
  seq,ac,bc,sc,ctrl,inc,done,entities,players=map(int,(seq,ac,bc,sc,ctrl,inc,done,entities,players));assert seq==i and rr==run and p.name==f'{i:03d}.dat' and scope=='AUTHORED_FICTION_FIXTURE'
  a,b=(aid,ac),(bid,bc);actual=(a,b);truth=(aid=='minecraft:cobblestone' and ac>=1 and bid=='minecraft:oak_planks' and bc>=1);assert (condition=='true')==truth
  native=nbt(p)
  assert native=={'scope':scope,'run':run,'sequence':i,'action':action,'active_batch':activeReported,'requested_batch':requested,'event_id':event,'reason':reason,'bin_a_native_item':{} if ac==0 else {'id':aid,'count':ac},'bin_b_native_item':{} if bc==0 else {'id':bid,'count':bc},'native_ledger_score':sc,'native_control_score':ctrl,'authored_inc_count':inc,'completed_batch_count':done,'native_empty_entity_index_count':entities,'native_empty_player_index_entries':players,'condition_satisfied':int(truth)}
  assert item(native['bin_a_native_item'])==a and item(native['bin_b_native_item'])==b
  if action=='STOCK_MATCHED_LEDGER_SETUP':assert i==0 and active is None and actual==bins
  elif action=='AUTHORED_BEGIN_NEW_BATCH':
   assert active is None and requested not in used and bins==(('minecraft:air',0),)*2 and actual==bins;active=requested;used.add(requested)
  elif action=='AUTHORED_BEGIN_REJECT_ACTIVE':assert active is not None and actual==bins
  elif action=='AUTHORED_BEGIN_REJECT_REUSED':assert active is None and requested in used and actual==bins
  elif action.startswith('DIAGNOSTIC_NATIVE_STAGE_BIN_'):
   assert active==requested and event.startswith('input_')
   k=0 if action.endswith('_A') else 1;assert actual[1-k]==bins[1-k];bins=actual
  elif action.startswith('AUTHORED_EVENT_') or action=='AUTHORED_EXPLICIT_NATIVE_SCORE_INCREMENT':
   assert actual==bins
   if active!=requested:expected='AUTHORED_EVENT_REJECT_STALE_BATCH'
   elif event in seen:expected='AUTHORED_EVENT_REJECT_DUPLICATE_ID'
   else:
    seen.add(event)
    if active in completed:expected='AUTHORED_EVENT_NOOP_CONSUMED_BATCH'
    elif not truth:expected='AUTHORED_EVENT_NOOP_INCOMPLETE'
    else:expected='AUTHORED_EXPLICIT_NATIVE_SCORE_INCREMENT';completed.add(active);score+=1;incrows.append(i)
   assert action==expected,(run,i,action,expected)
   if action!='AUTHORED_EXPLICIT_NATIVE_SCORE_INCREMENT':controls.append({'sequence':i,'event':event,'reason':reason,'native_score':sc})
  elif action=='AUTHORED_CLOSE_BATCH_BEFORE_CLEAR':assert active==requested and actual==bins and (reason=='completed')==(active in completed)
  elif action=='DIAGNOSTIC_NATIVE_CLEAR_BINS':assert active==requested and actual==(('minecraft:air',0),)*2;active=None;bins=actual
  elif action=='FIXTURE_COMPLETE':assert i==39 and active is None and actual==bins==(('minecraft:air',0),)*2 and completed=={'batch_1','batch_2'} and used=={'batch_1','batch_2','batch_3'}
  else:raise AssertionError(action)
  assert activeReported==(active or '-') and sc==inc==score==len(completed)==done and ctrl==0 and entities==players==0
  allrows.append({'run':run,'sequence':i,'action':action,'active_batch':activeReported,'requested_batch':requested,'event_id':event,'reason':reason,'native_bin_a':list(a),'native_bin_b':list(b),'native_condition_satisfied':truth,'native_ledger_score':sc,'native_control_score':ctrl,'authored_increments_total':inc,'completed_batches_total':done,'native_empty_entity_index_count':entities,'native_empty_player_index_entries':players,'native_nbt_record':str(p.relative_to(P)),'native_nbt_sha256':sha(p)})
  norm.append(r[2:])
 assert incrows==[13,27] and score==2
 sp=ROOT/run/'native_final_scoreboard/minecraft/scoreboard.dat';d=nbt(sp);assert d['DataVersion']==5018
 assert {(x['Name'],x['Objective']):x.get('Score',0) for x in d['data']['PlayerScores']}=={('StorehouseLedgerFixture','authored_work'):2,('StorehouseWitnessFixture','authored_work'):0}
 assert all(x['display']=='Work tally fixture' for x in d['data']['PlayerScores'])
 assert f'LEDGER_NATIVE_SAVE_RESTORE,{run},2,0,2,0' in logs
 results.append({'run':run,'native_item_nbt_records':len(files),'explicit_authored_increments':len(incrows),'increment_sequences':incrows,'completed_batches':sorted(completed),'negative_control_events':controls,'native_final_scoreboard':str(sp.relative_to(P)),'native_final_scoreboard_sha256':sha(sp),'readback_scores':{'ledger':2,'matched_display_witness':0}})
 normalized.append(norm)
assert normalized[0]==normalized[1]
source=P/'AuthoredStorehouseLedgerFixture.java';s=source.read_text();assert s.count('score.increment()')==1 and s.index('completed.add(batch)')<s.index('score.increment()')
q={'scope':'AUTHORED_FICTION_FIXTURE. Explicit external idempotent two-bin controller invokes stock native SimpleContainer, actual ItemStack and Scoreboard APIs; actual native per-event ItemStack NBT and final scoreboard save/readback, no World/ServerLevel/player/client/connection or real account lookup. Native item/state data are synthetic staged evidence, not actual gameplay or stock automatic tally rule.','prior_stock_scoreboard_receipt_sha256':sha(prior),'summary':{'independent_fixture_repetitions':2,'native_item_nbt_event_records':len(allrows),'authored_score_increments_total':4,'positive_batches_per_run':2,'aborted_incomplete_batches_per_run':1,'duplicate_stale_wrong_incomplete_consumed_extra_inc':0,'matched_label_witness_score_final_each':0,'independent_empty_native_entity_index_each':0,'normalized_event_trace_identical_between_runs':True,'all_passed':True},'source_sha256':sha(source),'verifier_sha256':sha(P/'verify_authored_ledger.py'),'native_log_sha256':sha(P/'native_authored_ledger.log'),'runs':results,'rows':allrows,'actual_gameplay_verified':False,'actual_person_presence_absence_verified':False}
(P/'NATIVE_AUTHORED_TWO_BIN_LEDGER_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q['summary'],indent=2))
