#!/usr/bin/env python3
"""Independent numerical replay of actual native frustum data, preserving chosen depth convention and camera translation."""
import pathlib,csv,json,hashlib,zipfile,itertools,math
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parsehex(x):return np.array([float.fromhex(v) for v in x.split(';')],dtype=np.float64)
def boolx(x):assert x in ('true','false');return x=='true'
CONFIGS={'d4_low_cloud':(4,2,70,70),'d2_default_cloud':(2,128,55,70),'d32_default_cloud':(32,128,70,70)}
CENTERS=((0,0,0),(12550824.5,95.5,-12550824.5),(.5,95.5,-3200000.5))
def planes(m):
 # Native FrustumIntersection uses six conventional homogeneous -w..w clip planes.
 return np.array([m[3]+m[0],m[3]-m[0],m[3]+m[1],m[3]-m[1],m[3]+m[2],m[3]-m[2]],dtype=np.float64)
def test(bounds,c,pl):
 local=np.array([bounds[:3]-c,bounds[3:]-c],dtype=np.float32).astype(np.float64)
 corners=np.array([(*v,1) for v in itertools.product(*[(local[0,i],local[1,i]) for i in range(3)])])
 point=np.r_[((bounds[:3]+bounds[3:])*.5-c).astype(np.float32).astype(np.float64),1]
 return bool(np.all(np.max(corners@pl.T,axis=0)>=0)),bool(np.all(pl@point>=0))
log=list(csv.reader((P/'native_frustum.log').read_text().splitlines()));assert ['NATIVE_FRUSTUM_PROBE_PASS'] in log
fixtures={};boxes=[];translations=[]
for r in log:
 if not r:continue
 if r[0]=='FRUSTUM_FIXTURE':
  _,id,profile,d,cloud,dyn,conf,fov,z01,w,h,near,far,cx,cy,cz,vm,pm,nb=r
  d,cloud,w,h=map(int,(d,cloud,w,h));dyn,conf,fov,near,far,cx,cy,cz=map(float,(dyn,conf,fov,near,far,cx,cy,cz));z01=boolx(z01)
  assert (d,cloud,dyn,conf)==CONFIGS[profile] and fov==max(dyn,conf) and near==.05 and far==max(d*16*4,cloud*16) and (w,h)==(1600,900)
  suffix=id[len(profile)+1:].split('_');assert suffix[0]==str(z01).lower();ci,yaw=map(int,suffix[1:]);assert tuple((cx,cy,cz))==CENTERS[ci] and yaw in (0,90)
  view=parsehex(vm).reshape((4,4),order='F');proj=parsehex(pm).reshape((4,4),order='F');nb=parsehex(nb)
  s=1/math.tan(math.radians(fov)*.5)
  p=np.array([[s/(w/h),0,0,0],[0,s,0,0],[0,0,far/(near-far) if z01 else (far+near)/(near-far),far*near/(near-far) if z01 else 2*far*near/(near-far)],[0,0,-1,0]],float)
  assert np.allclose(proj,p,atol=2e-7)
  rv=math.radians(yaw);expectedV=np.array([[math.cos(rv),0,math.sin(rv),0],[0,1,0,0],[-math.sin(rv),0,math.cos(rv),0],[0,0,0,1]],float)
  assert np.allclose(view,expectedV,atol=2e-7)
  m=proj@view;pl=planes(m)
  # Native getNearPlaneBounds uses inverse matrix NDC z=-1 regardless of selected convention.
  inv=np.linalg.inv(m);corners=np.array([inv@np.array([x,y,-1,1],float) for x,y in itertools.product((-1,1),repeat=2)]);corners=corners[:,:3]/corners[:,3,None]
  expectedBounds=np.r_[corners.min(axis=0),corners.max(axis=0)]
  assert np.allclose(nb,expectedBounds,atol=2e-6)
  fixtures[id]={'profile':profile,'effective_distance_fixture':d,'cloud_range_fixture':cloud,'dynamic_fov_fixture':dyn,'configured_fov_fixture':conf,'cull_fov':fov,'z_zero_to_one_fixture':z01,'aspect':w/h,'source_formula_near':near,'source_formula_far':far,'center':np.array([cx,cy,cz]),'center_index':ci,'yaw_matrix_fixture_degrees':yaw,'view':view,'projection':proj,'planes':pl,'native_near_bounds':nb,'raw_view_hex':vm,'raw_projection_hex':pm}
 elif r[0]=='FRUSTUM_BOX':
  _,id,name,raw,visible,point=r;f=fixtures[id];bounds=parsehex(raw);assert bounds.shape==(6,) and np.all(bounds[:3]<=bounds[3:])
  v,pt=map(boolx,(visible,point));expected=test(bounds,f['center'],f['planes']);assert (v,pt)==expected,(id,name,(v,pt),expected)
  boxes.append({'fixture':id,'case':name,'native_world_aabb':bounds.tolist(),'raw_native_aabb_hex':raw,'native_visible':v,'native_center_point_inside':pt})
 elif r[0]=='FRUSTUM_TRANSLATE':
  _,id,raw,before,after,x,y,z=r;f=fixtures[id];bounds=parsehex(raw);new=np.array([float(x),float(y),float(z)])
  assert np.array_equal(new,f['center']+np.array([10000,0,10000]))
  assert boolx(before)==test(bounds,f['center'],f['planes'])[0]==True
  assert boolx(after)==test(bounds,new,f['planes'])[0]==False
  translations.append({'fixture':id,'same_native_world_aabb':bounds.tolist(),'native_before':True,'native_after':False,'shifted_camera_position':new.tolist()})
assert len(fixtures)==36 and len(boxes)==504 and len(translations)==36
by={x['fixture']:{r['case']:r for r in boxes if r['fixture']==x['fixture']} for x in boxes}
for id,f in fixtures.items():
 rs=by[id];assert len(rs)==14
 for name in ('front','near_straddle','far_inside','far_straddle','side_partial_center_out','beyond_tracking_but_projection_inside'):assert rs[name]['native_visible']
 for name in ('side_out','vertical_out','behind','very_near','far_outside'):assert not rs[name]['native_visible']
 assert rs['near_convention_probe']['native_visible']==f['z_zero_to_one_fixture']
 assert not rs['far_straddle']['native_center_point_inside'] and not rs['side_partial_center_out']['native_center_point_inside']
 assert rs['fixed_world_minus_Z']['native_visible']==(f['yaw_matrix_fixture_degrees']==0)
 assert rs['fixed_world_plus_X']['native_visible']==(f['yaw_matrix_fixture_degrees']==90)
for zero in (False,True):
 for ci in range(3):
  for yaw in (0,90):
   a=f'd2_default_cloud_{str(zero).lower()}_{ci}_{yaw}';b=f'd32_default_cloud_{str(zero).lower()}_{ci}_{yaw}'
   assert fixtures[a]['raw_projection_hex']==fixtures[b]['raw_projection_hex']
   assert {k:(v['native_visible'],v['native_center_point_inside']) for k,v in by[a].items()}=={k:(v['native_visible'],v['native_center_point_inside']) for k,v in by[b].items()}
for config in CONFIGS:
 for z in (False,True):
  base=by[f'{config}_{str(z).lower()}_0_0']
  rel={k:(v['native_visible'],v['native_center_point_inside']) for k,v in base.items() if not k.startswith('fixed_world')}
  for ci in range(3):
   for yaw in (0,90):
    other=by[f'{config}_{str(z).lower()}_{ci}_{yaw}'];assert rel=={k:(v['native_visible'],v['native_center_point_inside']) for k,v in other.items() if not k.startswith('fixed_world')}
client=P.parent/'client_prereqs/26.3-pre-2/client.jar';joml=P.parent/'official_server_cp/org/joml/joml/1.10.9/joml-1.10.9.jar';clientJoml=P.parent/'client_prereqs/26.3-pre-2/libraries/org/joml/joml/1.10.9/joml-1.10.9.jar';assert sha(joml)==sha(clientJoml)
def ch(j,ns):
 with zipfile.ZipFile(j) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in ns}
fi=[]
for id,f in fixtures.items():
 fi.append({'fixture':id,**{k:v for k,v in f.items() if k not in ('center','view','projection','planes','native_near_bounds')},'native_camera_center':f['center'].tolist(),'native_near_plane_bounds_relative':f['native_near_bounds'].tolist()})
q={'scope':'Exact official 26.3-pre2 native pure client Frustum and AABB objects, actual official JOML dependency, chosen projection/view math and staged camera doubles. Source-derived Camera formula/option ranges only, no Camera/Minecraft/renderer/GPU/actual client/window/graphics loaded state/meshes/fog/occlusion/FPS. Native plane broadphase is culling eligibility, not visible rendered pixel. Both device depth conventions deliberately chosen as fixtures, no actual device selection observed.','summary':{'native_frustum_fixtures':36,'native_aabb_and_center_predicate_pairs':504,'native_same_box_shifted_camera_controls':36,'native_copied_frustum_matches':504,'native_large_coordinate_translation_local_cases_consistent':True,'native_d2_and_d32_default_cloud_projection_equal':True,'native_far_straddle_and_partial_side_box_true_center_false':True,'native_z_zero_to_one_near_convention_probe_accepts':18,'native_negative_one_to_one_near_convention_probe_rejects':18,'actual_gpu_or_client_device_verified':False,'actual_fps_verified':False},'source_semantics':['Camera.update depthFar=max(effective render distance×16×4, cloudRange×16); near .05. Options cloudRange2..128 default128. Thus configured default cloud range gives far2048 for d2 through d32 under this formula. No actual client options were instantiated.','Camera.createProjectionMatrixForCulling uses max(dynamic FOV, configured FOV), actual window aspect and near/far, device zZeroToOne; Options FOV range30..110 default70. Actual render Projection.getMatrix calls device and uses far,near reversed depth; not executed.','Frustum calculates projection×view, JOML FrustumIntersection.set and subtracts camera position in double before relative float conversion; native AABB visible accepts intersection/full inclusion, center test separate.','Native getNearPlaneBounds inverse NDC z=-1: in chosen zZeroToOne true matrix, native near-bound depth≈.025 instead of configured near .05; native FrustumIntersection also accepts chosen .030..040 probe. This is actual pure class fixture, not assertion about live GPU rendering or defect consequences.','Far projection culling eligibility extends beyond nominal render-distance blocks in test. Tracking/load, visibility/frustum, fog/occlusion and actual rendered pixels are separate predicates.'],'official_client_jar_sha256':sha(client),'official_joml_library_sha256':sha(joml),'client_joml_exact_same_bytes':True,'client_source_classes':ch(client,['net/minecraft/client/renderer/culling/Frustum.class','net/minecraft/client/Camera.class','net/minecraft/client/renderer/Projection.class','net/minecraft/client/Options.class','net/minecraft/world/phys/AABB.class']),'joml_source_classes':ch(joml,['org/joml/Matrix4f.class','org/joml/FrustumIntersection.class']),'source_sha256':sha(P/'NativeFrustumProbe.java'),'verifier_sha256':sha(P/'verify_frustum.py'),'native_log_sha256':sha(P/'native_frustum.log'),'fixtures':fi,'native_aabb_rows':boxes,'native_translation_rows':translations,'actual_gameplay_verified':False}
(P/'NATIVE_FRUSTUM_MATH_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['summary'])
