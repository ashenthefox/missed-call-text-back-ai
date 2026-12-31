#!/usr/bin/env python3
"""Independent exact stock scoreboard saved NBT/trace/source checks, no identity/account claims."""
import pathlib,hashlib,zipfile,re,csv,json,gzip,struct,io
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
class NBT:
 def __init__(self,b):self.f=io.BytesIO(b);self.nodes=0
 def take(self,n):
  assert 0<=n<=2_000_000;b=self.f.read(n);assert len(b)==n;return b
 def num(self,f):return struct.unpack('>'+f,self.take(struct.calcsize('>'+f)))[0]
 def s(self):return self.take(self.num('H')).decode('utf-8')
 def val(self,t,depth=0):
  self.nodes+=1;assert depth<64 and self.nodes<100000
  if 1<=t<=6:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.take(self.num('i'))
  if t==8:return self.s()
  if t==9:
   typ=self.num('B');n=self.num('i');assert 0<=n<=100000;return [self.val(typ,depth+1) for _ in range(n)]
  if t==10:
   d={}
   while typ:=self.num('B'):
    k=self.s();assert k not in d;d[k]=self.val(typ,depth+1)
   return d
  if t in (11,12):
   n=self.num('i');assert 0<=n<=100000;return [self.num('i' if t==11 else 'q') for _ in range(n)]
  raise AssertionError(t)
 def read(self):
  assert self.num('B')==10;self.s();q=self.val(10);assert not self.f.read(1);return q
p=P/'native_scoreboard_probe/native_scoreboard_data/minecraft/scoreboard.dat'
with gzip.open(p,'rb') as f:b=f.read(2_000_001)
assert len(b)<=2_000_000
q=NBT(b).read();assert set(q)=={'data','DataVersion'} and q['DataVersion']==5018
d=q['data'];assert set(d)=={'PlayerScores','DisplaySlots','Objectives'} and d['DisplaySlots']=={'sidebar':'diagnostic_work'}
assert {x['Name'] for x in d['Objectives']}=={'diagnostic_work','diagnostic_other'} and len(d['Objectives'])==2
expected={('LedgerProbe_01','diagnostic_work'):(8,'Diagnostic roster label'),('ledgerprobe_01','diagnostic_work'):(17,'Diagnostic roster label'),('#ledger_internal','diagnostic_work'):(4,None),('LedgerProbe_01','diagnostic_other'):(99,None)}
rows={}
for v in d['PlayerScores']:
 assert set(v) in ({'Objective','Locked','Score','Name'},{'Objective','Locked','Score','Name','display'})
 key=v['Name'],v['Objective'];assert key not in rows and v['Locked']==1;rows[key]=(v['Score'],v.get('display'))
assert rows==expected
log=(P/'native_scoreboard_probe.log').read_text();r=[]
for line in log.splitlines():
 m=re.search(r'\b(?:STOCK_(?:INITIAL|ZERO_ROW|NAME_ALIAS|DISTINCT_COUNTS|RESTORE_COUNTS|RESET_CONTROL)|SCORE_ROW),.*',line)
 if m:r.append(next(csv.reader([m.group(0)])))
b={x[0]:x[1:] for x in r if x[0]!='SCORE_ROW'}
assert b=={'STOCK_INITIAL':['0','0','0','NONE'],'STOCK_ZERO_ROW':['1','0','0','0'],'STOCK_NAME_ALIAS':['LedgerProbe_01','8','true','0','0'],'STOCK_DISTINCT_COUNTS':['3','3','1','0','0'],'STOCK_RESTORE_COUNTS':['3','3','1','0','0'],'STOCK_RESET_CONTROL':['2','0','0','NONE','17']}
assert 'NATIVE_SCORE_HOLDER_ARCHIVE_PASS' in log
for phase in ('before_save','after_restore'):
 seen={}
 for x in r:
  if x[0]!='SCORE_ROW' or x[1]!=phase:continue
  _,_,obj,owner,val,hidden,display=x;assert (owner,obj) not in seen;seen[(owner,obj)]=(int(val),display)
  assert (hidden=='true')==owner.startswith('#')
 assert seen=={(owner,obj):(v,label or owner) for (owner,obj),(v,label) in expected.items()}
s=(P/'scoreboard_bytecode.local.txt').read_text();e=(P/'scoreboard_extra.local.txt').read_text()
g=s.split('public net.minecraft.world.scores.ScoreAccess getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder, net.minecraft.world.scores.Objective, boolean);',1)[1].split('public net.minecraft.world.scores.ReadOnlyScoreInfo',1)[0]
assert 'ScoreHolder.getScoreboardName:' in g and 'Method getOrCreatePlayerInfo:(Ljava/lang/String;)' in g
tracked=s.split('public java.util.Collection<net.minecraft.world.scores.ScoreHolder> getTrackedPlayers();',1)[1].split('public void resetAllPlayerScores(',1)[0]
assert 'Field playerScores:Ljava/util/Map;' in tracked and 'Map.keySet:' in tracked
profile=s.split('public static net.minecraft.world.scores.ScoreHolder fromGameProfile(',1)[1].split('private net.minecraft.network.chat.Style',1)[0]
assert 'GameProfile.name:' in profile and 'GameProfile.id:' not in profile
parse=s.split('private static java.util.Collection lambda$parse$3(',1)[1].split('private static java.util.Collection lambda$parse$2(',1)[0]
assert 'PlayerList.getPlayerByName:' in parse and 'ifnull' in parse and 'aload_1' in parse
pl=s.split('public int getPlayerCount();',1)[1].split('public int getMaxPlayers();',1)[0]
assert 'Field players:Ljava/util/List;' in pl and 'List.size:()I' in pl
pname=s.split('public net.minecraft.server.level.ServerPlayer getPlayerByName(',1)[1].split('public ',1)[0];assert 'String.equalsIgnoreCase:' in pname
assert 'String #' in e and 'public boolean isHidden();' in e
jar=D/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar'
with zipfile.ZipFile(jar) as z:cls={k:h(z.read(k+'.class')) for k in ['net/minecraft/world/scores/Scoreboard','net/minecraft/world/scores/ScoreHolder','net/minecraft/world/scores/ScoreHolder$2','net/minecraft/world/scores/ScoreHolder$3','net/minecraft/world/scores/ScoreboardSaveData','net/minecraft/world/scores/ScoreboardSaveData$Packed','net/minecraft/world/scores/PlayerScoreEntry','net/minecraft/server/ServerScoreboard','net/minecraft/server/players/PlayerList','net/minecraft/commands/arguments/ScoreHolderArgument','net/minecraft/world/level/entity/EntityLookup']}
report={'scope':'Actual stock modern26.3-pre2 base Scoreboard, native empty independent EntityLookup, native scoreboard packed/save/reload with disposable SavedDataStorage. No ServerLevel/PlayerList/connection or actual player/entity instantiated, no real account or profile lookup; two synthetic fixed UUID GameProfile data objects only. Numeric counts are stock scoreboard rows vs separately empty diagnostic entity index, not a live player absence proof. No gameplay/visuals.','official_server_bundle_sha256':json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text())['source_bundle_sha256'],'server_inner_jar_sha256':sha(jar),'class_hashes':cls,'summary':{'initial_holders':0,'zero_score_creation_holders':1,'tracked_holders':3,'score_rows':4,'objectives':2,'independent_empty_native_entity_index_count':0,'independent_empty_native_player_entity_entries':0,'actual_server_playerlist_not_instantiated':True,'synthetic_same_name_profiles_different_UUID_same_record':True,'case_variant_distinct_record':True,'distinct_owner_keys_same_display_label':True,'one_hidden_hash_prefix_record':True,'native_save_reload_exact':True,'exact_name_reset_only_removes_matching_owner':True},'actual_native_score_rows':[{'owner':k[0],'objective':k[1],'score':v[0],'display_override':v[1],'hidden_stock_prefix':k[0].startswith('#')} for k,v in sorted(rows.items())],'native_scoreboard_file':str(p.relative_to(P)),'native_scoreboard_file_sha256':sha(p),'native_scoreboard_data_version':5018,'native_persisted_top_fields':sorted(d),'native_persisted_score_entry_fields':sorted({k for x in d['PlayerScores'] for k in x}),'no_profile_UUID_or_connected_roster_in_this_score_data':True,'source_semantics':['Scoreboard key is getScoreboardName string; getTrackedPlayers enumerates score-key map, not connected participants.','ScoreHolder.forNameOnly creates arbitrary name holder; fromGameProfile uses only profile.name and does not establish authentication or player.','Literal score-holder command resolves current connected PlayerList.byName if found else name-only fallback; source only, no live command executed.','PlayerList.getPlayerCount is List<ServerPlayer>.size; name lookup case-insensitive, independent of raw string-key scoreboard case distinction.','PlayerScoreEntry.isHidden checks # prefix; ownerName may be display override not unique owner. Stock score counter not player identity.'],'source_sha256':sha(P/'NativeScoreHolderArchiveProbe.java'),'verifier_sha256':sha(P/'verify_native_score_holder.py'),'native_probe_log_sha256':sha(P/'native_scoreboard_probe.log'),'actual_person_presence_or_absence_verified':False,'actual_gameplay_verified':False}
(P/'NATIVE_SCORE_HOLDER_ARCHIVE_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report['summary'],indent=2))
