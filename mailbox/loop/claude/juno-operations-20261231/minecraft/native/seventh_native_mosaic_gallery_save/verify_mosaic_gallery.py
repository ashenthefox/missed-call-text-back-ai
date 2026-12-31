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
name='ASHEN_AUTHORED_MOSAIC_GALLERY';root=pathlib.Path(sys.argv[1]);p=root/name;logs=pathlib.Path(sys.argv[2]);rows=(P/'receipts/native_rows.txt').read_text().splitlines()
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(17,75,17) and 'Player' not in m
assert not list(p.glob('players/*'))
chunks={}
for rg in sorted((p/'region').glob('*.mcr')):
 q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
refs={};design={}
for line in rows:
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
assert set(refs)==set(chunks) and len(chunks)==80 and len(design)==11843 and all((x,z) in chunks for x in range(-3,5) for z in range(-3,5))
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[]
for pos,c in sorted(chunks.items()):
 n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
def get(x,y,z):
 n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
for xyz,expected in design.items():assert get(*xyz)==expected
plan=json.loads((P/'PLAN.json').read_text()); slots=sum(plan['sample_slot_map'].values(),[]);exp=[tuple(a) for a in plan['stock_expected_initial']];assert [get(*pos) for pos in slots]==exp
portraits=[]
for start in [5,20]:
 art=[]
 for y in range(86,77,-1):
  row=[get(x,y,5) for x in range(start,start+9)];assert all(id==35 or (id==0 and (start,y)==(20,78)) for id,meta in row);art.append(row)
 assert all(get(x,y,4)==(1,0) for x in range(start,start+9) for y in range(78,87));assert all(get(x,77,5)==get(x,87,5)==(5,0) for x in range(start-1,start+10));assert all(get(start-1,y,5)==get(start+9,y,5)==(5,0) for y in range(78,87));portraits.append(art)
assert portraits[0]!=portraits[1] and all(v[0]==35 for row in portraits[0] for v in row) and sum(v[0]==0 for row in portraits[1] for v in row)==2
entities=collections.Counter();tiles=collections.Counter()
for c in chunks.values():
 for e in c['level']['Entities']:entities[e['id']]+=1
 for e in c['level']['TileEntities']:tiles[e['id']]+=1
assert not any('player' in x.lower() for x in entities)
build=(P/'build.log').read_text().splitlines();found={}
for line in build:
 if line.startswith('FOUNDATION,'):
  x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
assert len(found)==612
body=[];wait=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_STOCK_MOSAIC_GALLERY_NO_AUTHORED_CONTROLLER'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
 elif f[0]=='STOCK_STATIC':
  assert f[2:5]==['3','1','3'] and [tuple(map(int,a.split(':'))) for a in f[5].split(';')]==exp;wait.append(int(f[1]))
assert len(body)==82 and wait==list(range(21))
points={(x,z) for x,y,z in body};seen={(17,17)};todo=list(seen)
while todo:
 x,z=todo.pop()
 for p0 in [(x-1,z),(x+1,z),(x,z-1),(x,z+1)]:
  if p0 in points and p0 not in seen:seen.add(p0);todo.append(p0)
assert all((x,z+1) in seen for x,y,z in slots) and seen==points
r={'scope':'AUTHORED calm physical gallery only, original flat art not a person/body or injury; no tags, consent controller, anomaly or transfer installed. Native stock save and independent NBT, no actual actor/player/client/footage.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[17,75,17],'no_player_tag':True,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_entity_counts':dict(tiles),'panels_native_block_meta_top_to_bottom':{'portrait':portraits[0],'mural':portraits[1]},'exact_sample_coordinates':slots,'initial_sample_states':exp,'initial_source_destination_control_counts':[3,1,3],'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'native_body_support_checks':body,'unique_cardinal_connected_safe_cells':len(seen),'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'stock_static_wait_ticks':wait,'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted((root/name).rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaMosaicGallery.java','verify_mosaic_gallery.py','receipts/native_rows.txt','build.log']},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
