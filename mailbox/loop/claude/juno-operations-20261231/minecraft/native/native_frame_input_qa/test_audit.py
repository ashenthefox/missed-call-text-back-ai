#!/usr/bin/env python3
"""Synthetic only; deliberately not gameplay."""
import copy,json,math,pathlib,tempfile,unittest,subprocess
from audit import *
def fixture():
 start=1_000_000_000;duration=8;dt=20_000_000
 rows=[{'event':'armed','seq':0,'mono_ns':start,'official_runtime_client_sha256':SHA,'build':'26.3-pre-2','seed':42,'dimension':'minecraft:overworld','debug_farlands':True,'distance':16,'duration_seconds':duration,'camera':[2820008.5,180.62,8.5,90,0],'synthetic_fixture':True,'max_heap_bytes':1_000_000_000}]
 gaps=[start+i*1_000_000_000+5_000_000 for i in range(1,7)];yaw=90;last=start;inp=0
 for i in range(400):
  t=start+(i+1)*dt
  while inp<len(gaps) and gaps[inp]<t:
   rows.append({'event':'accepted_relative_mouse','input_id':inp,'mono_ns':gaps[inp],'dx':3.5,'dy':0});yaw+=.5;inp+=1
  m11=1/math.tan(math.radians(70)/2)
  rows.append({'event':'native_present_return','frame_id':i,'mono_ns':t,'interval_ns':t-last,'native_frame_time_ns':dt,'configured_distance':16,'effective_distance':16,'configured_simulation_distance':12,'configured_fov_degrees':70,'live_camera_fov_degrees':70,'projection_vertical_fov_degrees':70,'projection_m11':m11,'camera':[2820008.5,180.62,8.5,yaw,0],'loaded_chunks':700,'visible_sections':1000,'renderer_all_sections_ready':True,'native_target_size':[320,180]});last=t
 rows.append({'event':'end','status':'OBSERVATION_COMPLETE_EXTERNAL_QA_REQUIRED','frames':400,'inputs':inp,'mono_ns':start+duration*1_000_000_000+5_000_000})
 for i,r in enumerate(rows):r['seq']=i
 return rows
class QATests(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.p=P(self.t.name)/'SYNTHETIC_FIXTURE.jsonl'
 def tearDown(self):self.t.cleanup()
 def run_rows(self,rows,flag=True):
  self.p.write_text('\n'.join(json.dumps(x) for x in rows)+'\n');return verify(self.p,flag)
 def check_hold(self,f):
  r=fixture();f(r)
  with self.assertRaises(Hold):self.run_rows(r)
 def test_good(self):
  q=self.run_rows(fixture());self.assertTrue(q['benchmark_candidate']);self.assertEqual(len(q['responded_groups']),6);self.assertEqual(q['latency_summary_ms']['median'],15)
 def test_fixture_never_actual(self):
  with self.assertRaises(Hold):self.run_rows(fixture(),False)
 def test_clock_backwards(self):self.check_hold(lambda r:r[2].update(mono_ns=0))
 def test_seq(self):self.check_hold(lambda r:r[3].update(seq=7))
 def test_distance(self):self.check_hold(lambda r:r[3].update(effective_distance=15))
 def test_heap_cap(self):self.check_hold(lambda r:r[0].update(distance=32,max_heap_bytes=999_999_999))
 def test_fov(self):self.check_hold(lambda r:r[2].update(projection_vertical_fov_degrees=71))
 def test_camera(self):self.check_hold(lambda r:r[2]['camera'].__setitem__(0,0))
 def test_status(self):self.check_hold(lambda r:r[-1].update(status='HOLD_SCENE_OR_READINESS_CHANGED'))
 def test_native_loading(self):self.check_hold(lambda r:r[1].update(renderer_all_sections_ready=False))
 def test_wrong_identity(self):self.check_hold(lambda r:r[0].update(official_runtime_client_sha256='x'))
 def test_duration(self):self.check_hold(lambda r:r[-1].update(mono_ns=r[-1]['mono_ns']+1_000_000_000))
 def test_interval(self):self.check_hold(lambda r:r[3].update(interval_ns=9))
 def test_no_response(self):
  r=fixture()
  for f in r:
   if f['event']=='native_present_return':f['camera'][3]=90
  q=self.run_rows(r);self.assertFalse(q['benchmark_candidate']);self.assertEqual(len(q['ambiguous_groups']),6)
 def test_two_clips(self):
  for dynamic,source in [(True,'testsrc2=size=160x90:rate=30:duration=4'),(False,'color=black:size=160x90:rate=30:duration=4')]:
   path=self.p.parent/('SYNTHETIC_DYNAMIC.mkv' if dynamic else 'SYNTHETIC_STATIC.mkv')
   r=subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',source,'-an','-c:v','ffv1',str(path)],capture_output=True)
   self.assertEqual(r.returncode,0,r.stderr)
   q=verify_clip(path,sha(path),True);self.assertEqual(q['frames'],120);self.assertEqual(q['continuity_candidate'],dynamic);self.assertFalse(q['input_to_clip_clock_sync_certified'])
   with self.assertRaises(Hold):verify_clip(path,'wrong')
if __name__=='__main__':unittest.main(verbosity=2)
