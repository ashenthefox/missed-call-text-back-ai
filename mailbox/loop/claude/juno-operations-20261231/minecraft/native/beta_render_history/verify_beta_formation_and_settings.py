#!/usr/bin/env python3
"""Independent Beta render input region data and derived static renderer geometry, not pixels."""
import pathlib,csv,json,re,hashlib,zipfile,math
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def block_solid(v):return v not in (0,8,9,10,11)
def origins(camera,i):
 k=256>>i;w=min(400,64<<(3-i));p=w//16+1;s=p*16
 return sorted(16*j-((16*j+s//2-(camera-8))//s)*s for j in range(p))
dis=(P/'official_disassembly.local.txt').read_text();cl=(P/'world_provider_and_client.local.txt').read_text();rr=(P/'world_render_cache.local.txt').read_text();mesh=(P/'chunk_renderer_disassembly.local.txt').read_text()
# Independent static evidence checks; full official bytecode stays local, not bundled.
pers=dis.split('private void a(float, int);',1)[1].split('private void b(float, int);',1)[0]
assert re.search(r'sipush\s+256[\s\S]*Field kv.e:I[\s\S]*ishr[\s\S]*Field k:F',pers)
assert len(re.findall(r'0\.05f[\s\S]*?Field k:F[\s\S]*?fconst_2[\s\S]*?gluPerspective',pers))==2
fog=dis.split('private void a(int, float);',1)[1].split('private java.nio.FloatBuffer a(',1)[0]
assert 'sipush        9729' in fog and 'float 0.25f' in fog and 'float 0.8f' in fog and 'float 0.1f' in fog and 'GL_NV_fog_distance' in fog
grid=dis.split('public class n implements pm',1)[1].split('public class kv',1)[0]
assert re.search(r'bipush\s+64[\s\S]*iconst_3[\s\S]*Field H:I[\s\S]*ishl[\s\S]*sipush\s+400',grid)
recenter=grid.split('private void b(int, int, int);',1)[1].split('public int a(ls, int, double);',1)[0]
assert 'iinc          1, -8' in recenter and 'Field p:I' in recenter and 'Field r:I' in recenter and 'Method dk.a:(III)V' in recenter
assert 'double 16.0d' in grid.split('public int a(ls, int, double);',1)[1].split('private void a(int, int);',1)[0]
tick=dis.split('protected void n();',1)[1].split('public ',1)[0];assert 'bipush        9' in tick and 'Method c:(II)Llm;' in tick
preload=cl.split('private void d(java.lang.String);',1)[1].split('public ',1)[0];assert 'String Building terrain' in preload and 'sipush        128' in preload and 'iinc          8, 16' in preload
assert 'Field b:Llm;' in cl and 'Method fd.c:(II)Llm;' in rr and 'Method ew."<init>":(Lfd;IIIIII)V' in mesh
opt=list(csv.reader((P/'native_beta_options.log').read_text().splitlines()));labels={int(r[1]):r[2] for r in opt if r and r[0]=='OPTION_LABEL'};assert list(labels.values())==['Render Distance: Far','Render Distance: Normal','Render Distance: Short','Render Distance: Tiny']
assert [r[1:] for r in opt if r and r[0]=='MATERIAL_ROW']==[['8','true','false'],['9','true','false'],['10','false','true'],['11','false','true']]
settings=[]
for i in range(4):
 k=256>>i;w=min(400,64<<(3-i));p=w//16+1;s=p*16;a=origins(12550784,i)
 assert len(a)==p and all(b-a==16 for a,b in zip(a,a[1:]))
 settings.append({'index':i,'label':labels[i],'camera_distance_parameter_blocks':k,'perspective_near':.05,'perspective_far':2*k,'ordinary_air_linear_fog_start':k*.25,'ordinary_air_linear_fog_end':k,'sky_pass_fog_start':0,'sky_pass_fog_end':k*.8,'renderer_grid_width_variable':w,'horizontal_cells_per_axis':p,'vertical_cells':8,'actual_grid_span_blocks':s,'mesh_slot_count':p*p*8,'max_padded_cache_span_chunks_if_every_cell_rebuilt':p+2,'example_camera_floor_x':12550784,'recentered_mesh_origin_min_x':a[0],'recentered_mesh_origin_max_x':a[-1],'recentered_mesh_block_coverage_x_inclusive':[a[0],a[-1]+15]})
rows=[];poses=[]
for seed in (42,1337):
 d=P/f'formation_seed{seed}';pos={}
 l=P/f'native_beta_formation_seed{seed}.log';meta=[]
 for r in csv.reader(l.read_text().splitlines()):
  if not r:continue
  if r[0]=='FORMATION_META':meta=list(map(int,r[1:]))
  if r[0]!='FORMATION_ROW':continue
  _,s,x,z,tall,h=r;s,x,z,tall=map(int,(s,x,z,tall));assert s==seed
  p=d/f'{s}_{x}_{z}.bin';b=p.read_bytes();assert len(b)==32768 and sha(p)==h
  tops=[max((y for y in range(128) if block_solid(b[i*128+y])),default=-1) for i in range(256)]
  assert sum(y>=120 for y in tops)==tall
  pos[x,z]=b;rows.append({'seed':s,'x':x,'z':z,'height':128,'column_top_min':min(tops),'column_top_max':max(tops),'tall_columns_ge120':tall,'sha256':h,'path':str(p.relative_to(P))})
 assert meta==[seed,784423,784429,-2,2,63] and len(pos)==35
 def get(x,y,z):return pos[(x//16*16,z//16*16)][((x%16)*16+z%16)*128+y]
 for y,z in [(95,0),(95,8),(105,8)]:
  x=12550784
  if get(x,y,z)!=0:continue
  hit=next((q for q in range(x+1,12550880) if block_solid(get(q,y,z))),None)
  if hit is None:continue
  poses.append({'seed':seed,'candidate_eye_xyz':[x+.5,y+.5,z+.5],'look_axis':'+X','first_nonair_nonfluid_voxel_in_sampled_axial_ray_x':hit,'first_block_id':get(hit,y,z),'horizontal_distance_from_candidate_eye_to_first_voxel_boundary':hit-(x+.5),'sampled_axial_path_ids':[get(q,y,z) for q in range(x,hit+1)],'static_renderer_grid_contains_hit_by_option':[a['recentered_mesh_block_coverage_x_inclusive'][0]<=hit<=a['recentered_mesh_block_coverage_x_inclusive'][1] for a in settings],'ordinary_linear_fog_end_beyond_hit_by_option':[a['ordinary_air_linear_fog_end']>hit-(x+.5) for a in settings],'not_verified_camera_reachability_or_visibility':True})
assert len(rows)==70
jar=D/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:hashes={k:hashlib.sha256(z.read(k+'.class')).hexdigest() for k in ('kv','ht','px','n','dk','ew','fd','ok','kx','ln','uu','net/minecraft/client/Minecraft')}
report={'scope':'Exact historical native Beta1.7.3 options labels/material identities under Java8 and inspected official renderer/world bytecode; mathematically derived geometry/fog parameters; actual native contiguous render-input block data sampled in isolated worlds; not actual client/rendered pixels/visual horizon or player reachability.','client_sha256':sha(jar),'class_hashes':hashes,'native_default_render_distance_index':0,'native_options':settings,'ordinary_fog_notes':['Cloud camera flag D and water use GL_EXP density0.1; lava GL_EXP density2.0, independent of configured distance.','Dimension xa.c true sets linear fog start0.','GL_NV_fog_distance optional mode applied only when capability present. Projection far plane differs from linear fog end.','Sky pass negative fog parameter start0/end0.8k; sky render conditional option index<2.'],'native_grid_notes':['Grid count p=floor(min(400,64<<(3-index))/16)+1; actual span p×16, vertical cells 8 (Y0..127).','Renderer recenter when squared movement from stored position >16; uses floored coordinates, subtracts8 then wraps native section origins with period p×16.','Every dk.a mesh rebuild constructs ew with one-block halo, potentially requesting 3×3 actual world chunks for one section; total mesh slots ≠ loaded chunks.','SP world fd.b creates ok global chunk map; render-cache accesses fd.c. Alternate kx provider separately bounds lookup center by ±15 and 32×32 ring; do not apply it to verified normal SP ok.','Ordinary world fd.n rebuilds square ±9 chunks around each player and queries those chunks: 19×19 per player before union; independent of render-distance setting, not a graphical horizon.','Minecraft Building terrain preload loops ±128 block offsets in16 steps (17×17 requests) around selected spawn/player point at Y64 through fd.a.','Native FOV base 70 in air,60 in water (material ID8/9), with dynamic death/effect fields; not user-adjustable FOV claim.'], 'formation_rows':rows,'formation_summary':{'seeds':[42,1337],'contiguous_export_per_seed':'112x80x128 blocks (7x5 chunks)','native_3x3ish_region_halo_chunks_per_seed':63,'native_export_chunks':len(rows),'block_states':len(rows)*32768,'local_provider_origin_key_validation':True},'candidate_fixed_axis_poses':poses,'native_options_log_sha256':sha(P/'native_beta_options.log'),'native_formation_source_sha256':sha(P/'BetaNativeFormationRegionProbe.java'),'native_formation_log_sha256':{str(seed):sha(P/f'native_beta_formation_seed{seed}.log') for seed in (42,1337)},'actual_capture_available':False}
(P/'NATIVE_BETA_FORMATION_AND_RENDER_GEOMETRY_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'formation':report['formation_summary'],'poses':poses},indent=2))
