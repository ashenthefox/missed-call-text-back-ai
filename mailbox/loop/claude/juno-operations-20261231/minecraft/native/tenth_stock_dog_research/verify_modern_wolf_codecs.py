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
expected={
 'same_name_collar_a':(201,101,11,'blue','GardenDogFixture',True),
 'same_name_collar_b':(202,102,11,'blue','GardenDogFixture',True),
 'same_owner_distinct_dog':(203,101,11,'blue','GardenDogFixture',True),
 'same_dog_recolored_renamed':(201,101,13,'green','RenamedDogFixture',False),
 'missing_owner_default_collar':(204,None,None,'red',None,False)}
log=(P/'modern_codec.log').read_text();assert 'NATIVE_MODERN_WOLF_METADATA_CODECS_PASS' in log
lines=[r for r in csv.reader(log.splitlines()) if r and r[0]=='MODERN_WOLF_CODEC_ROW'];assert len(lines)==5
rows=[]
for r,(name,values) in zip(lines,expected.items()):
 dog,own,color,colorName,surname,sit=values
 assert r==['MODERN_WOLF_CODEC_ROW',name,str(uuid.UUID(int=dog)),'-' if own is None else str(uuid.UUID(int=own)),colorName,str(14 if color is None else color),surname or '-',str(sit).lower(),str(own is not None).lower(),'0']
 f=P/'modern_codec_data'/(name+'.dat');d=nbt(f)
 exp={'UUID':[0,0,0,dog],'Sitting':int(sit)}
 if own is not None:exp['Owner']=[0,0,0,own]
 if color is not None:exp['CollarColor']=color
 if surname is not None:exp['CustomName']=surname
 assert d==exp
 rows.append({'scenario':name,'synthetic_animal_uuid':r[2],'synthetic_owner_uuid':r[3],'native_collar_codec_name':colorName,'native_collar_codec_id':int(r[5]),'native_name_component':r[6],'native_sitting_value':sit,'owner_reference_present':own is not None,'independent_empty_native_entity_index':0,'native_codec_nbt_file':str(f.relative_to(P)),'native_codec_nbt_sha256':sha(f),'raw_fields':d})
server=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';client=P.parent/'client_prereqs/26.3-pre-2/client.jar'
def classes(jar,names):
 with zipfile.ZipFile(jar) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in names}
q={'scope':'Native modern26.3-pre2 metadata codec and storage API probe; actual stock EntityReference, UUIDUtil, DyeColor, ComponentSerialization, native NBT input/output. Synthetic records explicitly authored from known source field names, NOT serialized actual Wolf entity. No modern entity/player/Level/ServerLevel/client/real account lookup or actual renderer execution. Empty native EntityLookup separate. Source-derived Wolf load and renderer semantics only.','summary':{'native_metadata_codec_records':5,'same_name_and_color_distinct_animal_uuid_distinct_owner_uuid':True,'same_owner_uuid_distinct_animal_uuid':True,'same_animal_uuid_and_owner_with_changed_name_and_color':True,'missing_owner_ref_and_collar_defaults_to_red_source':True,'independent_empty_lookup_unresolved_owner_ref':True,'actual_modern_wolf_entity_instantiated':False,'actual_modern_wolf_tame_flag_observed':False,'actual_gameplay_verified':False},'source_semantics':['Entity saves entity UUID via UUIDUtil.CODEC and custom name via ComponentSerialization.CODEC separately.','TamableAnimal saves owner EntityReference separately and orderedToSit boolean; load valid owner reference sets tame bit, missing owner clears owner/tame. No claim this Wolf load executed in codec-only test.','Wolf saves CollarColor via DyeColor.LEGACY_ID_CODEC, load absent default RED, distinct variant and sound variant. Renderer extracts collar only when isTame, separately from entity name or owner.','Native owner reference UUID can exist while independent empty lookup resolves no owner; self/owner actual presence cannot be inferred solely from metadata. Actual isOwnedBy source compares resolved owner entity object; not invoked.','Do not use legacy conversion old string owner path (would involve level/server); codec test uses modern UUID or missing field only.'],'official_server_inner_sha256':sha(server),'official_client_sha256':sha(client),'server_source_classes':classes(server,['net/minecraft/world/entity/TamableAnimal.class','net/minecraft/world/entity/animal/wolf/Wolf.class','net/minecraft/world/entity/Entity.class','net/minecraft/world/entity/EntityReference.class','net/minecraft/world/item/DyeColor.class','net/minecraft/network/chat/ComponentSerialization.class','net/minecraft/core/UUIDUtil.class']),'client_source_classes':classes(client,['net/minecraft/client/renderer/entity/WolfRenderer.class','net/minecraft/client/renderer/entity/layers/WolfCollarLayer.class']),'probe_source_sha256':sha(P/'NativeWolfMetadataCodecProbe.java'),'verifier_sha256':sha(P/'verify_modern_wolf_codecs.py'),'native_log_sha256':sha(P/'modern_codec.log'),'rows':rows}
(P/'NATIVE_MODERN_WOLF_METADATA_CODEC_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['summary'])
