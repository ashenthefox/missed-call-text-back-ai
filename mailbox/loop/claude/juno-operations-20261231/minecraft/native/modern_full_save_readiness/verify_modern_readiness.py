#!/usr/bin/env python3
"""Read-only current evidence audit. Never write level.dat, region files or a game/launcher configuration."""
import pathlib,hashlib,json,sys,collections,subprocess,re,zipfile,shutil
P=pathlib.Path(__file__).resolve().parent;B=P.parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(B))
from read_native_chunks import region_chunk,measure_modern,Invalid
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
server=B/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';client=B/'client_prereqs/26.3-pre-2/client.jar'
assert sha(server)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a' and sha(client)=='f5ec060c533e6dd77bd906aac77aee9c0cb515f1b1da8304925765f65923824b'
parents={'NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json':'c388860e3f6255e6d0eeb451d6c3cff1acaf0c976aa58cb005f4176868691297','NATIVE_FEATURE_LIGHT_STAGE_RECEIPT.json':'53e9a3c4dba66f9e1481ce168c397864a8d9b59425ba45a15fa2cb8f34226a7c','NATIVE_CLIENT_AUTHORIZED_LAUNCH_PREFLIGHT_RECEIPT.json':'f095f005077f122ee542bd782311d08948287a9a1f772c64375f2db5e8566469'}
for n,h in parents.items():assert sha(B/n)==h
classes=['net.minecraft.world.level.chunk.status.ChunkStatus','net.minecraft.world.level.chunk.status.ChunkPyramid','net.minecraft.world.level.chunk.status.ChunkStatusTasks','net.minecraft.world.level.chunk.status.WorldGenContext','net.minecraft.world.level.chunk.LevelChunk','net.minecraft.world.level.chunk.storage.SerializableChunkData','net.minecraft.server.level.ServerLevel','net.minecraft.server.MinecraftServer','net.minecraft.world.level.storage.LevelStorageSource$LevelStorageAccess','net.minecraft.world.level.storage.PrimaryLevelData','net.minecraft.world.level.levelgen.WorldGenSettings','net.minecraft.server.level.GenerationChunkHolder','net.minecraft.server.level.ThreadedLevelLightEngine']
with zipfile.ZipFile(server) as z:classhash={n:digest(z.read(n.replace('.','/')+'.class')) for n in classes}
javap=B/'jdk25_local/jdk-25.0.5.1+2/bin/javap'
def dis():return {n:subprocess.run([str(javap),'-p','-c','-classpath',str(server),n],check=True,text=True,capture_output=True).stdout for n in classes}
d=dis()
def check(n,contains,patterns):
 a=d[n];start=a.index(contains);m=re.search(r'\n  (?:public|private|protected|static) ',a[start+1:]);s=a[start:start+1+m.start()] if m else a[start:]
 for p in patterns:assert re.search(p,s),(n,contains,p)
 return digest(s.encode())
T='net.minecraft.world.level.chunk.status.ChunkStatusTasks';S='net.minecraft.world.level.chunk.storage.SerializableChunkData';M='net.minecraft.server.MinecraftServer';L='net.minecraft.world.level.storage.LevelStorageSource$LevelStorageAccess'
methods={}
methods['spawn']=check(T,'  public static java.util.concurrent.CompletableFuture<net.minecraft.world.level.chunk.ChunkAccess> generateSpawn(',[r'WorldGenContext.level:.*ServerLevel',r'WorldGenRegion',r'ChunkGenerator.spawnOriginalMobs'])
methods['full_dispatch']=check(T,'  public static java.util.concurrent.CompletableFuture<net.minecraft.world.level.chunk.ChunkAccess> full(',[r'StaticCache2D.get',r'GenerationChunkHolder',r'WorldGenContext.mainThreadExecutor',r'CompletableFuture.supplyAsync'])
methods['full_native_promotion']=check(T,'  private static net.minecraft.world.level.chunk.ChunkAccess lambda$full$0(',[r'LevelChunk."<init>":.*ServerLevel.*ProtoChunk',r'GenerationChunkHolder.replaceProtoChunk',r'LevelChunk.setFullStatus',r'LevelChunk.runPostLoad',r'LevelChunk.setLoaded',r'LevelChunk.registerAllBlockEntitiesAfterLevelLoad',r'LevelChunk.registerTickContainerInLevel',r'LevelChunk.setUnsavedListener'])
methods['native_disk_copy']=check(S,'  public static net.minecraft.world.level.chunk.storage.SerializableChunkData copyOf(',[r'ServerLevel',r'getLightEngine',r'getPersistedStatus'])
methods['native_disk_read']=check(S,'  public net.minecraft.world.level.chunk.ProtoChunk read(',[r'ServerLevel',r'PoiManager',r'LevelChunk'])
methods['native_save_every_level']=check(M,'  public boolean saveAllChunks(boolean, boolean, boolean);',[r'ServerLevel.save',r'saveDataTag',r'SavedDataStorage.saveAndJoin'])
methods['metadata_write_only']=check(L,'  public void saveDataTag(net.minecraft.world.level.storage.WorldData, java.util.UUID);',[r'WorldData.createTag',r'String Data',r'saveLevelData'])
# Constructor persists world-generation settings independently in actual saved-data storage.
assert re.search(r'WorldGenSettings.TYPE:[^\n]+\n[\s\S]{0,350}SavedDataStorage.set',d[M])
source_flags=[]
for cond in ['control','farlands_debug']:
 q=json.loads((B/f'NATIVE_MODERN_PROTOCHUNK_SWEEP_{cond.upper()}.json').read_text());source_flags.append({'condition':cond,'native_meta':q['run']['native_meta'],'sha256':sha(B/f'NATIVE_MODERN_PROTOCHUNK_SWEEP_{cond.upper()}.json')})
q=json.loads((B/'NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json').read_text());pairs=[]
for r in q['rows']:
 if r['seed']==42 and r['dimension']=='the_end' and r['origin_x'] in (12560000,12600000) and r['origin_z']==0:
  p=B/r['raw_relative_path'];assert sha(p)==r['raw_sha256'] and p.stat().st_size==4*16*16*128;pairs.append(r)
assert len(pairs)==4
variants=[]
for label in ['debug','control','emptyengine_debug','emptyengine_control']:
 n=f'NATIVE_FEATURE_LIGHT_{label.upper()}_INDEPENDENT.json';p=B/n;v=json.loads(p.read_text());folder=B/f'native_modern_feature_light_{label}';actual=[]
 for r in v['rows']:
  case=folder/r['case']/'region';top,read=region_chunk(case,r['x']//16,r['z']//16,False)
  assert top['Status']==r['status'] and top['DataVersion']==5018 and not top.get('isLightOn',0)
  assert read['chunk_nbt_sha256']==r['region_receipt']['chunk_nbt_sha256'] and read['region_sha256']==r['region_receipt']['region_sha256']
  try:measure_modern(top,r['x']//16,r['z']//16,r['dimension'],5018)
  except Invalid as e:assert 'Status not FULL' in str(e)
  else:raise AssertionError('unexpected FULL status')
  actual.append({'case':r['case'],'x':r['x'],'z':r['z'],'status':top['Status'],'lightCorrect':bool(top.get('isLightOn',0)),'actual_disk_nbt_sha256':read['chunk_nbt_sha256'],'actual_region_sha256':read['region_sha256']})
 assert not list(folder.rglob('level.dat'))
 variants.append({'variant':label,'previous_receipt_sha256':sha(p),'rows':actual,'strict_full_rejected':len(actual),'status_counts':dict(collections.Counter(x['status'] for x in actual)),'level_dat_files':0})
assert sum(v['strict_full_rejected'] for v in variants)==144
native=(P/'native_prereqs.log').read_text().splitlines();lines=[l.split('[STDOUT]: ')[-1] for l in native if l.split('[STDOUT]: ')[-1].startswith(('META,','STATUS,','STEP,','DIM,','SAVED_DATA,','PASS_NO_WORLD_CREATED'))];assert lines[-1]=='PASS_NO_WORLD_CREATED'
status=[];steps=[];dims=[];saved=None
for l in lines:
 a=l.split(',')
 if a[0]=='STATUS':_,i,st,parent,typ=a;status.append({'index':int(i),'status':st,'parent':parent,'chunk_type':typ})
 elif a[0]=='STEP':_,mode,st,wr,dr,ar,ds,acs=a;steps.append({'pyramid':mode,'status':st,'block_write_radius':int(wr),'direct_radius':int(dr),'accumulated_radius':int(ar),'direct_by_radius':ds.split(';') if ds else [],'accumulated_by_radius':acs.split(';') if acs else []})
 elif a[0]=='DIM':_,dim,mn,h,lh,sky,ceiling,nmn,nh,path=a;dims.append({'dimension':dim,'min_y':int(mn),'height':int(h),'logical_height':int(lh),'has_sky_light':sky=='true','has_ceiling':ceiling=='true','active_noise_min_y':int(nmn),'active_noise_height':int(nh),'native_storage_path_fixture':path})
 elif a[0]=='SAVED_DATA':saved=a[1:]
assert len(status)==10 and len(steps)==20 and len(dims)==3 and saved
full=next(s for s in steps if s['pyramid']=='generation' and s['status'].split(':')[-1]=='full')
r={'scope':'No generation or fake save attempted. Exact authorized official native code/static method audit + pure native ChunkPyramid/status/dimension metadata + current independent disk reread of existing partial regions. No world/client/server startup, storage lock, EULA acceptance, license/auth bypass, actual FULL chunk or player staging. Native stock FULL/LevelChunk save/read requires authentic server context and lifecycle beyond available isolated adapter.','decision':'HOLD_NATIVE_FULL_SAVE_UNAVAILABLE; do not promote ProtoChunk or fabricate playable level.dat','official_client_sha256':sha(client),'official_server_inner_sha256':sha(server),'class_hashes':classhash,'source_method_disassembly_hashes':methods,'source_sha256':sha(P/'NativeFullSavePrereqs.java'),'verifier_sha256':sha(P/'verify_modern_readiness.py'),'parents':parents,'native_statuses':status,'native_stage_dependencies':steps,'native_full_generation_step':full,'native_dimensions':dims,'native_saved_data_id_and_level_resources':saved,'existing_native_partial_region_recheck':variants,'S11_exact_initial_noise_fill_source_rows':pairs,'S11_prior_flag_conditions':source_flags,'prior_pair_not_single_toggle':True,'current_launcher_executables_in_PATH':{k:bool(shutil.which(k)) for k in ['minecraft-launcher','prismlauncher','MultiMC']},'authenticated_owner_session_verified_in_current_context':False,'cold':None}
if len(sys.argv)>1:
 cc=(P/'native_prereqs_cold.log').read_text().splitlines();cold=[l.split('[STDOUT]: ')[-1] for l in cc if l.split('[STDOUT]: ')[-1].startswith(('META,','STATUS,','STEP,','DIM,','SAVED_DATA,','PASS_NO_WORLD_CREATED'))];assert cold==lines
 d2=dis();assert all(d2[k]==d[k] for k in classes);r['cold']={'exact_native_metadata_rows':len(lines),'exact_static_class_disassemblies':len(classes)}
(P/'NATIVE_MODERN_FULL_SAVE_READINESS_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print('FULL step',full);print('dimensions',dims);print('saved data',saved);print('partial rejected',sum(v['strict_full_rejected'] for v in variants));print('PASS HOLD')
