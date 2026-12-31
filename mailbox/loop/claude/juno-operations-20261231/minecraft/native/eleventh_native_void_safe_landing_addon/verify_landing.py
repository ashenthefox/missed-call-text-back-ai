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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);oldpath=pathlib.Path(sys.argv[3]);name='ASHEN_AUTHORED_VERTICAL_QUERY_STATION_LANDING';p=root/name
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(24,75,17) and 'Player' not in m
oldmeta=NBT(gzip.decompress((p/'level.dat_old').read_bytes())).root()['Data'];assert oldmeta['LevelName']=='ASHEN_AUTHORED_VERTICAL_QUERY_STATION' and 'Player' not in oldmeta
assert not list(p.glob('players/*'))
def loadall(p):
 c={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(c)&set(q);c.update(q)
 return c
old=loadall(oldpath);chunks=loadall(p);assert set(old)==set(chunks) and len(chunks)==74
refs={};writes={};targets={}
for line in (P/'receipts/native_rows.txt').read_text().splitlines():
 f=line.split(',')
 if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
 elif f[0]=='WRITE':writes[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
 elif f[0]=='TARGET':targets[tuple(map(int,f[1:4]))]=int(f[4])
assert len(writes)==3768 and len(targets)==3829 and set(refs)==set(chunks)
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
assert len(actual)==3768 and set(writes)==set(actual) and all(writes[k][2:]==actual[k][2:] for k in writes)
pre=[[*k,*writes[k],*actual[k]] for k in sorted(writes) if writes[k]!=actual[k]];assert len(pre)==9 and not any('player' in e.lower() for e in entities)
assert len(changed)==10 and all((k[0] in [2,3]) for k in changed)
def get(data,x,y,z):
 n=data[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
def raw(data,x,y,z,field):
 n=data[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return (n[field][i//2]>>(4*(i%2)))&15
for q,id in targets.items():assert get(chunks,*q)==(id,0)
origrows=(P.parent/'eleventh_native_void_station_save/receipts/native_rows.txt').read_text().splitlines();origblocks=0
for line in origrows:
 if line.startswith('BLOCK,'):
  x,y,z,id,meta=map(int,line.split(',')[1:]);assert get(old,x,y,z)==get(chunks,x,y,z)==(id,meta);origblocks+=1
assert origblocks==2580
# The actual original lower enclosure remains topologically sealed; a direct access opening would require a source cell change.
for x in range(3,46):
 for z in range(9,15):
  assert get(chunks,x,0,z)[0] in [1,20] and get(chunks,x,4,z)==(1,0)
  for y in range(1,4):
   if x in [3,45] or z in [9,14]:assert get(chunks,x,y,z)==((20 if z==9 and x in [8,24,40] else 1),0)
   else:assert get(chunks,x,y,z)==(0,0)
path={}
for z in range(-43,43):
 for x in range(49,52):path[x,z]=43-z
for x in range(49,58):
 for z in range(43,46):path[x,z]=0
for x in range(55,58):
 for z in range(16,43):path[x,z]=0
for x in range(55,60):
 for z in range(13,15):path[x,z]=0
for x in range(55,58):path[x,15]=0
assert len(path)==379
walls=set();roofs=set();lights=0
for (x,z),f in path.items():
 assert get(chunks,x,f,z)==(4,0) and all(get(chunks,x,y,z)==(0,0) for y in range(f+1,f+5))
 roof=get(chunks,x,f+5,z);assert roof in [(4,0),(89,0)];lights+=roof==(89,0);roofs.add((x,f+5,z))
 for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
  xx,zz=x+dx,z+dz
  if (xx,zz) in path or zz==-44:continue
  for y in range(f,f+6):assert get(chunks,xx,y,zz)==(4,0);walls.add((xx,y,zz))
assert len(roofs)==379 and len(walls)==1525
for x in range(49,52):assert get(old,x,86,-44)==get(chunks,x,86,-44)==(2,0)
found={};lowest=[]
for line in (P/'build.log').read_text().splitlines():
 f=line.split(',')
 if f[0]=='FOUNDATION':
  x,z,fy,y,id=map(int,f[1:]);assert get(chunks,x,y,z)[0]==id and id in [1,2,3,4,7];assert all(get(chunks,x,yy,z)==(4,0) for yy in range(y+1,fy+1));found[x,z]=y
 elif f[0]=='LOWEST_LAYER_FLOOR':
  x,z=map(int,f[1:]);assert path[x,z]==0 and get(chunks,x,0,z)==(4,0);lowest.append([x,z])
assert len(found)==258 and len(lowest)==121
body=[];oldbody=[];barriers=[];query=[];shell=[];minimum=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_SEPARATE_LOWER_LANDING_ORIGINAL_QUERY_UNCHANGED'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  if f[1] in ['INDEPENDENT_ROUTE','NATURAL_ACCESS']:
   tag=f[1];x,y,z,support=map(int,f[2:6]);light=int(f[8]);assert get(chunks,x,y,z)==get(chunks,x,y+1,z)==(0,0) and get(chunks,x,y-1,z)[0]==support and float.fromhex(f[6])==y and float.fromhex(f[7])<y+2;assert light==max(raw(chunks,x,y,z,'SkyLight'),raw(chunks,x,y,z,'BlockLight'));body.append([x,y,z,tag,light])
  else:
   x,y,z,support=map(int,f[1:5]);assert get(old,x,y,z)==get(chunks,x,y,z)==(0,0) and get(old,x,y+1,z)==get(chunks,x,y+1,z)==(0,0) and get(old,x,y-1,z)==get(chunks,x,y-1,z);oldbody.append([x,y,z])
 elif f[0]=='BARRIER':barriers.append(list(map(int,f[1:])))
 elif f[0]=='MIN_ROUTE_NATIVE_COMBINED_LIGHT':minimum.append(int(f[1]))
 elif f[0]=='SHELL_COLLISION':shell.append(list(map(int,f[1:])))
 elif f[0].startswith('VOID_'):query.append(line)
assert len(body)==382 and len(oldbody)==230 and len(barriers)==12 and minimum==[10] and min(b[4] for b in body if b[3]=='INDEPENDENT_ROUTE')==10 and shell==[[379,1525]]
priorlog=P.parent/'eleventh_native_void_station_save/read.log';priorquery=[ln for ln in priorlog.read_text().splitlines() if ln.startswith('VOID_')];assert query==priorquery and len(query)==58
# Independent native raw input clamp still matches all original actual 38 observed rows.
for line in query:
 f=line.split(',')
 if f[0]=='VOID_ROW':
  x,y=int(f[3]),int(f[4]);clamped=min(127,max(0,y));assert raw(old,x,clamped,8,'SkyLight')==raw(chunks,x,clamped,8,'SkyLight')==int(f[12]) and raw(old,x,clamped,8,'BlockLight')==raw(chunks,x,clamped,8,'BlockLight')==int(f[13])
points={(x,y,z) for x,y,z,t,l in body};seen={(50,87,-44)};todo=list(seen)
while todo:
 x,y,z=todo.pop()
 for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
  for dy in [-1,0,1]:
   q=(x+dx,y+dy,z+dz)
   if q in points and q not in seen:seen.add(q);todo.append(q)
assert seen==points and (57,1,13) in seen and not seen&{tuple(v) for v in oldbody};assert min(x for x,y,z in seen)>=49 and max(x for x,y,z in oldbody)<=44 or all((x,y,z) not in seen for x,y,z in oldbody)
r={'scope':'Additive independent in-range lower landing and supported protected full-block stepped passage; original sealed observer room untouched and unreachable directly without changing authored boundary cells. Pointwise native body/support/shell collision and plausible cardinal-step graph, no actual player descent/client/travel or visible Void matter; source exact query controls unchanged.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[24,75,17],'no_player_tag':True,'old_native_metadata_backup_held':True,'all_2580_original_authored_states_unchanged':True,'all_original_entity_tile_lists_preserved':True,'native_nonplayer_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'explicit_native_writes':len(writes),'actual_original_to_new_block_meta_difference_count':len(actual),'target_state_count':len(targets),'actual_difference_rows':[[*k,*actual[k]] for k in sorted(actual)],'explicit_write_prestate_changed_by_prior_native_neighbor_callbacks':pre,'changed_chunk_array_fields':changed,'supported_route_columns':258,'solid_lowest_valid_layer_floor_cells':121,'native_route_body_support_checks':body,'original_body_support_cells_rechecked':len(oldbody),'original_glass_barrier_cells_rechecked':len(barriers),'native_roof_collision_count':len(roofs),'native_side_wall_collision_count':len(walls),'native_integrated_roof_glowstone_count':lights,'initial_failed_min_native_route_light':5,'corrected_actual_min_native_route_light':10,'plausible_cardinal_step_connected_cells':len(seen),'original_query_rows_exact_byte_identical':True,'original_query_rows_count':len(query),'original_lower_room_still_sealed_no_access':True,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','PLAN_V2.json','BetaVoidSafeLanding.java','BetaVoidSafeLanding_build_v2.java.source','BetaVoidSafeLanding_initial_light_hold.java.source','verify_landing.py','receipts/native_rows.txt','build.log','build_initial_light_hold.log','read_initial_light_hold.log','read_geometry_v2.log']},'original_native_query_log_sha256':sha(priorlog),'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
