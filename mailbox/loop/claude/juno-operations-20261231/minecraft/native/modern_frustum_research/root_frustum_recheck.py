from pathlib import Path
import json,hashlib,csv,struct,math
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_FRUSTUM_MATH_RECEIPT.json';d=json.loads(s.read_text());assert sha(p/'native_frustum.log')==d['native_log_sha256']
def mat(raw):
 x=[float.fromhex(v)for v in raw.split(';')];assert len(x)==16
 return [[x[i+4*j]for j in range(4)]for i in range(4)]
def mult(a,b):return [[sum(a[i][k]*b[k][j]for k in range(4))for j in range(4)]for i in range(4)]
def f32(x):return struct.unpack('>f',struct.pack('>f',x))[0]
def planes(f):
 m=mult(mat(f['raw_projection_hex']),mat(f['raw_view_hex']))
 return [[m[3][k]+sg*m[axis][k]for k in range(4)]for axis in (0,1,2)for sg in (1,-1)]
def test(box,center,ps):
 lo=[f32(box[i]-center[i])for i in range(3)];hi=[f32(box[i+3]-center[i])for i in range(3)]
 mid=[f32((box[i]+box[i+3])*.5-center[i])for i in range(3)]
 inside=all(v[3]+sum(v[i]*(hi[i]if v[i]>=0 else lo[i]) for i in range(3))>=0 for v in ps)
 point=all(v[3]+sum(v[i]*mid[i]for i in range(3))>=0 for v in ps)
 return inside,point
fi={r['fixture']:r for r in d['fixtures']};ps={k:planes(f)for k,f in fi.items()};assert len(fi)==36
for k,f in fi.items():
 assert f['source_formula_far']==max(f['effective_distance_fixture']*64,f['cloud_range_fixture']*16)
 assert f['cull_fov']==max(f['dynamic_fov_fixture'],f['configured_fov_fixture'])
for r in d['native_aabb_rows']:
 f=fi[r['fixture']];b=r['native_world_aabb'];assert b==[float.fromhex(x)for x in r['raw_native_aabb_hex'].split(';')]
 assert test(b,f['native_camera_center'],ps[r['fixture']])==(r['native_visible'],r['native_center_point_inside'])
for r in d['native_translation_rows']:
 f=fi[r['fixture']];b=r['same_native_world_aabb'];a=f['native_camera_center'];z=r['shifted_camera_position'];assert (test(b,a,ps[r['fixture']])[0],test(b,z,ps[r['fixture']])[0])==(True,False)
 assert z==[a[0]+10000,a[1],a[2]+10000]
assert len(d['native_aabb_rows'])==504 and len(d['native_translation_rows'])==36
for f in fi.values():
 if f['profile']in ('d2_default_cloud','d32_default_cloud'):assert f['source_formula_far']==2048
 z=f['fixture'];r=next(x for x in d['native_aabb_rows']if x['fixture']==z and x['case']=='near_convention_probe')
 assert r['native_visible']==f['z_zero_to_one_fixture']
out={'source_sha256':sha(s),'native_formula_fixtures_checked':36,'native_AABB_and_point_result_pairs_checked':504,'native_camera_translation_controls_checked':36,'same_far_plane_2_and_32_default_cloud':2048,'scope':'Independent pure Python native plane interval math and raw hex measurement; explicit chosen camera/device convention, not actual rendered visibility/loaded state/FPS.'}
(p/'ROOT_FRUSTUM_MATH_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
