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
name='ASHEN_AUTHORED_WRONG_WORLD_STATION'
root=pathlib.Path(sys.argv[1]);p=root/name
logs=pathlib.Path(sys.argv[2]); rows=(P/'receipts/native_rows.txt').read_text().splitlines()
meta=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data']
assert meta['RandomSeed']==42 and meta['version']==19132 and meta['LevelName']==name and meta['Time']==6000 and (meta['SpawnX'],meta['SpawnY'],meta['SpawnZ'])==(14,75,15) and 'Player' not in meta
assert not list(p.glob('players/*'))
chunks={}
for rg in sorted((p/'region').glob('*.mcr')):
 q=region(rg);assert not (set(chunks)&set(q));chunks.update(q)
refs={};design={}
for line in rows:
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
assert set(refs)==set(chunks) and len(chunks)==64 and len(design)==5848
assert all((x,z) in chunks for x in range(-3,5) for z in range(-3,5))
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap']; checks=[]
for pos,c in sorted(chunks.items()):
 n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256]
 hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
def get(x,y,z):
 n=chunks[x//16,z//16]['level'];idx=((x%16)*16+z%16)*128+y;return n['Blocks'][idx],(n['Data'][idx//2] >> (4*(idx%2)))&15
for xyz,expected in design.items():assert get(*xyz)==expected,(xyz,expected,get(*xyz))
for x in [8,20]:
 assert get(x,76,8)==(93,12) and get(x,76,9)==(69,5)
 for z in range(7,11):assert get(x,75,z)==(1,0)
 for xx in [x-1,x+1]:assert get(xx,75,7)==(35,11 if x==8 else 0)
build=(P/'build.log').read_text().splitlines();found={}
for line in build:
 if line.startswith('FOUNDATION,'):
  x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
assert len(found)==425
body=[];pulse={8:[],20:[]};never=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_STOCK_STATION_NO_FICTION_REPLAY'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support;assert float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
 elif f[0]=='NEVER_INPUT':never.append(int(f[1]))
 elif f[0]=='PULSE':
  x,t,id,other=map(int,f[1:5]);start=20 if x==8 else 40;on=8<=t-start<16;assert id==(94 if on else 93) and other==93 and f[5]==str(t==start).lower() and f[6]==str(on).lower() and f[7]=='false' and f[9]=='-';assert f[8]==('93:'+str(start+8) if t<start+8 else '94:'+str(start+16) if on else '-');pulse[x].append(t-start)
assert len(body)==24 and never==list(range(18)) and all(v==list(range(18)) for v in pulse.values())
entity_ids=collections.Counter(e['id'] for c in chunks.values() for e in c['level']['Entities']);assert not any('player' in x.lower() for x in entity_ids)
result={'scope':'AUTHORED physical station native Beta McRegion set; stock circuits only, independent NBT and native callback readback; no fictional replay implementation, client, gameplay, real player, identity, travel or actual visibility','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[14,75,15],'no_player_tag':True,'native_generated_nonplayer_entity_counts':dict(entity_ids),'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'native_inert_body_support_checks':body,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'tile_entities':sum(x['tile_entities'] for x in checks),'stock_circuit_never_input_ticks':never,'separate_native_calibration_pulse_ticks':{'left':list(range(8,16)),'right':list(range(8,16))},'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaWrongWorldStation.java','verify_station.py','receipts/native_rows.txt','build.log']},'native_read_log_sha256':sha(logs)}
print(json.dumps(result,indent=2))
