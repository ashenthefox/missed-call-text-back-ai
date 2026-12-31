"""Independent top-plane topology of bounded consecutive raw native Beta strips; not rendered terrain."""
from pathlib import Path
import hashlib,json,collections
P=Path(__file__).resolve().parent;R=P/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json'
r=json.loads(R.read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
solid={int(k) for k,v in r['native_id_material_flags'].items() if v.split(':')[1]=='true'}
assert solid=={1,2,3,7,12,13,24,79}
groups=collections.defaultdict(list);ordinary=0;hash_count=0
for row in r['rows']:
 raw=(P/row['raw_file']).read_bytes();assert len(raw)==32768 and sha(raw)==row['raw_sha256'];hash_count+=1
 if row['phase']=='NORMAL_CONTROL':
  assert all(raw[(x*16+z)*128+y] not in solid for x in range(16)for z in range(16)for y in (120,127));ordinary+=1
 if row['phase']=='ONSET_WINDOW':groups[row['seed'],row['axis']].append((row,raw))
assert hash_count==648 and ordinary==72 and len(groups)==32
def stat(points,axis,chunks):
 unseen=set(points);components=[];spanning=0
 while unseen:
  todo=[unseen.pop()];n=0;rs=[]
  while todo:
   x,z=todo.pop();n+=1;rs.append(x if axis.endswith('X') else z)
   for k in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
    if k in unseen:unseen.remove(k);todo.append(k)
  components.append(n)
  if min(rs)//16!=max(rs)//16:spanning+=1
 longitudinal=collections.Counter(x if axis.endswith('X') else z for x,z in points)
 start=min(c[0] if axis.endswith('X')else c[1] for c in chunks)*16
 end=(max(c[0] if axis.endswith('X')else c[1] for c in chunks)+1)*16
 assert end-start==176
 row_counts=[longitudinal[i] for i in range(start,end)]
 if axis.startswith('NEG'):row_counts.reverse()
 positive=[i for i,v in enumerate(row_counts)if v>0];after_first=row_counts[positive[0]:]if positive else []
 interior=row_counts[positive[0]:positive[-1]+1]if positive else []
 full_width=sum(v==16 for v in row_counts);gaps=sum(v==0 for v in row_counts)
 # Native seam-connected cells crossing adjacent sampled chunk boundary.
 edges=sum(((x+1,z) in points and (x+1)%16==0) if axis.endswith('X') else ((x,z+1) in points and (z+1)%16==0) for x,z in points)
 return {'solid_cells':len(points),'components':len(components),'largest_component_cells':max(components,default=0),'cross_chunk_components':spanning,'cross_chunk_cell_edges':edges,'full_width_16_rows':full_width,'full_width_0_rows':gaps,'gap_rows_after_first_solid':sum(v==0 for v in after_first),'gap_rows_between_first_last_solid':sum(v==0 for v in interior),'first_outward_solid_row_index':positive[0]if positive else None,'last_outward_solid_row_index':positive[-1]if positive else None,'longitudinal_cells':len(row_counts),'extent_min':start,'extent_max':end-1}
rows=[]
for (seed,axis),group in sorted(groups.items()):
 assert len(group)==11
 chunks={(row['cx'],row['cz']) for row,b in group}
 axis_positions=sorted(c[0]if axis.endswith('X')else c[1]for c in chunks);assert axis_positions==list(range(min(axis_positions),max(axis_positions)+1))
 for y in (120,127):
  pts={(row['cx']*16+x,row['cz']*16+z)for row,raw in group for x in range(16)for z in range(16)if raw[(x*16+z)*128+y] in solid}
  st=stat(pts,axis,chunks);rows.append({'seed':seed,'axis':axis,'y':y,**st})
summary={}
for y in (120,127):
 v=[q for q in rows if q['y']==y]
 summary[y]={'strips':len(v),'total_solid_cells':sum(q['solid_cells'] for q in v),'nonempty_strips':sum(q['solid_cells']>0 for q in v),'strips_with_cross_chunk_components':sum(q['cross_chunk_components']>0 for q in v),'strips_with_full_width_rows':sum(q['full_width_16_rows']>0 for q in v),'strips_with_full_width_air_or_nonsolid_rows':sum(q['full_width_0_rows']>0 for q in v),'strips_with_interior_full_width_gaps':sum(q['gap_rows_between_first_last_solid']>0 for q in v),'strips_with_gaps_after_first_solid':sum(q['gap_rows_after_first_solid']>0 for q in v),'largest_component_minmax':[min(q['largest_component_cells']for q in v),max(q['largest_component_cells']for q in v)],'examples_max_component':sorted(v,key=lambda q:-q['largest_component_cells'])[:3]}
# Y127 nonempty count must independently reconcile exact top=127 from native source.
assert summary[127]['total_solid_cells']==r['phase_groups']['ONSET_WINDOW']['total_solid_top_y127_columns']==26837
out={'scope':'Actual raw historical prepopulation top-plane solid material 4-neighbor topology, 176x16 strips on signed axes, 32 finite seed-axis pairs. No populated world, visibility, walkability, contiguous full domain or render-distance claim. Non-solid rows can contain air or fluid. Axis coverage at transverse coordinate 0..15 only.','raw_verified_count':hash_count,'ordinary_control_chunks_without_solid_on_both_planes':ordinary,'source_receipt_sha256':sha(R.read_bytes()),'summary':summary,'rows':rows}
(P/'ROOT_BETA_ONSET_TOPOLOGY_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(summary,indent=2))
