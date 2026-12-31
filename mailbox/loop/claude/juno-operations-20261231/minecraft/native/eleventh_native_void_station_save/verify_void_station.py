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
name='ASHEN_AUTHORED_VERTICAL_QUERY_STATION';root=pathlib.Path(sys.argv[1]);p=root/name;logs=pathlib.Path(sys.argv[2]);rows=(P/'receipts/native_rows.txt').read_text().splitlines()
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(24,75,17) and 'Player' not in m
assert not list(p.glob('players/*'))
chunks={}
for rg in sorted((p/'region').glob('*.mcr')):
 q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
refs={};design={}
for line in rows:
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
assert set(refs)==set(chunks) and len(chunks)==74 and len(design)==2580 and all((x,z) in chunks for x in range(-3,6) for z in range(-3,5))
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[]
for pos,c in sorted(chunks.items()):
 n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
def get(x,y,z):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
def raw(x,y,z,field):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return (n[field][i//2]>>(4*(i%2)))&15
for xyz,expected in design.items():assert get(*xyz)==expected
for x,lower,upper in [(8,89,0),(24,1,89),(40,0,0)]:
 assert get(x,0,8)==(lower,0) and get(x,127,8)==(upper,0) and all(get(x,y,8)==(0,0) for y in [1,2,3,125,126]);assert raw(x,0,8,'BlockLight')==(15 if x==8 else 0)
 for y in range(4):
  for dx,dz in [(-1,0),(1,0),(0,-1),(0,1)]:assert get(x+dx,y,8+dz)==((20 if dz==1 else 1),0)
 assert all(get(x+dx,4,8+dz)==(1,0) for dx in range(-1,2) for dz in range(-1,2))
assert get(56,127,8)==(1,0) and raw(56,127,8,'BlockLight')==0 and raw(24,127,8,'BlockLight')==15
# Fully enclosed lower observer rectangle, no floor gap or direct access to the cells.
for x in range(3,46):
 for z in range(9,15):
  assert get(x,0,z)[0] in [1,20] and get(x,4,z)==(1,0)
  for y in range(1,4):
   if x in [3,45] or z in [9,14]:assert get(x,y,z)==((20 if z==9 and x in [8,24,40] else 1),0)
   else:assert get(x,y,z)==(0,0)
for x in range(18,31):
 for z in range(15,23):
  assert get(x,75,z)[0] in [4,5]
  if x in [18,30] or z in [15,22]:assert get(x,76,z)==(4,0) and get(x,77,z)==(20,0)
entities=collections.Counter();tiles=collections.Counter()
for c in chunks.values():
 for e in c['level']['Entities']:entities[e['id']]+=1
 for e in c['level']['TileEntities']:tiles[e['id']]+=1
assert not any('player' in x.lower() for x in entities)
build=(P/'build.log').read_text().splitlines();found={}
for line in build:
 if line.startswith('FOUNDATION,'):
  x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
assert len(found)==104
body=[];barriers=[];queries=[];rays=[];guards=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_STOCK_VERTICAL_QUERY_STATION'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==y and float.fromhex(f[6])<y+2;body.append([x,y,z])
 elif f[0]=='BARRIER':
  x,y,z,id=map(int,f[1:]);assert get(x,y,z)==(id,0) and id==20;barriers.append([x,y,z])
 elif f[0]=='VOID_ROW':
  seed=int(f[1]);x,y,id,meta=map(int,f[3:7]);combined,sky,block,height=map(int,f[11:15]);assert seed==42;clamped=max(0,min(127,y));assert sky==raw(x,clamped,8,'SkyLight') and block==raw(x,clamped,8,'BlockLight')
  if y<0 or y>=128:assert (id,meta)==(0,0) and f[7:10]==['true','true','false'] and f[10]==str(y>=128).lower();assert y>=0 or combined==0
  else:assert get(x,y,8)==(id,meta)
  queries.append({'x':x,'y':y,'id':id,'raw_sky':sky,'raw_block':block,'combined':combined,'height':height})
 elif f[0]=='VOID_RAY':
  x=int(f[3]);tag=f[2];hits=((tag in ['down_cross_bottom','up_cross_bottom'] and x in [8,24]) or (tag=='down_cross_top' and x==24) or tag=='cross_top_stone');assert (f[6]=='HIT')==hits
  if hits:
   hx,hy,hz,face=map(int,f[7:11]);assert hx==x and hz==8 and hy==(127 if 'top' in tag else 0);assert get(hx,hy,hz)[0]==int(f[12]);assert float(f[11])==(128 if hy==127 else 0 if tag=='up_cross_bottom' else 1)
  rays.append(f[2:])
 elif f[0]=='VOID_WRITE_GUARD':assert f[3:5]==['false','false'];guards.append(f[2:])
assert len(body)==230 and len(barriers)==12 and len(queries)==38 and len(rays)==17 and len(guards)==3
assert len({(x,z) for x,y,z in body if y==1})==164 and len({(x,z) for x,y,z in body if y==76})==66
r={'scope':'AUTHORED protected native vertical query station, isolated actual stock query/light/ray evidence only; no player descent, damage, actual visible Void light/matter or client. Lower observer sealed, no surface connection built; upper inaccessible sample only.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[24,75,17],'no_player_tag':True,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_entity_counts':dict(tiles),'native_boundary_query_rows':queries,'native_ray_rows':rays,'native_outside_write_guard_rows':guards,'authored_native_block_state_count':len(design),'supported_surface_foundation_columns':len(found),'native_lower_body_support_cells':164,'native_surface_body_support_cells':66,'native_glass_barrier_collision_cells':barriers,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted((root/name).rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaVerticalStation.java','verify_void_station.py','receipts/native_rows.txt','build.log']},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
