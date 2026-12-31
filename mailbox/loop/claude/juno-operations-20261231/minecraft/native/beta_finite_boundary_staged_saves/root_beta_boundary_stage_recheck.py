import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_BETA_BOUNDARY_STAGE_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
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
for cx,h in r['raw_chunk_sha256'].items():
 f=p/'raw_replay'/f"-1_{cx}_0.bin";g=p/'raw_cold_replay'/f.name
 assert len(f.read_bytes())==32768 and sha(f.read_bytes())==sha(g.read_bytes())==h
assert len(r['raw_chunk_sha256'])==5
solid={int(l.split(',')[1]) for l in (p/'native_materials.log').read_text().splitlines() if l.startswith('MATERIAL,') and l.split(',')[3]=='true'}
def get(d,x,y,z):
 c=d[x//16,z//16];i=((x%16)*16+(z%16))*128+y
 return c['Blocks'][i]
summary=[]
for w in r['worlds']:
 d=load(p/'staged',w);assert sum(bool(c['TerrainPopulated'])for c in d.values())==36 and not any(c['Entities']or c['TileEntities']for c in d.values())
 x,y,z=w['spawn'];pos=w['native_inert_player_metadata_pose'];assert -32000000<=x<32000000 and abs(abs(pos[0])-32000000)==4.5
 assert get(d,x,y,z)==2 and get(d,x,y+1,z)==get(d,x,y+2,z)==0
 for c in w['candidate_search']:
  top=max(Y for Y in range(128)if get(d,c['x'],Y,c['z'])in solid)
  assert c['populated_top']==[top,get(d,c['x'],top,c['z'])]
  if c['status']=='HOLD_HEADROOM':assert top==127
  else:assert c['status']=='PASS_NATIVE_BODY_SUPPORT'and top==y
 inside=w['lookup_last_valid_x'];outside=w['lookup_first_excluded_x'];assert (inside,outside) in ((31999999,32000000),(-32000000,-32000001))
 rows=w['native_full_y_lookup_rows_y_direct_normal_outside_normal_outside_direct'];assert len(rows)==128
 for Y,row in enumerate(rows):assert row==[Y,get(d,inside,Y,z),get(d,inside,Y,z),0,get(d,outside,Y,z)]
 n1=sum(row[1]!=0 for row in rows);n2=sum(row[4]!=0 for row in rows);assert (n1,n2)==(w['native_inside_nonair'],w['native_outside_provider_nonair'])
 outrows=[[cx,cz,bool(c['TerrainPopulated'])]for (cx,cz),c in sorted(d.items())if cx*16>=32000000 or cx*16<-32000000]
 assert outrows==sorted(w['persisted_outside_normal_x_provider_chunks']) and len(outrows)==21
 log=[l.split(',')for l in (p/'read.log').read_text().splitlines()if l.startswith('LOOKUP,'+w['world']+',')];assert len(log)==128
 for f,row in zip(log,rows):
  vx,ox,Y,Z,direct,normal,outside_normal,outside_direct=map(int,f[2:]);assert (vx,ox,Z)==(inside,outside,z) and row==[Y,direct,normal,outside_normal,outside_direct]
 summary.append({'axis':w['axis'],'stage_pose':pos,'feet_y':w['native_feet_y'],'biome':w['native_biome_name'],'persisted_chunks':len(d),'array_hashes':len(d)*5,'outside_persisted_provider_chunks':len(outrows),'last_accepted_x':inside,'first_excluded_x':outside,'inside_nonair_rows':n1,'outside_provider_nonair_rows':n2,'outside_normal_zero_rows':128,'inert_metadata_only':True})
assert (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
assert [(x['persisted_chunks'],x['inside_nonair_rows'],x['outside_provider_nonair_rows'])for x in summary]==[(82,80,80),(54,101,100)]
o={'source_receipt_sha256':sha(s.read_bytes()),'raw_native_source_hashes':5,'independent_256_native_lookup_vectors':256,'total_chunks':136,'native_array_hashes':680,'worlds':summary,'scope':'Independent actual stock saved raw provider and native normal accessor log vectors at finite X coordinate bounds; inert safe-position metadata inside only, no real client, traversal, physics or visible world endpoint.'}
(p/'ROOT_BETA_BOUNDARY_STAGE_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
