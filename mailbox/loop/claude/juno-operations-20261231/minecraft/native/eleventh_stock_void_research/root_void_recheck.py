from pathlib import Path
import csv,hashlib,json
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_VERTICAL_QUERY_RECEIPT.json';d=json.loads(s.read_text())
n=0;ray=0;guard=0
for seed in (42,1337):
 f=p/f'seed{seed}.log';assert sha(f)==d['native_logs'][f.name]
 raw=list(csv.reader(f.read_text().splitlines()))
 rows={(r['x'],r['y']):r for r in d['rows'] if r['seed']==seed}
 for a in (r for r in raw if r and r[0]=='VOID_ROW'):
  x,y=int(a[3]),int(a[4]);z=rows[(x,y)]
  assert tuple(map(int,(a[5],a[6],a[11],a[12],a[13],a[14])))==tuple(z[k] for k in ('native_block_id','native_metadata','native_combined_light','native_raw_sky_light','native_raw_block_light','native_heightmap_value'))
  assert [a[i]=='true' for i in range(7,11)]==[z[k] for k in ('native_air_id','native_air_material','native_in_range_loaded_coordinate','native_sky_visibility')]
  if y<0:
   assert z['native_block_id']==0 and z['native_combined_light']==0 and z['native_raw_block_light']==rows[(x,0)]['native_raw_block_light']
  if y>=128:
   assert z['native_block_id']==0 and z['native_raw_block_light']==rows[(x,127)]['native_raw_block_light']
  n+=1
 assert rows[(8,-1)]['native_raw_block_light']==15 and rows[(24,-1)]['native_raw_block_light']==rows[(40,-1)]['native_raw_block_light']==0
 assert rows[(24,128)]['native_raw_block_light']==15
 rays={(r['x'],r['test']):r for r in d['ray_queries'] if r['seed']==seed}
 for a in (r for r in raw if r and r[0]=='VOID_RAY'):
  z=rays[(int(a[3]),a[2])];assert (float(a[4]),float(a[5]))==(z['from_y'],z['to_y'])
  hit=z['native_hit'];assert (hit is None)==(a[6]=='NULL')
  if hit:assert hit==[*map(int,a[7:11]),float(a[11]),int(a[12])] and hit[1] in (0,127)
  if a[2].endswith('_only'):assert hit is None
  ray+=1
 for a in (r for r in raw if r and r[0]=='VOID_WRITE_GUARD'):
  assert a[3:5]==['false','false'];z=next(r for r in d['write_guards'] if r['seed']==seed and r['x']==int(a[2]))
  assert list(map(int,a[5:]))==[z['native_bottom_id_retained'],z['native_top_id_retained']];guard+=2
assert (n,ray,guard)==(66,30,12)
out={'source_sha256':sha(s),'actual_native_query_rows_checked':n,'actual_native_rays_checked':ray,'actual_native_outside_write_guards_checked':guard,'scope':'Independent raw native log and exact source result check. Stock raw block-light clamping; not physical light, rendered imagery, player or traversal.'}
(p/'ROOT_VOID_NATIVE_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
