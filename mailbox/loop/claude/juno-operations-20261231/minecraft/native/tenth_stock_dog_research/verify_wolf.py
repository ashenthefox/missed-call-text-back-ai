#!/usr/bin/env python3
import pathlib,hashlib,json,csv,gzip,io,struct,zipfile,uuid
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
BETA=['same_texture_owner_alpha','same_texture_owner_beta','same_owner_distinct_wolf','wild_empty_owner','owner_without_tame_flag_diagnostic','tame_flag_without_owner_diagnostic']
expected=[
 ('FixtureOwnerAlpha',True,True,True),('FixtureOwnerBeta',True,True,True),('FixtureOwnerAlpha',True,True,True),
 ('-',False,False,False),('FixtureOwnerAlpha',False,False,True),('-',True,False,False)]
rows=[];traces=[];raw_records=[]
for seed in (42,1337):
 log=list(csv.reader((P/f'beta_seed{seed}.log').read_text().splitlines()))
 assert ['NATIVE_BETA_WOLF_PROBE_PASS',str(seed)] in log
 rr=[r for r in log if r and r[0]=='BETA_WOLF_ROW'];assert len(rr)==12
 for i,(name,ex) in enumerate(zip(BETA,expected)):
  owner,pretame,sit,posttame=ex
  for off,phase,tame,nid in ((0,'before_save',pretame,i),(1,'after_native_restore',posttame,i+6)):
   r=rr[2*i+off]
   assert r==['BETA_WOLF_ROW',str(seed),name,phase,str(nid),owner,str(tame).lower(),str(sit).lower(),'/mob/wolf_tame.png' if tame else '/mob/wolf.png']
   rows.append({'seed':seed,'scenario':name,'phase':phase,'native_runtime_entity_id':nid,'native_owner_string':owner,'native_tame_flag':tame,'native_sitting':sit,'native_texture_path':r[-1]})
  p=P/f'beta_seed{seed}'/(name+'.dat');d=nbt(p)
  assert d['Owner']==('' if owner=='-' else owner) and d['Sitting']==int(sit) and d['id']=='Wolf' and d['Angry']==0
  assert not {'UUID','CustomName','CollarColor','Tame'}&set(d)
  raw_records.append({'seed':seed,'scenario':name,'native_file':str(p.relative_to(P)),'sha256':sha(p),'native_id':d['id'],'native_owner':d['Owner'],'native_sitting':d['Sitting'],'native_persisted_field_names':sorted(d)})
 traces.append([r[2:] for r in rr])
assert traces[0]==traces[1]
betaJar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(betaJar) as z: betaClasses={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('gi.class','jc.class','sn.class','as.class')}
q={'scope':'Actual stock Beta1.7.3 native gi Wolf object construction in disposable ordinary in-memory world, native entity metadata setters as diagnostic staging (not tame interaction), native NBT save/read and registry reconstruction. No player, actual owner lookup, animal AI ticks/spawn into world/harm, client or rendered footage. Texture path not rendered pixels. Two synthetic owner strings, no real person.','summary':{'seeds':2,'actual_native_wolf_objects_per_seed':12,'native_save_files':12,'native_metadata_readback_rows':24,'same_tame_texture_distinct_owner_true':True,'same_owner_distinct_wolves_true':True,'runtime_id_not_persisted':True,'native_load_nonempty_owner_restores_tame':True,'native_load_empty_owner_fresh_wolf_not_tame':True,'explicit_staged_inconsistent_flags_not_stock_taming_achieved':True,'no_native_custom_name_or_collar_color_in_this_historical_saved_format':True,'actual_gameplay_verified':False},'exact_stock_source_semantics':['Wolf registered as gi, species name Wolf, numeric registry95. Native texture getter returns wolf_tame.png if tame flag, else wolf_angry.png if angry else normal. Texture paths do not imply individual identity.','Native metadata owner string slot17 independent from byte bit4 tame and bit1 sitting; exact native serialization stores Owner, Sitting, Angry but not Tame. Fresh load with nonempty Owner sets owner and tame flag.','Owner interaction source string equalsIgnoreCase; not invoked because no player instantiated. Beta source does not have modern collar-color or custom name metadata.'],'official_client_jar_sha256':sha(betaJar),'source_class_hashes':betaClasses,'source_sha256':sha(P/'NativeBetaWolfProbe.java'),'verifier_sha256':sha(P/'verify_wolf.py'),'native_logs':{f'beta_seed{s}.log':sha(P/f'beta_seed{s}.log') for s in (42,1337)},'rows':rows,'native_raw_nbt':raw_records}
(P/'NATIVE_BETA_WOLF_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['summary'])
