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
name='ASHEN_AUTHORED_BALANCE_GARDEN';root=pathlib.Path(sys.argv[1]);p=root/name;logs=pathlib.Path(sys.argv[2]);rows=(P/'receipts/native_rows.txt').read_text().splitlines()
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
assert set(refs)==set(chunks) and len(chunks)==81 and len(design)==6640 and all((x,z) in chunks for x in range(-3,6) for z in range(-3,6))
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[]
for pos,c in sorted(chunks.items()):
 n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
def get(x,y,z):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
def sky(x,y,z):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return (n['SkyLight'][i//2]>>(4*(i%2)))&15
for xyz,expected in design.items():assert get(*xyz)==expected
for z in [8,40]:
 assert get(8,76,z)==(3,0) and get(8,77,z)==(0,0) and sky(8,77,z)==15
 assert get(40,76,z)==(35,5) and get(40,77,z)==(0,0) and sky(40,77,z)==15
 assert get(40,76,z+1)==(2,0) and get(41,76,z+1)==(3,0)
 for x in [8,40]:
  for dx in [-3,3]:
   for dz in [-3,3]:assert get(x+dx,76,z+dz)==(37 if z==8 else 38,0) and get(x+dx,75,z+dz)==(2,0)
assert get(24,76,25)==(2,0) and get(25,76,25)==(3,0)
for dx in [-3,3]:
 for dz in [-3,3]:assert get(24+dx,76,24+dz)==(37,0)
entities=collections.Counter();tiles=collections.Counter()
for c in chunks.values():
 for e in c['level']['Entities']:entities[e['id']]+=1
 for e in c['level']['TileEntities']:tiles[e['id']]+=1
assert not any('player' in x.lower() for x in entities)
build=(P/'build.log').read_text().splitlines();found={};overhead=[]
for line in build:
 if line.startswith('FOUNDATION,'):
  x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
 elif line.startswith('OVERHEAD_NATIVE_CLEAR,'):
  x,y,z,id=map(int,line.split(',')[1:]);assert 83<=y<=127 and id!=0 and get(x,y,z)==(0,0);overhead.append([x,y,z,id])
assert len(found)==615 and len(overhead)==457 and any(x==40 and z==40 for x,y,z,id in overhead)
body=[];wait=[];states=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_STOCK_GARDEN_NO_AUTHORED_CONTROLLER'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
 elif f[0]=='GARDEN':states.append([f[1],*map(int,f[2:])])
 elif f[0]=='STATIC_MARKERS':assert f[2:]==['5','5'];wait.append(int(f[1]))
assert len(body)==130 and wait==list(range(21))
expected=[['BASELINE',0,15,0,15,5,5,15,15,3,3,2,3],['UNMARKED_SHADE',0,15,1,0,5,5,15,15,3,3,2,3],['BOTH_SHADE',1,0,1,0,5,5,15,15,3,3,2,3],['LOCAL_STOCK_CALLBACKS',1,0,1,0,5,5,15,15,2,2,2,3],['UNRELATED_STOCK_CALLBACK',1,0,1,0,5,5,15,15,2,2,2,2],['UNMARKED_OPEN',1,0,0,15,5,5,15,15,2,2,2,2],['MARKED_OPEN',0,15,0,15,5,5,15,15,2,2,2,2]];assert states==expected
points={(x,z) for x,y,z in body};seen={(24,18)};todo=list(seen)
while todo:
 x,z=todo.pop()
 for p0 in [(x-1,z),(x+1,z),(x,z-1),(x,z+1)]:
  if p0 in points and p0 not in seen:seen.add(p0);todo.append(p0)
assert all((x,z-1) in seen for x in [8,40] for z in [8,40]) and (24,26) in seen and seen==points
r={'scope':'AUTHORED static stock garden, exact 32-block horizontal paired sites, controlled native local callbacks and light only; no fictional controller, sentience or elapsed natural growth, actual actor/client/travel/footage.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[24,75,18],'no_player_tag':True,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_entity_counts':dict(tiles),'native_source_display_coordinates':{'source':[[8,76,8],[8,76,40]],'display':[[40,76,8],[40,76,40]],'local_grass_dirt_pairs':[[[40,76,9],[41,76,9]],[[40,76,41],[41,76,41]]],'unrelated_grass_dirt_pair':[[24,76,25],[25,76,25]]},'exact_horizontal_spacing':32,'source_fixture_y_mapped_from_110_to_76':True,'native_planted_flower_count':20,'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'initial_failed_overhead_light_correction_logged_native_cells':overhead,'native_body_support_checks':body,'unique_cardinal_connected_safe_cells':len(seen),'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'stock_manual_calibration_states':states,'stock_static_marker_wait_ticks':wait,'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted((root/name).rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','PLAN_V2.json','BetaBalanceGardenSet.java','verify_garden_set.py','receipts/native_rows.txt','build.log','build_initial_hold.log']},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
