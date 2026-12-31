import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_VOID_LANDING_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text());origp=p.parent/'eleventh_native_void_station_save';old=json.loads((origp/'NATIVE_VOID_STATION_RECEIPT.json').read_text())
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
 assert set(found)==set(expected)==set(q for q in found) and len(found)==74
 return found
a=load(origp/'staged',old);b=load(p/'staged',r);assert set(a)==set(b)
def idx(d,x,y,z):
 return d[x//16,z//16],((x%16)*16+(z%16))*128+y
def get(d,x,y,z):
 c,i=idx(d,x,y,z);return [c['Blocks'][i],(c['Data'][i//2]>>(4*(i%2)))&15]
def raw(d,x,y,z,k):
 c,i=idx(d,x,y,z);return (c[k][i//2]>>(4*(i%2)))&15
oldcount=0;oldpos=set()
for l in (origp/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,id,m=l.split(',');x,y,z,id,m=map(int,[x,y,z,id,m]);assert get(a,x,y,z)==get(b,x,y,z)==[id,m];oldpos.add((x,y,z));oldcount+=1
assert oldcount==len(oldpos)==2580
fields=('Blocks','Data','SkyLight','BlockLight','HeightMap');diff=[];chunks=[]
for k in sorted(a):
 aa,bb=a[k],b[k];assert aa['Entities']==bb['Entities'] and aa['TileEntities']==bb['TileEntities']
 f=[x for x in fields if aa[x]!=bb[x]]
 if not f:continue
 chunks.append([*k,f])
 for i in range(32768):
  pre=[aa['Blocks'][i],(aa['Data'][i//2]>>(4*(i%2)))&15];post=[bb['Blocks'][i],(bb['Data'][i//2]>>(4*(i%2)))&15]
  if pre!=post:diff.append([k[0]*16+i//2048,i%128,k[1]*16+(i//128)%16,*pre,*post])
assert sorted(diff)==sorted(r['actual_difference_rows']) and chunks==r['changed_chunk_array_fields'] and len(diff)==3768
route={};access=set()
for x,y,z,tag,light in r['native_route_body_support_checks']:
 assert get(b,x,y,z)==get(b,x,y+1,z)==[0,0] and get(b,x,y-1,z)[0] in (2,4)
 assert light==max(raw(b,x,y,z,'SkyLight'),raw(b,x,y,z,'BlockLight'))
 if tag=='INDEPENDENT_ROUTE':route[x,z]=(y,light)
 else:assert tag=='NATURAL_ACCESS' and get(a,x,y-1,z)==get(b,x,y-1,z)==[2,0];access.add((x,y,z))
assert len(route)==379 and len(access)==3 and min(v[1]for v in route.values())==10
walls=set();roofs=set();lights=0
for (x,z),(y,light) in route.items():
 assert get(b,x,y-1,z)==[4,0] and all(get(b,x,Y,z)==[0,0]for Y in range(y,y+4))
 roof=get(b,x,y+4,z);assert roof in ([4,0],[89,0]);roofs.add((x,y+4,z));lights+=roof==[89,0]
 for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
  xx,zz=x+dx,z+dz
  if (xx,zz)in route or zz==-44:continue
  for Y in range(y-1,y+5):assert get(b,xx,Y,zz)==[4,0];walls.add((xx,Y,zz))
assert len(roofs)==379 and len(walls)==1525 and lights==127 and sum(Y==1 for Y,L in route.values())==121
oldbody={tuple(map(int,l.split(',')[1:4]))for l in (origp/'read.log').read_text().splitlines()if l.startswith('BODY,')}
points={(x,y,z)for (x,z),(y,l)in route.items()}|access
assert len(oldbody)==230 and len(points)==382 and not oldbody&points
todo=[(50,87,-44)];seen=set(todo)
while todo:
 x,y,z=todo.pop()
 for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
  for dy in (-1,0,1):
   k=x+dx,y+dy,z+dz
   if k in points and k not in seen:seen.add(k);todo.append(k)
assert seen==points and (57,1,13)in seen
# Entire old lower room shell and glass kept; no inference of actual route from spawn.
for x,y,z in oldbody:assert get(a,x,y,z)==get(b,x,y,z)==[0,0] and get(a,x,y+1,z)==get(b,x,y+1,z)==[0,0] and get(a,x,y-1,z)==get(b,x,y-1,z)
for x,y,z in old['native_glass_barrier_collision_cells']:assert get(a,x,y,z)==get(b,x,y,z)==[20,0]
for row in old['native_boundary_query_rows']:
 x,y=row['x'],row['y'];c=min(127,max(0,y))
 for k,key in [('SkyLight','raw_sky'),('BlockLight','raw_block')]:assert raw(a,x,c,8,k)==raw(b,x,c,8,k)==row[key]
oldq=[l for l in (origp/'read.log').read_text().splitlines()if l.startswith('VOID_')]
newq=[l for l in (p/'read.log').read_text().splitlines()if l.startswith('VOID_')]
assert oldq==newq and len(newq)==58 and (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
o={'source_receipt_sha256':sha(s.read_bytes()),'original_authored_cells':oldcount,'actual_raw_block_meta_change_count':len(diff),'actual_native_array_hashes':370,'persisted_chunks':74,'changed_chunk_array_fields':chunks,'raw_combined_route_minimum':10,'natural_entry_cells':len(access),'independent_cardinal_geometry_cells':len(seen),'roof_cells':len(roofs),'wall_cells':len(walls),'glowstone_roofs':lights,'original_body_cells':len(oldbody),'original_query_rows_exact':len(newq),'original_entities_tiles_unchanged':True,'scope':'Independent raw saved geometry and exact original query comparison; pointwise light, not client visibility/mob guarantee. No actual descent, spawn-to-entrance route, direct access to original sealed room or Void matter.'}
(p/'ROOT_ELEVENTH_LANDING_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
