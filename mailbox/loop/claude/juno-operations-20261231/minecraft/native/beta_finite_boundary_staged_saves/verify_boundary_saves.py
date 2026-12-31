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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);rawdir=pathlib.Path(sys.argv[3]);plan=json.loads((P/'PLAN.json').read_text());SEED=-1;names=['ASHEN_BETA_NEG1_BOUNDARY_POS_X','ASHEN_BETA_NEG1_BOUNDARY_NEG_X'];worlds=[];materials={0:(False,False)}
for line in (P/'native_materials.log').read_text().splitlines():
 if line.startswith('MATERIAL,'):
  _,id,cls,s,f=line.split(',');materials[int(id)]=(s=='true',f=='true')
assert (P/'native_materials.log').read_text().splitlines()[-1]=='PASS'
def top(raw,x,z):
 y=next((y for y in range(127,-1,-1) if raw[(x*16+z)*128+y]!=0),-1);return y,raw[(x*16+z)*128+y] if y>=0 else 0
# Recalculate the robust candidate seed selection strictly from the prior frozen raw source.
pr=P.parent/'beta_expanded_seed_sweep';r=json.loads((pr/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json').read_text());scores=[]
for v in plan['selection_scores']:
 s=v['seed'];counts=[]
 for c in [1999999,-1999999]:
  row=next(q for q in r['rows'] if q['seed']==s and q['cx']==c and q['cz']==0);raw=(pr/row['raw_file']).read_bytes();assert sha_bytes(raw)==row['raw_sha256'];counts.append(sum(y<=124 and id in [1,2,3] for x in range(16) for z in range(16) for y,id in [top(raw,x,z)]))
 scores.append({'seed':s,'positive_last_raw_safe_candidates':counts[0],'negative_inner_raw_safe_candidates':counts[1],'minimum':min(counts)})
assert scores==plan['selection_scores'] and max(scores,key=lambda q:q['minimum'])['seed']==SEED
raws={x:(rawdir/f'-1_{x}_0.bin').read_bytes() for x,z in plan['raw_chunks']};assert len(raws)==5 and all(len(v)==32768 for v in raws.values())
for x in [1999999,-1999999]:assert raws[x]==(pr/f'seed-1/-1_{x}_0.bin').read_bytes()
build=(P/'build.log').read_text().splitlines();assert build[-1]=='PASS_NATIVE_BOUNDARY_STAGES';rawlogs=[ln.split(',') for ln in build if ln.startswith('RAW,')];assert len(rawlogs)==5 and all(sha_bytes(raws[int(f[1])])==f[3] and (f[2]=='true')==(int(f[1]) in [1999999,-1999999]) for f in rawlogs)
native_log=logs.read_text().splitlines();assert native_log[-1]=='PASS_NATIVE_BOUNDARY_STAGES'
for i,name in enumerate(names):
 p=root/name;rows=(P/'receipts'/f'{name}.native_rows.txt').read_text().splitlines();f=rows[0].split(',');assert f[:2]==['POSE',name] and int(f[2])==SEED;x,y,z,ground=map(int,f[3:7]);assert (x,y,z,ground)==((31999995,114,8,2) if i==0 else (-31999996,108,6,2));xyz=[float.fromhex(v) for v in f[7:10]];yaw,pitch=[float.fromhex(v) for v in f[10:12]];feet,head=[float.fromhex(v) for v in f[12:14]];biome=f[14];assert yaw==(-90 if i==0 else 90) and pitch==0 and feet==y+1 and head<y+3 and biome==('Shrubland' if i==0 else 'Forest') and -32000000<xyz[0]<32000000 and 32000000-abs(xyz[0])==4.5
 m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==SEED and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(x,y,z)
 pl=m['Player'];assert pl['Dimension']==0 and pl['Pos']==xyz and pl['Rotation']==[yaw,pitch] and pl['Motion']==[0.0,0.0,0.0] and pl['Health']==20 and pl['Inventory']==[] and not any(k.lower() in ['name','username','uuid'] for k in pl);assert not list(p.glob('players/*'))
 chunks={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(chunks)&set(q);chunks.update(q)
 refs={}
 for line in rows[1:]:
  f=line.split(',');assert f[:2]==['CHUNK',name];refs[int(f[2]),int(f[3])]=f[4:]
 assert set(refs)==set(chunks) and len(chunks)==(82 if i==0 else 54)
 fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];entity=collections.Counter();tile=collections.Counter();outside=[]
 for pos,c in sorted(chunks.items()):
  n=c['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
  for e in n['Entities']:entity[e['id']]+=1
  for e in n['TileEntities']:tile[e['id']]+=1
  if pos[0]<-2000000 or pos[0]>=2000000:outside.append([*pos,bool(n['TerrainPopulated'])])
  checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
 assert len(outside)==21 and all((a,b) in chunks for a in range((x>>4)-3,(x>>4)+4) for b in range(-3,4))
 edge=1999999 if i==0 else -2000000;valid=31999999 if i==0 else -32000000;out=32000000 if i==0 else -32000001
 n=chunks[edge,0]['level'];raw=raws[edge];assert n['TerrainPopulated']==1 and top(n['Blocks'],x%16,z)==(y,2) and top(raw,x%16,z)==(y,2)
 assert all(n['Blocks'][((x%16)*16+z)*128+yy]==0 for yy in [y+1,y+2]);assert not any('player' in e.lower() for e in entity)
 # Actual nearest-candidate order and exact top readbacks; only negative rejects are ceiling headroom.
 selected=[];candlog=[ln.split(',') for ln in build if ln.startswith('CANDIDATE,'+name+',')];expected_z=[8] if i==0 else [8,7,9,6];assert [int(f[4]) for f in candlog]==expected_z and all(int(f[2])==4 and int(f[3])==x for f in candlog)
 for q in candlog:
  xx,zz,rt,rid=map(int,q[3:7]);assert top(raw,xx%16,zz)==(rt,rid);pt=top(n['Blocks'],xx%16,zz)
  if q[7]=='HOLD':assert pt[0]>124 and q[8]=='headroom';selected.append({'x':xx,'z':zz,'raw_top':[rt,rid],'populated_top':pt,'status':'HOLD_HEADROOM'})
  else:assert q[-1]=='PASS' and pt==(int(q[7]),int(q[8]));selected.append({'x':xx,'z':zz,'raw_top':[rt,rid],'populated_top':pt,'status':'PASS_NATIVE_BODY_SUPPORT'})
 # Compare normal accessor rows directly to independent NBT vectors; outside provider may contain real stock raw IDs while normal lookup returns numeric zero.
 outchunk=chunks[out//16,0]['level']['Blocks'];inside=n['Blocks'];look=[ln.split(',') for ln in native_log if ln.startswith('LOOKUP,'+name+',')];assert len(look)==128
 vector=[]
 for f in look:
  vx,ox,yy,zz,direct,normal,outside_normal,outside_direct=map(int,f[2:]);assert (vx,ox,zz)==(valid,out,z) and yy==len(vector);assert direct==normal==inside[((valid%16)*16+z)*128+yy] and outside_normal==0 and outside_direct==outchunk[((out%16)*16+z)*128+yy];vector.append([yy,direct,normal,outside_normal,outside_direct])
 src_count=sum(q[1]!=0 for q in vector);out_count=sum(q[4]!=0 for q in vector);assert (src_count,out_count)==((80,80) if i==0 else (101,100));assert any(ln.startswith('LOOKUP_SUMMARY,'+name+',') for ln in native_log)
 # Build actual values (outside normal assertion zero not printed initially) match cold explicit readback.
 initial=[ln.split(',') for ln in build if ln.startswith('LOOKUP,'+name+',')];assert len(initial)==128 and all([*f[:8],f[8]]==[*g[:8],g[9]] for f,g in zip(initial,look))
 assert any(ln.startswith('READBACK,'+name+',') for ln in native_log)
 worlds.append({'world':name,'axis':'POS_X' if i==0 else 'NEG_X','seed':SEED,'spawn':[x,y,z],'native_inert_player_metadata_pose':xyz,'native_rotation':[yaw,pitch],'native_feet_y':feet,'native_head_y':head,'native_ground_id':ground,'native_biome_name':biome,'stage_center_distance_to_excluded_x_plane':4.5,'actual_player_login_or_registered_entity_false':True,'candidate_search':selected,'persisted_chunk_count':len(checks),'terrain_populated_count':sum(c['terrain_populated'] for c in checks),'native_nonplayer_entity_counts':dict(entity),'native_tile_counts':dict(tile),'persisted_outside_normal_x_provider_chunks':outside,'lookup_last_valid_x':valid,'lookup_first_excluded_x':out,'native_full_y_lookup_rows_y_direct_normal_outside_normal_outside_direct':vector,'native_inside_nonair':src_count,'native_outside_provider_nonair':out_count,'normal_outside_numeric_air_rows':128,'native_accessor_cache_unchanged_per_source_assertion':True,'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()}})
r={'scope':'Stock native Beta finite normal fd.a block lookup boundary, separate safe in-range staged inert Player metadata and actual provider data outside lookup. No client/render/FPS/actual collision/traversal/physical world endpoint or actual player login. Native generator/provider persisted outside X chunks are not accepted by normal block lookup.','seed':SEED,'selection_scores':scores,'raw_chunk_sha256':{str(x):sha_bytes(v) for x,v in raws.items()},'prior_two_exact_frozen_raw_chunks_match':True,'explicit_four_block_inward_candidate_buffer':True,'matched_center_margin_4_5':True,'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaFiniteBoundarySaves.java','BetaFiniteBoundarySaves_build_source.java.source','NativeMaterialFlags.java','native_materials.log','verify_boundary_saves.py','build.log',*(f'receipts/{n}.native_rows.txt' for n in names)]},'native_read_log_sha256':sha(logs),'worlds':worlds}
print(json.dumps(r,indent=2))
