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

s=P/'NATIVE_TEAM_VISIBILITY_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'native_visibility.log')==d['native_log_sha256']
assert len(d['rows'])==72
for r in d['rows']:
 m=r['native_visibility'];v=r['source_assumed_visible_to_observer'];same=r['native_alliance'];none=r['native_observer_team']=='NONE';friend=r['native_friendly_invisibles']
 e= v if m=='ALWAYS' else False if m=='NEVER' else (v if none else (friend or v)if same else False)if m=='HIDE_FOR_OTHER_TEAMS' else (False if same else v)
 assert e==r['source_derived_team_branch_result'] and r['native_subject_score']==17 and r['independent_empty_entity_index']==0
assert sum(r['phase']=='sweep'for r in d['rows'])==48 and sum(r['phase']!='sweep'for r in d['rows'])==24
for r in d['native_persistence']:
 f=P/r['native_scoreboard_file'];assert sha(f)==r['native_scoreboard_sha256'];v=readnbt(f)['data'];team=next(t for t in v['Teams']if t['Name']=='exhibit_a')
 assert team.get('NameTagVisibility','always')==r['raw_persisted_name'] and bool(team.get('SeeFriendlyInvisibles',True))==r['friendly_invisibles']
 assert sorted(team['Players'])==sorted(r['native_members']) and any(x['Score']==17 for x in v['PlayerScores'])
assert len(d['native_persistence'])==4 and d['summary']['source_derived_not_native_renderer_executed'] and not d['summary']['actual_pixels_verified']
r={'scope':'Root independently checks four stock saved team NBT files and source-derived branch evaluator for all72 rows; no actual renderer invoked or pixels/server/player presence.','source_sha256':sha(s),'saved_team_records':4,'sweep_rows':48,'restored_rows':24,'source_branch_rows_checked':72,'subject_score':17,'actual_pixels':False}
(P/'ROOT_TEAM_VISIBILITY_RECHECK.json').write_text(json.dumps(r,indent=2));print(r)
