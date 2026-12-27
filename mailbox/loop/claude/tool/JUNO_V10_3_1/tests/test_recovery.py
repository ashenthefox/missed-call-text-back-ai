import unittest,sys,tempfile,pathlib,os,subprocess,json,io,shutil,types,numpy as np
from unittest.mock import patch
from PIL import Image
from test_hardening import load
class Recovery(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.t.name);self.j=j=load()
  j.JUNO=self.p;j.ROOT=self.p/'ctl';j.ROOT.mkdir();j.LOG=j.ROOT/'log';j.W=self.p/'work';j.X=j.W/'shorts';j.X.mkdir(parents=True);j.log=lambda *_:None
 def tearDown(self):self.t.cleanup()
 def test_prefix_recovers_suffix(self):
  j=self.j;vo=j.X/'demo_vo';vo.mkdir();plan=j.X/'out';plan.mkdir();a=j.prep_artifacts('shoebilly','demo',vo)
  for paths in a.values():
   for p in paths:p.write_text(p.name)
  s={'source':'key','done':list(j.PREP_STEPS),'artifacts':{step:j.stage_hashes(paths) for step,paths in a.items()}}
  self.assertEqual(j.prep_prefix(s,'key',a),5);(vo/'words.json').write_text('corrupt');self.assertEqual(j.prep_prefix(s,'key',a),3)
  s['artifacts']['voice']=[];self.assertEqual(j.prep_prefix(s,'key',a),2)
  s['artifacts']['lines']=None;self.assertEqual(j.prep_prefix(s,'key',a),1)
  for bad in [None,[],{'source':'key','done':None},{'source':'key','done':['voice'],'artifacts':{}}]:self.assertEqual(j.prep_prefix(bad,'key',a),0)
 def test_chunk_coverage(self):
  j=self.j;c=j.ReadCoverage(2);key=('doc','edit',0,'a');raw='é'*120003
  for pos in (1,len(raw),len(raw)+1,-1):
   with self.assertRaises(RuntimeError):c.chunk(key,raw,pos)
  self.assertEqual(c.chunk(key,raw,0)[1],60000);self.assertFalse(c.complete(key,len(raw)))
  self.assertEqual(c.chunk(key,raw,60000)[1],120000);self.assertFalse(c.complete(('doc','edit',0,'b'),len(raw)))
  self.assertIsNone(c.chunk(key,raw,120000)[1]);self.assertTrue(c.complete(key,len(raw)))
  c.chunk('other','',0);c.chunk('another','',0);self.assertFalse(c.complete(key,len(raw)))
 def test_auth_non_ascii(self):
  j=self.j
  for a in ('é','☃',None,123,''):self.assertFalse(j.constant_equal(a,'secret'))
  self.assertTrue(j.constant_equal('secret','secret'))
 def test_cut_interruption_and_retry(self):
  j=self.j;src=self.p/'cut.py';src.write_text('fixture');out=self.p/'movie.mp4';state=j.ROOT/'CUT_ATTEMPTS'/'movie.json';calls=[]
  def cut(src,out,env):
   calls.append('cut');out.write_bytes(b'synthetic fake output')
   if len(calls)==1:raise RuntimeError('interrupted')
  j.native_cut=cut;j.final_sheet=lambda *a:dict(simulated=True)
  with self.assertRaisesRegex(RuntimeError,'interrupted'):j.cut_with_resume(src,out,{},'movie',state)
  self.assertTrue(out.exists());self.assertTrue(state.exists());self.assertTrue(j.cut_with_resume(src,out,{},'movie',state)['simulated']);self.assertEqual(len(calls),2)
  self.assertTrue(list(self.p.glob('movie.mp4.old-*')));j.cut_with_resume(src,out,{},'movie',state);self.assertEqual(len(calls),2)
  src.write_text('changed')
  with self.assertRaisesRegex(RuntimeError,'preserved'):j.cut_with_resume(src,out,{},'movie',state)
 def test_unowned_cut(self):
  j=self.j;src=self.p/'cut.py';src.write_text('fixture');out=self.p/'movie.mp4';out.write_text('original')
  with self.assertRaisesRegex(RuntimeError,'preserved'):j.cut_with_resume(src,out,{},'movie',j.ROOT/'attempt.json')
  self.assertEqual(out.read_text(),'original')
 def test_decode_error_never_passes(self):
  j=self.j;src=self.p/'bad.mp4';src.write_bytes(b'not a movie')
  with self.assertRaisesRegex(RuntimeError,'audio failed'):j.decode_audio(src,os.environ,21)
 def test_readiness_block_persists(self):
  j=self.j;j.LAST_SETUP['readiness']={'ashen':{'ready':False,'reasons':['Proof missing']}};j.LAST_SETUP['blocks']={'voice':'Proof missing'}
  j.run_owner=lambda *a,**kw:subprocess.CompletedProcess([],0,'READINESS PREFLIGHT: PASS')
  with patch('shutil.disk_usage',return_value=type('D',(),{'free':25<<30})()):
   with self.assertRaisesRegex(RuntimeError,'Proof missing'):j.command_execute(('readiness','ashen'),{'ready':False,'lanes':{'ashen':{}}})
 def test_retry_registration_commands(self):
  j=self.j;token='a'*64
  self.assertEqual(j.parse_command(f'ashen register test {token}'),('ashen','register','test',token))
  self.assertEqual(j.parse_command(f'minecraft register test {token}'),('minecraft','register','test',token))
  with self.assertRaises(ValueError):j.parse_command(f'edit register test {token}')
 def test_fox_partial_recovery(self):
  j=self.j;frames=j.X/'frames';frames.mkdir();plan=self.p/'plan';plan.write_text('{"N":3}')
  Image.new('RGB',(720,1280)).save(frames/'f_0001.jpg');(frames/'f_0002.jpg').write_bytes(b'bad');Image.new('RGB',(720,1280)).save(frames/'f_0004.jpg')
  j.scan_fox_frames(frames,plan);self.assertEqual([p.name for p in frames.glob('*.jpg')],['f_0001.jpg']);self.assertEqual(len(list(frames.glob('*.old-*'))),2)
  for i in (2,3):Image.new('RGB',(720,1280)).save(frames/f'f_{i:04d}.jpg')
  j.check_fox(frames,plan)
 def test_corrupt_short_state_retains_reviewed_voice(self):
  j=self.j;name='demo';d=j.jobdir(name);d.mkdir(parents=True);vo=j.X/(name+'_vo');vo.mkdir();(vo/'vo.wav').write_bytes(b'approved')
  j.require_read=lambda *a:None;j.check_storage=lambda *a:None;j.require_review=lambda *a:'review';j.job=lambda *a:d;j.source_hashes=lambda *a:{'script_sha':'a','scene_sha':'b'}
  state=j.ROOT/'JOB_STATE'/'shoebilly_demo.json';state.parent.mkdir();state.write_bytes(b'{invalid')
  def full(*a):
   self.assertEqual(j.readrec(state),dict(key=j.source_hashes(name),pre=True));self.assertEqual((vo/'vo.wav').read_bytes(),b'approved');(j.X/'demo_final.mp4').write_bytes(b'fixture')
  j.full_short=full;j.final_sheet=lambda *a:None;j.copy_verified_movie=lambda *a:None;j.produce_short('shoebilly',name,{})
  self.assertTrue(list(state.parent.glob('*.damaged-*')))
 def test_unlaunchable_venv_is_preserved(self):
  j=self.j;d=j.ROOT/'venv';(d/'Scripts').mkdir(parents=True);(d/'pyvenv.cfg').write_text('home = fixture');(d/'Scripts'/'python.exe').write_bytes(b'nonempty broken')
  with patch.object(j.sys,'platform','win32'),patch('subprocess.run',return_value=subprocess.CompletedProcess([],1)),patch('time.sleep'):
   self.assertFalse(j.healthy_venv(d))
  self.assertFalse(d.exists());self.assertEqual(len(list(j.ROOT.glob('venv.old-*'))),1)
 def test_atomic_promotion(self):
  j=self.j;old=self.p/'old.mp4';new=self.p/'pending.mp4';old.write_bytes(b'previous');new.write_bytes(b'candidate')
  with patch('os.replace',side_effect=PermissionError('busy')),patch('time.sleep'):
   with self.assertRaises(PermissionError):j.promote_file(new,old)
  self.assertEqual(old.read_bytes(),b'previous');self.assertEqual(new.read_bytes(),b'candidate')
  j.promote_file(new,old);self.assertEqual(old.read_bytes(),b'candidate')
 def test_shot_gap_rejected(self):
  j=self.j;meta=self.p/'meta';meta.write_text('{"shots":{"a":[1,2],"b":[4,5]},"order":["a","b"]}')
  with self.assertRaisesRegex(RuntimeError,'gap'):j.frame_range(meta)
 def test_failed_png_conversion(self):
  j=self.j;frames=j.X/'frames';frames.mkdir();meta=self.p/'meta';meta.write_text('{"shots":{"s":[1,2]}}')
  for i in (1,2):Image.new('RGB',(540,960)).save(frames/f'f_{i:04d}.png')
  class Adapter:
   IMREAD_COLOR=1;IMWRITE_JPEG_QUALITY=1;fail=True
   @staticmethod
   def imdecode(buffer,flags):return np.asarray(Image.open(io.BytesIO(buffer.tobytes())).convert('RGB'))[:,:,::-1].copy()
   @classmethod
   def imencode(cls,ext,source,params):
    if cls.fail:return False,None
    buf=io.BytesIO();Image.fromarray(source[:,:,::-1]).save(buf,format='JPEG',quality=params[-1]);return True,np.frombuffer(buf.getvalue(),dtype=np.uint8)
  with patch.dict(sys.modules,cv2=Adapter):
   with self.assertRaisesRegex(RuntimeError,'JPEG encoding failed'):j.convert_generated_frames(frames,meta)
   self.assertEqual(len(list(frames.glob('*.png'))),2)
   Adapter.fail=False;j.convert_generated_frames(frames,meta);j.convert_generated_frames(frames,meta)
  self.assertEqual(len(list(frames.glob('*.png'))),0);self.assertEqual(len(list(frames.glob('*.jpg'))),2)
if __name__=='__main__':unittest.main(verbosity=2)
