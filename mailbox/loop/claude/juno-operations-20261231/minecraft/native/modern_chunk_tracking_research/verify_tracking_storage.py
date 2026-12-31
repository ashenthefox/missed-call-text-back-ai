#!/usr/bin/env python3
import pathlib,csv,json,hashlib,zipfile
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
D=(2,4,8,12,16,24,32)
CENTERS=((0,0),(784426,-784427),(-784427,784426),(0,-200000))
def native_formula(x,z,d,core):
 margin=1 if core else 2
 return {(a,b) for a in range(x-d-3,x+d+4) for b in range(z-d-3,z+d+4) if max(0,abs(a-x)-margin)**2+max(0,abs(b-z)-margin)**2<d*d}
def readset(path,width,digest):
 raw=path.read_bytes();assert len(raw)%(4*width)==0 and sha(path)==digest
 a=np.frombuffer(raw,dtype='>i4').reshape(-1,width)
 rows=[tuple(int(x) for x in row) for row in a];assert rows==sorted(rows) and len(rows)==len(set(rows));return set(rows)
log=list(csv.reader((P/'native_tracking.log').read_text().splitlines()));assert ['NATIVE_TRACKING_VIEW_PASS'] in log
views={};viewRows=[];diffRows=[];trackedFiles=set()
for r in log:
 if not r or r[0] not in ('TRACK_VIEW','TRACK_SHIFT'):continue
 typ,tag,d,x,z,count,coreCount,h,coreH=r;d,x,z,count,coreCount=map(int,(d,x,z,count,coreCount))
 track=native_formula(x,z,d,False);core=native_formula(x,z,d,True)
 assert core<=track and len(track)==count and len(core)==coreCount
 for label,actual,checksum in [('track',track,h),('core',core,coreH)]:
  f=P/'native_tracking'/f'{tag}_{label}.bin';assert readset(f,2,checksum)==actual;trackedFiles.add(f)
 assert tag not in views;views[tag]=track
 viewRows.append({'kind':typ,'tag':tag,'distance':d,'center':[x,z],'native_tracking_positions':count,'native_core_positions':coreCount,'native_tracking_raw_file':f'native_tracking/{tag}_track.bin','native_tracking_sha256':h,'native_core_raw_file':f'native_tracking/{tag}_core.bin','native_core_sha256':coreH})
for r in log:
 if not r or r[0]!='TRACK_DIFF':continue
 _,tag,old,nxt,overlap,added,removed,ha,hr=r;old,nxt,overlap,added,removed=map(int,(old,nxt,overlap,added,removed))
 if tag.endswith('_from_empty'):a=set();b=views[tag[:-11]]
 elif tag.endswith('_to_empty'):a=views[tag[:-9]];b=set()
 else:a=views[tag.split('_shift_')[0]];b=views[tag]
 exp=(len(a),len(b),len(a&b),len(b-a),len(a-b));assert exp==(old,nxt,overlap,added,removed)
 for name,s,h in [('add',b-a,ha),('remove',a-b,hr)]:
  f=P/'native_tracking'/f'{tag}_{name}.bin';assert readset(f,2,h)==s;trackedFiles.add(f)
 diffRows.append({'tag':tag,'old':old,'new':nxt,'overlap':overlap,'native_added':added,'native_removed':removed,'native_add_raw_sha256':ha,'native_remove_raw_sha256':hr})
assert len(viewRows)==140 and len(diffRows)==168 and len(trackedFiles)==616
assert trackedFiles==set((P/'native_tracking').glob('*.bin'))
byDistance=[]
for d in D:
 bases=[r for r in viewRows if r['distance']==d and r['kind']=='TRACK_VIEW'];assert len(bases)==4 and {tuple(r['center']) for r in bases}==set(CENTERS)
 assert len({(r['native_tracking_positions'],r['native_core_positions']) for r in bases})==1
 base=bases[0];d0=[r for r in diffRows if r['tag']==f'{d}_0_0_shift_1_0'][0];diag=[r for r in diffRows if r['tag']==f'{d}_0_0_shift_1_-1'][0]
 byDistance.append({'distance':d,'server_native_padded_count':base['native_tracking_positions'],'server_native_core_count':base['native_core_positions'],'server_native_1chunk_x_add_remove':[d0['native_added'],d0['native_removed']],'server_native_1chunk_diag_add_remove':[diag['native_added'],diag['native_removed']],'client_horizontal_square_slots':(2*d+1)**2,'client_overworld_vertical24_capacity':(2*d+1)**2*24,'client_nether_end_vertical16_capacity':(2*d+1)**2*16})
storageLog=list(csv.reader((P/'native_storage.log').read_text().splitlines()));assert ['NATIVE_ROTATING_STORAGE_PASS'] in storageLog
assert 'native storage size' in (P/'native_storage_initial_iterator_failure.log').read_text()
iterator=[];storage=[];allStorageFiles=set();prev={}
centers=[(0,0,0),(0,0,0),(1,0,0),(2,0,-1),(-784427,0,784426),(-784426,0,784426)]
for r in storageLog:
 if not r:continue
 if r[0]=='STORAGE_ITERATOR':
  _,tag,t,size,foreach,it,missing=r;t,size,foreach,it,missing=map(int,(t,size,foreach,it,missing))
  assert foreach==size and it==size-1 and missing==size-1 and -1<=t<=5
  iterator.append({'tag':tag,'step':t,'native_size':size,'native_foreach_count':foreach,'native_iterator_hasNext_count':it,'native_missing_slot_index':missing})
 if r[0]!='STORAGE_ROW':continue
 _,tag,d,mn,height,lo,hi,x,y,z,t,moved,size,overlap,changed,h=r
 d,mn,height,lo,hi,x,y,z,t,size,overlap,changed=map(int,(d,mn,height,lo,hi,x,y,z,t,size,overlap,changed))
 assert d in D and (mn,height) in ((-64,384),(0,256)) and (lo,hi)==(mn//16,(mn+height-1)//16) and (x,y,z)==centers[t] and moved==str(t!=1).lower()
 expected={(a,b,c) for a in range(x-d,x+d+1) for b in range(lo,hi+1) for c in range(z-d,z+d+1)}
 assert size==len(expected)==(2*d+1)**2*(hi-lo+1)
 if t==0:old={(a,b,c) for a in range(2*d+1) for b in range(lo,hi+1) for c in range(2*d+1)}
 else:old=prev[tag]
 assert overlap==len(expected&old) and changed==len(expected-old)
 f=P/'native_storage'/f'{tag}_step{t}.bin';assert readset(f,3,h)==expected;allStorageFiles.add(f)
 prev[tag]=expected
 storage.append({'tag':tag,'distance':d,'dimension_min_y':mn,'dimension_height':height,'min_section_y':lo,'max_section_y':hi,'section_height':hi-lo+1,'center':[x,y,z],'step':t,'native_center_moved':moved=='true','native_allocated_generic_slots':size,'native_overlap_positions':overlap,'native_value_setSectionNode_callbacks':changed,'raw_file':str(f.relative_to(P)),'raw_sha256':h})
assert len(storage)==84 and len(iterator)==98 and allStorageFiles==set((P/'native_storage').glob('*.bin'))
assert len({(r['tag'],r['step']) for r in iterator})==98
for r in storage:
 s=next(x for x in iterator if x['tag']==r['tag'] and x['step']==r['step']);assert s['native_size']==r['native_allocated_generic_slots']
server=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';client=P.parent/'client_prereqs/26.3-pre-2/client.jar'
def classes(jar,names):
 with zipfile.ZipFile(jar) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in names}
q={'scope':'Exact modern26.3-pre2 stock server pure ChunkTrackingView actual native set iteration/contains/core/difference callbacks. Exact official client generic RotatingSectionStorage actual native slot allocation/repositioning with inert fixture Values, not RenderSection/ViewArea/GL/client launch. Native source LevelRenderer/ViewArea/Options static analysis; no actual player, server session, chunk loading, meshes, render visibility, FPS, memory consumption or stability.','summary':{'distances':list(D),'signed_centers':len(CENTERS),'actual_native_tracking_view_rows':len(viewRows),'actual_native_difference_rows':len(diffRows),'native_tracking_raw_files':len(trackedFiles),'actual_native_generic_storage_rows':len(storage),'actual_native_storage_iterator_audits':len(iterator),'actual_native_iterator_missing_exact_last_slot_all_audits':True,'native_storage_raw_files':len(allStorageFiles),'actual_render_section_or_viewarea_instantiated':False,'actual_fps_measured':False},'source_semantics':['Server native contains padded margin2 and core margin1 with strict squared inequality; positioned foreach bounds center±(d+1); actual chunk memberships not loaded state. Difference callback additions/removals exact set operations for overlapping/disjoint/equal/empty.','Client ViewArea passes effective radius and min/max sectionY to RotatingSectionStorage. Native capacity (2d+1)^2*(maxSectionY−minSectionY+1); level normal dimension requested −64..319 =>24 sections or0..255=>16 sections. Native source Options renderDistance range2..32 if Runtime.maxMemory>=1,000,000,000 B else2..16; default12. Positive serverRenderDistance cap yields min(configured,server), else configured. Diagnostic direct storage radius32 with inert values is not actual configured client option.','Native storage repositions via modulo mapping, invokes setSectionNode only on changed node coordinate, independent of client actual mesh work.','Observed stock ordinary iterator.hasNext uses i<nodes.length−1 and thus native iteration omits exact last slot; native forEach and size include all. ViewArea.releaseAllBuffers source uses iterator; render-resource consequence not tested, no FPS/stability inference. Initial honest assertion failure retained.'],'distance_comparison':byDistance,'official_server_inner_sha256':sha(server),'official_client_jar_sha256':sha(client),'server_source_classes':classes(server,['net/minecraft/server/level/ChunkTrackingView.class','net/minecraft/server/level/ChunkTrackingView$Positioned.class','net/minecraft/world/level/ChunkPos.class']),'client_source_classes':classes(client,['net/minecraft/client/RotatingSectionStorage.class','net/minecraft/client/RotatingSectionStorage$1.class','net/minecraft/client/RotatingSectionStorage$Value.class','net/minecraft/client/renderer/ViewArea.class','net/minecraft/client/renderer/LevelRenderer.class','net/minecraft/client/Options.class','net/minecraft/world/level/LevelHeightAccessor.class','net/minecraft/core/SectionPos.class']),'native_source_sha256':{n:sha(P/n) for n in ('NativeTrackingViewProbe.java','NativeRotatingStorageProbe.java','NativeRotatingStorageProbe.initial.java.source')},'native_logs_sha256':{n:sha(P/n) for n in ('native_tracking.log','native_storage.log','native_storage_initial_iterator_failure.log')},'verifier_sha256':sha(P/'verify_tracking_storage.py'),'native_tracking_views':viewRows,'native_tracking_differences':diffRows,'native_generic_storage':storage,'native_storage_iterator_audit':iterator,'actual_gameplay_verified':False}
(P/'NATIVE_TRACKING_STORAGE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({'summary':q['summary'],'distance_comparison':byDistance},indent=2))
