from pathlib import Path
import hashlib,struct,io,gzip,zlib,json,math,collections
p=Path(__file__).resolve().parent;s=p/'NATIVE_ORIENTATION_STATION_RECEIPT.json';sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(s.read_text());base=p/'staged';assert r['no_player_tag'] is True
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

worlds=[];all_found=[];all_placements=[]
for w in r['worlds']:
 world=base/w['world'];expected={(q['cx'],q['cz']):q for q in w['chunks']};found={}
 for rel,h in w['world_file_hashes'].items():assert sha((base/rel).read_bytes())==h
 assert {str(f.relative_to(base))for f in world.rglob('*')if f.is_file()}==set(w['world_file_hashes'])
 level=parse(gzip.decompress((world/'level.dat').read_bytes()))['Data'];assert level['RandomSeed']==r['seed'] and level['version']==r['version'] and level['Time']==r['world_time'] and 'Player' not in level
 assert [level[k]for k in ('SpawnX','SpawnY','SpawnZ')]==r['spawn']
 for reg in (world/'region').glob('*.mcr'):
  _,rx,rz,_=reg.name.split('.');rx,rz=map(int,(rx,rz));data=reg.read_bytes();used={0,1};assert len(data)%4096==0
  for i in range(1024):
   index=int.from_bytes(data[4*i:4*i+4],'big')
   if not index:continue
   start,count=index>>8,index&255;assert start>=2 and count>0 and start+count<=len(data)//4096 and not used&set(range(start,start+count));used.update(range(start,start+count))
   loc=(rx*32+i%32,rz*32+i//32);assert loc in expected and loc not in found
   head=start*4096;n=int.from_bytes(data[head:head+4],'big');typ=data[head+4];assert 0<n<=count*4096-4 and typ in (1,2)
   payload=(gzip.decompress if typ==1 else zlib.decompress)(data[head+5:head+4+n]);q=expected[loc];assert sha(payload)==q['nbt_payload_sha256']
   tag=parse(payload)['Level'];assert (tag['xPos'],tag['zPos'])==loc and bool(tag['TerrainPopulated'])==q['terrain_populated']
   for k,v in q['array_sha256'].items():assert sha(tag[k])==v
   found[loc]=tag
  assert used==set(range(len(data)//4096))
 assert set(found)==set(expected) and len(found)==w['persisted_chunk_count'];all_found.append(found)
 entities=[e for d in found.values()for e in d.get('Entities',[])]
 cows=[e for e in entities if e['id']=='Cow'];assert cows==w['exact_cow_native_nbt']
 natural=collections.Counter(e['id']for e in entities if e['id']!='Cow');assert dict(collections.Counter(e['id']for e in entities))==w['native_generated_nonplayer_entity_counts']
 assert sorted(e['Pos']for e in cows)==[[8.5,76.,8.5],[12.5,76.,8.5]]
 for e in cows:assert e['Health']==10 and e['Motion']==[0.,0.,0.] and e['HurtTime']==e['DeathTime']==e['AttackTime']==0
 positions={}
 for l in (p/'receipts'/f"{w['world']}.native_rows.txt").read_text().splitlines():
  if not l.startswith('BLOCK,'):continue
  _,x,y,z,b,m=l.split(',');x,y,z,b,m=map(int,[x,y,z,b,m]);key=(x,y,z);assert key not in positions
  a=found[x//16,z//16];idx=((x%16)*16+(z%16))*128+y
  assert (a['Blocks'][idx],(a['Data'][idx//2]>>(4*(idx%2)))&15)==(b,m);positions[key]=(b,m)
 assert len(positions)==2888;all_placements.append(positions)
 rows=w['native_direct_look_rows'];assert len(rows)==4 and [x['yaw_after']for x in rows]==[0,-30,-60,-90] and [x['invoke']for x in rows]==[False,True,True,True]
 assert all(x['pitch']==0 and x['native_autonomous_target_null']for x in rows)
 for q in rows:
  expect=(-math.sin(math.radians(q['yaw_after'])),0.,math.cos(math.radians(q['yaw_after'])))
  assert max(abs(a-b)for a,b in zip(q['vector'],expect))<0.001
  assert q['visible']==(not w['opaque_blocker'])
 eye=w['native_eye_ray'];assert eye[3]==str(not w['opaque_blocker']).lower() and eye[4]==('HIT'if w['opaque_blocker']else'NULL')
 if w['opaque_blocker']:assert eye[5]=='10:77:8:1'
 worlds.append({'world':w['world'],'files':len(w['world_file_hashes']),'chunks':len(found),'arrays':len(found)*5,'exact_positions':len(positions),'actual_cows':len(cows),'direct_look_rows':len(rows),'eye_clear':not w['opaque_blocker'],'generated_only_noncow_entities':dict(natural)})
clear,blocked=all_placements;assert set(clear)==set(blocked)
diff=[[x,y,z,clear[x,y,z][0],blocked[x,y,z][0]]for x,y,z in sorted(clear)if clear[x,y,z]!=blocked[x,y,z]]
assert diff==r['authored_state_difference_only_four_stone_cells']
aa,bb=all_found;ac=aa[0,0];bc=bb[0,0]
local=[]
for i,(c,b)in enumerate(zip(ac['Blocks'],bc['Blocks'])):
 if c!=b:local.append([i//2048,i%128,(i//128)%16,c,b])
assert local==r['local_chunk_0_0_entire_block_array_difference_only_four_stone_cells']
fields=('Blocks','Data','SkyLight','BlockLight','HeightMap');assert [f for f in fields if ac[f]!=bc[f]]==r['local_chunk_0_0_changed_array_fields']
keys=set(aa)&set(bb);other=[[k[0],k[1],[f for f in fields if aa[k][f]!=bb[k][f]]]for k in sorted(keys)if any(aa[k][f]!=bb[k][f]for f in fields)]
assert sorted(other)==sorted(r['shared_chunk_differences'])
assert sorted([list(x)for x in set(aa)-set(bb)])==sorted(r['only_clear_chunks']) and sorted([list(x)for x in set(bb)-set(aa)])==sorted(r['only_blocked_chunks'])
assert r['worlds'][0]['exact_cow_native_nbt']==r['worlds'][1]['exact_cow_native_nbt'] and (p/'read.log').read_bytes()==(p/'read_cold.log').read_bytes()
o={'source_receipt_sha256':sha(s.read_bytes()),'worlds':worlds,'authored_only_four_stone_cells':diff,'local_block_array_only_four_stone_cells':local,'local_changed_arrays':r['local_chunk_0_0_changed_array_fields'],'matched_exact_cow_nbt':True,'broader_shared_chunk_differences':len(other),'direct_look_yaw_sequence':[0,-30,-60,-90],'scope':'Independent actual stock saved NBT, local blocker and source direct helper output verification only. Other generated terrain differs; no AI/actual gaze, perception, real players, client or footage.'}
(p/'ROOT_THIRTEENTH_ORIENTATION_STATION_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
