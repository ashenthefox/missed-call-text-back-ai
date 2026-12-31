#!/usr/bin/env python3
import pathlib,io,struct,gzip,zlib,hashlib,json,re,sys,collections
P=pathlib.Path(__file__).resolve().parent
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
class NBT:
 def __init__(self,d):self.f=io.BytesIO(d)
 def get(self,n):
  b=self.f.read(n);assert len(b)==n;return b
 def num(self,t):return struct.unpack('>'+t,self.get(struct.calcsize('>'+t)))[0]
 def string(self):return self.get(self.num('H')).decode('utf8','strict')
 def payload(self,t):
  if t in [1,2,3,4,5,6]:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.get(self.num('i'))
  if t==8:return self.string()
  if t==9:
   elem=self.num('B');n=self.num('i');assert 0<=n<1000000;return [self.payload(elem) for _ in range(n)]
  if t==10:
   r={}
   while True:
    tag=self.num('B')
    if tag==0:return r
    k=self.string();assert k not in r;r[k]=self.payload(tag)
  if t in [11,12]:return [self.num('i' if t==11 else 'q') for _ in range(self.num('i'))]
  raise ValueError(t)
 def root(self):
  t=self.num('B');assert t==10;name=self.string();r=self.payload(t);assert self.f.read()==b'';return r
def region(path):
 r=path.read_bytes();assert len(r)>=8192 and len(r)%4096==0
 m=re.fullmatch(r'r\.(-?\d+)\.(-?\d+)\.mcr',path.name);assert m;rx,rz=map(int,m.groups());out={};sectors=set([0,1])
 for i in range(1024):
  e=int.from_bytes(r[4*i:4*i+4],'big')
  if e==0:continue
  start=e>>8;n=e&255;assert start>=2 and n>0 and (start+n)*4096<=len(r)
  used=set(range(start,start+n));assert not sectors&used;sectors|=used
  off=start*4096;ln=int.from_bytes(r[off:off+4],'big');assert 1<=ln<=n*4096-4;ct=r[off+4];comp=r[off+5:off+4+ln];assert ct in [1,2];data=gzip.decompress(comp) if ct==1 else zlib.decompress(comp)
  nbt=NBT(data).root()['Level'];cx=rx*32+i%32;cz=rz*32+i//32;assert nbt['xPos']==cx and nbt['zPos']==cz
  out[cx,cz]={'region':path.name,'sector_start':start,'sector_count':n,'compression':ct,'nbt_payload_sha256':sha_bytes(data),'nbt_payload_bytes':len(data),'timestamp':int.from_bytes(r[4096+4*i:4100+4*i],'big'),'level':nbt}
 return out
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);oldpath=pathlib.Path(sys.argv[3]);name='ASHEN_AUTHORED_ROUTE_DEPOT_DESTINATION';p=root/name
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6024 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(18,75,25) and 'Player' not in m
oldmeta=NBT(gzip.decompress((p/'level.dat_old').read_bytes())).root()['Data'];assert oldmeta['LevelName']=='ASHEN_AUTHORED_ROUTE_DEPOT' and oldmeta['Time']==6000 and 'Player' not in oldmeta
assert not list(p.glob('players/*'))
def loadall(p):
 c={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(c)&set(q);c.update(q)
 return c
old=loadall(oldpath);chunks=loadall(p);assert set(old)==set(chunks) and len(chunks)==71
refs={}
for line in (P/'receipts/native_rows.txt').read_text().splitlines():
 f=line.split(',');assert f[0]=='CHUNK';refs[int(f[1]),int(f[2])]=f[3:]
assert set(refs)==set(chunks)
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];actual={};changed=[];entities=collections.Counter();tiles=collections.Counter();tile_changes=[];last=collections.Counter()
for pos,c in sorted(chunks.items()):
 n=c['level'];o=old[pos]['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate'] in [6000,6024];last[n['LastUpdate']]+=1
 assert n['Entities']==o['Entities'] and n['TerrainPopulated']==o['TerrainPopulated']
 for e in n['Entities']:entities[e['id']]+=1
 for e in n['TileEntities']:tiles[e['id']]+=1
 if n['TileEntities']!=o['TileEntities']:tile_changes.append([pos,o['TileEntities'],n['TileEntities']])
 modified=[f for f in fields if n[f]!=o[f]]
 if modified:changed.append([*pos,modified])
 for i,(u,v) in enumerate(zip(o['Blocks'],n['Blocks'])):
  d=(o['Data'][i//2]>>(4*(i%2)))&15;dd=(n['Data'][i//2]>>(4*(i%2)))&15
  if (u,d)!=(v,dd):actual[(pos[0]*16+i//2048,i%128,pos[1]*16+(i//128)%16)]=(u,d,v,dd)
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'last_update':n['LastUpdate'],'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
assert actual=={(18,76,4):(35,7,35,5),(18,76,24):(35,5,35,7)} and changed==[[1,0,['Data']],[1,1,['Data']]] and last=={6000:60,6024:11}
assert len(tile_changes)==1 and tile_changes[0][0]==(1,0);before,after=tile_changes[0][1:];assert len(before)==len(after)==2
x=lambda tl,k:next(e for e in tl if e['x']==k and e['y']==76 and e['z']==5 and e['id']=='Chest')
assert x(before,16)['Items']==x(before,20)['Items']==x(after,20)['Items']==[];shipment=[{'Slot':0,'id':4,'Count':8,'Damage':0},{'Slot':1,'id':5,'Count':4,'Damage':0},{'Slot':2,'id':1,'Count':2,'Damage':0}];assert x(after,16)['Items']==shipment and not any('player' in e.lower() for e in entities)
assert {k:v for k,v in x(before,16).items() if k!='Items'}=={k:v for k,v in x(after,16).items() if k!='Items'} and x(before,20)==x(after,20)
def get(data,x,y,z):
 n=data[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
origrows=(P.parent/'sixth_native_route_depot_save/receipts/native_rows.txt').read_text().splitlines();origblocks=0;origdiff=[]
for line in origrows:
 if line.startswith('BLOCK,'):
  x0,y,z,id,meta=map(int,line.split(',')[1:]);assert get(old,x0,y,z)==(id,meta);new=get(chunks,x0,y,z)
  if new!=(id,meta):origdiff.append([x0,y,z,id,meta,*new])
  origblocks+=1
assert origblocks==5528 and sorted(origdiff)==[[18,76,4,35,7,35,5],[18,76,24,35,5,35,7]]
# Exact prior left_action source trace normalized only by world-time base and omitted sequence index.
priorpath=P.parent/'sixth_authored_route_fixture/seed42.log';prior=[];reasons={}
for line in priorpath.read_text().splitlines():
 f=line.split(',')
 if len(f)>3 and f[2]=='left_action':
  if f[0]=='ROUTE_REASON':reasons[int(f[3])]=f[4]
  elif f[0]=='ROUTE_ROW':prior.append(f)
expected=[]
for f in prior:
 seq=int(f[4]);clock=int(f[5]);assert int(f[6])==1000+clock;expected.append(['ROUTE',f[7],f[5],str(6000+clock),*f[8:18],reasons[seq]])
build=(P/'build.log').read_text().splitlines();actual_route=[ln.split(',') for ln in build if ln.startswith('ROUTE,')];assert actual_route==expected,(len(actual_route),len(expected),[(a,b) for a,b in zip(actual_route,expected) if a!=b][:2])
assert [r[4] for r in actual_route if r[1]=='AUTHORED_EXPLICIT_NATIVE_MARKER_WRITE']==['event1','event2']
manual=[list(map(int,ln.split(',')[1:])) for ln in build if ln.startswith('AUTHORED_MANUAL_STOCK_CHEST_PLACEMENT')];assert manual==[[16,76,5,0,4,8,0],[16,76,5,1,5,4,0],[16,76,5,2,1,2,0]];assert max(i for i,l in enumerate(build) if l.startswith('ROUTE,'))<min(i for i,l in enumerate(build) if l.startswith('AUTHORED_MANUAL_STOCK_CHEST_PLACEMENT'))
body=[];wait=[];lever=[];chestread=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_AUTHORED_DESTINATION_STATIC_STOCK_SAVE'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x0,y,z,support=map(int,f[1:5]);assert get(chunks,x0,y,z)==get(chunks,x0,y+1,z)==(0,0) and get(chunks,x0,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x0,y,z])
 elif f[0]=='WAIT_STATIC_DEPOT':wait.append(int(f[1]))
 elif f[0]=='STOCK_LEVER':
  n,d=f[1:3];t,state,meta=map(int,f[3:6]);assert meta==(13 if state else 5) and f[6]=='35:7;35:7;35:7;35:5';lever.append((n,d,t,state))
 elif f[0]=='CHEST_SLOT':chestread.append(list(map(int,f[1:])))
assert len(body)==67 and wait==list(range(21)) and chestread==manual*3
assert lever==[(n,d,21+2*(i*2+j)+(1-state),state) for i,n in enumerate(['ENTRY','WEST','EAST','DEPOT']) for j,d in enumerate(['LEFT','RIGHT']) for state in [1,0]]
priorgeo=json.loads((P.parent/'sixth_native_route_depot_save/NATIVE_ROUTE_DEPOT_RECEIPT.json').read_text());assert body==priorgeo['native_body_support_checks']
r={'scope':'AUTHORED destination staging with exact linked prior authored table/event sequence and explicit manual native chest placement after final state. Static vanilla native save has no controller installed; no real player travel/delivery, property or footage.','world':name,'seed':42,'version':19132,'world_time':6024,'spawn':[18,75,25],'no_player_tag':True,'old_native_metadata_backup_held':True,'original_5528_authored_state_changes_only_two_final_marker_metadata':sorted(origdiff),'all_original_native_entity_lists_preserved':True,'native_nonplayer_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'actual_original_to_final_block_meta_difference_count':len(actual),'changed_chunk_array_fields':changed,'last_update_counts':dict(last),'native_stock_shipment_chest_position':[16,76,5],'native_stock_shipment_item_nbt':shipment,'other_authored_chest_empty':[20,76,5],'native_authored_manual_shipment_placements':manual,'native_source_linked_authored_route_rows':actual_route,'normalized_exact_prior_left_action_trace_match':True,'native_direct_stock_callbacks_final_calibration':lever,'native_stock_static_wait_ticks':wait,'native_body_support_cells':body,'unique_safe_cells':len({tuple(v) for v in body}),'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaRouteDestination.java','verify_destination.py','receipts/native_rows.txt','build.log']},'prior_exact_left_action_log_sha256':sha(priorpath),'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
