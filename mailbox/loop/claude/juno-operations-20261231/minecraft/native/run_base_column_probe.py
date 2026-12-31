#!/usr/bin/env python3
'''Native exact normal-preset getBaseColumn diagnostic. No client/server/world launch.'''
import pathlib,json,hashlib,os,subprocess,sys,time
D=pathlib.Path(__file__).resolve().parent; j=json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text());java=D/j['java'];javac=java.with_name('javac');ref=json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text());cp=[]
for r in ref['classpath']:
 p=D/r['relative'];assert p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256'];cp.append(str(p))
classes=D/'probe_classes';classes.mkdir(exist_ok=True);cp=os.pathsep.join([str(classes),*cp]); c=subprocess.run([str(javac),'-cp',cp,'-d',str(classes),str(D/'FarlandsBaseColumnProbe.java')],timeout=30,capture_output=True,text=True);assert c.returncode==0,c.stderr
outdir=D/'native_base_column_attempt';outdir.mkdir(exist_ok=True);rows=[];metadata=[]
for cond,flags in [('control',[]),('farlands_debug',['-DMC_DEBUG_ENABLED','-DMC_DEBUG_ENABLE_FARLANDS'])]:
 path=outdir/(cond+'_seed42.log');start=time.monotonic();r=subprocess.run([str(java),'-Xmx640m','-XX:ActiveProcessorCount=2',*flags,'-cp',cp,'FarlandsBaseColumnProbe','42'],cwd=outdir,timeout=150,capture_output=True,text=True);path.write_text(r.stdout+'\n--- STDERR ---\n'+r.stderr);print(cond,r.returncode,'seconds',round(time.monotonic()-start,2),flush=True)
 if r.returncode:print(r.stdout[-1500:]);print(r.stderr[-3000:]);sys.exit(r.returncode)
 found=[]
 for line in r.stdout.splitlines():
  if 'COLUMN_META,' in line:metadata.append((cond,line.split('COLUMN_META,',1)[1]))
  if 'COLUMN_ROW,' in line:
   cols=line.split('COLUMN_ROW,',1)[1].split(',');assert len(cols)==13;seed,dim,x,z,mn,h,air,water,lava,other,lo,hi,counts=cols;counts={k:int(v) for k,v in (q.split('=') for q in counts.split(';'))};assert sum(counts.values())==int(h)==sum(map(int,(air,water,lava,other)))
   found.append(dict(condition=cond,seed=int(seed),dimension=dim,x=int(x),z=int(z),min_y=int(mn),height=int(h),air=int(air),water=int(water),lava=int(lava),non_air_nonfluid=int(other),lowest_non_air_nonfluid_y=None if lo=='none' else int(lo),highest_non_air_nonfluid_y=None if hi=='none' else int(hi),by_block=counts))
 assert len(found)==108,(cond,len(found));rows+=found
p=D/'NATIVE_BASE_COLUMN_DIAGNOSTIC_RECEIPT.json';p.write_text(json.dumps({'scope':'exact normal-preset getBaseColumn native base terrain block queries; no final surface, feature, structure passes, generated chunk save, collision, imagery, client or server launch. Does not establish visual wall extent.','server_bundle_sha256':ref['source_bundle_sha256'],'source_sha256':hashlib.file_digest((D/'FarlandsBaseColumnProbe.java').open('rb'),'sha256').hexdigest(),'seed':42,'metadata':metadata,'rows':rows},indent=2)+'\n');print('NATIVE BASE COLUMN DIAGNOSTIC',len(rows),'columns',sum(q['height'] for q in rows),'returned block states',flush=True)
