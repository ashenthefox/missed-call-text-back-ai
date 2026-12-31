#!/usr/bin/env python3
"""Independent native cache/accessor sample readback. Source/probe results only, never gameplay."""
import csv,pathlib,hashlib,json,zipfile,collections,math
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):return sha(p.read_bytes())
def read(p):b=p.read_bytes();assert len(b)==32768;return b
def solid(x):return x not in (0,8,9,10,11)
def domain(x,z):return -32000000<=x<32000000 and -32000000<=z<=32000000
def key(x,z):
 v=((0x80000000 if x<0 else 0)|((x&32767)<<16)|(32768 if z<0 else 0)|(z&32767));return v-2**32 if v>=2**31 else v
def diff(a,b):return sum(x!=y for x,y in zip(a,b))
cache=[];alias=[];fresh=[]
for seed in (42,1337):
 for typ in ('raw','fresh'):
  d=P/f'{typ}_seed{seed}';log=P/(f'native_beta_render_cache_seed{seed}.log' if typ=='raw' else f'native_beta_render_fresh_seed{seed}.log')
  for r in csv.reader(log.read_text().splitlines()):
   if not r:continue
   if r[0]=='CACHE_ROW':
    _,s,x,z,rn,an,rs,aas,ds,hr,ha,hp=r;s,x,z,rn,an,rs,aas,ds=map(int,(s,x,z,rn,an,rs,aas,ds));assert s==seed
    b=f'{s}_{x}_{z}';c=read(d/f'{b}.render_input.bin');a=read(d/f'{b}.world_accessor.bin');p=read(d/f'{b}.provider.bin')
    assert (sha(c),sha(a),sha(p))==(hr,ha,hp) and c==p
    assert (sum(v!=0 for v in c),sum(v!=0 for v in a),sum(map(solid,c)),sum(map(solid,a)),diff(c,a))==(rn,an,rs,aas,ds)
    for i,(v,w) in enumerate(zip(c,a)):
     xx=x+i//2048;zz=z+(i//128)%16;assert w==(v if domain(xx,zz) else 0)
    cache.append({'seed':s,'origin_x':x,'origin_z':z,'block_states':len(c),'render_input_nonair':rn,'world_accessor_nonair':an,'render_input_nonair_nonfluid':rs,'world_accessor_nonair_nonfluid':aas,'different_states':ds,'render_input_sha256':hr,'world_accessor_sha256':ha,'actual_provider_sha256':hp,'all_32768_domain_checks_pass':True,'raw_files':[str((d/f'{b}.{k}.bin').relative_to(P)) for k in ('render_input','world_accessor','provider')]})
   elif r[0]=='FRESH_ROW':
    _,s,x,z,checks,dpg,dhp,dhr,hp,hg,hh=r;s,x,z,checks,dpg,dhp,dhr=map(int,(s,x,z,checks,dpg,dhp,dhr));b=f'{s}_{x}_{z}'
    p=read(d/f'{b}.fresh_single_provider.bin');g=read(d/f'{b}.fresh_direct_generator.bin');h=read(d/f'{b}.fresh_halo.bin');old=read(P/f'raw_seed{s}'/f'{b}.render_input.bin')
    assert (sha(p),sha(g),sha(h))==(hp,hg,hh) and (diff(p,g),diff(h,p),diff(h,old))==(dpg,dhp,dhr)
    assert checks==9 and dpg==0 and dhr==0
    fresh.append({'seed':s,'origin_x':x,'origin_z':z,'nine_actual_halo_chunk_origins_verified':checks,'fresh_single_provider_sha256':hp,'fresh_direct_generator_sha256':hg,'fresh_halo_sha256':hh,'single_provider_vs_direct_different_states':dpg,'halo_vs_unpopulated_direct_different_states':dhp,'fresh_halo_vs_prior_render_different_states':dhr,'local_halo_native_key_collision':False,'raw_files':[str((d/f'{b}.{k}.bin').relative_to(P)) for k in ('fresh_single_provider','fresh_direct_generator','fresh_halo')]})
   elif r[0]=='ALIAS_ROW':
    _,s,x0,z0,x1,z1,k0,k1,already,same,ax,az,h0,h1,hc=r;s,x0,z0,x1,z1,k0,k1,ax,az=map(int,(s,x0,z0,x1,z1,k0,k1,ax,az));assert (key(x0,z0),key(x1,z1))==(k0,k1)
    base=f'{s}_{x0}_{z0}_{x1}_{z1}';a,b,c=[read(d/f'{base}.{f}.bin') for f in ('first','second','control')]
    assert (sha(a),sha(b),sha(c))==(h0,h1,hc) and (same=='true')==(k0==k1)==(already=='true')
    if same=='true':assert (ax,az)==(x0,z0) and a==b and b!=c
    else:assert (ax,az)==(x1,z1) and b==c
    alias.append({'seed':s,'requested_first_chunk':[x0,z0],'requested_second_chunk':[x1,z1],'native_key_first':k0,'native_key_second':k1,'aliases':same=='true','same_native_chunk_object':same=='true','second_actual_origin':[ax,az],'fresh_independent_target_diff_states':diff(b,c),'first_sha256':h0,'second_sha256':h1,'fresh_target_sha256':hc,'raw_files':[str((d/f'{base}.{k}.bin').relative_to(P)) for k in ('first','second','control')]})
coll=[];move=[]
for r in csv.reader((P/'native_beta_collision.log').read_text().splitlines()):
 if not r:continue
 if r[0]=='COLLISION_ROW':
  _,x,z,render,a,count,y0,y1,noclip=r;x,z,render,a,count=map(int,(x,z,render,a,count));y0,y1=map(float,(y0,y1))
  assert render==7 and noclip=='false' and y0==2 and ((a==7 and count>0 and y1>=1) if domain(x,z) else (a==0 and count==0 and y1==-2))
  coll.append({'x':x,'z':z,'sample_y':0,'render_cache_block_id':render,'world_accessor_block_id':a,'native_collision_boxes_in_bedrock_interior':count,'base_entity_start_y':y0,'base_entity_after_requested_minus4_y':y1,'noclip':False,'base_entity_not_player':True})
 elif r[0]=='MOVE_ROW':
  _,x,z,dx,dz,nx,ny,nz,noclip=r;x,z,dx,dz,nx,ny,nz=map(float,(x,z,dx,dz,nx,ny,nz));assert nx==x+dx and nz==z+dz and ny==140 and noclip=='false'
  move.append({'start_xz':[x,z],'requested_delta_xz':[dx,dz],'end_xyz':[nx,ny,nz],'noclip':False,'base_entity_not_player':True})
assert len(cache)==len(fresh)==24 and len(alias)==32 and len(coll)==11 and len(move)==4
classes=['px','n','kv','dk','ew','fd','lm','ok','kx','yy','sn','eq','net/minecraft/client/Minecraft']
jar=D/'client_prereqs/b1.7.3/client.jar';assert filehash(jar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
with zipfile.ZipFile(jar) as z:ch={c:sha(z.read(c+'.class')) for c in classes}
report={'scope':'Actual native Beta1.7.3 Java8 in-memory standard Overworld cache/source block data, fresh provider identities, co-cached key alias and base entity collision/direct movement primitives; not actual player, client, rendered pixels, visual horizon, reachability or full world save.','beta_client_sha256':filehash(jar),'class_hashes':ch,'cache_rows':cache,'fresh_rows':fresh,'alias_rows':alias,'collision_rows':coll,'movement_rows':move,'summary':{'cache_chunks':len(cache),'cache_domain_checks':sum(r['block_states'] for r in cache),'cache_provider_exact_chunks':len(cache),'fresh_halo_reproduction_exact_chunks':len(fresh),'fresh_provider_direct_generator_exact_chunks':len(fresh),'all_halo_neighbor_origins_verified':sum(r['nine_actual_halo_chunk_origins_verified'] for r in fresh),'local_halo_alias_contaminated_chunks':0,'co_cached_alias_pairs':sum(r['aliases'] for r in alias),'distinct_key_control_pairs':sum(not r['aliases'] for r in alias),'collision_point_queries':len(coll),'base_entity_horizontal_moves':len(move)},'sources':{p.name:filehash(p) for p in P.glob('*.java')},'logs':{p.name:filehash(p) for p in P.glob('native_beta_*.log')}}
(P/'NATIVE_BETA_RENDER_CACHE_HISTORY_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['summary'],indent=2))
