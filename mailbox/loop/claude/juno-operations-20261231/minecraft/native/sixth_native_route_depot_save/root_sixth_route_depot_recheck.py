from pathlib import Path
import hashlib,struct,io,gzip,zlib,json,math,collections
p=Path(__file__).resolve().parent;s=p/'NATIVE_ROUTE_DEPOT_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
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
assert set(found)==set(expected) and len(found)==71
ent=collections.Counter(x['id']for a in found.values()for x in a.get('Entities',[]));assert dict(ent)==r['native_generated_nonplayer_entity_counts']
positions={}
for l in (p/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,b,m=l.split(',');x,y,z,b,m=map(int,[x,y,z,b,m]);key=(x,y,z);assert key not in positions
 a=found[x//16,z//16];idx=((x%16)*16+(z%16))*128+y
 assert (a['Blocks'][idx],(a['Data'][idx//2]>>(4*(idx%2)))&15)==(b,m),(key,b,m)
 positions[key]=(b,m)
assert len(positions)==5528
out={'source_receipt_sha256':sha(s.read_bytes()),'actual_native_frozen_files':len(r['world_file_hashes']),'actual_disk_chunks':len(found),'array_hash_checks':len(found)*5,'authored_placement_metadata_exact':len(positions),'terrain_populated_count':sum(x['TerrainPopulated']for x in found.values()),'native_generated_entities_only':dict(ent),'actual_player_tag_absent':True,'scope':'Independent actual stock-saved NBT/raw array and authored block-state validation. Separate stock circuit callback logs and native body/support tests exist, static saved world not a fictional replay or actual loaded client.'}
lines=(p/'read.log').read_text().splitlines();assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
quiet=[int(l.split(',')[1])for l in lines if l.startswith('WAIT_STATIC,')];assert quiet==list(range(21))
controls=[]
for l in lines:
 if l.startswith('LEVER,'):
  _,node,direction,t,pressed,block,meta,*markers=l.split(',')
  assert int(block)==69 and int(meta)==(13 if pressed=='1'else 5) and list(map(int,markers))==[5,7,7,7]
  controls.append([node,direction,int(t),int(pressed)])
assert controls==r['stock_control_callbacks'] and len(controls)==16
body={tuple(q)for q in r['native_body_support_checks']};assert len(body)==59 and len(r['native_body_support_checks'])==67
seen={next(iter(body))}
while True:
 n=seen|{q for q in body if any(abs(q[0]-x)+abs(q[2]-z)==1 and q[1]==y for x,y,z in seen)}
 if n==seen:break
 seen=n
assert seen==body
tiles=[q for a in found.values()for q in a.get('TileEntities',[])]
for x,y,z in r['authored_empty_chest_positions']:
 q=next(q for q in tiles if (q['x'],q['y'],q['z'])==(x,y,z));assert q['id']=='Chest' and q['Items']==[]
out['native_stock_wait_ticks']=len(quiet);out['native_stock_independent_lever_callbacks']=len(controls);out['native_marker_baseline_immutable']=True;out['native_body_checks']=67;out['native_unique_cardinal_connected_cells']=len(body);out['authored_empty_chests_exact']=len(r['authored_empty_chest_positions']);out['actual_source_read_log_sha256']=sha((p/'read.log').read_bytes())
out['scope']='Independent native McRegion/NBT and exact authored positions, true native isolated stock lever logs, cardinal adjacency of separately checked body cells; no actual traveled path or client, no fictional route controller installed.'
(p/'ROOT_SIXTH_ROUTE_DEPOT_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
