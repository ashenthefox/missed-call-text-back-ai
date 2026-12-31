from pathlib import Path
import struct,json,hashlib
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_TRACKING_STORAGE_RECEIPT.json';d=json.loads(s.read_text())
def rd(name,width,digest):
 f=p/name;b=f.read_bytes();assert sha(f)==digest and len(b)%(4*width)==0
 rows=list(struct.iter_unpack('>'+str(width)+'i',b));assert rows==sorted(rows) and len(set(rows))==len(rows);return set(rows)
def scope(x,z,dist,margin):
 return {(x+a,z+b)for a in range(-dist-2,dist+3)for b in range(-dist-2,dist+3)if (max(abs(a)-margin,0)**2+max(abs(b)-margin,0)**2)<dist**2}
views={};nfiles=0;records=0
for r in d['native_tracking_views']:
 x,z=r['center'];v=r['distance'];a=rd(r['native_tracking_raw_file'],2,r['native_tracking_sha256']);b=rd(r['native_core_raw_file'],2,r['native_core_sha256'])
 assert a==scope(x,z,v,2) and b==scope(x,z,v,1) and (len(a),len(b))==(r['native_tracking_positions'],r['native_core_positions'])
 views[r['tag']]=a;nfiles+=2;records+=len(a)+len(b)
for r in d['native_tracking_differences']:
 t=r['tag']
 if t.endswith('_from_empty'):a=set();b=views[t.removesuffix('_from_empty')]
 elif t.endswith('_to_empty'):a=views[t.removesuffix('_to_empty')];b=set()
 else:a=views[t.split('_shift_')[0]];b=views[t]
 assert (len(a),len(b),len(a&b))==(r['old'],r['new'],r['overlap'])
 for tag,h,expected in [('add',r['native_add_raw_sha256'],b-a),('remove',r['native_remove_raw_sha256'],a-b)]:
  z=rd('native_tracking/'+t+'_'+tag+'.bin',2,h);assert z==expected and len(z)==r['native_added'if tag=='add'else'native_removed'];nfiles+=1;records+=len(z)
assert len(views)==140 and nfiles==616
previous={}
for r in d['native_generic_storage']:
 x,y,z=r['center'];v=r['distance'];lo,hi=r['min_section_y'],r['max_section_y']
 a=rd(r['raw_file'],3,r['raw_sha256'])
 assert len(a)==(2*v+1)**2*(hi-lo+1)==r['native_allocated_generic_slots']
 assert all(x-v<=i<=x+v and lo<=j<=hi and z-v<=k<=z+v for i,j,k in a)
 if r['step']==0:old=(0,2*v,0,2*v)
 else:
  xx,zz=previous[r['tag']];old=(xx-v,xx+v,zz-v,zz+v)
 overlap_x=max(0,min(x+v,old[1])-max(x-v,old[0])+1);overlap_z=max(0,min(z+v,old[3])-max(z-v,old[2])+1)
 overlap=overlap_x*overlap_z*(hi-lo+1);assert overlap==r['native_overlap_positions'] and len(a)-overlap==r['native_value_setSectionNode_callbacks']
 previous[r['tag']]=(x,z);nfiles+=1;records+=len(a)
assert nfiles==700 and len(d['native_storage_iterator_audit'])==98
for r in d['native_storage_iterator_audit']:assert r['native_foreach_count']==r['native_size'] and r['native_iterator_hasNext_count']==r['native_size']-1 and r['native_missing_slot_index']==r['native_size']-1
out={'source_sha256':sha(s),'raw_files_checked':nfiles,'raw_coordinate_records_checked':records,'native_tracking_views_checked':140,'native_difference_rows_checked':168,'native_generic_storage_states_checked':84,'native_iterator_audits_checked':98,'scope':'Root independent big-endian integer readback and finite square/rounded-set geometry. Native inert storage and server membership not actual rendered slots or measured FPS/memory/stability.'}
(p/'ROOT_TRACKING_STORAGE_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
