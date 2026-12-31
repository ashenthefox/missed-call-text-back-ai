"""Read-only source candidate pairing. No actual client acceptance or automatic publication."""
from pathlib import Path
import hashlib,json,re,math,sys
P=Path(__file__).resolve().parent
FORMAT='ASHEN_PAIRED_CAPTURE_CANDIDATE_V1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def empty():return {'format':FORMAT,'release':'HOLD','accepted_pairs':0,'pairs':[]}
def check_file(root,rel,h):
 assert type(rel)is str and not Path(rel).is_absolute() and '..' not in Path(rel).parts
 p=(root/rel).resolve();assert p.is_relative_to(root.resolve())and p.is_file() and re.fullmatch('[0-9a-f]{64}',h) and sha(p)==h;return p
def number(x):return type(x)in(int,float) and math.isfinite(x)
def validate(d,root):
 assert set(d)=={'format','release','accepted_pairs','pairs'} and d['format']==FORMAT and d['release']=='HOLD' and d['accepted_pairs']==0
 seen=set()
 for pair in d['pairs']:
  assert set(pair)=={'id','build','seed','dimension','target','anchors','tolerance_seconds','prediction','observers'}
  assert pair['id'] not in seen and re.fullmatch('[A-Za-z0-9_-]{1,80}',pair['id']);seen.add(pair['id'])
  assert pair['build'] and type(pair['seed'])is int and type(pair['dimension']) is str and pair['dimension']
  assert isinstance(pair['target'],list) and len(pair['target'])==3 and all(type(x)is int for x in pair['target'])
  A=pair['anchors'];assert len(A)==2 and all(type(x)is str and x for x in A) and A[0]!=A[1]
  tol=pair['tolerance_seconds'];assert number(tol)and 0<tol<=2
  assert isinstance(pair['prediction'],str)and pair['prediction'].strip()
  assert len(pair['observers'])==2
  u,v=pair['observers'];assert u['session_label']!=v['session_label'] and u['artifact_sha256']!=v['artifact_sha256']
  for obs in (u,v):
   assert set(obs)=={'session_label','artifact_path','artifact_sha256','declared_scope','state','build','seed','dimension','target','local_span_seconds','anchors'}
   assert obs['session_label'] and obs['declared_scope']=='genuine_client_capture_candidate' and obs['state']=='recorded_unverified'
   assert all(obs[k]==pair[k]for k in ('build','seed','dimension','target'))
   check_file(root,obs['artifact_path'],obs['artifact_sha256'])
   sp=obs['local_span_seconds'];assert len(sp)==2 and all(number(x) for x in sp) and 0<=sp[0]<sp[1]
   a=obs['anchors'];assert len(a)==2 and [x['label'] for x in a]==A
   assert all(set(x)=={'label','local_seconds'} and number(x['local_seconds'])for x in a)
   assert sp[0]<=a[0]['local_seconds']<a[1]['local_seconds']<=sp[1]
  span=lambda o:o['anchors'][1]['local_seconds']-o['anchors'][0]['local_seconds']
  assert abs(span(u)-span(v))<=tol
 return {'candidate_pairs':len(seen),'accepted_real_pairs':0,'release':'HOLD','scope':'Local file SHA and declared source alignment only; no independent recording, audiovisual authenticity, or true synchronization certification.'}
if __name__=='__main__':
 print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_text()),Path(sys.argv[2])),indent=2))
