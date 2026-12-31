#!/usr/bin/env python3
'''Verify direct native debug flag semantics in a bounded, tiny official class probe.
No game/server launch, gameplay, world creation, server config, or account action.
'''
import hashlib,json,pathlib,subprocess,os
D=pathlib.Path(__file__).resolve().parent
j=json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text()); java=D/j['java'];javac=java.with_name('javac')
ref=json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text()); cp=[]
for r in ref['classpath']:
 p=D/r['relative'];assert p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256'];cp.append(str(p))
classes=D/'probe_classes';classes.mkdir(exist_ok=True)
compile=subprocess.run([str(javac),'-d',str(classes),str(D/'FarlandsFlagProbe.java')],timeout=30,capture_output=True,text=True); assert compile.returncode==0,compile.stderr
cp=os.pathsep.join([str(classes),*cp]);rows=[]
for name,flags,debug,far,wrapped in [('baseline',[],False,False,1.),('debug_only',['-DMC_DEBUG_ENABLED'],True,False,1.),('farlands_only',['-DMC_DEBUG_ENABLE_FARLANDS'],False,False,1.),('both',['-DMC_DEBUG_ENABLED','-DMC_DEBUG_ENABLE_FARLANDS'],True,True,67_108_865.)]:
 cmd=[str(java),'-Xmx256m',*flags,'-cp',cp,'FarlandsFlagProbe'];r=subprocess.run(cmd,timeout=30,text=True,capture_output=True)
 print(name,r.returncode,r.stdout.strip(),r.stderr[-300:]);assert r.returncode==0,(name,r.stderr)
 out=json.loads(next(x.split(' ',1)[1] for x in r.stdout.splitlines() if x.startswith('PROBE_RESULT ')))
 assert (out['debug'],out['farlands'],out['wrapped'])==(debug,far,wrapped),(name,out)
 assert not out['game_started'] and not out['terrain_measured']
 rows.append({'condition':name,'flags':flags,'result':out})
receipt={'status':'4/4 direct native exact class invocation assertions passed; no game or terrain generated','official_server_bundle_sha256':ref['source_bundle_sha256'],'source_sha256':hashlib.file_digest((D/'FarlandsFlagProbe.java').open('rb'),'sha256').hexdigest(),'portable_java_sha256':hashlib.file_digest(java.open('rb'),'sha256').hexdigest(),'results':rows}
(D/'NATIVE_FLAG_PROBE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
