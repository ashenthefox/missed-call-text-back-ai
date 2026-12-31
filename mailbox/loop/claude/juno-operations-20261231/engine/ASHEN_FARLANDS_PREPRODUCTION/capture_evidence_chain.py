"""Source-only provenance ledger for later genuine native capture, never a runtime or acceptance gate."""
from pathlib import Path
import datetime as dt,hashlib,json,re,sys
P=Path(__file__).resolve().parent
QUEUE=P/'NATIVE_CAPTURE_QUEUE_V1.json'
W='ASHEN_NATIVE_CAPTURE_EVENT_CHAIN_V1'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def header(q=QUEUE):
 return {'format':W,'queue_sha256':sha(q.read_bytes()),'release':'HOLD','native_acceptance_by_this_ledger':False,'events':[]}
def event_hash(event):
 return sha(canonical({k:v for k,v in event.items()if k!='event_sha256'}))
def checked_file(root,relative,digest):
 assert isinstance(relative,str) and relative and not Path(relative).is_absolute()
 segments=Path(relative).parts;assert all(x not in ('.','..')for x in segments)
 q=(root/relative).resolve();assert q.is_relative_to(root.resolve()) and q.is_file()
 assert re.fullmatch(r'[0-9a-f]{64}',digest) and sha(q.read_bytes())==digest
 return q
def validate(d,root,queue=QUEUE):
 root=Path(root).resolve();q=json.loads(queue.read_text());allowed={r['shot']:r for r in q['capture_order']}
 assert set(d)=={'format','queue_sha256','release','native_acceptance_by_this_ledger','events'}
 assert d['format']==W and d['queue_sha256']==sha(queue.read_bytes()) and d['release']=='HOLD' and d['native_acceptance_by_this_ledger'] is False
 seen=set();prev=d['queue_sha256'];last=None
 for e in d['events']:
  assert set(e)=={'id','shot','timestamp_utc','kind','previous_sha256','event_sha256','session_label','build_label','artifact_path','artifact_sha256','status','declared_scope'}
  assert re.fullmatch(r'[A-Za-z0-9_-]{1,80}',e['id']) and e['id'] not in seen;seen.add(e['id'])
  assert e['shot']in allowed
  assert e['status']=='recorded_unverified' and e['kind']in ('genuine_client_capture_candidate','native_settings_log_candidate','native_loaded_region_candidate','actor_observation_candidate','failed_attempt_candidate')
  assert e['previous_sha256']==prev and e['event_sha256']==event_hash(e);prev=e['event_sha256']
  assert e['timestamp_utc'].endswith('Z')
  t=dt.datetime.fromisoformat(e['timestamp_utc'][:-1]+'+00:00');assert last is None or t>=last;last=t
  assert e['session_label'] and e['build_label'] and e['declared_scope']
  if allowed[e['shot']]['version_required'] in ('Beta 1.7.3','26.3-pre-2'):
   assert e['build_label']==allowed[e['shot']]['version_required']
  checked_file(root,e['artifact_path'],e['artifact_sha256'])
 return {'record_count':len(seen),'accepted_native_captures':0,'head_sha256':prev,'verified_file_chain':True,'scope':'Local exact bytes and event order only; not proof timestamp is true, native origin, authenticity, renderer stability or independent acceptance. Every event remains recorded_unverified.'}
def seal(e,prev):
 e=dict(e);e['previous_sha256']=prev;e['event_sha256']=event_hash(e);return e
if __name__=='__main__':
 if len(sys.argv)>1:
  f=Path(sys.argv[1]);root=Path(sys.argv[2]);print(json.dumps(validate(json.loads(f.read_text()),root),indent=2))
 else:
  d=header();o=P/'NATIVE_CAPTURE_EVENT_CHAIN_EMPTY_V1.json';o.write_text(json.dumps(d,indent=2)+'\n')
  print(json.dumps(validate(d,P),indent=2))
