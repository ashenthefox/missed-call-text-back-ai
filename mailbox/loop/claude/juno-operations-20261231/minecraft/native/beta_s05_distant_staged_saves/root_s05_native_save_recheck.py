"""Independent stdlib parse of actual stock-saved McRegion sectors and NBT; no client."""
from pathlib import Path
import hashlib,struct,io,gzip,zlib,json,math
p=Path(__file__).resolve().parent;s=p/'NATIVE_BETA_S05_STAGED_SAVE_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(s.read_bytes())=='08258881f8d2d3cd66099e74dbf7d10c3675a90c02f45df27c32855c9385eba0'
r=json.loads(s.read_text());assert (p/'native_materials.log').read_bytes()==(p/'native_materials_cold.log').read_bytes();material={0:(False,False)}
for line in (p/'native_materials.log').read_text().splitlines():
 if line.startswith('MATERIAL,'):
  _,i,cls,sol,flu=line.split(',');material[int(i)]=(sol=='true',flu=='true')
base=p/'staged_verified';plan=json.loads((p/'PLAN.json').read_text())
def parse(b):
 f=io.BytesIO(b)
 def read(n):
  assert n>=0;v=f.read(n);assert len(v)==n
  return v
 def num(c):return struct.unpack('>'+c,read(struct.calcsize('>'+c)))[0]
 def string():return read(num('H')).decode('utf8')
 def value(t):
  if t in range(1,7):return num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return read(num('i'))
  if t==8:return string()
  if t==9:
   a=num('B');n=num('i');assert 0<=n<1000000
   return [value(a)for _ in range(n)]
  if t==10:
   q={}
   while (i:=num('B')):
    k=string();assert k not in q;q[k]=value(i)
   return q
  if t in (11,12):
   n=num('i');assert 0<=n<1000000
   return [num('i'if t==11 else'q')for _ in range(n)]
  raise AssertionError(t)
 assert num('B')==10;name=string();d=value(10);assert f.read()==b'';return d
out=[]
for w in r['worlds']:
 world=base/w['world'];expected={(q['cx'],q['cz']):q for q in w['chunks']};found={}
 for q in w['actual_frozen_files']:
  fp=base/q['path'];a=fp.read_bytes();assert sha(a)==q['sha256'] and len(a)==q['bytes']
 actual_files={str(f.relative_to(base))for f in world.rglob('*')if f.is_file()};assert actual_files=={q['path']for q in w['actual_frozen_files']}
 level=parse(gzip.decompress((world/'level.dat').read_bytes()))['Data']
 assert level['RandomSeed']==w['seed'] and level['version']==w['save_version'] and level['Time']==w['world_time']
 assert [level[x]for x in ('SpawnX','SpawnY','SpawnZ')]==w['spawn']
 player=level['Player'];assert player['Pos']==w['native_player_pos'] and player['Rotation']==w['native_rotation']
 for reg in (world/'region').glob('*.mcr'):
  _,rx,rz,_=reg.name.split('.');rx,rz=map(int,(rx,rz));data=reg.read_bytes()
  assert len(data)%4096==0;used={0,1}
  for i in range(1024):
   idx=int.from_bytes(data[4*i:4*i+4],'big');start,count=idx>>8,idx&255
   if not idx:continue
   assert start>=2 and count>0 and start+count<=len(data)//4096
   assert not (used&set(range(start,start+count)));used.update(range(start,start+count))
   loc=(rx*32+i%32,rz*32+i//32);assert loc in expected and loc not in found
   q=expected[loc];head=start*4096;n=int.from_bytes(data[head:head+4],'big');typ=data[head+4];assert 0<n<=count*4096-4 and typ in (1,2)
   content=data[head+5:head+4+n];payload=(gzip.decompress(content)if typ==1 else zlib.decompress(content));assert sha(payload)==q['nbt_payload_sha256'] and len(payload)==q['nbt_payload_bytes'] and start==q['sector_start'] and count==q['sector_count'] and typ==q['compression']
   tag=parse(payload)['Level'];assert [tag['xPos'],tag['zPos']]==list(loc)
   for name,digest in q['array_sha256'].items():assert sha(tag[name])==digest
   assert tag['TerrainPopulated'] in (0,1)
   found[loc]=tag
  assert used==set(range(len(data)//4096))
 assert set(found)==set(expected) and len(found)==w['persisted_chunk_count']
 assert sum(v['TerrainPopulated']for v in found.values())==w['terrain_populated_chunk_count']
 x,y,z=player['Pos'];cx,cz=math.floor(x)//16,math.floor(z)//16;g=found[cx,cz]['Blocks'];ground_y=int(w['native_feet_y'])-1
 idx=lambda Y:((math.floor(x)%16)*16+(math.floor(z)%16))*128+Y
 assert g[idx(ground_y)]==w['native_ground_id'] and g[idx(ground_y+1)]==0 and g[idx(ground_y+2)]==0
 halo={(cx+i,cz+j)for i in range(-3,4)for j in range(-3,4)};assert halo<=set(found)
 sp=next(q for q in plan['worlds']if q['name']==w['world']); assert [cx,cz]==sp['source_chunk']
 def metrics(data):
  solid=lambda v:material[v][0];tops=[max((y for y in range(128)if solid(data[128*c+y])),default=-1)for c in range(256)]
  import collections
  return {'solid_blocks':sum(map(solid,data)),'native_fluid_blocks':sum(material[x][1]for x in data),'solid_columns_at_y127':sum(x==127 for x in tops),'max_solid_y':max(tops),'mean_top':sum(tops)/256,'raw_id_counts':{str(k):v for k,v in collections.Counter(data).items()}}
 raw=(p.parent/'beta_expanded_seed_sweep'/sp['source_raw_file']).read_bytes();assert sha(raw)==sp['source_raw_sha256']
 c=w['source_vs_saved_anchor'];assert sha(g)==c['saved_populated_raw_sha256'] and metrics(raw)==c['native_source_raw_stage_metrics'] and metrics(g)==c['actual_saved_native_anchor_metrics']
 diff=sum(x!=y for x,y in zip(raw,g));assert diff==c['differing_raw_block_ids']
 if 'native_sand_support' in c:
  ss=c['native_sand_support'];assert g[idx(ss['top_y'])]==12 and g[idx(ss['solid_substrate_y'])]==ss['solid_substrate_id']==24
 out.append({'anchor_different_raw_ids':diff,'before_ceiling_columns':metrics(raw)['solid_columns_at_y127'],'saved_ceiling_columns':metrics(g)['solid_columns_at_y127'],'before_max_y':metrics(raw)['max_solid_y'],'saved_max_y':metrics(g)['max_solid_y'],'world':w['world'],'exact_frozen_files':len(actual_files),'regions':w['region_files'],'decoded_chunks':len(found),'native_array_digests_checked':5*len(found),'terrain_populated':w['terrain_populated_chunk_count'],'stage_halo_exact':len(halo),'player_metadata_exact':True,'ground_local_raw_id':g[idx(ground_y)],'two_air_blocks_raw':True})
o={'native_receipt_sha256':sha(s.read_bytes()),'worlds':out,'material_definition_correction':'Initial independent nonair/nonfluid proxy overcounted one ID31 and three ID40 after population; actual cold native material flags classify these four as non-solid/non-fluid. Original raw stage lacked these IDs; ceiling results unchanged. Exact source logs matched.','scope':'Independent real stock-saved file decompression and exact NBT/source array/pose readback. Raw block checks do not prove runtime visuals, login, client movement or actual collision; separate native helper collision tested independently.'}
(p/'ROOT_BETA_S05_NATIVE_STAGE_SAVE_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
