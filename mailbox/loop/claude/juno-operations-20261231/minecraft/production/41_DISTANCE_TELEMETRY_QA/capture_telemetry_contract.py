"""Offline structural triage for future authorized actual renderer measurements.
Never simulates a client, modifies settings, launches capture or grants release.
"""
from pathlib import Path,PurePosixPath
from math import ceil,isfinite
import hashlib,json,statistics,argparse,sys
D=(8,12,16,24,32)
def require(x,m):
 if not x:raise ValueError(m)
def q_nearest(x,p):return sorted(x)[max(0,ceil(len(x)*p)-1)]
def summarize(samples):
 require(type(samples) is list and len(samples)>0 and all(type(t)in (int,float) and isfinite(t) and 0<t<=60000 for t in samples),'Invalid renderer samples')
 return {'frame_count':len(samples),'measured_elapsed_s':sum(samples)/1000,'median_ms':statistics.median(samples),'p95_ms':q_nearest(samples,.95),'p99_ms':q_nearest(samples,.99),'max_ms':max(samples),'over_250ms_count':sum(t>250 for t in samples)}
def safe(root,n):
 require(type(n)is str and ':'not in n and '\\'not in n,'Unsafe member');rel=PurePosixPath(n)
 require(not rel.is_absolute() and '..'not in rel.parts and rel.as_posix()==n,'Unsafe path')
 f=root/n;require(f.is_file() and f.resolve().is_relative_to(root.resolve()),'Missing or escaped evidence')
 for x in (f,*f.parents):
  if x==root:break
  require(not x.is_symlink(),'Redirected evidence')
 return f
def sha(f):
 h=hashlib.sha256()
 with f.open('rb')as r:
  while b:=r.read(1024*1024):h.update(b)
 return h.hexdigest()
def verify_refs(run,root):
 expected={'native_runtime_log','renderer_frame_log','load_start','load_end','capture_media'}
 refs=run.get('evidence_files',{})
 require(set(refs)==expected,'Missing native renderer/capture proof references')
 require(len({v['path'] for v in refs.values()})==5,'Evidence paths must be distinct')
 files={}
 for k,v in refs.items():
  files[k]=safe(root,v['path']);require(sha(files[k])==v['sha256'],'Evidence digest changed: '+k)
 # Native authentication is not established by JSON; require exact structural cross-links.
 def j(k):return json.loads(files[k].read_text())
 for k in ('native_runtime_log','renderer_frame_log','load_start','load_end'):
  d=j(k);require(d['scene_identity_sha256']==run['scene_identity_sha256'] and d['actual_effective_distance']==run['actual_effective_distance'],'Evidence scene/distance mismatch: '+k)
 log=j('renderer_frame_log')
 require(log['frame_time_source']=='actual_renderer_instrumentation' and log['renderer_frame_ms']==run['renderer_frame_ms'] and log['capture_media_sha256']==refs['capture_media']['sha256'],'Frame log linkage mismatch')
 lo,hi=j('load_start'),j('load_end')
 require(lo['load_complete'] is True and hi['load_complete'] is True and lo['native_loaded_set_sha256']==hi['native_loaded_set_sha256'],'Stable load set mismatch')
 require(j('native_runtime_log')['exact_build']=='26.3-pre-2','Runtime build mismatch')
def assess(doc,root=None):
 require(doc.get('schema')=='ASHEN_RENDERER_DISTANCE_TELEMETRY_HOLD_1' and doc.get('publication_allowed') is False,'Publication boundary')
 require(doc.get('exact_build')=='26.3-pre-2' and isinstance(doc.get('scene_identity_sha256'),str) and len(doc['scene_identity_sha256'])==64,'Wrong build/scene key')
 require(doc.get('study_origin')in ('future_actual_capture_candidate','synthetic_contract_test'),'Unknown sample origin')
 maxcap=doc.get('actual_supported_effective_cap');require(type(maxcap)is int and 2<=maxcap<=32,'Invalid effective cap')
 ids=set();rows=[];groups={d:[]for d in D}
 for run in doc.get('runs',[]):
  key=(run.get('radius'),run.get('replicate'));require(key[0]in D and type(key[1])is int and key[1]in (1,2)and key not in ids,'Duplicate/wrong radius replicate');ids.add(key)
  require(run.get('scene_identity_sha256')==doc['scene_identity_sha256'],'Unmatched scene/settings condition')
  state=run.get('state');require(state in ('measured','failed','unsupported','not_tested'),'Unrecognized state')
  if state!='measured':
   require(isinstance(run.get('reason'),str)and run['reason'],'Reason missing')
   if state=='unsupported':require(key[0]>maxcap,'Unsupported radius contradicts declared cap')
   rows.append({'radius':key[0],'replicate':key[1],'state':state,'reason':run['reason']});groups[key[0]].append(False);continue
  require(key[0]<=maxcap and run['actual_effective_distance']==key[0],'Requested/effective mismatch')
  require(run.get('frame_time_source')=='actual_renderer_instrumentation','Encoder timestamps are not renderer cadence')
  if doc['study_origin']=='future_actual_capture_candidate':require(root is not None,'No evidence root');verify_refs(run,root)
  m=summarize(run['renderer_frame_ms'])
  state_ok=run.get('native_load_complete')is True and run.get('native_load_stable')is True and run.get('corrupt_decoded_frames')==0 and run.get('crashed')is False
  passed=state_ok and m['measured_elapsed_s']>=30 and m['p95_ms']<=33.3 and m['max_ms']<=250
  groups[key[0]].append(passed);rows.append({'radius':key[0],'replicate':key[1],'state':'structural_pass_candidate'if passed else'failed_proposed_gate','statistics':m})
 passed=[d for d in D if len(groups[d])==2 and all(groups[d])]
 highest=max(passed)if passed else None
 untested_higher=[d for d in D if (highest is None or d>highest)and d<=maxcap and len(groups[d])<2]
 return {'status':'STRUCTURAL_TELEMETRY_TRIAGE_ONLY','sample_origin':doc['study_origin'],'per_run':rows,'two_replicate_structural_passes':passed,'highest_structural_tested_pass':highest,'higher_without_two_rows':untested_higher,'actual_native_client_authenticity_verified':False,'maximum_stable_render_verified':False,'publication_allowed':False,'note':'Actual later independent strict visual F03/F04 verification required; no global maximum or real renderer authenticity inferred.'}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--evidence-root',type=Path);a=p.parse_args()
 try:print(json.dumps(assess(json.loads(a.input.read_text()),a.evidence_root.resolve()if a.evidence_root else None),indent=2));return 0
 except (ValueError,TypeError,KeyError,OSError) as e:print(json.dumps({'status':'HOLD_INVALID_TELEMETRY','publication_allowed':False,'problem':str(e)}),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
