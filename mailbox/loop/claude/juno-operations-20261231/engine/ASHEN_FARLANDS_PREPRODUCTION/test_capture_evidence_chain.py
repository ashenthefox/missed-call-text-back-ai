from capture_evidence_chain import *
import copy,tempfile
with tempfile.TemporaryDirectory()as t:
 p=Path(t);a=p/'test_fixture_not_gameplay.bin';a.write_bytes(b'unit test placeholder only')
 d=header();event={'id':'S01_test_fixture','shot':'S01','timestamp_utc':'2026-12-30T00:00:00Z','kind':'failed_attempt_candidate','session_label':'test-only','build_label':'Beta 1.7.3','artifact_path':a.name,'artifact_sha256':sha(a.read_bytes()),'status':'recorded_unverified','declared_scope':'synthetic unit-test fixture, absolutely not gameplay'}
 d['events']=[seal(event,d['queue_sha256'])]
 assert validate(d,p)['accepted_native_captures']==0
 failed=[]
 for bad in ['path_escape','changed_file_digest','false_verified','wrong_build','wrong_queue','wrong_release','invalid_time','bad_previous','chain_tamper','duplicate','extra_metadata']:
  v=copy.deepcopy(d);r=v['events'][0]
  if bad=='path_escape':r['artifact_path']='../'+a.name
  elif bad=='changed_file_digest':r['artifact_sha256']='0'*64
  elif bad=='false_verified':r['status']='accepted'
  elif bad=='wrong_build':r['build_label']='26.3-pre-2'
  elif bad=='wrong_queue':v['queue_sha256']='0'*64
  elif bad=='wrong_release':v['release']='PUBLIC'
  elif bad=='invalid_time':r['timestamp_utc']='not-a-time'
  elif bad=='bad_previous':r['previous_sha256']='0'*64
  elif bad=='chain_tamper':r['declared_scope']='tamper'
  elif bad=='duplicate':v['events'].append(seal(event,r['event_sha256']))
  else:r['extra']='unexpected'
  if bad not in ('chain_tamper','duplicate'):r['event_sha256']=event_hash(r)
  try:validate(v,p)
  except (AssertionError,ValueError,TypeError):failed.append(bad)
  else:raise AssertionError(bad)
 assert len(failed)==11
 print(json.dumps({'unit_test_fixture_only':True,'negatives_rejected':failed,'native_captures_accepted':0},indent=2))
