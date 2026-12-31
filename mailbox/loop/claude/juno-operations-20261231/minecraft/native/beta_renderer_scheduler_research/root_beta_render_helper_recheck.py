from pathlib import Path
import math,struct,itertools,hashlib,json,collections
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=(p/'native_helpers.log').read_bytes();b=(p/'native_helpers_cold.log').read_bytes();assert a==b
rows=a.decode().splitlines();assert rows[-1]=='PASS';cycles=[];planes=[];slots={};comp={};priority={}
near=struct.unpack('>f',struct.pack('>f',0.05))[0]
for line in rows[:-1]:
 t=line.split(',',1)[0]
 if t=='CYCLE':
  _,i,delta,o,label,s=line.split(',');v=(int(i)+int(delta))%4
  assert int(o)==v and label=='Render Distance: '+('Far','Normal','Short','Tiny')[v] and int(s)==1
  cycles.append([int(i),int(delta),v])
 elif t=='FRUSTUM':
  _,i,c,j,far,got,box=line.split(',',6);i,c,j,far=map(int,[i,c,j,far]);q=json.loads(box)
  corners=list(itertools.product(*[(q[k],q[k+3]) for k in range(3)]))
  tests=[lambda x,y,z:x+z,lambda x,y,z:-x+z,lambda x,y,z:y+z,lambda x,y,z:-y+z,lambda x,y,z:z-near,lambda x,y,z:far-z]
  want=all(any(test(*r)>0 for r in corners)for test in tests)
  assert (got=='true')==want;planes.append([i,c,j,want])
 elif t=='SLOT':
  _,c,i,vis,x,y,z,bits=line.split(',');c,i,x,y,z=map(int,[c,i,x,y,z]);dist=math.dist((0,0,0),(x,y,z))**2
  d=x*x+y*y+z*z;assert abs(dist-d)<1e-7 and struct.pack('>f',d).hex()==bits
  slots[c,i]=(vis=='true',d)
 elif t=='CMP':
  _,c,i,j,g=line.split(',');c,i,j,g=map(int,[c,i,j,g]);cmp_score=lambda k:(slots[c,k][0],-slots[c,k][1],-k)
  assert g==(1 if cmp_score(i)>cmp_score(j)else -1)
  comp[c,i,j]=g
 elif t=='PRIORITY':
  _,c,o=line.split(',');c=int(c);pr=list(map(int,o.split(';')));want=sorted(range(9),key=lambda k:(not slots[c,k][0],slots[c,k][1],k))
  assert want==pr;priority[c]=pr
 else:raise AssertionError(t)
assert (len(cycles),len(planes),len(slots),len(comp),len(priority))==(32,168,27,243,3)
# Derived schedule numbers from static option spans, not actual mesh or loaded state.
alloc=[]
for i,w in enumerate((400,256,128,64)):
 n=w//16+1;slots_count=n*n*8
 alloc.append({'option_index':i,'camera_parameter':256>>i,'perspective_far':512>>i,'normal_air_fog_start':64>>i,'normal_air_fog_end':256>>i,'square_slots':slots_count,'side_blocks':16*n,'all_slot_scan_draw_invocations_ceiling':math.ceil(slots_count/10)})
out={'native_primary_sha256':sha(p/'native_helpers.log'),'native_cold_sha256':sha(p/'native_helpers_cold.log'),'cold_native_log_rows':len(rows),'actual_option_cycle_cases':len(cycles),'actual_plane_aabb_checks':len(planes),'actual_slot_distance_returns':len(slots),'actual_comparator_pairs':len(comp),'priority_sequences':len(priority),'static_allocation_model':alloc,'scope':'Independent stdlib direct native pure helper log checks. Chosen planes only, static allocation arithmetic; no actual GL matrix, client, mesh, loaded world, frame timing or maximum stable rendered distance.'}
(p/'ROOT_BETA_RENDER_HELPER_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
