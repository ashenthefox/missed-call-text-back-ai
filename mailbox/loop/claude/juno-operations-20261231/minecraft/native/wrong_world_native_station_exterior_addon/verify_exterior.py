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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);oldpath=pathlib.Path(sys.argv[3]);name='ASHEN_AUTHORED_WRONG_WORLD_STATION_EXTERIOR';p=root/name
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(14,75,15) and 'Player' not in m
oldmeta=NBT(gzip.decompress((p/'level.dat_old').read_bytes())).root()['Data'];assert oldmeta['LevelName']=='ASHEN_AUTHORED_WRONG_WORLD_STATION' and 'Player' not in oldmeta
assert not list(p.glob('players/*'))
def loadall(p):
 c={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(c)&set(q);c.update(q)
 return c
old=loadall(oldpath);chunks=loadall(p);assert set(old)==set(chunks) and len(chunks)==64
refs={};writes={}
for line in (P/'receipts/native_rows.txt').read_text().splitlines():
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='WRITE':writes[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
assert len(writes)==145 and set(refs)==set(chunks)
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];actual={};changed=[];entities=collections.Counter();tiles=collections.Counter()
for pos,c in sorted(chunks.items()):
 n=c['level'];o=old[pos]['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 assert n['Entities']==o['Entities'] and n['TileEntities']==o['TileEntities'] and n['TerrainPopulated']==o['TerrainPopulated']
 for e in n['Entities']:entities[e['id']]+=1
 for e in n['TileEntities']:tiles[e['id']]+=1
 modified=[f for f in fields if n[f]!=o[f]]
 if modified:changed.append([*pos,modified])
 for i,(u,v) in enumerate(zip(o['Blocks'],n['Blocks'])):
  d=(o['Data'][i//2]>>(4*(i%2)))&15;dd=(n['Data'][i//2]>>(4*(i%2)))&15
  if (u,d)!=(v,dd):actual[(pos[0]*16+i//2048,i%128,pos[1]*16+(i//128)%16)]=(u,d,v,dd)
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
assert len(actual)==149 and set(writes)<=set(actual) and all(writes[k][2:]==actual[k][2:] for k in writes)
side=[[*k,*actual[k]] for k in sorted(set(actual)-set(writes))];assert side==[[16,73,28,18,0,18,8],[16,74,28,18,0,18,8],[17,73,25,18,0,18,8],[17,74,25,18,0,18,8]]
pre=[[*k,*writes[k],*actual[k]] for k in sorted(writes) if writes[k]!=actual[k]];assert len(pre)==5
assert changed==[[0,1,['Blocks','Data','SkyLight','HeightMap']],[1,1,['Blocks','Data','SkyLight','HeightMap']]]
assert not any('player' in e.lower() for e in entities)
def get(data,x,y,z):
 n=data[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
# All original authored geometry is byte-equivalent at each original explicitly planned block.
origrows=(P.parent/'wrong_world_native_station_save/receipts/native_rows.txt').read_text().splitlines();origblocks=0
for line in origrows:
 if line.startswith('BLOCK,'):
  x,y,z,id,meta=map(int,line.split(',')[1:]);assert get(old,x,y,z)==get(chunks,x,y,z)==(id,meta);origblocks+=1
assert origblocks==5848
for z in range(20,28):
 f=max(69,94-z)
 for x in range(13,16):assert get(chunks,x,f,z)==(4,0) and get(chunks,x,f+1,z)==get(chunks,x,f+2,z)==(0,0)
 for x in [12,16]:assert get(chunks,x,f,z)==get(chunks,x,f+1,z)==(4,0) and get(chunks,x,f+2,z)==(20,0)
for x in range(13,16):assert get(old,x,69,28)==get(chunks,x,69,28)==(2,0)
found={}
for line in (P/'build.log').read_text().splitlines():
 if line.startswith('FOUNDATION,'):
  x,z,f,y,id=map(int,line.split(',')[1:]);assert get(chunks,x,y,z)[0]==id and id in [1,2,3,4];assert all(get(chunks,x,yy,z)==(4,0) for yy in range(y+1,f+1));found[x,z]=y
assert len(found)==40
body=[];rails=[];pulses=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_STOCK_EXTERIOR_OPEN_ARCH'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  tag=f[1];x,y,z,support=map(int,f[2:6]);assert get(chunks,x,y,z)==get(chunks,x,y+1,z)==(0,0) and get(chunks,x,y-1,z)[0]==support and float.fromhex(f[6])==y and float.fromhex(f[7])<y+2;assert all(get(chunks,x,yy,z)[0] not in [12,13] for yy in range(y,128));body.append([x,y,z,tag]);
  if tag in ['NATURAL_LANDING','NATURAL_EGRESS']:assert get(old,x,y-1,z)==get(chunks,x,y-1,z)==(2,0)
 elif f[0]=='RAIL':
  x,y,z,id=map(int,f[1:]);assert get(chunks,x,y,z)[0]==id;rails.append([x,y,z,id])
 elif f[0]=='PULSE':
  x,t,id,other=map(int,f[1:5]);start=20 if x==8 else 40;on=8<=t-start<16;assert id==(94 if on else 93) and other==93 and f[5]==str(t==start).lower() and f[6]==str(on).lower() and f[7]=='false' and f[9]=='-';assert f[8]==('93:'+str(start+8) if t<start+8 else '94:'+str(start+16) if on else '-');pulses.append([x,t-start,id])
assert len(body)==49 and len(rails)==32 and len(pulses)==36
# Pointwise native body cells; cardinal neighboring one-block full-step plausible connectivity (not actual movement).
points={(x,y,z) for x,y,z,tag in body};seen={(14,76,15)};todo=list(seen)
while todo:
 x,y,z=todo.pop()
 for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
  for dy in [-1,0,1]:
   q=(x+dx,y+dy,z+dz)
   if q in points and q not in seen:seen.add(q);todo.append(q)
assert seen==points and (14,70,28) in seen and (14,70,30) in seen
r={'scope':'Additive authored exterior on fresh exact original native save copy, open arch unchanged; no real player/traversal, client, door callback or fiction controller. Full block one-step path plausibility only, actual movement unverified.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[14,75,15],'no_player_tag':True,'old_native_metadata_backup_held':True,'all_5848_original_authored_states_unchanged':True,'all_original_native_entity_tile_lists_preserved':True,'native_nonplayer_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'explicit_native_writes':len(writes),'actual_original_to_new_block_meta_difference_count':len(actual),'actual_difference_rows':[[*k,*actual[k]] for k in sorted(actual)],'native_neighbor_metadata_side_effect_rows':side,'explicit_write_prestate_changed_by_prior_native_neighbor_callbacks':pre,'changed_chunk_array_fields':changed,'supported_route_and_rail_foundation_columns':40,'native_body_support_cells':body,'native_rail_collision_cells':rails,'plausible_cardinal_step_connected_cells':len(seen),'stock_original_pulse_calibration_rows':pulses,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaStationExterior.java','BetaStationExterior_build_source.java.source','verify_exterior.py','receipts/native_rows.txt','build.log','read_initial_geometry.log']},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
