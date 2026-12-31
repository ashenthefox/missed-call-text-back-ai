import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_STATION_EXTERIOR_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text());origp=p.parent/'wrong_world_native_station_save';old=json.loads((origp/'NATIVE_STATION_RECEIPT.json').read_text())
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
 level=parse(gzip.decompress((world/'level.dat').read_bytes()))['Data'];assert level['RandomSeed']==r['seed'] and 'Player'not in level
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
 assert set(found)==set(expected)==set(q for q in found) and len(found)==64
 return found
a=load(origp/'staged',old);b=load(p/'staged',r);assert set(a)==set(b)
def get(d,x,y,z):
 c=d[x//16,z//16];i=((x%16)*16+(z%16))*128+y
 return [c['Blocks'][i],(c['Data'][i//2]>>(4*(i%2)))&15]
old_positions=[]
for l in (origp/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,id,m=l.split(',');x,y,z,id,m=map(int,[x,y,z,id,m]);assert get(a,x,y,z)==get(b,x,y,z)==[id,m];old_positions.append([x,y,z])
assert len(old_positions)==5848
changed_chunks=[];changes=[]
fields=('Blocks','Data','SkyLight','BlockLight','HeightMap')
for k in sorted(a):
 aa,bb=a[k],b[k];assert aa['Entities']==bb['Entities'] and aa['TileEntities']==bb['TileEntities']
 f=[x for x in fields if aa[x]!=bb[x]]
 if not f:continue
 changed_chunks.append([k[0],k[1],f])
 for i in range(32768):
  v=[aa['Blocks'][i],(aa['Data'][i//2]>>(4*(i%2)))&15];w=[bb['Blocks'][i],(bb['Data'][i//2]>>(4*(i%2)))&15]
  if v!=w:changes.append([k[0]*16+i//2048,i%128,k[1]*16+(i//128)%16,*v,*w])
assert sorted(changed_chunks)==sorted(r['changed_chunk_array_fields']) and sorted(changes)==sorted(r['actual_difference_rows']) and len(changes)==149
assert len(r['native_neighbor_metadata_side_effect_rows'])==4 and all(x in changes for x in r['native_neighbor_metadata_side_effect_rows'])
assert len(r['native_body_support_cells'])==49 and len(r['native_rail_collision_cells'])==32
cells={tuple(x[:3])for x in r['native_body_support_cells']};seen={next(iter(cells))}
while True:
 q=seen|{c for c in cells if any(abs(c[0]-x)+abs(c[2]-z)==1 and abs(c[1]-y)<=1 for x,y,z in seen)}
 if q==seen:break
 seen=q
assert len(seen)==len(cells)==49
pulse=r['stock_original_pulse_calibration_rows'];assert len(pulse)==36
for x in (8,20):assert [t for a,t,id in pulse if a==x and id==94]==list(range(8,16))
assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
o={'source_receipt_sha256':sha(s.read_bytes()),'original_authored_cells_preserved':5848,'new_frozen_files':len(r['world_file_hashes']),'persisted_chunks':64,'native_arrays':320,'changed_chunk_array_fields':changed_chunks,'actual_block_meta_changes':149,'explicit_writes':145,'neighbor_metadata_side_effects':4,'native_inert_body_connected_cells':49,'rail_collision_cells':32,'exact_stock_pulse_calibration_rows':36,'native_entity_tile_lists_preserved':True,'unreferenced_sector_counts':free_sectors,'scope':'Independent actual native disk NBT before/after comparison and body-cell adjacency, conditional path only; no actual actor travel, functioning door or client.'}
(p/'ROOT_STATION_EXTERIOR_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
