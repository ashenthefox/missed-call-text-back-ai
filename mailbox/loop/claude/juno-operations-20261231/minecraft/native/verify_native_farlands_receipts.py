#!/usr/bin/env python3
'''Independent raw-evidence consistency checks. Never upgrades generator probes to footage, rendered scene or complete saved world.''' 
import argparse,pathlib,json,hashlib,collections,struct,gzip
D=pathlib.Path(__file__).resolve().parent
HARD_BETA={0,8,9,10,11};HARD_MODERN={'minecraft:air','minecraft:cave_air','minecraft:void_air','minecraft:water','minecraft:lava'}
def fail(msg):raise ValueError(msg)
def need(x,msg):
 if not x:fail(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def safe_path(root,rel):
 root=pathlib.Path(root).resolve();p=(root/rel).resolve();need(p.is_relative_to(root) and p.is_file(),'unreadable/outside evidence path '+str(rel));return p
def get_beta_raw(root,r):
 p=safe_path(root,r['raw_relative_path']);b=p.read_bytes();need(len(b)==32768,'bad beta raw size');need(hashlib.sha256(b).hexdigest()==r['raw_sha256'],'beta raw hash mismatch');return b
def verify_beta_row(root,r):
 b=get_beta_raw(root,r);counts={int(k):v for k,v in r['block_id_counts'].items()};need(collections.Counter(b)==counts,'beta raw counts mismatch');tops=[max((y for y,v in enumerate(b[i*128:(i+1)*128]) if v not in HARD_BETA),default=-1) for i in range(256)];need((min(tops),max(tops),sum(v>=120 for v in tops),sum(v<40 for v in tops))==(r['solid_top_min_y'],r['solid_top_max_y'],r['solid_top_ge120_count'],r['solid_top_lt40_count']),'beta top mismatch');need(r['origin_block_x']==r['chunk_x']*16 and r['origin_block_z']==r['chunk_z']*16,'beta origin mismatch');return len(b)
def state_map(log):
 state={}
 with pathlib.Path(log).open() as fh:
  for ln in fh:
   if ln.startswith('STATE_ID,'):
    _,sid,name=ln.strip().split(',');sid=int(sid);need(sid not in state,'duplicate state mapping');state[sid]=name
 need(len(state)==35723,'incomplete official modern state ID mapping');return state
def verify_modern_row(root,r,state):
 p=safe_path(root,r['raw_relative_path']);b=gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes();need(len(b)==256*r['height']*4,'bad proto raw size');need(hashlib.sha256(b).hexdigest()==r['raw_sha256'],'proto raw hash mismatch');
 try:vals=[state[k[0]] for k in struct.iter_unpack('>i',b)]
 except KeyError as e:fail('unmapped modern block state '+str(e))
 c=collections.Counter(vals);need(c==r['block_counts'],'proto raw block counts mismatch');solid=sum(v for k,v in c.items() if k not in HARD_MODERN);air=sum(v for k,v in c.items() if k in HARD_MODERN-{'minecraft:water','minecraft:lava'});need((solid,air,c['minecraft:water'],c['minecraft:lava'])==(r['solid'],r['air'],r['water'],r['lava']),'proto raw solid/air/fluid mismatch');h=r['height'];miny=r['min_y'];tops=[max((miny+y for y,v in enumerate(vals[i*h:(i+1)*h]) if v not in HARD_MODERN),default=miny-1)for i in range(256)];need((min(tops),max(tops),tops.count(miny-1))==(r['min_top_y'],r['max_top_y'],r['columns_without_solids']),'proto top mismatch');need(r['origin_x']%16==r['origin_z']%16==0,'proto origin not aligned');return len(vals)
def unique(rows,key):
 result={key(q):q for q in rows};need(len(result)==len(rows),'duplicate coordinates');return result
def verify_all(root=D):
 root=pathlib.Path(root);read=lambda name:json.loads((root/name).read_text()); beta=read('NATIVE_BETA_CHUNK_DIAGNOSTIC_RECEIPT.json');need(sha(root/'BetaNativeChunkProbe.java')==beta['java_source_sha256'],'beta source mismatch');need(sha(root/'downloaded_binaries/b1.7.3-client.jar')==beta['jar_sha256'],'beta source jar mismatch');B=unique(beta['rows'],lambda r:(r['seed'],r['chunk_x'],r['chunk_z']));Bbytes=sum(verify_beta_row(root,r) for r in B.values());need(len(B)==216 and Bbytes==7077888,'beta row count');repeat=0
 for key,r in B.items():
  if r['seed']==42:
   p=safe_path(root,'native_beta_chunk_attempt/reverse42/'+f'{r["seed"]}_{r["chunk_x"]}_{r["chunk_z"]}.bin');need(sha(p)==r['raw_sha256'],'beta reverse-order mismatch');repeat+=1
 need(repeat==108,'beta reverse count');edge=read('NATIVE_BETA_WORLD_COORDINATE_BOUNDARY_RECEIPT.json');need(sha(root/'BetaWorldCoordinateBoundaryProbe.java')==edge['source_sha256'],'edge source mismatch');need(edge['beta_jar_sha256']==beta['jar_sha256'],'edge jar mismatch');E=unique(edge['rows'],lambda q:(q['x'],q['y'],q['z']));need(len(E)==91,'edge row count');
 for q in E.values():
  inside=-32000000<=q['x']<32000000 and -32000000<=q['z']<=32000000 and 0<=q['y']<128;need(q['expected_domain_by_static_fd_method']==inside,'edge bound mismatch');need(q['native_world_accessor_block_id']==(q['raw_generator_block_id'] if inside else 0),'edge native read mismatch')
 modern=read('NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json');need(sha(root/'ModernNativeProtoChunkSweep.java')==modern['java_source_sha256'],'modern source mismatch');need(sha(root/'downloaded_binaries/26.3-pre-2-server.jar')==modern['official_server_sha256'],'modern server jar mismatch');M=unique(modern['rows'],lambda r:(r['condition'],r['seed'],r['dimension'],r['origin_x'],r['origin_z']));maps={cond:state_map(root/'native_modern_proto_sweep'/cond/'run.log') for cond in ('control','farlands_debug')};Mstates=sum(verify_modern_row(root,r,maps[r['condition']]) for r in M.values());need(len(M)==524 and Mstates==28966912,'modern matched state count');need({k[1:] for k in M if k[0]=='control'}=={k[1:] for k in M if k[0]=='farlands_debug'},'modern controls not matched');
 for run in modern['runs']:need(sha(root/'native_modern_proto_sweep'/run['condition']/'run.log')==run['log_sha256'],'modern log hash mismatch');
 neg0=M[('farlands_debug',1337,'overworld',0,-2900000)];neg1=M[('farlands_debug',1337,'overworld',0,-3000000)];need(neg0['solid']==0 and neg1['solid']==16209 and neg1['columns_without_solids']==192 and neg1['max_top_y']==253,'negative-Z reappearance mismatch');diagram=read('NATIVE_GEOMETRY_ANALYSIS_RECEIPT.json');need(sha(root/'derived_geometry/beta_native_onset_two_z_slices.png')==diagram['beta_diagram_sha256'],'derived diagram hash mismatch')
 carved=read('NATIVE_MODERN_CARVED_REGION_RECEIPT.json');need(sha(root/'ModernNativeCarvedTerrainDiagnostic.java')==carved['java_source_sha256'],'carved source mismatch');need(carved['official_server_sha256']==modern['official_server_sha256'],'carved server identity mismatch');C=unique(carved['rows'],lambda r:(r['condition'],r['seed'],r['dimension'],r['origin_x'],r['origin_z']));cmaps={cond:state_map(root/'native_modern_carved_regions'/cond/'run.log')for cond in ('control','farlands_debug')};Cstates=sum(verify_modern_row(root,r,cmaps[r['condition']])for r in C.values());need(len(C)==288 and Cstates==23592960,'carved region states mismatch');need({k[1:]for k in C if k[0]=='control'}=={k[1:]for k in C if k[0]=='farlands_debug'},'carved controls not matched')
 for rr in carved['regions']:
  sub=[C[(rr['condition'],rr['seed'],rr['dimension'],rr['center_origin_x']+dx,rr['center_origin_z']+dz)]for dx in (-16,0,16)for dz in(-16,0,16)];need(len(sub)==rr['chunk_count']==9,'carved region count');need(sum(q['solid']for q in sub)==rr['solid']and sum(q['water']for q in sub)==rr['water']and sum(q['lava']for q in sub)==rr['lava']and sum(q['air']for q in sub)==rr['air'],'carved region tally mismatch');need(sum(q['solid']>0 for q in sub)==rr['chunks_with_solid'],'carved region occupied chunk tally mismatch')
 for run in carved['runs']:need(sha(root/'native_modern_carved_regions'/run['condition']/'run.log')==run['log_sha256'],'carved native log hash mismatch')
 replay=read('NATIVE_BETA_JAVA8_REPLAY_RECEIPT.json');need(replay['all_identical']is True and replay['beta_client_sha256']==beta['jar_sha256'],'Java8 replay summary mismatch');Rcount=0
 for k,r in B.items():
  p=safe_path(root,'native_beta_java8_replay/'+f'{r["seed"]}_{r["chunk_x"]}_{r["chunk_z"]}.bin');need(sha(p)==r['raw_sha256'],'Java8 native raw replay mismatch');Rcount+=1
 need(Rcount==216,'Java8 replay raw count')
 initial=read('NATIVE_MODERN_PROTOCHUNK_INITIAL_RECEIPT.json');need(sha(root/'ModernNativeProtoChunkProbe.java')==initial['source_sha256'],'initial source mismatch');Istates=sum(verify_modern_row(root,r,state_map(root/'native_modern_proto_attempt_test.log'))for r in initial['rows']);need(Istates==425984,'initial protochunk states mismatch')
 return {'status':'NATIVE_GENERATOR_RECEIPT_CONSISTENCY_PASS','beta_unique_chunks':len(B),'beta_raw_bytes':Bbytes,'beta_reverse_repeat_chunks':repeat,'beta_JRE8_exact_replay_chunks':Rcount,'beta_world_accessor_paired_reads':len(E),'modern_matched_protochunks':len(M),'modern_noise_fill_block_states':Mstates,'modern_initial_protochunk_states':Istates,'modern_actual_predecoration_carved_region_chunks':len(C),'modern_actual_predecoration_carved_region_states':Cstates,'modern_complete_sampled_48x48_regions':len(carved['regions']),'negative_z_reappearance_verified':True,'native_playback_verified':False,'native_graphics_verified':False,'full_saved_chunk_verified':False,'render_distance_runtime_stability_verified':False,'release_authorized':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=pathlib.Path,default=D);args=p.parse_args();print(json.dumps(verify_all(args.root),indent=2))
