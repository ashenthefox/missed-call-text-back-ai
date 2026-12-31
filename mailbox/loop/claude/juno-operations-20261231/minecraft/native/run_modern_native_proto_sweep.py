#!/usr/bin/env python3
'''Run two native JVMs with exact controls and debug flags, two seeds, geometry arrays and scoped native generation times.''' 
import pathlib,json,hashlib,os,subprocess,sys,time,struct,collections
D=pathlib.Path(__file__).resolve().parent;J=json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text());java=D/J['java'];javac=java.with_name('javac');ref=json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text());cp=[]
for r in ref['classpath']:
 p=D/r['relative'];assert p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256'];cp.append(str(p))
classes=D/'probe_classes';cp=os.pathsep.join([str(classes),*cp]);src=D/'ModernNativeProtoChunkSweep.java';r=subprocess.run([str(javac),'-cp',cp,'-d',str(classes),str(src)],timeout=30,capture_output=True,text=True);assert r.returncode==0,r.stderr
outdir=D/'native_modern_proto_sweep';outdir.mkdir(exist_ok=True)
align=lambda x:(x//16)*16
points={}
for dim in ['overworld','the_end','the_nether']:
 if dim=='overworld':xs=[0,2700000,*range(2800000,3000001,20000),3200000,12550824,12600000,13000000];keypoints=[2800000,2900000,3000000,12550824]
 else:xs=[0,12500000,*range(12550000,12600001,5000),12610000,13000000];keypoints=[12550824,12560000,12580000,12600000]
 pts={(align(x),0) for x in xs}
 for x in map(align,keypoints):pts.update({(x,-16),(x,16),(-x,0),(0,x),(0,-x),(x,x),(-x,-x)})
 points[dim]=sorted(pts)
expected=[(seed,dim,x,z) for seed in (42,1337) for dim,points_ in points.items() for x,z in points_]
assert len(set(expected))==len(expected);args=[str(v) for q in expected for v in q]
conditions=[('control',[]),('farlands_debug',['-DMC_DEBUG_ENABLED','-DMC_DEBUG_ENABLE_FARLANDS'])]
rows=[];receipt=[]
for cond,flags in conditions:
 d=outdir/cond;d.mkdir(exist_ok=True);t=time.monotonic();r=subprocess.run([str(java),'-Xmx640m','-XX:ActiveProcessorCount=2',*flags,'-cp',cp,'ModernNativeProtoChunkSweep',str(d),*args],cwd=d,capture_output=True,text=True,timeout=300);log=d/'run.log';log.write_text(r.stdout+'\n--- STDERR ---\n'+r.stderr);assert r.returncode==0,r.stderr[-4000:];lines=r.stdout.splitlines();state={};perf={};frows=[]
 for ln in lines:
  if ln.startswith('STATE_ID,'):
   _,sid,name=ln.split(',');state[int(sid)]=name
  elif ln.startswith('PROTO_PERF,'):
   _,seed,dim,x,z,fill,read=ln.split(',');perf[(int(seed),dim,int(x),int(z))]=(int(fill),int(read))
 assert len(state)==35723 and len(perf)==len(expected)
 for ln in lines:
  if not ln.startswith('PROTO_ROW,'):continue
  _,seed,dim,x,z,miny,h,solid,air,water,lava,lo,hi,voidcols,hash_,counts=ln.split(',');seed,x,z,miny,h,solid,air,water,lava,lo,hi,voidcols=map(int,(seed,x,z,miny,h,solid,air,water,lava,lo,hi,voidcols));f=d/f'{seed}_{dim}_{x}_{z}.states';raw=f.read_bytes();assert hashlib.sha256(raw).hexdigest()==hash_;vals=[state[k[0]] for k in struct.iter_unpack('>i',raw)];assert len(vals)==16*16*h; c=collections.Counter(vals);assert c=={k:int(v) for k,v in (q.split('=') for q in counts.split(';'))};hard={'minecraft:air','minecraft:water','minecraft:lava'};assert solid==sum(v for k,v in c.items() if k not in hard);assert air==c['minecraft:air'] and water==c['minecraft:water'] and lava==c['minecraft:lava'];tops=[max((miny+y for y,v in enumerate(vals[i*h:(i+1)*h]) if v not in hard),default=miny-1) for i in range(256)];assert (min(tops),max(tops),tops.count(miny-1))==(lo,hi,voidcols)
  fill,read=perf[(seed,dim,x,z)];frows.append(dict(condition=cond,seed=seed,dimension=dim,origin_x=x,origin_z=z,min_y=miny,height=h,solid=solid,air=air,water=water,lava=lava,min_top_y=lo,max_top_y=hi,columns_without_solids=voidcols,raw_sha256=hash_,raw_relative_path=str(f.relative_to(D)),block_counts=dict(c),native_fill_ns=fill,readback_export_ns=read))
 assert [(q['seed'],q['dimension'],q['origin_x'],q['origin_z']) for q in frows]==expected
 metadata=[ln for ln in lines if ln.startswith('PROTO_META,')];assert len(metadata)==1 and metadata[0].split(',')[1:3]==(['false','false'] if cond=='control' else ['true','true'])
 rows+=frows;receipt.append(dict(condition=cond,elapsed_seconds=time.monotonic()-t,rows=len(frows),blocks=sum(256*q['height'] for q in frows),log_sha256=hashlib.file_digest(log.open('rb'),'sha256').hexdigest(),native_meta=metadata))
 print(cond,len(frows),'native chunks,',round(receipt[-1]['elapsed_seconds'],2),'s',flush=True)
 # Save partial evidence durably even if second condition fails.
 (D/f'NATIVE_MODERN_PROTOCHUNK_SWEEP_{cond.upper()}.json').write_text(json.dumps(dict(scope='Native doFill only; no structures/surface/carve/full save or actual gameplay; exact normal registry, noise aquifer and native block arrays; native fill timing not fps.',run=receipt[-1],rows=frows),indent=2)+'\n')
(D/'NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json').write_text(json.dumps(dict(scope='Actual official 26.3-pre-2 native NoiseBasedChunkGenerator.doFill invoked on ProtoChunk using normal preset NoiseGeneratorSettings and native exact generator fluid picker, native Beardifier.EMPTY (structures excluded), Blender.empty. Native 16xH x16 block state arrays, height is noise settings not final world height. Before surface/carvers/structures/features/full save/loading/collision/graphics. Timings are native generation/readback only, not render FPS or stability. No interpolation/unsampled-coordinate claims.',java_source_sha256=hashlib.file_digest(src.open('rb'),'sha256').hexdigest(),script_sha256=hashlib.file_digest(pathlib.Path(__file__).open('rb'),'sha256').hexdigest(),official_server_sha256=ref['source_bundle_sha256'],rows=rows,runs=receipt),indent=2)+'\n');print(len(rows),'matched native chunks',sum(256*q['height'] for q in rows),'states',flush=True)
