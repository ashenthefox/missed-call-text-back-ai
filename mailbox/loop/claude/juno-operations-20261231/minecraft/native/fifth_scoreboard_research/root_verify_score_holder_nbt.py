from pathlib import Path
import json,hashlib,gzip,struct,io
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

s=P/'NATIVE_SCORE_HOLDER_ARCHIVE_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=P/d['native_scoreboard_file'];assert sha(f)==d['native_scoreboard_file_sha256']
v=readnbt(f);data=v['data'];rows=data['PlayerScores']
assert v['DataVersion']==d['native_scoreboard_data_version'] and sorted(data)==d['native_persisted_top_fields']
r={(x['Name'],x['Objective']):(x['Score'],x.get('display'))for x in rows}
expected={(x['owner'],x['objective']):(x['score'],x['display_override'])for x in d['actual_native_score_rows']}
assert len(r)==4 and r==expected and len({x['Name']for x in rows})==3
assert len(data['Objectives'])==2 and all('UUID'not in x and 'connection'not in x for x in rows)
assert d['summary']['independent_empty_native_entity_index_count']==0 and d['summary']['actual_server_playerlist_not_instantiated']
assert r['LedgerProbe_01','diagnostic_work']==(8,'Diagnostic roster label') and r['ledgerprobe_01','diagnostic_work']==(17,'Diagnostic roster label')
assert not d['actual_person_presence_or_absence_verified']and not d['actual_gameplay_verified']
out={'scope':'Root independently verified actual saved native base scoreboard NBT. Separate empty diagnostic entity index from receipt, not a current server or actual player absence proof.','source_sha256':sha(s),'scoreboard_nbt_sha256':sha(f),'rows':len(r),'holder_keys':len({x['Name']for x in rows}),'objectives':len(data['Objectives']),'duplicate_display_different_keys':True,'actual_client_or_person_proved':False}
(P/'ROOT_SCORE_HOLDER_NBT_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
