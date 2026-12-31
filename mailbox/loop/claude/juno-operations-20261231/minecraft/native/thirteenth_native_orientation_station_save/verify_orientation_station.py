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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);names=['ASHEN_AUTHORED_ORIENTATION_CLEAR','ASHEN_AUTHORED_ORIENTATION_BLOCKED'];wresults=[];allrefs=[];alldesign=[];allchunks=[]
def grouped(path):
 r={};active=None
 for line in path.read_text().splitlines():
  if line.startswith('WORLD,'):active=line.split(',')[1];r[active]=[]
  elif active:r[active].append(line)
 return r
build=grouped(P/'build.log');read=grouped(logs);assert logs.read_text().splitlines()[-1]=='PASS_STOCK_ORIENTATION_STATION_NO_AI'
for name,blocked in zip(names,[False,True]):
 p=root/name;m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(10,75,16) and 'Player' not in m;assert not list(p.glob('players/*'))
 chunks={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
 refs={};design={}
 for line in (P/'receipts'/f'{name}.native_rows.txt').read_text().splitlines():
  f=line.split(',')
  if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
  elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
 assert set(refs)==set(chunks) and len(chunks)==(65 if blocked else 68) and len(design)==2888 and all((x,z) in chunks for x in range(-3,5) for z in range(-3,5));allrefs.append(refs);alldesign.append(design);allchunks.append(chunks)
 fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];entities=collections.Counter();cow=[];tiles=collections.Counter()
 for pos,c in sorted(chunks.items()):
  n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
  for e in n['Entities']:
   entities[e['id']]+=1
   if e['id']=='Cow':assert pos==(0,0);cow.append(e)
  for e in n['TileEntities']:tiles[e['id']]+=1
  checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
 assert not any('player' in x.lower() for x in entities) and len(cow)==2
 cow.sort(key=lambda e:e['Pos'][0]);assert [e['Pos'] for e in cow]==[[8.5,76.0,8.5],[12.5,76.0,8.5]]
 for c in cow:assert c['Motion']==[0.0,0.0,0.0] and c['Rotation']==[0.0,0.0] and c['Health']==10 and c['HurtTime']==c['DeathTime']==c['AttackTime']==0 and c['FallDistance']==0.0
 def get(x,y,z):
  n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
 for xyz,expected in design.items():assert get(*xyz)==expected
 for x in range(4,17):
  for z in range(4,13):
   assert get(x,75,z)[0] in [2,35]
   if x in [4,16] or z in [4,12]:assert get(x,76,z)==(85,0)
   elif (x,z)!=(10,8):assert get(x,76,z)==get(x,77,z)==(0,0)
 for y in range(76,80):assert get(10,y,8)==(int(blocked),0)
 found={};overhead=[]
 for line in build[name]:
  if line.startswith('FOUNDATION,'):
   x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
  elif line.startswith('OVERHEAD_NATIVE_CLEAR,'):
   x,y,z,id=map(int,line.split(',')[1:]);assert get(x,y,z)==(0,0) and y>=83;overhead.append([x,y,z,id])
 assert len(found)==195
 body=[];fences=[];look=[];eye=[];cow_safe=[]
 for line in read[name]:
  f=line.split(',')
  if f[0]=='BODY':
   x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
  elif f[0]=='FENCE':
   x,y,z=map(int,f[1:]);assert get(x,y,z)==(85,0);fences.append([x,y,z])
  elif f[0]=='COW_SAFE':assert f[1]=='Cow' and f[-1]=='false' and float(f[-2])==1.105;cow_safe.append([float(a) for a in f[2:-1]])
  elif f[0]=='EYE_RAY':assert f[1]==str(blocked).lower() and [float(a) for a in f[2:4]]==[77.105,77.105] and f[4]==str(not blocked).lower() and f[5:]==(['HIT','10:77:8:1'] if blocked else ['NULL','-']);eye.append(f[1:])
  elif f[0]=='LOOK':
   b,i,invoke=f[1:4];i=int(i);before,pitch,expected,actual,ap,vx,vy,vz=map(float,f[4:12]);assert b==str(blocked).lower() and invoke==str(i>0).lower() and before==-30*max(0,i-1) and pitch==ap==0 and expected==actual==-30*i and abs((vx*vx+vy*vy+vz*vz)**.5-1)<.002 and f[12]==str(not blocked).lower() and f[13]=='true';look.append({'step':i,'invoke':i>0,'yaw_before':before,'yaw_after':actual,'pitch':ap,'vector':[vx,vy,vz],'visible':not blocked,'native_autonomous_target_null':True})
 assert len(body)==126-int(blocked) and len(fences)==40 and len(cow_safe)==2 and len(eye)==1 and [q['step'] for q in look]==list(range(4));assert [a[:3] for a in cow_safe]==[[8.5,76.0,8.5],[12.5,76.0,8.5]]
 wresults.append({'world':name,'opaque_blocker':blocked,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_entity_counts':dict(tiles),'exact_cow_native_nbt':cow,'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'overhead_clear_native_cell_count':len(overhead),'native_body_support_cells':body,'native_fence_collision_cells':fences,'native_cow_safe_readback':cow_safe,'native_eye_ray':eye[0],'native_direct_look_rows':look,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()}})
a,b=allrefs;g0,g1=alldesign;assert set(g0)==set(g1);assert sorted(k for k in g0 if g0[k]!=g1[k])==[(10,y,8) for y in range(76,80)]
cl,bl=[c[0,0]['level'] for c in allchunks];delta=[]
for i,(u,v) in enumerate(zip(cl['Blocks'],bl['Blocks'])):
 if u!=v:delta.append([i//2048,i%128,(i//128)%16,u,v])
assert delta==[[10,y,8,0,1] for y in range(76,80)] and cl['Data']==bl['Data'] and cl['BlockLight']==bl['BlockLight']
assert wresults[0]['exact_cow_native_nbt']==wresults[1]['exact_cow_native_nbt']
common=set(a)&set(b);diff=sorted(k for k in common if a[k]!=b[k]);r={'scope':'AUTHORED separate native clear/opaque orientation stations. Actual saved two harmless native Cow objects per case, exact fixed local geometry difference only stone blocker, native independent eye ray and manual direct helper. No AI tick/autonomous tracking, real player, surveillance, harm or actual footage.','seed':42,'version':19132,'world_time':6000,'spawn':[10,75,16],'no_player_tag':True,'matched_cow_nbt_identical':True,'authored_state_difference_only_four_stone_cells':delta,'local_chunk_0_0_entire_block_array_difference_only_four_stone_cells':delta,'local_chunk_0_0_changed_array_fields':[f for f in fields if cl[f]!=bl[f]],'shared_chunk_differences':[[*k,[fields[i] if i<5 else 'TerrainPopulated' for i,(u,v) in enumerate(zip(a[k],b[k])) if u!=v]] for k in diff],'only_clear_chunks':sorted(set(a)-set(b)),'only_blocked_chunks':sorted(set(b)-set(a)),'worlds':wresults,'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaOrientationStation.java','verify_orientation_station.py','build.log',*(f'receipts/{n}.native_rows.txt' for n in names)]},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
