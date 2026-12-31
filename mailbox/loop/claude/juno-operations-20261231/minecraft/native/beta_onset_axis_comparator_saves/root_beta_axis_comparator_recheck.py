import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_BETA_AXIS_STAGE_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text())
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


free_sectors={}
def load(base,r):
 world=base/r['world'];expected={(q['cx'],q['cz']):q for q in r['chunks']};found={}
 for rel,h in r['world_file_hashes'].items():assert sha((base/rel).read_bytes())==h
 assert {str(f.relative_to(base))for f in world.rglob('*')if f.is_file()}==set(r['world_file_hashes'])
 level=parse(gzip.decompress((world/'level.dat').read_bytes()))['Data'];assert level['RandomSeed']==r['seed'] and level['Player']['Pos']==r['native_inert_player_metadata_pose'] and level['Player']['Rotation']==r['native_rotation'] and [level['SpawnX'],level['SpawnY'],level['SpawnZ']]==r['spawn']
 for reg in (world/'region').glob('*.mcr'):
  _,rx,rz,_=reg.name.split('.');rx,rz=map(int,(rx,rz));b=reg.read_bytes();used={0,1}
  for i in range(1024):
   idx=int.from_bytes(b[i*4:i*4+4],'big')
   if not idx:continue
   a,c=idx>>8,idx&255;assert a>=2 and c>0 and a+c<=len(b)//4096 and not used&set(range(a,a+c));used.update(range(a,a+c))
   loc=(rx*32+i%32,rz*32+i//32);assert loc in expected and loc not in found
   off=a*4096;n=int.from_bytes(b[off:off+4],'big');typ=b[off+4];assert 0<n<=c*4096-4 and typ in(1,2)
   payload=(gzip.decompress if typ==1 else zlib.decompress)(b[off+5:off+4+n]);q=expected[loc];assert sha(payload)==q['nbt_payload_sha256']
   data=parse(payload)['Level'];assert (data['xPos'],data['zPos'])==loc
   for k,v in q['array_sha256'].items():assert sha(data[k])==v
   found[loc]=data
  assert used<=set(range(len(b)//4096));free_sectors[str(reg.relative_to(base))]=len(set(range(len(b)//4096))-used)
 assert set(found)==set(expected)==set(q for q in found) and len(found)==r['persisted_chunk_count']
 return found
source=p.parent/'beta_expanded_seed_sweep/NATIVE_BETA_EXPANDED_GRID_RECEIPT.json';src=json.loads(source.read_text())
old_top=p.parent/'beta_expanded_seed_sweep/ROOT_BETA_ONSET_TOPOLOGY_RECHECK.json'
assert sha(old_top.read_bytes())==r['source_topology_receipt_sha256']
material={}
for l in (p/'native_materials.log').read_text().splitlines():
 if l.startswith('MATERIAL,'):
  _,id,cls,sol,fluid=l.split(',');material[int(id)]=(sol=='true',fluid=='true')
assert material;solid={k for k,v in material.items()if v[0]}
def get(d,x,y,z):
 c=d[x//16,z//16];i=((x%16)*16+(z%16))*128+y
 return c['Blocks'][i]
def summarize(points):
 unseen=set(points);comp=[]
 while unseen:
  todo=[unseen.pop()];n=0
  while todo:
   x,z=todo.pop();n+=1
   for q in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
    if q in unseen:unseen.remove(q);todo.append(q)
  comp.append(n)
 rows=collections.Counter(x for x,z in points);indices=sorted(rows);interior=sum(rows[k]==0 for k in range(indices[0],indices[-1]+1))
 return {'solid_cells':len(points),'component_count':len(comp),'component_sizes_desc':sorted(comp,reverse=True),'interior_nonsolid_full_width_rows':interior}
summary=[]
for w in r['worlds']:
 d=load(p/'staged',w);assert sum(bool(c['TerrainPopulated'])for c in d.values())==w['terrain_populated_count']
 assert not any(c['Entities']for c in d.values())
 assert dict(collections.Counter(t['id']for c in d.values()for t in c['TileEntities']))==w['native_tile_counts']
 x,_,z=w['spawn'];assert get(d,x,63,z)==2 and get(d,x,64,z)==get(d,x,65,z)==0
 axis=w['axis'];rows=[q for q in src['rows']if q['seed']==r['seed']and q['axis']==axis and q['phase']=='ONSET_WINDOW'];rows.sort(key=lambda q:q['cx']if axis=='POS_X' else q['cz'])
 assert len(rows)==11
 rr=[]
 for y in (120,127):
  raw=set();pop=set()
  for j,q in enumerate(rows):
   k=q['cx'],q['cz'];c=d[k];assert c['TerrainPopulated']
   b=(source.parent/q['raw_file']).read_bytes();assert sha(b)==q['raw_sha256'] and len(b)==32768
   data=c['Blocks']
   for long in range(16):
    for trans in range(16):
     cx,cz=(long,trans) if axis=='POS_X' else (trans,long);i=(cx*16+cz)*128+y;key=j*16+long,trans
     if b[i]in solid:raw.add(key)
     if data[i]in solid:pop.add(key)
  ar=summarize(raw);ap=summarize(pop);t=w['finite_strip_topology'][str(y)]
  for k,v in ar.items():assert t['raw'][k]==v,(axis,y,k,v,t['raw'][k])
  for k,v in ap.items():assert t['actual_populated'][k]==v,(axis,y,k,v,t['actual_populated'][k])
  rr.append({'y':y,'raw':ar,'populated':ap,'added_solid_cells':len(pop-raw),'removed_solid_cells':len(raw-pop)})
 summary.append({'axis':axis,'native_biome':w['native_biome_name'],'persisted_chunks':len(d),'populated_chunks':w['terrain_populated_count'],'raw_array_hashes':len(d)*5,'pose':w['native_inert_player_metadata_pose'],'rotation':w['native_rotation'],'topology':rr})
assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
o={'source_receipt_sha256':sha(s.read_bytes()),'raw_source_receipt_sha256':sha(source.read_bytes()),'exact_raw_chunks':22,'actual_two_saved_comparators':summary,'total_chunks':230,'total_native_array_hashes':1150,'scope':'Independent actual saved Beta NBT and raw/populated bounded strip comparison with inert Player metadata only, distinct native biomes, no actual player/login/render/distance/travel.'}
(p/'ROOT_BETA_AXIS_COMPARATOR_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(o,indent=2))
