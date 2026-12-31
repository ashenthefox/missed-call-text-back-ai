import copy,unittest
from capture_telemetry_contract import assess
def base():
 key='1'*64
 run={'radius':16,'replicate':1,'scene_identity_sha256':key,'state':'measured','actual_effective_distance':16,'frame_time_source':'actual_renderer_instrumentation','renderer_frame_ms':[25.0]*1200,'native_load_complete':True,'native_load_stable':True,'corrupt_decoded_frames':0,'crashed':False}
 return {'schema':'ASHEN_RENDERER_DISTANCE_TELEMETRY_HOLD_1','publication_allowed':False,'exact_build':'26.3-pre-2','scene_identity_sha256':key,'study_origin':'synthetic_contract_test','actual_supported_effective_cap':32,'runs':[run,{**run,'replicate':2}]}
class GateTests(unittest.TestCase):
 def test_good_synthetic_never_certifies(self):
  r=assess(base());self.assertEqual(r['highest_structural_tested_pass'],16);self.assertEqual(r['higher_without_two_rows'],[24,32]);self.assertFalse(r['maximum_stable_render_verified']);self.assertFalse(r['publication_allowed'])
 def test_one_run(self):
  d=base();d['runs'].pop();self.assertIsNone(assess(d)['highest_structural_tested_pass'])
 def test_encoder_not_renderer(self):
  d=base();d['runs'][0]['frame_time_source']='encoder_pts'
  with self.assertRaises(ValueError):assess(d)
 def test_unmatched(self):
  d=base();d['runs'][0]['scene_identity_sha256']='2'*64
  with self.assertRaises(ValueError):assess(d)
 def test_stall(self):
  d=base();d['runs'][0]['renderer_frame_ms']=[25.0]*1199+[300.0];self.assertIsNone(assess(d)['highest_structural_tested_pass'])
 def test_p95(self):
  d=base();d['runs'][0]['renderer_frame_ms']=[40.0]*1000;self.assertIsNone(assess(d)['highest_structural_tested_pass'])
 def test_short(self):
  d=base();d['runs'][0]['renderer_frame_ms']=[25.0]*100;self.assertIsNone(assess(d)['highest_structural_tested_pass'])
 def test_unsupported(self):
  d=base();d['actual_supported_effective_cap']=12
  with self.assertRaises(ValueError):assess(d)
 def test_duplicate(self):
  d=base();d['runs'][1]['replicate']=1
  with self.assertRaises(ValueError):assess(d)
 def test_fake_actual_no_root(self):
  d=base();d['study_origin']='future_actual_capture_candidate'
  with self.assertRaises(ValueError):assess(d)
 def test_unstable_load(self):
  d=base();d['runs'][1]['native_load_stable']=False;self.assertIsNone(assess(d)['highest_structural_tested_pass'])
 def test_promotion(self):
  d=base();d['publication_allowed']=True
  with self.assertRaises(ValueError):assess(d)
if __name__=='__main__':unittest.main(verbosity=2)
