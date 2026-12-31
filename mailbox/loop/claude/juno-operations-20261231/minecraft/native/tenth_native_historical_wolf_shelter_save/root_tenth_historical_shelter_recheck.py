import hashlib,struct,io,gzip,zlib,json,math,collections
from pathlib import Path
p=Path(__file__).resolve().parent;s=p/'NATIVE_HISTORICAL_WOLF_SHELTER_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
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
 assert set(found)==set(expected)==set(q for q in found) and len(found)==84
 return found
a=load(p/'staged',r)
def get(d,x,y,z):
 c=d[x//16,z//16];i=((x%16)*16+(z%16))*128+y
 return [c['Blocks'][i],(c['Data'][i//2]>>(4*(i%2)))&15]
oldcount=0;pos=set()
for l in (p/'receipts/native_rows.txt').read_text().splitlines():
 if not l.startswith('BLOCK,'):continue
 _,x,y,z,id,m=l.split(',');x,y,z,id,m=map(int,[x,y,z,id,m]);assert get(a,x,y,z)==[id,m];pos.add((x,y,z));oldcount+=1
assert oldcount==len(pos)==5353
wolves=[];entities=collections.Counter();tiles=collections.Counter()
for k,c in a.items():
 for e in c['Entities']:
  entities[e['id']]+=1
  if e['id']=='Wolf':assert (int(e['Pos'][0])//16,int(e['Pos'][2])//16)==k;wolves.append(e)
 for t in c['TileEntities']:tiles[t['id']]+=1
wolves.sort(key=lambda e:e['Pos'][0]);assert wolves==r['exact_native_wolf_nbt'] and len(wolves)==3
assert dict(entities)==r['native_generated_nonplayer_entity_counts'] and dict(tiles)==r['native_tile_counts']
assert [e['Owner']for e in wolves]==['FixtureOwnerAlpha','FixtureOwnerBeta','FixtureOwnerAlpha']
for i,e in enumerate(wolves):
 assert e['Pos']==[8.5+16*i,76.,8.5] and e['Motion']==[0.,0.,0.] and e['Health']==20 and e['Angry']==0 and e['Sitting']==1
 assert not set(e)&{'CustomName','CollarColor','UUID','OwnerUUID','Tame'}
 x,y,z=map(int,e['Pos']);assert get(a,x,y,z)==get(a,x,y+1,z)==[0,0] and get(a,x,y-1,z)==[2,0]
for row in r['native_body_support_cells']:
 x,y,z=row[:3];assert get(a,x,y,z)==get(a,x,y+1,z)==[0,0] and get(a,x,y-1,z)[0]!=0
assert len(r['native_body_support_cells'])==201
for row in r['native_fence_collision_cells']:
 x,y,z=row[:3];assert get(a,x,y,z)[0]==85
assert len(r['native_fence_collision_cells'])==96
prior=p.parent/'tenth_stock_dog_research/beta_seed42.log';raw=(p/'read.log').read_bytes();assert sha(prior.read_bytes())==r['prior_exact_stock_wolf_log_sha256'] and raw==(p/'read_cold.log').read_bytes()
rows=[l.split(',') for l in prior.read_text().splitlines()if l.startswith('BETA_WOLF_ROW,')and ',after_native_restore,'in l][:3]
assert [x[5]for x in rows]==[e['Owner']for e in wolves] and all(x[6:]==['true','true','/mob/wolf_tame.png']for x in rows)
o={'source_receipt_sha256':sha(s.read_bytes()),'native_saved_chunks':84,'native_array_hashes':420,'authored_states_exact':oldcount,'actual_distinct_saved_wolf_nbt':len(wolves),'owner_labels':[e['Owner']for e in wolves],'native_health':[e['Health']for e in wolves],'native_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'native_body_checks':201,'fence_collision_points':96,'prior_historical_owner_texture_log_consistent':True,'no_player_tag':True,'scope':'Actual saved historical Beta synthetic Wolf object NBT and authored physical set; no modern collar/name/real owner, motion, actor or actual client. Texture path source not pixels.'}
(p/'ROOT_TENTH_HISTORICAL_SHELTER_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
