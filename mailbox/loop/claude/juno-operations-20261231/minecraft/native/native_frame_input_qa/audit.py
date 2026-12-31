#!/usr/bin/env python3
"""Strict bounded observer/clip QA. Never certifies authentication or game authenticity from self-reported logs."""
import argparse,collections,hashlib,json,math,pathlib,statistics,subprocess,sys
P=pathlib.Path;SHA='f5ec060c533e6dd77bd906aac77aee9c0cb515f1b1da8304925765f65923824b'
class Hold(ValueError):pass
def need(b,m):
 if not b:raise Hold(m)
def pct(xs,q):
 a=sorted(xs);return a[max(0,math.ceil(q*len(a))-1)]
def num(x):return type(x) in (int,float) and math.isfinite(x)
def integer(x):return type(x) is int
def angular(a,b):return abs(math.remainder(a-b,360.0))
def pose_delta(a,b):return max(angular(a[3],b[3]),abs(a[4]-b[4]))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(log,fixture=False):
 need(log.stat().st_size<64_000_000,'telemetry too large')
 rows=[json.loads(x) for x in log.read_text().splitlines() if x.strip()];need(len(rows)>2,'empty telemetry')
 a=rows[0];e=rows[-1]
 need(a.get('event')=='armed' and e.get('event')=='end','missing terminal boundaries')
 need(a.get('synthetic_fixture') is fixture,'fixture labeling mismatch (never promote synthetic data)')
 need(a.get('build')=='26.3-pre-2' and a.get('official_runtime_client_sha256')==SHA,'wrong reported client identity')
 need(type(a.get('debug_farlands')) is bool and integer(a.get('seed')) and a.get('dimension') in ('minecraft:overworld','minecraft:the_nether','minecraft:the_end'),'scene identity invalid')
 distance=a.get('distance');heap=a.get('max_heap_bytes');dur=a.get('duration_seconds')
 need(integer(heap) and heap>0 and integer(distance) and 2<=distance<=(32 if heap>=1_000_000_000 else 16),'native option range exceeded')
 need(integer(dur) and 5<=dur<=45,'plan duration invalid')
 pose=a.get('camera');need(isinstance(pose,list) and len(pose)==5 and all(num(x) for x in pose),'invalid anchor pose')
 for i,r in enumerate(rows):
  need(r.get('seq')==i and integer(r.get('mono_ns')),'sequence or clock invalid')
  if i:need(r['mono_ns']>=rows[i-1]['mono_ns'],'clock backwards')
 need(e.get('status')=='OBSERVATION_COMPLETE_EXTERNAL_QA_REQUIRED','observer did not finish cleanly')
 need(dur*1e9<=e['mono_ns']-a['mono_ns']<=(dur+.5)*1e9,'actual measured duration invalid')
 frames=[];inputs=[];last=a['mono_ns'];dims=None
 for r in rows[1:-1]:
  if r.get('event')=='native_present_return':
   need(r.get('frame_id')==len(frames) and integer(r.get('interval_ns')) and r['interval_ns']==r['mono_ns']-last,'present interval mismatch')
   last=r['mono_ns'];need(r.get('configured_distance')==distance==r.get('effective_distance'),'distance changed')
   need(r.get('renderer_all_sections_ready') is True and integer(r.get('loaded_chunks')) and r['loaded_chunks']>0 and integer(r.get('visible_sections')) and r['visible_sections']>0,'native readiness lost')
   need(integer(r.get('native_frame_time_ns')) and r['native_frame_time_ns']>=0,'invalid native frame timer')
   cam=r.get('camera');need(isinstance(cam,list) and len(cam)==5 and all(num(x) for x in cam) and all(abs(x-y)<=.25 for x,y in zip(cam[:3],pose[:3])),'camera moved out of isolated anchor')
   need(-90<=cam[4]<=90,'invalid camera pitch')
   cfg=r.get('configured_fov_degrees');eff=r.get('projection_vertical_fov_degrees');m11=r.get('projection_m11');live=r.get('live_camera_fov_degrees')
   need(integer(cfg) and 30<=cfg<=110 and num(eff) and 0<eff<180 and num(m11) and m11 !=0 and num(live) and 0<live<180,'invalid FOV')
   need(abs(eff-math.degrees(2*math.atan(1/abs(m11))))<1e-4,'projection FOV mismatch')
   sim=r.get('configured_simulation_distance');need(integer(sim) and 2<=sim<=(32 if heap>=1_000_000_000 else 16),'invalid simulation distance')
   size=r.get('native_target_size');need(isinstance(size,list) and len(size)==2 and all(integer(x) and x>0 for x in size),'invalid native target dimensions')
   if dims is None:dims=size
   need(dims==size,'native target changed');frames.append(r)
  elif r.get('event')=='accepted_relative_mouse':
   need(r.get('input_id')==len(inputs) and all(num(r.get(k)) for k in ('dx','dy')) and (r['dx']!=0 or r['dy']!=0),'invalid accepted input');inputs.append(r)
  else:raise Hold('unknown event')
 need(e.get('frames')==len(frames) and e.get('inputs')==len(inputs) and len(frames)>=90,'terminal count mismatch or too few real present samples')
 intervals=[(f['mono_ns']-g['mono_ns'])/1e6 for g,f in zip(frames,frames[1:])];need(all(x>0 for x in intervals),'duplicate present time')
 span=(frames[-1]['mono_ns']-frames[0]['mono_ns'])/1e9;need(span>=dur-.5,'missing start/end native present coverage')
 groups=[]
 for i in inputs:
  if not groups or (i['mono_ns']-groups[-1][-1]['mono_ns'])>100_000_000:groups.append([])
  groups[-1].append(i)
 measurements=[];ambiguous=[]
 for gi,g in enumerate(groups):
  t=g[0]['mono_ns'];quiet=[f for f in frames if t-300_000_000<=f['mono_ns']<t]
  if not quiet or t-quiet[-1]['mono_ns']>100_000_000 or t-quiet[0]['mono_ns']<200_000_000 or max(pose_delta(f['camera'],quiet[-1]['camera']) for f in quiet)>.05:
   ambiguous.append({'group':gi,'reason':'no stable quiet pre-input sampled pose'});continue
  if g[-1]['mono_ns']-t>250_000_000 or (gi+1<len(groups) and groups[gi+1][0]['mono_ns']-t<500_000_000):
   ambiguous.append({'group':gi,'reason':'overlapping/long input gesture'});continue
  response=next((f for f in frames if t<=f['mono_ns']<=t+500_000_000 and pose_delta(f['camera'],quiet[-1]['camera'])>=.1),None)
  if response is None:ambiguous.append({'group':gi,'reason':'no >=0.1 degree camera response within 500ms'});continue
  measurements.append({'group':gi,'input_id':g[0]['input_id'],'accepted_events':len(g),'present_frame':response['frame_id'],'callback_to_present_return_ms':(response['mono_ns']-t)/1e6,'camera_change_degrees':pose_delta(response['camera'],quiet[-1]['camera'])})
 latency=[m['callback_to_present_return_ms'] for m in measurements]
 return {'scope':'synthetic fixture only' if fixture else 'self-reported isolated native callback-to-GPU-present-return candidate; not authentication, photon, remote, motion-to-pixel, or full chunk verification','synthetic_fixture':fixture,'telemetry_sha256':sha(log),'distance':distance,'scene':{'seed':a['seed'],'dimension':a['dimension'],'debug_farlands':a['debug_farlands'],'camera':pose},'native_target_size':dims,'configured_fov_values':sorted({f['configured_fov_degrees'] for f in frames}),'configured_simulation_distances':sorted({f['configured_simulation_distance'] for f in frames}),'frames':len(frames),'observed_seconds':span,'fps_mean_present':(len(frames)-1)/span,'frame_interval_ms':{'median':statistics.median(intervals),'p95':pct(intervals,.95),'p99':pct(intervals,.99),'max':max(intervals),'over_50ms':sum(x>50 for x in intervals),'over_100ms':sum(x>100 for x in intervals)},'input_groups':len(groups),'responded_groups':measurements,'ambiguous_groups':ambiguous,'latency_summary_ms':{'median':statistics.median(latency),'p95':pct(latency,.95),'max':max(latency)} if latency else None,'benchmark_candidate':len(measurements)>=5 and not ambiguous,'native_visible_frame_certified':False,'release_authorized':False}
def run(args):
 r=subprocess.run(args,capture_output=True,text=True,timeout=120);need(r.returncode==0,'media tool failed: '+r.stderr[-300:]);return r.stdout
def verify_clip(path,expected_sha,dynamic=False):
 need(path.stat().st_size<=2_000_000_000 and sha(path)==expected_sha,'clip hash/size mismatch')
 q=json.loads(run(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=codec_name,width,height,time_base:frame=best_effort_timestamp_time,pkt_duration_time','-of','json',str(path)]))
 need(len(q.get('streams',[]))==1,'missing video');s=q['streams'][0]
 pts=[float(f['best_effort_timestamp_time']) for f in q.get('frames',[])];need(len(pts)>=2 and all(math.isfinite(x) for x in pts),'invalid clip PTS')
 gaps=[b-a for a,b in zip(pts,pts[1:])];need(all(x>0 for x in gaps),'duplicate/nonmonotonic clip PTS')
 decoded=run(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-an','-fps_mode','passthrough','-f','framehash','-hash','sha256','-'])
 hs=[x.split(',')[-1].strip() for x in decoded.splitlines() if x and not x.startswith('#')]
 need(len(hs)==len(pts),'fully decoded frame count mismatch')
 duplicate=sum(a==b for a,b in zip(hs,hs[1:]));runmax=1;r=1
 for a,b in zip(hs,hs[1:]):
  r=r+1 if a==b else 1;runmax=max(runmax,r)
 med=statistics.median(gaps);maxgap=max(gaps)
 return {'scope':'continuity of supplied encoded video only; no independent native authenticity or observer synchronization; stationary views can legitimately repeat','sha256':expected_sha,'width':s['width'],'height':s['height'],'codec':s['codec_name'],'frames':len(pts),'duration_pts_seconds':pts[-1]-pts[0],'median_pts_gap_ms':med*1000,'max_pts_gap_ms':maxgap*1000,'gap_over_1_5x_median':sum(x>1.5*med for x in gaps),'exact_adjacent_duplicate_frames':duplicate,'max_identical_frame_run':runmax,'continuity_candidate':pts[-1]-pts[0]>=3 and maxgap<=max(.1,2.0*med) and (not dynamic or duplicate/len(hs)<=.05),'input_to_clip_clock_sync_certified':False}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('telemetry',type=P);ap.add_argument('--fixture',action='store_true');ap.add_argument('--clip',type=P);ap.add_argument('--clip-sha');ap.add_argument('--dynamic-clip',action='store_true');ap.add_argument('--out',type=P);a=ap.parse_args()
 try:
  result=verify(a.telemetry,a.fixture)
  if a.clip:
   need(a.clip_sha is not None,'clip SHA required');result['clip']=verify_clip(a.clip,a.clip_sha,a.dynamic_clip)
  result['actual_gameplay_certified']=False
 except (Hold,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as e:print(json.dumps({'status':'HOLD','reason':str(e)}));sys.exit(2)
 txt=json.dumps(result,indent=2)+'\n'
 if a.out:a.out.write_text(txt)
 print(txt)
