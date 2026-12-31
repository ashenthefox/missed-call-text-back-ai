import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_ROUTE_DESTINATION_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text());origp=p.parent/'sixth_native_route_depot_save';old=json.loads((origp/'NATIVE_ROUTE_DEPOT_RECEIPT.json').read_text())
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
 assert set(found)==set(expected)==set(q for q in found) and len(found)==71
 return found
a=load(origp/'staged',old);b=load(p/'staged',r);assert set(a)==set(b)
def get(d,x,y,z):
 c=d[x//16,z//16];i=((x%16)*16+(z%16))*128+y
 return [c['Blocks'][i],(c['Data'][i//2]>>(4*(i%2)))&15]
oldcount=0;changed=[];tiles=[];last=collections.Counter()
for l in (origp/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,id,m=l.split(',');x,y,z,id,m=map(int,[x,y,z,id,m]);assert get(a,x,y,z)==[id,m]
 n=get(b,x,y,z);oldcount+=1
 if n!=[id,m]:changed.append([x,y,z,id,m,*n])
assert oldcount==5528 and sorted(changed)==sorted(r['original_5528_authored_state_changes_only_two_final_marker_metadata'])
fields=('Blocks','Data','SkyLight','BlockLight','HeightMap');diff=[];chunks=[]
for k in sorted(a):
 aa,bb=a[k],b[k];assert aa['Entities']==bb['Entities'];last[bb['LastUpdate']]+=1
 ac={(t['x'],t['y'],t['z']):t for t in aa['TileEntities']};bc={(t['x'],t['y'],t['z']):t for t in bb['TileEntities']};assert ac.keys()==bc.keys()
 for key in ac:
  if ac[key]!=bc[key]:tiles.append((key,ac[key],bc[key]))
 f=[x for x in fields if aa[x]!=bb[x]]
 if not f:continue
 chunks.append([*k,f])
 for i in range(32768):
  v=[aa['Blocks'][i],(aa['Data'][i//2]>>(4*(i%2)))&15];w=[bb['Blocks'][i],(bb['Data'][i//2]>>(4*(i%2)))&15]
  if v!=w:diff.append([k[0]*16+i//2048,i%128,k[1]*16+(i//128)%16,*v,*w])
assert sorted(diff)==sorted(changed) and chunks==r['changed_chunk_array_fields']
assert len(tiles)==1;key,pre,post=tiles[0];assert list(key)==r['native_stock_shipment_chest_position'] and pre['Items']==[] and post['Items']==r['native_stock_shipment_item_nbt']
assert {k:v for k,v in pre.items() if k!='Items'}=={k:v for k,v in post.items() if k!='Items'}
assert b[1,0]['LastUpdate'] in (6000,6024) and last=={6000:60,6024:11}
prior=(p.parent/'sixth_authored_route_fixture/seed42.log').read_text().splitlines()
rows=[l.split(',') for l in prior if l.startswith('ROUTE_ROW,42,left_action,')];reason={int(t[3]):t[4] for l in prior if l.startswith('ROUTE_REASON,42,left_action,') for t in [l.split(',')]}
expected=[['ROUTE',t[7],t[5],str(int(t[6])+5000),*t[8:18],reason[int(t[4])]] for t in rows]
actual=[l.split(',') for l in (p/'build.log').read_text().splitlines() if l.startswith('ROUTE,')]
assert expected==actual==r['native_source_linked_authored_route_rows'] and len(actual)==30
assert r['native_body_support_cells']==old['native_body_support_checks']
assert r['native_stock_static_wait_ticks']==list(range(21)) and len(r['native_direct_stock_callbacks_final_calibration'])==16
assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
o={'source_receipt_sha256':sha(s.read_bytes()),'base_authored_cells':oldcount,'unchanged_authored_cells':oldcount-len(diff),'native_array_hashes':355,'persisted_chunks':71,'changed_native_block_metadata_rows':diff,'changed_chunk_array_fields':chunks,'changed_tile_position':list(key),'actual_saved_chest_items':post['Items'],'native_entity_lists_preserved':True,'native_source_trace_rows_exact':len(actual),'native_original_geometry_checks':len(r['native_body_support_cells']),'additional_stock_callbacks':16,'stock_wait_ticks':21,'last_update_counts':dict(last),'scope':'Actual stock disposable saved NBT and separate explicit authored controls; no actual actor travel, property, delivery, client or film.'}
(p/'ROOT_SIXTH_ROUTE_DESTINATION_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
