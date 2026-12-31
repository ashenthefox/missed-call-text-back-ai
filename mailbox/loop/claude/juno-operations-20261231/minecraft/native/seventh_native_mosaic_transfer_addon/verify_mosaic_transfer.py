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
root=pathlib.Path(sys.argv[1]);logs=pathlib.Path(sys.argv[2]);oldpath=pathlib.Path(sys.argv[3]);name='ASHEN_AUTHORED_MOSAIC_GALLERY_TRANSFER';p=root/name
m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000 and (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(17,75,17) and 'Player' not in m
oldmeta=NBT(gzip.decompress((p/'level.dat_old').read_bytes())).root()['Data'];assert oldmeta['LevelName']=='ASHEN_AUTHORED_MOSAIC_GALLERY' and oldmeta['Time']==6000 and 'Player' not in oldmeta
assert not list(p.glob('players/*'))
def loadall(p):
 c={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not set(c)&set(q);c.update(q)
 return c
old=loadall(oldpath);chunks=loadall(p);assert set(old)==set(chunks) and len(chunks)==80
refs={}
for line in (P/'receipts/native_rows.txt').read_text().splitlines():
 f=line.split(',');assert f[0]=='CHUNK';refs[int(f[1]),int(f[2])]=f[3:]
assert set(refs)==set(chunks)
fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];checks=[];actual={};changed=[];entities=collections.Counter();tiles=collections.Counter()
for pos,c in sorted(chunks.items()):
 n=c['level'];o=old[pos]['level'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256];hashes=[sha_bytes(n[k]) for k in fields];assert hashes==refs[pos][:5] and bool(n['TerrainPopulated'])==(refs[pos][5]=='true') and n['LastUpdate']==6000
 assert n['Entities']==o['Entities'] and n['TileEntities']==o['TileEntities'] and n['TerrainPopulated']==o['TerrainPopulated']
 for e in n['Entities']:entities[e['id']]+=1
 for e in n['TileEntities']:tiles[e['id']]+=1
 modified=[f for f in fields if n[f]!=o[f]]
 if modified:changed.append([*pos,modified])
 for i,(u,v) in enumerate(zip(o['Blocks'],n['Blocks'])):
  d=(o['Data'][i//2]>>(4*(i%2)))&15;dd=(n['Data'][i//2]>>(4*(i%2)))&15
  if (u,d)!=(v,dd):actual[(pos[0]*16+i//2048,i%128,pos[1]*16+(i//128)%16)]=(u,d,v,dd)
 checks.append({'cx':pos[0],'cz':pos[1],'array_sha256':dict(zip(fields,hashes)),'terrain_populated':bool(n['TerrainPopulated']),'entities':len(n['Entities']),'tile_entities':len(n['TileEntities']),'nbt_payload_sha256':c['nbt_payload_sha256']})
assert actual=={(8,78,5):(35,5,0,0),(9,78,5):(35,11,0,0),(23,78,5):(0,0,35,5),(24,78,5):(0,0,35,11)} and changed==[[0,0,['Blocks','Data','SkyLight','BlockLight']],[1,0,['Blocks','Data','SkyLight','BlockLight']]] and not any('player' in e.lower() for e in entities)
def get(data,x,y,z):
 n=data[x//16,z//16]['level'];i=((x%16)*16+z%16)*128+y;return n['Blocks'][i],(n['Data'][i//2]>>(4*(i%2)))&15
origrows=(P.parent/'seventh_native_mosaic_gallery_save/receipts/native_rows.txt').read_text().splitlines();origblocks=0;origdiff=[]
for line in origrows:
 if line.startswith('BLOCK,'):
  x,y,z,id,meta=map(int,line.split(',')[1:]);assert get(old,x,y,z)==(id,meta);new=get(chunks,x,y,z)
  if new!=(id,meta):origdiff.append([x,y,z,id,meta,*new])
  origblocks+=1
assert origblocks==11843 and sorted(origdiff)==[[*k,*actual[k]] for k in sorted(actual)]
plan=json.loads((P/'PLAN.json').read_text());slots=plan['native_sample_positions'];initial=[(35,5),(35,11),(35,5),(0,0),(0,0),(35,5),(35,5),(35,11),(35,5)];final=[(0,0),(0,0),(35,5),(35,5),(35,11),(35,5),(35,5),(35,11),(35,5)];assert [get(old,*q) for q in slots]==initial and [get(chunks,*q) for q in slots]==final
art=[]
for start in [5,20]:
 art.append([[get(chunks,x,y,5) for x in range(start,start+9)] for y in range(86,77,-1)])
 assert all(get(chunks,x,y,4)==(1,0) for x in range(start,start+9) for y in range(78,87))
 assert all(get(chunks,x,77,5)==get(chunks,x,87,5)==(5,0) for x in range(start-1,start+10))
 assert all(get(chunks,start-1,y,5)==get(chunks,start+9,y,5)==(5,0) for y in range(78,87))
assert sum(v[0]==0 for row in art[0] for v in row)==2 and all(v[0]==35 for row in art[1] for v in row)
# Exact source trace includes original synthetic authorization flag, token ledger, predicted/observed readbacks and all rejected events.
priorpath=P.parent/'seventh_authored_mosaic_fixture/seed42.log';expected=[line for line in priorpath.read_text().splitlines() if line.startswith('MOSAIC_ROW,')];build=(P/'build.log').read_text().splitlines();actual_trace=[line for line in build if line.startswith('MOSAIC_ROW,')];assert actual_trace==expected and len(actual_trace)==35
pred=[line.split(',') for line in actual_trace if ',PREDICTION_BEFORE_AUTHORED_TRANSFER,' in line];accepted=[f for f in pred if f[11]=='1'];rejected=[f for f in pred if f[11]=='0'];assert len(accepted)==2 and len(rejected)==10 and [f[5] for f in accepted]==['event1','event2']
# Every prediction and observed state exactly preserves count4 in counted regions,3 separate comparison; authored transfers only accepted.
for line in actual_trace:
 f=line.split(',');assert int(f[13])+int(f[14])==4 and int(f[15])==3
assert actual_trace[-1].split(',')[10]=='false' and actual_trace[-1].split(',')[12:16]==['2','1','3','3']
body=[];wait=[];log=logs.read_text().splitlines();assert log[-1]=='PASS_AUTHORED_MOSAIC_FINAL_STATIC_STOCK_SAVE'
for line in log:
 f=line.split(',')
 if f[0]=='BODY':
  x,y,z,support=map(int,f[1:5]);assert get(chunks,x,y,z)==get(chunks,x,y+1,z)==(0,0) and get(chunks,x,y-1,z)[0]==support and float.fromhex(f[5])==76 and float.fromhex(f[6])<78;body.append([x,y,z])
 elif f[0]=='STATIC_FINAL':assert f[2:5]==['1','3','3'] and [tuple(map(int,v.split(':'))) for v in f[5].split(';')]==final;wait.append(int(f[1]))
assert len(body)==82 and wait==list(range(21));priorgeo=json.loads((P.parent/'seventh_native_mosaic_gallery_save/NATIVE_MOSAIC_GALLERY_RECEIPT.json').read_text());assert body==priorgeo['native_body_support_checks']
r={'scope':'AUTHORED final flat painted-block gallery state after external synthetic choice/provenance controller explicit mapped stock block writes. No actual consent/actor/player, body/injury or real harm; static native save has no tags/controller installed; no actual client/footage.','world':name,'seed':42,'version':19132,'world_time':6000,'spawn':[17,75,17],'no_player_tag':True,'old_native_metadata_backup_held':True,'original_11843_authored_state_changes_only_four_sample_cells':sorted(origdiff),'all_original_native_entity_tile_lists_preserved':True,'native_nonplayer_entity_counts':dict(entities),'native_tile_counts':dict(tiles),'actual_original_to_final_block_meta_difference_count':len(actual),'changed_chunk_array_fields':changed,'sample_coordinates':slots,'initial_sample_states':initial,'final_sample_states':final,'initial_counts':[3,1,3],'final_counts':[1,3,3],'final_native_panel_block_meta_top_to_bottom':{'portrait':art[0],'mural':art[1]},'exact_prior_authored_trace_match':True,'explicit_authored_transfer_count':2,'explicit_rejected_event_count':10,'native_source_linked_authored_trace_rows':actual_trace,'stock_static_final_wait_ticks':wait,'native_body_support_cells':body,'unique_safe_cells':len({tuple(v) for v in body}),'persisted_chunk_count':len(checks),'terrain_populated_count':sum(x['terrain_populated'] for x in checks),'chunks':checks,'world_file_hashes':{str(f.relative_to(root)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()},'source_hashes':{f:sha(P/f) for f in ['PLAN.json','BetaMosaicTransfer.java','verify_mosaic_transfer.py','receipts/native_rows.txt','build.log']},'prior_exact_source_log_sha256':sha(priorpath),'native_read_log_sha256':sha(logs)}
print(json.dumps(r,indent=2))
