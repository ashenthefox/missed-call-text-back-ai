from pathlib import Path
import hashlib,struct,io,gzip,zlib,json,math,collections
p=Path(__file__).resolve().parent;s=p/'NATIVE_STATION_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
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
assert set(found)==set(expected) and len(found)==64
ent=collections.Counter(x['id']for a in found.values()for x in a.get('Entities',[]));assert dict(ent)==r['native_generated_nonplayer_entity_counts']
positions={}
for l in (p/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,b,m=l.split(',');x,y,z,b,m=map(int,[x,y,z,b,m]);key=(x,y,z);assert key not in positions
 a=found[x//16,z//16];idx=((x%16)*16+(z%16))*128+y
 assert (a['Blocks'][idx],(a['Data'][idx//2]>>(4*(idx%2)))&15)==(b,m),(key,b,m)
 positions[key]=(b,m)
assert len(positions)==5848
out={'source_receipt_sha256':sha(s.read_bytes()),'actual_native_frozen_files':len(r['world_file_hashes']),'actual_disk_chunks':len(found),'array_hash_checks':len(found)*5,'authored_placement_metadata_exact':len(positions),'terrain_populated_count':sum(x['TerrainPopulated']for x in found.values()),'native_generated_entities_only':dict(ent),'actual_player_tag_absent':True,'scope':'Independent actual stock-saved NBT/raw array and authored block-state validation. Separate stock circuit callback logs and native body/support tests exist, static saved world not a fictional replay or actual loaded client.'}
lines=(p/'read.log').read_text().splitlines()
quiet=[tuple(map(int,l.split(',')[1:]))for l in lines if l.startswith('NEVER_INPUT,')];assert quiet==[(i,)for i in range(18)]
pulse={}
for l in lines:
 if l.startswith('PULSE,'):
  f=l.split(',');ident,t,active,other=map(int,f[1:5]);pulse.setdefault(ident,[]).append((t,active,other,f[5]))
assert set(pulse)=={8,20}
for ident,rows in pulse.items():
 assert len(rows)==18 and all(r[2]==93 for r in rows)
 start=rows[0][0];assert [t-start for t,active,other,lever in rows if active==94]==list(range(8,16))
 assert [t-start for t,active,other,lever in rows if lever=='true']==[0]
out['native_stock_never_input_ticks']=len(quiet);out['native_stock_calibration_pulse_offsets']={str(ident):list(range(8,16))for ident in pulse};out['actual_source_read_log_sha256']=sha((p/'read.log').read_bytes())
(p/'ROOT_WRONG_WORLD_STATION_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
