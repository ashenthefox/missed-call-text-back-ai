#!/usr/bin/env python3
'''Replay actual Beta unmodified generator under official portable Java8, compare exact prior native bytes; no client launch/auth.'''
import pathlib,json,subprocess,hashlib,time
D=pathlib.Path(__file__).resolve().parent;j=json.load(open(D/'NATIVE_BETA_PORTABLE_JRE8_RECEIPT.json'));java=D/j['java_relative_path'];receipt=json.load(open(D/'NATIVE_BETA_CHUNK_DIAGNOSTIC_RECEIPT.json'));src=D/'BetaNativeChunkProbe.java';jar=D/'downloaded_binaries/b1.7.3-client.jar';assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==receipt['java_source_sha256'];assert hashlib.file_digest(jar.open('rb'),'sha256').hexdigest()==receipt['jar_sha256'];J25=D/json.load(open(D/'JDK25_PORTABLE_RECEIPT.json'))['java'];c=subprocess.run([str(J25.with_name('javac')),'--release','8','-cp',str(jar),'-d',str(D/'probe_classes'),str(src)],capture_output=True,text=True,timeout=30);assert c.returncode==0,c.stderr
rows=[];dest=D/'native_beta_java8_replay';dest.mkdir(exist_ok=True)
for seed in (42,1337):
 subset=[q for q in receipt['rows']if q['seed']==seed];args=[str(v)for q in subset for v in(q['origin_block_x'],q['origin_block_z'])];t=time.monotonic();r=subprocess.run([str(java),'-Xmx384m','-cp',f'{D/"probe_classes"}:{jar}','BetaNativeChunkProbe',str(seed),str(dest),*args],cwd=dest,capture_output=True,text=True,timeout=120);(dest/f'seed{seed}.log').write_text(r.stdout+'\n--- STDERR ---\n'+r.stderr);assert r.returncode==0,r.stderr
 same=0;different=[]
 for q in subset:
  b=(dest/f'{seed}_{q["chunk_x"]}_{q["chunk_z"]}.bin').read_bytes();h=hashlib.sha256(b).hexdigest();assert len(b)==32768
  if h==q['raw_sha256']:same+=1
  else:different.append([q['chunk_x'],q['chunk_z'],q['raw_sha256'],h])
 rows.append({'seed':seed,'count':len(subset),'exact_byte_identical':same,'different':different,'seconds':time.monotonic()-t});print(seed,same,'of',len(subset),'native chunks identical',flush=True)
report={'scope':'Official Beta1.7.3 exact native generator direct in-memory class invocation, Java8 target runtime as official launcher manifest requires. Compared against prior Java25 probe bytes. No game launch, login, visual/player, or full world population.','runtime_release':j['release'],'runtime_archive_sha256':j['archive_sha256'],'beta_client_sha256':receipt['jar_sha256'],'rows':rows,'all_identical':all(r['exact_byte_identical']==r['count']for r in rows)};(D/'NATIVE_BETA_JAVA8_REPLAY_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');assert report['all_identical'],'native runtime mismatch'
