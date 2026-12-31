#!/usr/bin/env python3
import pathlib,io,struct,gzip,zlib,hashlib,json,re,sys,collections
P=pathlib.Path(__file__).resolve().parent
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
class NBT:
 def __init__(self,d):self.f=io.BytesIO(d)
 def get(self,n):
  b=self.f.read(n);assert len(b)==n;return b
 def num(self,t):return struct.unpack('>'+t,self.get(struct.calcsize('>'+t)))[0]
 def string(self):return self.get(self.num('H')).decode('utf8','strict')
 def payload(self,t):
  if t in [1,2,3,4,5,6]:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.get(self.num('i'))
  if t==8:return self.string()
  if t==9:
   elem=self.num('B');n=self.num('i');assert 0<=n<1000000;return [self.payload(elem) for _ in range(n)]
  if t==10:
   r={}
   while True:
    tag=self.num('B')
    if tag==0:return r
    k=self.string();assert k not in r;r[k]=self.payload(tag)
  if t in [11,12]:return [self.num('i' if t==11 else 'q') for _ in range(self.num('i'))]
  raise ValueError(t)
 def root(self):
  t=self.num('B');assert t==10;name=self.string();r=self.payload(t);assert self.f.read()==b'';return r
def region(path):
 r=path.read_bytes();assert len(r)>=8192 and len(r)%4096==0
 m=re.fullmatch(r'r\.(-?\d+)\.(-?\d+)\.mcr',path.name);assert m;rx,rz=map(int,m.groups());out={};sectors=set([0,1])
 for i in range(1024):
  e=int.from_bytes(r[4*i:4*i+4],'big')
  if e==0:continue
  start=e>>8;n=e&255;assert start>=2 and n>0 and (start+n)*4096<=len(r)
  used=set(range(start,start+n));assert not sectors&used;sectors|=used
  off=start*4096;ln=int.from_bytes(r[off:off+4],'big');assert 1<=ln<=n*4096-4;ct=r[off+4];comp=r[off+5:off+4+ln];assert ct in [1,2];data=gzip.decompress(comp) if ct==1 else zlib.decompress(comp)
  nbt=NBT(data).root()['Level'];cx=rx*32+i%32;cz=rz*32+i//32;assert nbt['xPos']==cx and nbt['zPos']==cz
  out[cx,cz]={'region':path.name,'sector_start':start,'sector_count':n,'compression':ct,'nbt_payload_sha256':sha_bytes(data),'nbt_payload_bytes':len(data),'timestamp':int.from_bytes(r[4096+4*i:4100+4*i],'big'),'level':nbt}
 return out
name='ASHEN_AUTHORED_HISTORICAL_WOLF_SHELTER';root=pathlib.Path(sys.argv[1]);p=root/name;logs=pathlib.Path(sys.argv[2]);rows=(P/'receipts/native_rows.txt').read_text().splitlines()
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(24,75,18) and 'Player' not in m
assert not list(p.glob('players/*'))
chunks={}
for rg in sorted((p/'region').glob('*.mcr')):
 q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
refs={};design={}
for line in rows:
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
assert set(refs)==set(chunks) and len(chunks)==84 and len(design)==5353 and all((x,z) in chunks for x in range(-3,6) for z in range(-3,5))
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];entities=collections.Counter();tiles=collections.Counter();wolves=[]
for pos,c in sorted(chunks.items()):
 n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 for e in n['Entities']:
  entities[e['id']]+=1
  if e['id']=='Wolf':assert pos==(int(e['Pos'][0])//16,0);wolves.append(e)
 for e in n['TileEntities']:tiles[e['id']]+=1
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
assert not any('player' in x.lower() for x in entities) and len(wolves)==3
wolves.sort(key=lambda e:e['Pos'][0]);owners=['FixtureOwnerAlpha','FixtureOwnerBeta','FixtureOwnerAlpha'];assert [e['Owner'] for e in wolves]==owners
for i,e in enumerate(wolves):
 assert e['Pos']==[8.5+16*i,76.0,8.5] and e['Motion']==[0.0,0.0,0.0] and e['Rotation']==[0.0,0.0] and e['Health']==20 and e['Angry']==0 and e['Sitting']==1 and e['HurtTime']==e['DeathTime']==e['AttackTime']==0 and e['FallDistance']==0.0 and e['Fire']==0
 assert all(k not in e for k in ['UUID','UUIDMost','UUIDLeast','CollarColor','CustomName','OwnerUUID','Tame'])
def get(x,y,z):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
for xyz,expected in design.items():assert get(*xyz)==expected
for cx in [8,24,40]:
 for x in range(cx-4,cx+5):
  for z in range(4,13):
   assert get(x,75,z)==(2,0)
   if x in [cx-4,cx+4] or z in [4,12]:assert get(x,76,z)==(85,0)
   else:assert get(x,76,z)==get(x,77,z)==(0,0)
 for x in range(cx-3,cx+4):
  for z in [5,6]:assert get(x,79,z)==(5,0)
found={};overhead=[]
for line in (P/'build.log').read_text().splitlines():
 if line.startswith('FOUNDATION,'):
  x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
 elif line.startswith('OVERHEAD_NATIVE_CLEAR,'):
  x,y,z,id=map(int,line.split(',')[1:]);assert get(x,y,z)==(0,0) and y>=83;overhead.append([x,y,z,id])
assert len(found)==461
body=[];fences=[];nativewolf=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_HISTORICAL_NATIVE_WOLF_SHELTER_NO_AI'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
 elif f[0]=='FENCE':
  x,y,z=map(int,f[1:]);assert get(x,y,z)==(85,0);fences.append([x,y,z])
 elif f[0]=='WOLF':
  i=int(f[2]);assert f[1]=='cold_registered_readback' and f[3:9]==['Wolf',owners[i],'true','true','/mob/wolf_tame.png','20'];v=[float(a) for a in f[9:]];x=8.5+16*i;assert v==[x,76.0,8.5,x-.4,76.0,8.1,x+.4,76.8,8.9] or all(abs(u-vv)<1e-5 for u,vv in zip(v,[x,76.0,8.5,x-.4,76.0,8.1,x+.4,76.8,8.9]));nativewolf.append(f[2:])
assert len(body)==201 and len(fences)==96 and len(nativewolf)==3
build=(P/'build.log').read_text().splitlines();setup=[ln.split(',')[1:] for ln in build if ln.startswith('AUTHORED_HEALTHY_METADATA_SETUP,')];assert setup==[[str(i),owners[i],'8','20'] for i in range(3)]
prior=(P.parent/'tenth_stock_dog_research/beta_seed42.log').read_text().splitlines();priorw=[f.split(',') for f in prior if f.startswith('BETA_WOLF_ROW,') and ',after_native_restore,' in f][:3];assert [f[5] for f in priorw]==owners and all(f[6:]==['true','true','/mob/wolf_tame.png'] for f in priorw)
r={'scope':'AUTHORED historical Beta native Wolf physical comparator only; actual healthy registered serialized native objects, synthetic local owner labels, same texture path not pixels or identity. No actual owner or change, AI, movement, harm, player/client, modern name/collar/UUID or footage. Modern actor opening remains HOLD.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[24,75,18],'no_player_tag':True,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'exact_native_wolf_nbt':wolves,'native_synthetic_owner_labels':owners,'native_texture_paths':['/mob/wolf_tame.png']*3,'stock_initial_tame_health_setup':[8,20],'native_cold_registered_wolf_readbacks':nativewolf,'all_three_distinct_native_wolf_objects_same_texture':True,'no_modern_name_collar_uuid_fields':True,'local_synthetic_owner_lookup_null':True,'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'native_body_support_cells':body,'native_fence_collision_cells':fences,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaHistoricalWolfShelter.java','verify_wolf_shelter.py','receipts/native_rows.txt','build.log']},'prior_exact_stock_wolf_log_sha256':sha(P.parent/'tenth_stock_dog_research/beta_seed42.log'),'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
