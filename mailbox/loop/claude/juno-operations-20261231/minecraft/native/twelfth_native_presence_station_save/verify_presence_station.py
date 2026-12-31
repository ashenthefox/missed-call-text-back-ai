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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);names=['ASHEN_AUTHORED_PRESENCE_EMPTY','ASHEN_AUTHORED_PRESENCE_COW'];wresults=[];allrefs=[];alldesign=[]
def grouped(path):
 r={};active=None
 for line in path.read_text().splitlines():
  if line.startswith('WORLD,'):active=line.split(',')[1];r[active]=[]
  elif active:r[active].append(line)
 return r
build=grouped(P/'build.log');read=grouped(logs);assert logs.read_text().splitlines()[-1]=='PASS_STOCK_PRESENCE_STATION_NO_SOUND'
for name,positive in zip(names,[False,True]):
 p=root/name;m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(24,75,18) and 'Player' not in m;assert not list(p.glob('players/*'))
 chunks={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
 refs={};design={}
 for line in (P/'receipts'/f'{name}.native_rows.txt').read_text().splitlines():
  f=line.split(',')
  if f[0]=='CHUNK':refs[int(f[1]),int(f[2])]=f[3:]
  elif f[0]=='BLOCK':design[tuple(map(int,f[1:4]))]=tuple(map(int,f[4:]))
 assert set(refs)==set(chunks) and len(chunks)==(78 if positive else 75) and len(design)==4469 and all((x,z) in chunks for x in range(-3,6) for z in range(-3,5));allrefs.append(refs);alldesign.append(design)
 fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];entities=collections.Counter();cow=[];tiles=collections.Counter();chest=[]
 for pos,c in sorted(chunks.items()):
  n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
  for e in n['Entities']:
   entities[e['id']]+=1
   if e['id']=='Cow':assert pos==(0,0);cow.append(e)
  for e in n['TileEntities']:
   tiles[e['id']]+=1
   if (e['x'],e['y'],e['z']) in [(21,76,21),(27,76,21)]:assert e['id']=='Chest' and e['Items']==[];chest.append([e['x'],e['y'],e['z']])
  checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
 assert not any('player' in x.lower() for x in entities) and len(cow)==int(positive) and sorted(chest)==[[21,76,21],[27,76,21]]
 if positive:
  c=cow[0];assert c['Pos']==[8.5,76.0,8.5] and c['Motion']==[0.0,0.0,0.0] and c['Health']==10 and c['HurtTime']==c['DeathTime']==c['AttackTime']==0 and c['FallDistance']==0.0
 def get(x,y,z):
  n=chunks[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
 for xyz,expected in design.items():assert get(*xyz)==expected
 for cx in [8,40]:
  for x in range(cx-4,cx+5):
   for z in range(4,13):
    assert get(x,75,z)==(2,0)
    if x in [cx-4,cx+4] or z in [4,12]:assert get(x,76,z)==(85,0)
    else:assert get(x,76,z)==get(x,77,z)==(0,0)
 for x in [21,27]:assert get(x,76,21)==(54,0)
 found={};overhead=[]
 for line in build[name]:
  if line.startswith('FOUNDATION,'):
   x,z,y,id=map(int,line.split(',')[1:]);assert get(x,y,z)[0]==id and id in [1,2,3,4];assert all(get(x,yy,z)==(4,0) for yy in range(y+1,75));found[x,z]=y
  elif line.startswith('OVERHEAD_NATIVE_CLEAR,'):
   x,y,z,id=map(int,line.split(',')[1:]);assert get(x,y,z)==(0,0) and y>=83;overhead.append([x,y,z,id])
 assert len(found)==380
 body=[];fences=[];queries=[];cow_safe=[]
 for line in read[name]:
  f=line.split(',')
  if f[0]=='BODY':
   x,y,z,support=map(int,f[1:5]);assert get(x,y,z)==get(x,y+1,z)==(0,0) and get(x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
  elif f[0]=='FENCE':
   x,y,z=map(int,f[1:]);assert get(x,y,z)==(85,0);fences.append([x,y,z])
  elif f[0]=='PRESENCE_QUERY':
   q=[float(a) for a in f[2:8]];counts=list(map(int,f[9:]));assert counts[-1]==0;queries.append({'tag':f[1],'aabb':q,'exclude_self':f[8]=='true','any':counts[0],'cow':counts[1],'player':counts[2]})
  elif f[0]=='COW_SAFE':assert positive and f[1]=='Cow' and f[-1]=='false' and [float(a) for a in f[2:5]]==[8.5,76.0,8.5];cow_safe.append(f[2:])
 assert len(body)==152 and len(fences)==64 and len(cow_safe)==int(positive)
 expected=[('near',int(positive),int(positive)),('far',0,0),('broad',int(positive),int(positive))]+([('exclude_self',0,1),('x_exact_touch',0,0),('x_overlap_0_01',1,1),('y_exact_touch',0,0),('y_overlap_0_01',1,1)] if positive else []);assert [(q['tag'],q['any'],q['cow']) for q in queries]==expected
 for q in queries:
  if positive:
   b=[float(a) for a in cow_safe[0][3:9]];a=q['aabb'];overlap=all(a[i]<b[i+3] and a[i+3]>b[i] for i in range(3));assert q['cow']==int(overlap) and q['any']==int(overlap and not q['exclude_self'])
 wresults.append({'world':name,'native_generated_nonplayer_entity_counts':dict(entities),'native_tile_entity_counts':dict(tiles),'exact_cow_native_nbt':cow,'authored_empty_chests':sorted(chest),'authored_native_block_state_count':len(design),'supported_foundation_columns':len(found),'overhead_clear_native_cell_count':len(overhead),'native_body_support_cells':body,'native_fence_collision_cells':fences,'native_query_rows':queries,'native_cow_safe_readback':cow_safe,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()}})
a,b=allrefs;assert alldesign[0]==alldesign[1];common=set(a)&set(b);diff=sorted(k for k in common if a[k]!=b[k]);assert len(diff)==12 and all(a[k]==b[k] for k in [(0,0),(1,0),(2,0)])
r={'scope':'AUTHORED matched local native empty versus passive Cow test save; exact authored cells/query-region arrays match, full surrounding generation not identical. Native registered saved Cow/readback and bounded queries only, no animal tick/harm, natural sound, monitor event, actor/player/client/footage.','seed':42,'version':19132,'world_time':6000,'spawn':[24,75,18],'no_player_tag':True,'no_native_sound_callbacks_in_save_fixture':True,'authored_state_lists_identical':True,'query_chunks_five_array_hashes_identical':[[0,0],[1,0],[2,0]],'shared_other_chunk_differences':[[*k,[fields[i] if i<5 else 'TerrainPopulated' for i,(u,v) in enumerate(zip(a[k],b[k])) if u!=v]] for k in diff],'only_empty_chunks':sorted(set(a)-set(b)),'only_cow_chunks':sorted(set(b)-set(a)),'worlds':wresults,'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaPresenceStation.java','verify_presence_station.py','build.log',*(f'receipts/{n}.native_rows.txt' for n in names)]},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
