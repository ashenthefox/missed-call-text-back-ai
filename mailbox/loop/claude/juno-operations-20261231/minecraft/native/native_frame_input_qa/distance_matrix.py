#!/usr/bin/env python3
"""Predeclared replicated candidate sweep on authorized native observer logs. No launch/change settings."""
import argparse,json,pathlib,random
from audit import verify,Hold
P=pathlib.Path
def design(candidates,seed=26302):
 r=random.Random(seed);seq=[]
 for i in range(3):
  a=list(candidates);r.shuffle(a);seq.extend({'replicate':i+1,'distance':d} for d in a)
 return seq
def evaluate(schedule,logs,fixture=False,thresholds=None):
 thresholds=thresholds or {'mean_fps_min':45,'p95_interval_ms_max':33.4,'p99_interval_ms_max':50,'max_interval_ms_max':100}
 if len(schedule)!=len(logs):raise Hold('complete predeclared sweep required; do not silently drop trials')
 if any(q['replicate'] not in (1,2,3) for q in schedule):raise Hold('invalid replicate')
 candidates=sorted({q['distance'] for q in schedule})
 if schedule!=design(candidates):raise Hold('schedule does not match predeclared randomized order')
 allrows=[];lock=None
 for idx,(q,path) in enumerate(zip(schedule,logs)):
  try:
   a=verify(P(path),fixture)
   if a['distance']!=q['distance']:raise Hold('distance does not match schedule')
   fixed=(a['scene'],a['native_target_size'],a['configured_fov_values'],a['configured_simulation_distances'])
   if len(fixed[2])!=1 or len(fixed[3])!=1:raise Hold('FOV or simulation settings changed')
   if lock is None:lock=fixed
   if lock!=fixed:raise Hold('scene or fixed options not matched')
   p=a['frame_interval_ms'];ok=(a['fps_mean_present']>=thresholds['mean_fps_min'] and p['p95']<=thresholds['p95_interval_ms_max'] and p['p99']<=thresholds['p99_interval_ms_max'] and p['max']<=thresholds['max_interval_ms_max'])
   allrows.append({**q,'trial_index':idx,'status':'PASS_PRESENT_PACING_CANDIDATE' if ok else 'FAIL_PRESENT_PACING','telemetry_sha256':a['telemetry_sha256'],'stats':p,'mean_fps':a['fps_mean_present'],'input_candidate':a['benchmark_candidate']})
  except (Hold,ValueError,OSError,KeyError,TypeError) as e:allrows.append({**q,'trial_index':idx,'status':'UNKNOWN_OR_FAILED_OBSERVATION','reason':str(e)})
 good=[d for d in candidates if sum(x['distance']==d and x['status']=='PASS_PRESENT_PACING_CANDIDATE' for x in allrows)==3]
 contiguous=[] # do not imply tested maximum if any smaller scheduled distance failed
 for d in candidates:
  if d not in good:break
  contiguous.append(d)
 return {'scope':'synthetic fixture only' if fixture else 'reported native present pacing under one matched isolated scene, not universal max, native authenticity, visual horizon or clip proof','synthetic_fixture':fixture,'thresholds':thresholds,'trials':allrows,'candidates_passing_all_three':good,'highest_contiguous_passing_tested_candidate':max(contiguous) if contiguous else None,'actual_native_client_certified':False,'release_authorized':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--design',action='store_true');p.add_argument('--max-heap-bytes',type=int,default=1_000_000_000);p.add_argument('--manifest',type=P);p.add_argument('--fixture',action='store_true');a=p.parse_args()
 if a.design:print(json.dumps(design([2,4,8,12,16]+([24,32] if a.max_heap_bytes>=1_000_000_000 else [])),indent=2))
 elif a.manifest:
  m=json.loads(a.manifest.read_text());print(json.dumps(evaluate(m['schedule'],m['telemetry_logs'],a.fixture),indent=2))
 else:p.error('design or manifest required')
