from pathlib import Path
import hashlib,struct,io,gzip,zlib,json,math,collections
p=Path(__file__).resolve().parent;s=p/'NATIVE_VOID_STATION_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text());base=p/'staged';world=base/r['world']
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

expected={(q['cx'],q['cz']):q for q in r['chunks']};found={}
for rel,h in r['world_file_hashes'].items():assert sha((base/rel).read_bytes())==h
assert {str(f.relative_to(base))for f in world.rglob('*')if f.is_file()}==set(r['world_file_hashes'])
level=parse(gzip.decompress((world/'level.dat').read_bytes()))['Data']
assert level['RandomSeed']==r['seed'] and level['version']==r['version'] and level['Time']==r['world_time'] and 'Player' not in level
assert [level[k]for k in ('SpawnX','SpawnY','SpawnZ')]==r['spawn']
for reg in (world/'region').glob('*.mcr'):
 _,rx,rz,_=reg.name.split('.');rx,rz=map(int,(rx,rz));data=reg.read_bytes();used={0,1};assert len(data)%4096==0
 for i in range(1024):
  idx=int.from_bytes(data[4*i:4*i+4],'big')
  if not idx:continue
  start,count=idx>>8,idx&255;assert start>=2 and count>0 and start+count<=len(data)//4096 and not used&set(range(start,start+count));used.update(range(start,start+count))
  loc=(rx*32+i%32,rz*32+i//32);assert loc in expected and loc not in found
  head=start*4096;n=int.from_bytes(data[head:head+4],'big');typ=data[head+4];assert 0<n<=count*4096-4 and typ in (1,2)
  payload=(gzip.decompress if typ==1 else zlib.decompress)(data[head+5:head+4+n]);q=expected[loc];assert sha(payload)==q['nbt_payload_sha256']
  tag=parse(payload)['Level'];assert (tag['xPos'],tag['zPos'])==loc and bool(tag['TerrainPopulated'])==q['terrain_populated']
  for k,v in q['array_sha256'].items():assert sha(tag[k])==v
  assert len(tag.get('Entities',[]))==q['entities'] and len(tag.get('TileEntities',[]))==q['tile_entities']
  found[loc]=tag
 assert used==set(range(len(data)//4096))
assert set(found)==set(expected) and len(found)==74
ent=collections.Counter(x['id']for a in found.values()for x in a.get('Entities',[]));assert dict(ent)==r['native_generated_nonplayer_entity_counts']
positions={}
for l in (p/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,b,m=l.split(',');x,y,z,b,m=map(int,[x,y,z,b,m]);key=(x,y,z);assert key not in positions
 a=found[x//16,z//16];idx=((x%16)*16+(z%16))*128+y
 assert (a['Blocks'][idx],(a['Data'][idx//2]>>(4*(idx%2)))&15)==(b,m),(key,b,m)
 positions[key]=(b,m)
assert len(positions)==2580
out={'source_receipt_sha256':sha(s.read_bytes()),'actual_native_frozen_files':len(r['world_file_hashes']),'actual_disk_chunks':len(found),'array_hash_checks':len(found)*5,'authored_placement_metadata_exact':len(positions),'terrain_populated_count':sum(x['TerrainPopulated']for x in found.values()),'native_generated_entities_only':dict(ent),'actual_player_tag_absent':True,'scope':'Independent actual stock-saved NBT/raw array and authored block-state validation. Separate stock circuit callback logs and native body/support tests exist, static saved world not a fictional replay or actual loaded client.'}
assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
def pos(x,y,z):
 return found[x//16,z//16],((x%16)*16+(z%16))*128+y
def state(x,y,z):
 a,i=pos(x,y,z);return [a['Blocks'][i],(a['Data'][i//2]>>(4*(i%2)))&15]
def raw(x,y,z,kind):
 a,i=pos(x,y,z);return (a[kind][i//2]>>(4*(i%2)))&15
for row in r['native_boundary_query_rows']:
 x,y=row['x'],row['y'];c=min(127,max(0,y));assert raw(x,c,8,'BlockLight')==row['raw_block'] and raw(x,c,8,'SkyLight')==row['raw_sky']
 if 0<=y<128:assert state(x,y,8)[0]==row['id']
 else:assert row['id']==0 and (y>=0 or row['combined']==0)
assert len(r['native_boundary_query_rows'])==38
assert len(r['native_glass_barrier_collision_cells'])==12 and all(state(x,y,z)==[20,0]for x,y,z in r['native_glass_barrier_collision_cells'])
for x in range(3,46):
 for z in range(9,15):
  assert state(x,0,z)[0]in(1,20) and state(x,4,z)==[1,0]
  for y in range(1,4):
   if x in(3,45)or z in(9,14):assert state(x,y,z)==[20 if z==9 and x in(8,24,40)else 1,0]
   else:assert state(x,y,z)==[0,0]
lines=(p/'read.log').read_text().splitlines();assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
body=[tuple(map(int,l.split(',')[1:4]))for l in lines if l.startswith('BODY,')]
assert len(body)==230 and sum(y==1 for x,y,z in body)==164 and sum(y==76 for x,y,z in body)==66
for x,y,z in body:assert state(x,y,z)==state(x,y+1,z)==[0,0] and state(x,y-1,z)[0]!=0
rays=r['native_ray_rows'];assert len(rays)==17
for tag,x,_1,_2,hit,hx,hy,hz,face,point,block in rays:
 x=int(x);expected=(tag in ('down_cross_bottom','up_cross_bottom') and x in (8,24))or(tag=='down_cross_top'and x==24)or tag=='cross_top_stone'
 assert (hit=='HIT')==expected
 if expected:assert state(int(hx),int(hy),int(hz))[0]==int(block)
assert len(r['native_outside_write_guard_rows'])==3 and all(x[1:3]==['false','false']for x in r['native_outside_write_guard_rows'])
out.update(actual_boundary_rows_checked=38,actual_raw_channel_clamp_exact=True,actual_native_ray_rows_checked=17,rejected_outside_write_guard_pairs=3,lower_glass_barriers=12,lower_safe_native_inert_body_cells=164,surface_safe_native_inert_body_cells=66,actual_source_read_log_sha256=sha((p/'read.log').read_bytes()))
out['scope']='Independent actual stock native saved station NBT/raw channel clamp, barrier geometry and native log readback. Lower sealed and surface separate; no actual access/descent, Void photons/matter, damage, client or player.'
(p/'ROOT_ELEVENTH_VOID_STATION_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
