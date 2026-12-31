from pathlib import Path
import copy,tempfile,json
from paired_capture_candidate_gate import validate,empty,sha,P
with tempfile.TemporaryDirectory() as td:
 root=Path(td);f=root/'synthetic_a.txt';g=root/'synthetic_b.txt';f.write_text('TEST DATA NOT PLAYBACK A');g.write_text('TEST DATA NOT PLAYBACK B')
 base={'build':'Beta 1.7.3','seed':42,'dimension':'overworld','target':[100,75,30]}
 def observer(label,file,offset):
  return {**base,'session_label':label,'artifact_path':file.name,'artifact_sha256':sha(file),'declared_scope':'genuine_client_capture_candidate','state':'recorded_unverified','local_span_seconds':[offset,offset+12],'anchors':[{'label':'A','local_seconds':offset+1},{'label':'B','local_seconds':offset+8}]}
 d=empty();d['pairs']=[{**base,'id':'SYNTHETIC_TEST_ONLY','anchors':['A','B'],'tolerance_seconds':.15,'prediction':'test case only','observers':[observer('test_a',f,0),observer('test_b',g,100)]}]
 assert validate(d,root)['accepted_real_pairs']==0
 def obs(x):return x['pairs'][0]['observers'][1]
 tests={
 'duplicate_artifact':lambda x:obs(x).update(artifact_sha256=sha(f),artifact_path=f.name),
 'duplicate_session':lambda x:obs(x).update(session_label='test_a'),
 'wrong_seed':lambda x:obs(x).update(seed=43),
 'wrong_world':lambda x:obs(x).update(dimension='nether'),
 'wrong_target':lambda x:obs(x).update(target=[1,2,3]),
 'wrong_build':lambda x:obs(x).update(build='modded'),
 'declared_reenactment':lambda x:obs(x).update(declared_scope='reenactment'),
 'fake_verified':lambda x:obs(x).update(state='verified'),
 'wrong_hash':lambda x:obs(x).update(artifact_sha256='0'*64),
 'path_escape':lambda x:obs(x).update(artifact_path='../x'),
 'anchor_reversal':lambda x:obs(x)['anchors'].reverse(),
 'anchor_outside':lambda x:obs(x)['anchors'][1].update(local_seconds=120),
 'anchor_drift':lambda x:obs(x)['anchors'][1].update(local_seconds=109),
 'missing_observer':lambda x:x['pairs'][0]['observers'].pop(),
 'false_promotion':lambda x:x.update(accepted_pairs=1),
 'publication':lambda x:x.update(release='PUBLIC'),
 }
 for k,mut in tests.items():
  c=copy.deepcopy(d);mut(c)
  try:validate(c,root)
  except (AssertionError,KeyError,TypeError,ValueError):pass
  else:raise AssertionError(k)
 e=empty();assert validate(e,P)['candidate_pairs']==0
 (P/'PAIRED_CAPTURE_CANDIDATE_EMPTY_V1.json').write_text(json.dumps(e,indent=2)+'\n')
 (P/'PAIRED_CAPTURE_CANDIDATE_TEST_RECEIPT.json').write_text(json.dumps({'actual_pair_records':0,'accepted_pairs':0,'synthetic_pass_is_not_capture':True,'rejected_negative_tests':list(tests),'scope':'Temporary plain-text fixtures only exercise integrity, scope, and anchor arithmetic; no client recordings, no acceptance.'},indent=2)+'\n')
 print('16 negative controls, zero actual paired candidates')
