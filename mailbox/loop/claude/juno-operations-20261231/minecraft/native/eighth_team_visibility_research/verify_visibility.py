#!/usr/bin/env python3
import pathlib,hashlib,json,csv,gzip,io,struct,zipfile
P=pathlib.Path(__file__).resolve().parent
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
V=['ALWAYS','NEVER','HIDE_FOR_OTHER_TEAMS','HIDE_FOR_OWN_TEAM']
OBS=['ExhibitSameObserverFixture','ExhibitOtherObserverFixture','ExhibitNoTeamObserverFixture']
NAMES=['always','never','hideForOtherTeams','hideForOwnTeam']
rows=[]
def boolean(x):assert x in ('true','false');return x=='true'
def expected(v,observer,vis,friend):
 if v=='ALWAYS':return vis
 if v=='NEVER':return False
 if v=='HIDE_FOR_OTHER_TEAMS':return vis if observer==2 else observer==0 and (vis or friend)
 if v=='HIDE_FOR_OWN_TEAM':return vis and observer!=0
 raise AssertionError(v)
log=(P/'native_visibility.log').read_text()
assert 'NATIVE_TEAM_VISIBILITY_PROBE_PASS' in log and 'STOCK_TEAM_REMOVAL_SCORE_UNCHANGED,17,1,0' in log
for r in csv.reader(log.splitlines()):
 if not r or r[0]!='VISIBILITY_ROW':continue
 _,phase,v,name,index,friendly,observer,team,allied,visible,pred,score,count,entities=r
 i=OBS.index(observer);j=V.index(v);friend,ally,vis,result=map(boolean,(friendly,allied,visible,pred))
 assert name==NAMES[j] and int(index)==j
 assert team==['exhibit_a','exhibit_b','NONE'][i] and ally==(i==0)
 assert (int(score),int(count),int(entities))==(17,1,0) and result==expected(v,i,vis,friend)
 rows.append({'phase':phase,'native_visibility':v,'native_serialized_name':name,'native_id':j,'native_friendly_invisibles':friend,'synthetic_observer':observer,'native_observer_team':team,'native_alliance':ally,'source_assumed_visible_to_observer':vis,'source_derived_team_branch_result':result,'native_subject_score':17,'native_score_owner_count':1,'independent_empty_entity_index':0})
assert len(rows)==72
assert {(r['native_visibility'],r['native_friendly_invisibles'],r['synthetic_observer'],r['source_assumed_visible_to_observer']) for r in rows if r['phase']=='sweep'}=={(v,f,o,s) for v in V for f in (False,True) for o in OBS for s in (False,True)}
assert {(r['native_visibility'],r['native_friendly_invisibles'],r['synthetic_observer'],r['source_assumed_visible_to_observer']) for r in rows if r['phase']=='restored'}=={(v,False,o,s) for v in V for o in OBS for s in (False,True)}
records=[]
for v,name in zip(V,NAMES):
 p=P/'native_visibility_data'/v/'minecraft/scoreboard.dat';raw=nbt(p)
 d=raw['data'];assert raw['DataVersion']==5018
 # exact native NBT policy: inspect structure independently, defaults may omit ALWAYS.
 teams={x['Name']:x for x in d['Teams']};a=teams['exhibit_a'];b=teams['exhibit_b']
 assert set(teams)=={'exhibit_a','exhibit_b'} and set(a['Players'])=={'ExhibitSameObserverFixture','ExhibitSubjectFixture'} and set(b['Players'])=={'ExhibitOtherObserverFixture'}
 assert a.get('NameTagVisibility','always')==name and a.get('SeeFriendlyInvisibles',1)==0
 assert len(d['PlayerScores'])==1
 x=d['PlayerScores'][0];assert (x['Name'],x['Objective'],x['Score'])==('ExhibitSubjectFixture','exhibit_credit',17)
 records.append({'native_visibility':v,'raw_persisted_name':a.get('NameTagVisibility','always'),'friendly_invisibles':False,'native_members':sorted(a['Players']),'native_score':17,'native_scoreboard_file':str(p.relative_to(P)),'native_scoreboard_sha256':sha(p)})
client=P.parent/'client_prereqs/26.3-pre-2/client.jar';server=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar'
classes=['net/minecraft/client/renderer/entity/LivingEntityRenderer.class','net/minecraft/client/renderer/entity/LivingEntityRenderer$1.class','net/minecraft/client/renderer/entity/EntityRenderer.class','net/minecraft/client/renderer/entity/player/AvatarRenderer.class','net/minecraft/world/entity/Entity.class','net/minecraft/world/entity/player/Player.class','net/minecraft/world/entity/ai/attributes/Attributes.class']
def classhash(z,paths):
 with zipfile.ZipFile(z) as f:return {p:hashlib.sha256(f.read(p)).hexdigest() for p in paths}
q={'scope':'Native modern26.3-pre2 stock Scoreboard/PlayerTeam/Team API and native SavedDataStorage persisted states, with separate source-derived evaluation of LivingEntityRenderer team branch. Actual renderer/player/entity/world/client/ServerLevel not instantiated, actual pixels and connected presence unverified. The visible input is the already-evaluated !isInvisibleTo branch input, not raw invisibility; entity index independently empty only. Fictional diagnostic names, no real account lookup.','summary':{'native_team_options':4,'native_option_observer_relationship_friendly_visibility_sweep_rows':48,'restored_rows':24,'native_persisted_mode_files':4,'native_subject_score_unchanged':17,'native_team_membership_preserved_before_and_after_save':True,'native_team_removal_does_not_remove_subject_score':True,'source_derived_not_native_renderer_executed':True,'actual_pixels_verified':False},'source_render_limits':['Discrete entity at squared distance >=1024 (32 blocks) returns false before branch. Normal name tag extraction requires camera and squared distance strictly below effective NAME_TAG_DISTANCE attribute squared; default64, allowed0..512 in registry source. Below-name attribute defaults10 and distinct.','Team branch checked only for non-local subject with a subject team. For HIDE_FOR_OTHER_TEAMS a no-team observer is allowed according to normal visibility while an opposing team is denied; for HIDE_FOR_OWN_TEAM same-team observer denied. NEVER denies; ALWAYS follows visibility.','Own/no-team fallback separately checks HUD hidden, camera entity, visibility and vehicle. Team branch returns earlier; do not claim HUD condition universally applies to all team modes.','AvatarRenderer additionally requires parent branch and Avatar.shouldShowName or custom name+crosshair. Exact Player.shouldShowName is true. Entity.isInvisibleTo returns false for spectator, or same team with friendly invisibles enabled; otherwise raw isInvisible. Entity.getTeam uses level scoreboard by getScoreboardName.','Render-state nameTag set null when name eligibility/distance fail; no native entity removal implied by that operation. No actual renderer called.'],'official_client_jar_sha256':sha(client),'official_server_inner_jar_sha256':sha(server),'client_source_class_sha256':classhash(client,classes),'server_team_classes_sha256':classhash(server,['net/minecraft/world/scores/Team.class','net/minecraft/world/scores/Team$Visibility.class','net/minecraft/world/scores/PlayerTeam.class','net/minecraft/world/scores/Scoreboard.class']),'native_log_sha256':sha(P/'native_visibility.log'),'source_sha256':sha(P/'NativeTeamVisibilityProbe.java'),'verifier_sha256':sha(P/'verify_visibility.py'),'native_persistence':records,'rows':rows}
(P/'NATIVE_TEAM_VISIBILITY_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['summary'])
