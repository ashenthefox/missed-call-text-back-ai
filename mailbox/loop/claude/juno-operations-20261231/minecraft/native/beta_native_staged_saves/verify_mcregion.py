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
names=['ASHEN_BETA42_ORDINARY_STAGED','ASHEN_BETA42_ONSET_STAGED']
root=P/'staged_v2';receipt=P/'receipts_v2'
native_read=(P/'readback_v2_corrected.log').read_text().splitlines()
assert native_read[-1]=='PASS'
native_flags={}
for r in native_read:
 if r.startswith('NATIVE_READ_CHUNK,'):
  _,name,cx,cz,orig_o,after_o,pop=r.split(',');native_flags[name,int(cx),int(cz)]={'initial_ephemeral_o':orig_o=='true','read_ephemeral_o':after_o=='true','native_persisted_terrain_populated':pop=='true'}
worlds=[]
for name in names:
 p=root/name;rows=(receipt/(name+'.native_rows.txt')).read_text().splitlines();pose=rows[0].split(',');_,_,seed,x,y,z,ground=pose[:7];seed,x,y,z,ground=map(int,[seed,x,y,z,ground]);xyz=[float.fromhex(v) for v in pose[7:10]];yaw,pitch=[float.fromhex(v) for v in pose[10:12]];feet,head=[float.fromhex(v) for v in pose[12:14]]
 m=NBT(gzip.decompress((p/'level.dat').read_bytes())).root()['Data'];assert m['RandomSeed']==seed==42 and m['version']==19132 and m['LevelName']==name and m['Time']==6000
 assert (m['SpawnX'],m['SpawnY'],m['SpawnZ'])==(x,y,z)
 pl=m['Player'];assert pl['Dimension']==0 and pl['Pos']==xyz and pl['Rotation']==[yaw,pitch] and pl['Motion']==[0.0,0.0,0.0]
 assert pl['Health']==20 and pl['Inventory']==[] and pl['OnGround'] in [0,1];assert feet==y+1 and head<=y+3
 assert not list((p/'players').glob('*')) if (p/'players').exists() else True
 chunk_data={}
 for rg in sorted((p/'region').glob('*.mcr')):
  q=region(rg);assert not (set(chunk_data)&set(q));chunk_data.update(q)
 refs={}
 for l in rows[1:]:
  _,n,cx,cz,*h=l.split(',');assert n==name;refs[int(cx),int(cz)]=h
 assert set(chunk_data)==set(refs),(name,set(chunk_data)-set(refs),set(refs)-set(chunk_data))
 checked=[]
 for pos,c in sorted(chunk_data.items()):
  n=c.pop('level');fields=['Blocks','Data','SkyLight','BlockLight','HeightMap'];assert [len(n[k]) for k in fields]==[32768,16384,16384,16384,256]
  hv=[sha_bytes(n[k]) for k in fields];assert hv==refs[pos][:5]
  flags=native_flags[name,*pos];assert bool(n['TerrainPopulated'])==flags['native_persisted_terrain_populated']
  assert n['LastUpdate']==6000
  checked.append({'cx':pos[0],'cz':pos[1],**c,'array_sha256':dict(zip(fields,hv)),'terrain_populated':bool(n['TerrainPopulated']),'entities_count':len(n['Entities']),'tile_entities_count':len(n['TileEntities']),'native_flags':flags})
 # All 7×7 explicitly requested stage area saved even if some border chunks not fully populated.
 cx,cz=x//16,z//16;assert all((a,b) in chunk_data for a in range(cx-3,cx+4) for b in range(cz-3,cz+4))
 # Ground/air verified independent block arrays from actual serialized chunk.
 q=region(p/'region'/f'r.{cx//32}.{cz//32}.mcr')[cx,cz]['level']['Blocks'];idx=((x%16)*16+z%16)*128;assert q[idx+y]==ground==2 and q[idx+y+1]==q[idx+y+2]==0
 assert any(r.startswith('READBACK,'+name+',') for r in native_read)
 files=[{'path':str(f.relative_to(root)),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(p.rglob('*')) if f.is_file()]
 worlds.append({'world':name,'seed':seed,'spawn':[x,y,z],'native_player_pos':xyz,'native_rotation':[yaw,pitch],'native_feet_y':feet,'native_head_y':head,'native_ground_id':ground,'player_tag_is_synthetic_inert_native_stage_record':True,'player_tag_keys':sorted(pl),'world_time':m['Time'],'save_version':m['version'],'persisted_chunk_count':len(checked),'terrain_populated_chunk_count':sum(c['terrain_populated'] for c in checked),'all_49_requested_stage_halo_chunks_saved':True,'region_files':len(list((p/'region').glob('*.mcr'))),'chunks':checked,'actual_frozen_files':files})
r={'scope':'Actual native Beta 1.7.3 McRegion save manager/world generator/stock save + direct native disk readback on fresh copies; no game/client/login/traversal. Native synthetic Player metadata only, authored stage, not real account. Source initial ordinary leafy position held, explicit nearest safe ordinary fallback in same chunk. Near exact chosen coordinate retained. Bytewise independent NBT region arrays compared to native pre-save/source hashes and native direct disk readback. lm.o ephemeral flag not serialized; actual TerrainPopulated from lm.n verified. No final loaded world/renderer/visual/performance proof.','official_client_sha256':sha(P.parent/'client_prereqs/b1.7.3/client.jar'),'source_sha256':sha(P/'BetaNativeSaveFixture.java'),'verifier_sha256':sha(P/'verify_mcregion.py'),'plans':{n:sha(P/n) for n in ['PLAN.json','PLAN_V2.json']},'build_logs':{n:sha(P/n) for n in ['initial_hold.log','build_v2.log','readback_initial_hold.log','readback_v2_corrected.log']},'worlds':worlds}
(P/'NATIVE_BETA_STAGED_SAVE_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
for w in worlds:print(w['world'],w['persisted_chunk_count'],w['terrain_populated_chunk_count'],w['native_player_pos'],w['region_files'])
print('PASS')
