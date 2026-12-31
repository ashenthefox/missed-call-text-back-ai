#!/usr/bin/env python3
'''Native direct in-memory generator invocation; raw chunk arrays, not footage/player or full population. Every sample is labeled by exact native seed and native chunk coordinates. Uses authorized isolated exact Mojang Beta artifact already verified.''' 
import json,hashlib,pathlib,subprocess,time,sys
from collections import Counter
D=pathlib.Path(__file__).resolve().parent
jar=D/'downloaded_binaries/b1.7.3-client.jar';manifest=json.loads((D/'OFFICIAL_BETA_CLIENT_STATIC_RECEIPT.json').read_text());assert hashlib.file_digest(jar.open('rb'),'sha256').hexdigest()==manifest['sha256'];assert hashlib.file_digest(jar.open('rb'),'sha1').hexdigest()==manifest['sha1']
java=D/'jdk25_local/jdk-25.0.5.1+2/bin/java';javac=java.with_name('javac'); source=D/'BetaNativeChunkProbe.java'; dest=D/'probe_classes'; dest.mkdir(exist_ok=True)
r=subprocess.run([str(javac),'--release','8','-cp',str(jar),'-d',str(dest),str(source)],capture_output=True,text=True,timeout=30);assert r.returncode==0,r.stderr
cp=f'{dest}:{jar}';out=D/'native_beta_chunk_attempt';out.mkdir(exist_ok=True)
# exact chunk-aligned landmarks, interpolation-bracket and axes; outside historical exact player-domain separated.
xs=[0, 12_550_688,12_550_768,12_550_800,12_550_816,12_550_832,12_550_848,12_550_864,12_550_880,12_551_008,12_560_000,12_600_000,13_000_000,15_000_000,20_000_000,25_000_000,29_999_984,30_000_000,31_999_984,32_000_000]
points={(x,z) for x in xs for z in (-16,0,16)}
for x in (12_550_800,12_550_816,12_550_832,12_550_880,12_560_000,13_000_000,20_000_000,29_999_984):
 points.update({(-x,0),(0,x),(0,-x),(x,x),(-x,-x),(x,-x)})
points=sorted(points);assert all(x%16==z%16==0 for x,z in points)
rows=[];receipts=[]
for seed,ordered,tag in [(42,points,'run42'),(1337,points,'run1337'),(42,list(reversed(points)),'reverse42')]:
 run=out/tag;run.mkdir(exist_ok=True); t=time.monotonic();r=subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',cp,'BetaNativeChunkProbe',str(seed),str(run),*[str(v) for pt in ordered for v in pt]],cwd=out,capture_output=True,text=True,timeout=120);(out/(tag+'.log')).write_text(r.stdout+'\n--- STDERR ---\n'+r.stderr);assert r.returncode==0,r.stderr
 assert f'BETA_META,{seed},yf' in r.stdout
 subset=[]
 for ln in r.stdout.splitlines():
  if not ln.startswith('BETA_ROW,'):continue
  _,s,cx,cz,lo,hi,high,low,hash_,count_list=ln.split(',');s,cx,cz,lo,hi,high,low=map(int,(s,cx,cz,lo,hi,high,low));raw=(run/f'{s}_{cx}_{cz}.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==hash_ and len(raw)==32768
  counts={int(k):int(v) for k,v in (q.split('=') for q in count_list.split(';'))};assert Counter(raw)==counts
  hard={0,8,9,10,11};heights=[max((y for y in range(128) if raw[(x*16+z)*128+y] not in hard),default=-1) for x in range(16) for z in range(16)]
  assert (min(heights),max(heights),sum(v>=120 for v in heights),sum(v<40 for v in heights))==(lo,hi,high,low)
  assert (cx*16,cz*16) in points
  subset.append({'seed':s,'chunk_x':cx,'chunk_z':cz,'origin_block_x':cx*16,'origin_block_z':cz*16,'direct_generator_only_ge32m':max(abs(cx*16),abs(cz*16))>=32000000,'solid_top_min_y':lo,'solid_top_max_y':hi,'solid_top_ge120_count':high,'solid_top_lt40_count':low,'block_id_counts':counts,'raw_sha256':hash_,'raw_relative_path':str((run/f'{s}_{cx}_{cz}.bin').relative_to(D))})
 assert len(subset)==len(ordered)
 assert [(q['origin_block_x'],q['origin_block_z']) for q in subset]==ordered
 receipts.append({'tag':tag,'elapsed_seconds':time.monotonic()-t,'chunks':len(subset),'raw_block_bytes':32768*len(subset),'stdout_sha256':hashlib.sha256(r.stdout.encode()).hexdigest()})
 if tag=='reverse42':
  first={(q['chunk_x'],q['chunk_z']):q['raw_sha256'] for q in rows if q['seed']==42};assert first=={(q['chunk_x'],q['chunk_z']):q['raw_sha256'] for q in subset},'order sensitivity'
 else:rows.extend(subset)
 print(tag,len(subset),'native chunks',round(receipts[-1]['elapsed_seconds'],2),flush=True)
e={'scope':'Beta1.7.3 official unmodified client generator yf.b via direct in-memory normal dimension fd/xa; native 16x128x16 raw byte arrays after terrain/surface/carve passes and lighting call, before neighbor-dependent population; not world save, loaded player-accessible chunks, collision, graphics, or render distance. Direct coordinates outside historical player bounds are not evidence of gameplay reach. Seeds 42 and 1337; 100-ish sampled locations only, cannot prove infinity or universal end.','jar_sha256':manifest['sha256'],'java_source_sha256':hashlib.file_digest(source.open('rb'),'sha256').hexdigest(),'runner_source_sha256':hashlib.file_digest(pathlib.Path(__file__).open('rb'),'sha256').hexdigest(),'native_generator_class':'yf','reverse_run_seed42_byte_identical':True,'runs':receipts,'rows':rows}
(D/'NATIVE_BETA_CHUNK_DIAGNOSTIC_RECEIPT.json').write_text(json.dumps(e,indent=2)+'\n');print(len(rows),'unique seed-coordinate native chunk samples',len(rows)*32768,'raw bytes')
