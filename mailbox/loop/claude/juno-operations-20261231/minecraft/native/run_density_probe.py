#!/usr/bin/env python3
'''Direct bounded diagnostic of pinned native final-density function (no generated worlds or gameplay).'''
import pathlib,json,hashlib,os,subprocess,sys,time,csv
D=pathlib.Path(__file__).resolve().parent; j=json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text()); java=D/j['java'];javac=java.with_name('javac');ref=json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text());cp=[]
for r in ref['classpath']:
 p=D/r['relative'];assert p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256'];cp.append(str(p))
classes=D/'probe_classes';classes.mkdir(exist_ok=True);cp=os.pathsep.join([str(classes),*cp]); c=subprocess.run([str(javac),'-cp',cp,'-d',str(classes),str(D/'FarlandsDensityProbe.java')],timeout=30,capture_output=True,text=True);assert c.returncode==0,c.stderr
outdir=D/'native_density_attempt';outdir.mkdir(exist_ok=True)
rows=[]; metadata=[]
for cond,flags in [('control',[]),('farlands_debug',['-DMC_DEBUG_ENABLED','-DMC_DEBUG_ENABLE_FARLANDS'])]:
 path=outdir/(cond+'_seed42.log'); start=time.monotonic()
 # Java class initialization/registry bootstrap only; never server main, client main, world or auth.
 r=subprocess.run([str(java),'-Xmx640m','-XX:ActiveProcessorCount=2',*flags,'-cp',cp,'FarlandsDensityProbe','42'],cwd=outdir,timeout=120,capture_output=True,text=True)
 path.write_text(r.stdout+'\n--- STDERR ---\n'+r.stderr); print(cond,r.returncode,'seconds',round(time.monotonic()-start,2),flush=True)
 if r.returncode: print(r.stdout[-1000:]);print(r.stderr[-1500:]);sys.exit(r.returncode)
 found=[]
 for l in r.stdout.splitlines():
  if 'PROBE_META,' in l: metadata.append((cond,l.split('PROBE_META,',1)[1]))
  if 'PROBE_ROW,' in l:
   cols=l.split('PROBE_ROW,',1)[1].split(',');assert len(cols)==8;seed,dim,x,n,pos,nf,mini,maxi=cols;found.append(dict(condition=cond,seed=int(seed),dimension=dim,x=int(x),sample_points=int(n),positive_final_density_count=int(pos),nonfinite_final_density_count=int(nf),finite_min=mini,finite_max=maxi))
 if len(found)!=36:raise RuntimeError(('wrong row count',len(found)))
 rows+=found
 assert len(metadata)>=1
p=D/'NATIVE_FINAL_DENSITY_DIAGNOSTIC_RECEIPT.json';p.write_text(json.dumps({'scope':'official native final density function; no chunk generation, block occupancy, images, game or server launch; cannot prove wall absent','server_bundle_sha256':ref['source_bundle_sha256'],'source_sha256':hashlib.file_digest((D/'FarlandsDensityProbe.java').open('rb'),'sha256').hexdigest(),'seed':42,'metadata':metadata,'rows':rows},indent=2)+'\n');print('NATIVE DENSITY DIAGNOSTIC',len(rows),'rows',sum(r['sample_points'] for r in rows),'pointwise evaluations')
