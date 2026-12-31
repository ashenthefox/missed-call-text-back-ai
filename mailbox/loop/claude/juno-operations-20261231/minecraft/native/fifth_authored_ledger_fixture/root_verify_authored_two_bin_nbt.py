from pathlib import Path
import json,hashlib,gzip,struct,io,collections
P=Path(__file__).resolve().parent
def readnbt(path):
 b=path.read_bytes();raw=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert len(raw)<2_000_000
 f=io.BytesIO(raw)
 def get(n):
  assert 0<=n<=2_000_000;v=f.read(n);assert len(v)==n;return v
 def n(fmt):return struct.unpack('>'+fmt,get(struct.calcsize(fmt)))[0]
 def st():return get(n('H')).decode('utf8')
 def value(k,depth=0):
  assert depth<40
  if k in (1,2,3,4,5,6):return n({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[k])
  if k==7:return get(n('i'))
  if k==8:return st()
  if k==9:
   z=n('B');l=n('i');assert 0<=l<100000;return [value(z,depth+1)for _ in range(l)]
  if k==10:
   out={}
   while (z:=n('B'))!=0:
    name=st();assert name not in out;out[name]=value(z,depth+1)
   return out
  if k in (11,12):
   l=n('i');assert 0<=l<100000;return [n('i'if k==11 else'q')for _ in range(l)]
  raise AssertionError(k)
 assert n('B')==10;st();v=value(10);assert not f.read(1);return v

s=P/'NATIVE_AUTHORED_TWO_BIN_LEDGER_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert d['prior_stock_scoreboard_receipt_sha256']==sha(P.parent/'fifth_scoreboard_research/NATIVE_SCORE_HOLDER_ARCHIVE_RECEIPT.json')
by=collections.defaultdict(list)
for r in d['rows']:
 f=P/r['native_nbt_record'];assert sha(f)==r['native_nbt_sha256'];x=readnbt(f)
 def item(z):return [z.get('id','minecraft:air'),z.get('count',0)]
 assert item(x['bin_a_native_item'])==r['native_bin_a'] and item(x['bin_b_native_item'])==r['native_bin_b']
 for a,b in [('native_empty_entity_index_count','native_empty_entity_index_count'),('native_empty_player_index_entries','native_empty_player_index_entries'),('native_ledger_score','native_ledger_score'),('native_control_score','native_control_score'),('authored_inc_count','authored_increments_total'),('completed_batch_count','completed_batches_total'),('run','run'),('sequence','sequence'),('action','action'),('active_batch','active_batch'),('requested_batch','requested_batch'),('event_id','event_id'),('reason','reason')]:assert x[a]==r[b]
 assert bool(x['condition_satisfied'])==r['native_condition_satisfied'] and x['scope']=='AUTHORED_FICTION_FIXTURE'
 assert x['native_control_score']==0
 by[r['run']].append(r)
assert set(by)=={'run1','run2'} and sum(map(len,by.values()))==80
for r in d['runs']:
 rr=by[r['run']];assert [x['sequence']for x in rr]==list(range(40))
 changes=[x['sequence']for i,x in enumerate(rr)if i and x['native_ledger_score']!=rr[i-1]['native_ledger_score']]
 assert changes==r['increment_sequences']==[13,27] and all(rr[i]['action']=='AUTHORED_EXPLICIT_NATIVE_SCORE_INCREMENT' and rr[i]['native_condition_satisfied']for i in changes)
 f=P/r['native_final_scoreboard'];assert sha(f)==r['native_final_scoreboard_sha256'];a=readnbt(f)['data']['PlayerScores']
 assert sorted(v.get('Score',0)for v in a)==[0,2]
assert not d['actual_gameplay_verified']and not d['actual_person_presence_absence_verified']
out={'scope':'Root independent actual 80 native event NBT and two final scoreboard saved data files. AUTHORED callback only; no actual client, real participant or stock autonomous tally.','source_sha256':sha(s),'event_records':80,'final_scoreboards':2,'increments':4,'control_final_score':0,'increment_sequences':[13,27],'actual_gameplay_verified':False}
(P/'ROOT_AUTHORED_TWO_BIN_NBT_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
