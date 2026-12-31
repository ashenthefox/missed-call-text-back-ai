#!/usr/bin/env python3
import pathlib,hashlib,json,subprocess,re,zipfile,struct,math,itertools,functools,sys
P=pathlib.Path(__file__).resolve().parent;B=P.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
jar=B/'client_prereqs/b1.7.3/client.jar';assert sha(jar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
parents={'beta_render_history/NATIVE_BETA_FORMATION_AND_RENDER_GEOMETRY_RECEIPT.json':'e7047113ffab72b397d572820dd93b4f1247e1a063d4568a20eb35a1922e3a56','NATIVE_RENDER_DISTANCE_STATIC_RECEIPT.json':'23b0bca033f07b7697cba05449c80045e7bffe3823d834fc503b1d6e0e7299b2','modern_chunk_tracking_research/NATIVE_TRACKING_STORAGE_RECEIPT.json':'ac88671f69b42b529dd744a92109cc7083b1939b9a1a3e58d200d630b08a4912','modern_frustum_research/NATIVE_FRUSTUM_MATH_RECEIPT.json':'865897caadd55ab866b0e19fa57dc0cf8a5f18b17a95ccfa1daf8bd8bfe9638e'}
for p,h in parents.items():assert sha(B/p)==h
javap=B/'jdk25_local/jdk-25.0.5.1+2/bin/javap'
classes=['kv','ht','n','dk','md','dr','sr','w','px','ge','nw','ls','sn']
with zipfile.ZipFile(jar) as z:class_hashes={k:digest(z.read(k+'.class')) for k in classes}
def dis():
 return {k:subprocess.run([str(javap),'-p','-c','-classpath',str(jar),k],text=True,check=True,capture_output=True).stdout for k in classes}
d=dis()
def method(cls,head):
 s=d[cls];i=s.index('  '+head+'\n');m=re.search(r'\n  (?:public|private|protected|static) ',s[i+1:]);return s[i:i+1+m.start()] if m else s[i:]
def check(cls,name,patterns):
 s=method(cls,name)
 for p in patterns:assert re.search(p,s), (cls,name,p)
 return digest(s.encode())
m={}
m['kv.option_cycle']=check('kv','public void a(ht, int);',[r'getfield.*e:I',r'iadd',r'iconst_3\s+\d+: iand',r'invokevirtual.*Method b:\(\)V'])
m['kv.load_save']=check('kv','public void b();',[r'String viewDistance:',r'FileWriter'])
m['n.allocate']=check('n','public void a();',[r'bipush\s+64',r'ishl',r'sipush\s+400',r'bipush\s+16',r'bipush\s+8',r'anewarray.*class dk'])
m['n.constructor']=check('n','public n(net.minecraft.client.Minecraft, ji);',[r'171: bipush\s+64',r'180: iconst_3',r'182: invokestatic.*ge.a',r'260: invokestatic.*glGenQueriesARB'])
m['n.update_queue']=check('n','public boolean a(ls, boolean);',[r'0: iconst_0',r'3: ifeq\s+172',r'172: iconst_2',r'245: ldc.*float 256.0f',r'293: iinc\s+12, -1',r'298: ifle\s+387',r'338: aload',r'442: invokevirtual.*dk.a:\(\)V',r'519: invokevirtual.*dk.a:\(\)V'])
m['n.cull_schedule']=check('n','public void a(yn, float);',[r'17: invokevirtual.*dk.e:\(\)Z',r'29: getfield.*dk.o:Z',r'40: iadd',r'41: bipush\s+15',r'43: iand',r'69: iadd'])
m['n.dirty_scan_draw']=check('n','public int a(ls, int, double);',[r'5: bipush\s+10',r'22: irem',r'39: getfield.*dk.u:Z',r'51: invokeinterface.*List.contains',r'94: aload',r'95: invokevirtual.*Method a:\(\)V'])
m['px.frame_deadline']=check('px','public void a(float, long);',[r'396: invokevirtual.*n.a:\(Lls;Z\)Z',r'415: invokestatic.*System.nanoTime',r'433: ldc2_w.*1000000000l',r'443: goto\s+386'])
m['md.priority']=check('md','public int a(dk, dk);',[r'getfield.*dk.o:Z',r'invokevirtual.*dk.a:\(Lsn;\)F',r'getfield.*dk.w:I'])
m['dk.center_distance']=check('dk','public float a(sn);',[r'sn.aM:D',r'sn.aN:D',r'sn.aO:D',r'd2f',r'fmul',r'fadd'])
m['dk.GL_init']=check('dk','public void a(int, int, int);',[r'glNewList',r'glEndList'])
m['dr.pure_plane']=check('dr','public boolean a(double, double, double, double, double, double);',[r'bipush\s+6',r'dcmpl',r'ifle'])
m['sr.GL_source']=check('sr','public sr();',[r'w.a:\(\)Ldr;'])
m['ge.display_list_reserve']=check('ge','public static synchronized int a(int);',[r'glGenLists']) if 'public static synchronized int a(int);' in d['ge'] else check('ge','public static int a(int);',[r'glGenLists'])
lines=(P/'native_helpers.log').read_text().splitlines();assert lines[-1]=='PASS'
cy=[];fr=[];slots={};cmp={};priority={}
for l in lines[:-1]:
 k=l.split(',')[0]
 if k=='CYCLE':
  _,i,delta,o,label,s=l.split(',');i,delta,o,s=map(int,[i,delta,o,s]);assert o==(i+delta)&3 and s==1;assert label=='Render Distance: '+['Far','Normal','Short','Tiny'][o];cy.append({'in':i,'delta':delta,'out':o,'observed_label':label,'intercepted_saves':s})
 elif k=='FRUSTUM':
  _,i,c,j,far,got,box=l.split(',',6);i,c,j,far=map(int,[i,c,j,far]);b=json.loads(box);near=struct.unpack('f',struct.pack('f',.05))[0];pl=[[1,0,1,0],[-1,0,1,0],[0,1,1,0],[0,-1,1,0],[0,0,1,-near],[0,0,-1,far]];expected=all(sum(p[a]*(b[a+3] if p[a]>=0 else b[a]) for a in range(3))+p[3]>0 for p in pl);assert got==str(expected).lower()
  fr.append({'option_index':i,'camera_translation_x':c,'box_index':j,'synthetic_far':far,'native_plane_accepted':expected,'fixture_relative_AABB':b})
 elif k=='SLOT':
  _,c,i,vis,x,y,z,b=l.split(',');c,i,x,y,z=map(int,[c,i,x,y,z]);dist=x*x+y*y+z*z;assert struct.pack('>f',dist).hex()==b;slots[c,i]={'visible_fixture':vis=='true','center_offset':[x,y,z],'native_distance_squared':dist}
 elif k=='CMP':
  _,c,i,j,g=l.split(',');c,i,j,g=map(int,[c,i,j,g]);a,b=slots[c,i],slots[c,j];ex=(1 if a['visible_fixture'] else -1) if a['visible_fixture']!=b['visible_fixture'] else 1 if a['native_distance_squared']<b['native_distance_squared'] else -1 if a['native_distance_squared']>b['native_distance_squared'] else 1 if i<j else -1;assert ex==g;cmp[c,i,j]=g
 elif k=='PRIORITY':
  _,c,o=l.split(',');c=int(c);priority[c]=list(map(int,o.split(';')))
 else:raise ValueError(l)
assert len(cy)==32 and len(fr)==168 and len(slots)==27 and len(cmp)==243 and len(priority)==3
# Source-equivalent synthetic queue allocation model only. It consumes actual native comparator results, not a live n instance.
def run(c,dirty,visible_only):
 near=[];far=[None,None]
 for j in dirty:
  s=slots[c,j]
  if not visible_only and s['native_distance_squared']>256:
   i=0
   while i<2:
    if far[i] is not None and cmp[c,far[i],j]>0:break
    i+=1
   i-=1
   if i<=0:continue
   k=i
   while True:
    k-=1
    if k==0:break
    far[k]=far[k-1]
   far[i]=j
  elif visible_only and not s['visible_fixture']:continue
  else:near.append(j)
 near=sorted(near,key=functools.cmp_to_key(lambda i,j:cmp[c,i,j]),reverse=True)
 assert far[0] is None
 done=near+[j for j in far[::-1] if j is not None]
 return done,[j for j in dirty if j not in done]
schedules=[]
for c in priority:
 assert priority[c]==sorted(range(9),key=functools.cmp_to_key(lambda i,j:cmp[c,i,j]),reverse=True)
 for vis in [False,True]:
  dirty=list(range(9));steps=[]
  for inv in range(4):
   done,left=run(c,dirty,vis);steps.append({'invocation':inv,'model_rebuild_ids':done,'remaining_dirty_ids':left})
   if not left or not done:break
   dirty=left
  schedules.append({'camera_x':c,'visible_only':vis,'steps':steps})
 for perm in itertools.permutations([2,4,8]):
  done,left=run(c,list(perm),False);assert done==[2] and len(left)==2
allocation=[]
for i,width in enumerate([400,256,128,64]):
 h=width//16+1;S=h*h*8;ph=[sum((j+k)&15==0 for j in range(S)) for k in range(16)];assert sum(ph)==S
 allocation.append({'index':i,'label':['Far','Normal','Short','Tiny'][i],'camera_distance_parameter':256>>i,'projection_far':512>>i,'span':h*16,'xz_cells':h,'vertical_cells':8,'mesh_slots':S,'active_list_ids_3_per_slot':3*S,'visible_nonempty_cull_checks_per_phase_if_all_visible':ph,'dirty_scan_invocations_to_visit_all_slots_at10_each':math.ceil(S/10)})
r={'scope':'Exact local authorized Beta 1.7.3 class bytecode/static schedule analysis and original inert native pure helper tests only, Java8. No actual renderer n instance, GL context, live client, settings save, world build, player or FPS measurement. Native dr planes are fixture-selected, not actual camera GL matrices. dk subclass intercepts GL-bearing placement initializer; md/distance methods are actual stock native. The n dirty queue/culling phase model is source-derived, not native executed.','official_client_sha256':sha(jar),'official_class_hashes':class_hashes,'exact_method_disassembly_hashes':m,'parent_receipts':parents,'source_sha256':sha(P/'BetaPureRenderHelpers.java'),'verifier_sha256':sha(P/'verify_beta_scheduler.py'),'native_log_sha256':sha(P/'native_helpers.log'),'native_option_cycles':cy,'native_frustum_rows':fr,'native_slot_rows':[dict(camera_x=c,slot=i,**v) for (c,i),v in slots.items()],'native_comparator_pairs':[{'camera_x':c,'a':i,'b':j,'native_compare':v} for (c,i,j),v in cmp.items()],'model_only_queue_steps':schedules,'model_far_order_permutations_checked':18,'static_allocation_and_phase_counts':allocation,'static_reserved_display_list_ids_constructor':64**3*3,'static_optional_occlusion_query_ids_constructor':64**3,'native_sort_self_compare_minus_one_observed_all27':all(cmp[c,i,i]==-1 for c,i in slots),'cold':None}
if len(sys.argv)>1:
 assert (P/'native_helpers.log').read_bytes()==(P/'native_helpers_cold.log').read_bytes()
 cold=dis();assert all(cold[k]==d[k] for k in classes)
 r['cold']={'native_log_byte_equal':True,'native_log_rows':len(lines),'static_class_disassemblies_byte_equal':len(classes)}
(P/'NATIVE_BETA_SCHEDULER_HELPERS_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS',len(cy),len(fr),len(slots),len(cmp),len(m));print('model queue',schedules[0:2]);print('allocation',allocation)
