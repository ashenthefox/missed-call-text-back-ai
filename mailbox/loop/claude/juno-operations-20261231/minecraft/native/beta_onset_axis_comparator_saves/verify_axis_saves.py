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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);rawdir=pathlib.Path(sys.argv[3]);plan=json.loads((P/'PLAN.json').read_text());SEED=20261230;names=['ASHEN_BETA20261230_ONSET_POS_X','ASHEN_BETA20261230_ONSET_POS_Z'];worlds=[];materials={0:(False,False)}
for line in (P/'native_materials.log').read_text().splitlines():
 if line.startswith('MATERIAL,'):
  _,id,cls,s,f=line.split(',');materials[int(id)]=(s=='true',f=='true')
assert (P/'native_materials.log').read_text().splitlines()[-1]=='PASS';solid={k for k,v in materials.items() if v[0]};fluid={k for k,v in materials.items() if v[1]};rawrefs={(v['cx'],v['cz']):v for v in plan['raw_source_rows']}
assert len(rawrefs)==22
for k,v in rawrefs.items():
 f=rawdir/pathlib.Path(v['raw_file']).name;assert f.stat().st_size==32768 and sha(f)==v['raw_sha256']
# Independent candidate rule recreation from confirmed native raw preceding chunk.
def top(raw,x,z):
 y=next((y for y in range(127,-1,-1) if raw[(x*16+z)*128+y]!=0),-1);return (y,raw[(x*16+z)*128+y] if y>=0 else 0)
xraw=(rawdir/'20261230_784425_0.bin').read_bytes();zraw=(rawdir/'20261230_0_784425.bin').read_bytes();candidates=[]
for l in range(16):
 for t in range(16):
  v=[top(xraw,l,t),top(zraw,t,l)]
  if all(y<=124 and id in [1,2,3] for y,id in v):candidates.append([784425*16+l,t,[list(a) for a in v]])
candidates.sort(key=lambda q:(abs(q[2][0][0]-q[2][1][0]),abs(q[0]-12550808)+abs(q[1]-8),q[0],q[1]));assert candidates==plan['candidate_pairs'] and candidates[0]==[12550808,13,[[63,2],[63,2]]]
# Exact finite strip topology, transverse 0..15, no interpolation.
def stats(points,axis):
 unseen=set(points);comp=[];spanning=0
 while unseen:
  todo=[unseen.pop()];p=[]
  while todo:
   x,z=todo.pop();p.append((x,z))
   for k in [(x-1,z),(x+1,z),(x,z-1),(x,z+1)]:
    if k in unseen:unseen.remove(k);todo.append(k)
  comp.append(len(p));a=[v[axis] for v in p];spanning+=int(min(a)//16!=max(a)//16)
 counter=collections.Counter(v[axis] for v in points);row=[counter[i] for i in range(12550752,12550928)];pos=[i for i,v in enumerate(row) if v];assert pos
 return {'solid_cells':len(points),'component_count':len(comp),'component_sizes_desc':sorted(comp,reverse=True),'largest_component_cells':max(comp),'cross_chunk_components':spanning,'first_outward_solid_row_index':pos[0],'last_outward_solid_row_index':pos[-1],'interior_nonsolid_full_width_rows':sum(v==0 for v in row[pos[0]:pos[-1]+1]),'full_width_solid_rows':sum(v==16 for v in row),'row_counts':row}
def classify(raw):
 ids=collections.Counter(raw);assert all(x in materials for x in ids);return {'solid_blocks':sum(n for id,n in ids.items() if id in solid),'fluid_blocks':sum(n for id,n in ids.items() if id in fluid),'ids':dict(sorted(ids.items()))}
source_top=json.loads((P.parent/'beta_expanded_seed_sweep/ROOT_BETA_ONSET_TOPOLOGY_RECHECK.json').read_text());native_log=logs.read_text().splitlines();assert native_log[-1]=='PASS_NATIVE_AXIS_STAGES';build=(P/'build.log').read_text().splitlines();assert [x for x in build if x.startswith('SELECTED,')]==['SELECTED,0,12550808,13'];assert len([x for x in build if x.startswith('RAW_MATCH,')])==22
for i,name in enumerate(names):
 p=root/name;rows=(P/'receipts'/f'{name}.native_rows.txt').read_text().splitlines();f=rows[0].split(',');assert f[0]=='POSE' and f[1]==name and int(f[2])==SEED;x,y,z,ground=map(int,f[3:7]);assert (x,y,z,ground)==((12550808,63,13,2) if i==0 else (13,63,12550808,2));xyz=[float.fromhex(v) for v in f[7:10]];yaw,pitch=[float.fromhex(v) for v in f[10:12]];feet,head=[float.fromhex(v) for v in f[12:14]];biome=f[14];assert yaw==(-90 if i==0 else 0) and pitch==0 and feet==64 and head<66 and biome==('Swampland' if i==0 else 'Forest')
 m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==SEED and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(x,y,z)
 pl=m['Player'];assert pl['Dimension']==0 and pl['Pos']==xyz and pl['Rotation']==[yaw,pitch] and pl['Motion']==[0.0,0.0,0.0] and pl['Health']==20 and pl['Inventory']==[] and not any(k.lower() in ['name','username','uuid'] for k in pl);assert not list(p.glob('players/*'))
 chunks={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
 refs={}
 for line in rows[1:]:
  f=line.split(',');assert f[:2]==['CHUNK',name];refs[int(f[2]),int(f[3])]=f[4:]
 assert set(refs)==set(chunks) and len(chunks)==(97 if i==0 else 133)
 fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];entity=collections.Counter();tile=collections.Counter();strips=[];rawpoints={120:set(),127:set()};savedpoints={120:set(),127:set()}
 for pos,c in sorted(chunks.items()):
  n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
  for e in n['Entities']:entity[e['id']]+=1
  for e in n['TileEntities']:tile[e['id']]+=1
  checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
 for n in range(784422,784433):
  pos=(n,0) if i==0 else (0,n);raw=(rawdir/pathlib.Path(rawrefs[pos]['raw_file']).name).read_bytes();d=chunks[pos]['level'];saved=d['Blocks'];assert d['TerrainPopulated']==1 and sha_bytes(raw)==rawrefs[pos]['raw_sha256']
  for plane in [120,127]:
   for lx in range(16):
    for lz in range(16):
     idx=(lx*16+lz)*128+plane;pt=(pos[0]*16+lx,pos[1]*16+lz)
     if raw[idx] in solid:rawpoints[plane].add(pt)
     if saved[idx] in solid:savedpoints[plane].add(pt)
  strips.append({'cx':pos[0],'cz':pos[1],'native_raw_sha256':sha_bytes(raw),'native_populated_saved_sha256':sha_bytes(saved),'changed_block_id_count':sum(a!=b for a,b in zip(raw,saved)),'raw':classify(raw),'populated':classify(saved)})
 assert all((a,b) in chunks for a in range((x>>4)-3,(x>>4)+4) for b in range((z>>4)-3,(z>>4)+4))
 n=chunks[x//16,z//16]['level'];idx=((x%16)*16+z%16)*128;assert n['Blocks'][idx+y]==2 and n['Blocks'][idx+y+1]==n['Blocks'][idx+y+2]==0 and top(n['Blocks'],x%16,z%16)==(63,2)
 assert not any('player' in e.lower() for e in entity);assert any(l.startswith('READBACK,'+name+',') for l in native_log)
 topo={}
 for plane in [120,127]:
  a=stats(rawpoints[plane],i);b=stats(savedpoints[plane],i);source=next(q for q in source_top['rows'] if q['seed']==SEED and q['axis']==('POS_X' if i==0 else 'POS_Z') and q['y']==plane);assert a['solid_cells']==source['solid_cells'] and a['component_count']==source['components'] and a['largest_component_cells']==source['largest_component_cells'] and a['interior_nonsolid_full_width_rows']==source['gap_rows_between_first_last_solid'];topo[str(plane)]={'raw':a,'actual_populated':b,'added_solid_plane_cells':len(savedpoints[plane]-rawpoints[plane]),'removed_solid_plane_cells':len(rawpoints[plane]-savedpoints[plane])}
 worlds.append({'world':name,'axis':'POS_X' if i==0 else 'POS_Z','seed':SEED,'spawn':[x,y,z],'native_inert_player_metadata_pose':xyz,'native_rotation':[yaw,pitch],'native_feet_y':feet,'native_head_y':head,'native_ground_id':ground,'native_biome_name':biome,'actual_player_login_or_entity_false':True,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(c['terrain_populated'] for c in checks),'native_nonplayer_entity_counts':dict(entity),'native_tile_counts':dict(tile),'all_11_evidence_strip_chunks_populated':True,'raw_vs_populated_strips':strips,'finite_strip_topology':topo,'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()}})
r={'scope':'Same native seed positive X/Z matched transposed safe stage pose, actual raw source and populated stock persisted bounded 176x16 strip topology independently measured; no client, visual visibility, traversal, FPS or actual player login. Native inert Player metadata only, biome confound Swampland vs Forest.','seed':SEED,'all_22_exact_native_raw_chunks_verified':True,'candidate_pairs':candidates,'selected_pair_rank':0,'actual_matched_outward_transverse':[12550808,13],'matched_feet_y':64,'source_topology_receipt_sha256':sha(P.parent/'beta_expanded_seed_sweep/ROOT_BETA_ONSET_TOPOLOGY_RECHECK.json'),'worlds':worlds,'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaOnsetAxisSaves.java','NativeMaterialFlags.java','native_materials.log','verify_axis_saves.py','build.log',*(f'receipts/{n}.native_rows.txt' for n in names)]},'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
