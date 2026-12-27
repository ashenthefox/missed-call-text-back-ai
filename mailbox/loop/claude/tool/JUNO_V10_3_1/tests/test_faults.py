"""Native-media and controller fault tests; no owner files or external services."""
import unittest,subprocess,sys,os,json,tempfile,types,hashlib,importlib.util,pathlib,io,shutil
from unittest.mock import patch
from PIL import Image
P=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('j',P/'JUNO_V10_3_1.py');j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
G=1<<30
def png():
 b=io.BytesIO();Image.new('RGB',(540,960),'#2874ae').save(b,format='PNG');return b.getvalue()
class Faults(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.d=pathlib.Path(self.t.name);j.JUNO=self.d;j.ROOT=self.d/'ctl';j.ROOT.mkdir();j.X=self.d/'shorts';j.X.mkdir();j.LOG=j.ROOT/'log';j.W=self.d/'work';j.log=lambda *a:None
 def tearDown(self):self.t.cleanup()
 def test_protect_existing_runtime(self):
  old=self.d/'03_WORK'/'JUNO_NATIVE_RUNTIME_26DEC';old.mkdir(parents=True)
  j.RENDER=self.d/'no-render';j.TTS=self.d/'no-tts';j.EDIT=self.d/'no-edit'
  with patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=15*G)):
   with self.assertRaisesRegex(RuntimeError,'reserve'):j.protect_install_space()
  with patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=17*G)):j.protect_install_space()
  (j.ROOT/'MASTER').mkdir();(j.ROOT/'MASTER'/'MASTER_LIST.csv').write_text('test')
  with patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=15*G)):
   with self.assertRaisesRegex(RuntimeError,'reserve'):j.protect_install_space()
 def test_policy_exception(self):
  valid='OK ffmpeg\nMISSING 20 GiB free where the work goes (C:/x): 19\nREADINESS PREFLIGHT: FAIL\n'
  def r(s,rc=1):return j.assess('shoebilly',subprocess.CompletedProcess([],rc,s),{},19*G)
  self.assertTrue(r(valid)['disk_policy_exception']);self.assertFalse(r(valid)['owner_preflight_passed']);self.assertFalse(r(valid)['production_ready'])
  for s,rc in [(valid+'Traceback\n',1),('Traceback\n'+valid,1),(valid,2),(valid,0),(valid.replace('FAIL','PASS'),1),(valid.replace('OK ffmpeg','MISSING venv'),1),(valid+valid,1),(valid.replace('READINESS PREFLIGHT: FAIL',''),1)]:
   with self.subTest(s=s,rc=rc): self.assertFalse(r(s,rc)['ready'])
 def test_p0_nested(self):
  args=['--setup','--existing-repeat','--expect-cache'];h='a'*64
  case=dict(passed=True,controller=h,arguments=args,platform='Windows-11',setup=dict(controller=h,all_ready=True,production_ready=False,readiness={n:dict(ready=True,reasons=[]) for n in j.LANES},blocks={},used_cache=True),usage=dict(exception=None,error=None,samples=2),cpu=dict(allowed_logical_cores=8,available_logical_cores=8))
  self.assertTrue(j.valid_p0_receipt(case,h,args))
  for key,value in [('setup',{}),('passed',False),('platform','Linux'),('controller','b'*64),('arguments',[]),('usage',{'samples':1})]:
   with self.subTest(key=key):self.assertFalse(j.valid_p0_receipt(dict(case,**{key:value}),h,args))
  case['setup']['used_cache']=False;self.assertFalse(j.valid_p0_receipt(case,h,args))
 def test_write_failure_preserves_current(self):
  p=self.d/'state';p.write_bytes(b'old')
  with patch('os.replace',side_effect=PermissionError('held')),patch('time.sleep'):
   with self.assertRaises(PermissionError):j.write_exact(p,b'new')
  self.assertEqual(p.read_bytes(),b'old')
  self.assertEqual(next(self.d.glob('state.old-*')).read_bytes(),b'old')
  self.assertFalse(list(self.d.glob('state.new-*')))
  j.write_exact(p,b'new');self.assertEqual(p.read_bytes(),b'new')
 def test_interrupted_commit_with_kill(self):
  mod=P/'JUNO_V10_3_1.py';p=self.d/'state'
  code="""import importlib.util,sys,os,pathlib
s=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(s);s.loader.exec_module(j)
real=os.replace
def die(a,b):
 if sys.argv[3]=='after':real(a,b)
 os._exit(77)
j.os.replace=die
j.write_exact(pathlib.Path(sys.argv[2]),b'new')"""
  for mode,expected in [('before',b'old'),('after',b'new')]:
   p.write_bytes(b'old')
   r=subprocess.run([sys.executable,'-c',code,str(mod),str(p),mode])
   self.assertEqual(r.returncode,77);self.assertEqual(p.read_bytes(),expected)
 def test_real_frame_decode(self):
  f=self.d/'frames';f.mkdir();meta=self.d/'meta';meta.write_text('{"shots":{"a":[1,4]}}')
  good=png();(f/'f_0001.png').write_bytes(good)
  (f/'f_0002.png').write_bytes(good[:10]+good[-12:])
  (f/'f_0003.jpg').write_bytes(b'\xff\xd8garbage\xff\xd9')
  Image.new('RGB',(10,10)).save(f/'f_0004.png')
  j.scan_frames(f,meta)
  self.assertEqual([p.name for p in f.glob('*.png')],['f_0001.png'])
  self.assertEqual(len(list(f.glob('*.old-*'))),3)
  self.assertEqual((f/'f_0001.png').read_bytes(),good)
 def test_resume_full_short(self):
  calls=[];fault=[True];draws=[];j.RENDER=sys.executable
  j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:{'script_sha':'s','scene_sha':'1'}
  name='test';vo=j.X/(name+'_vo');meta=j.X/'out'/('s'+name+'_meta.json');frames=j.X/(name+'_frames');final=j.X/(name+'_final.mp4')
  good=png()
  def owner(a,env,*k,**kw):
   calls.append(a[-1])
   if a[-1]=='all-pre':
    vo.mkdir(exist_ok=True);meta.parent.mkdir(exist_ok=True);meta.write_text('{"shots":{"a":[1,3]}}')
    for n in ('vo.wav','words.json','timings.json'):(vo/n).write_bytes(b'fixture')
   else:
    assert all(p.read_bytes()==good for p in frames.glob('*.png'));final.write_bytes(b'fixture mp4')
  def run(a,env=None,check=True,cwd=None):
   if '--scan-frames' in a:j.scan_frames(frames,meta);return subprocess.CompletedProcess(a,0,'')
   draws.append(1);frames.mkdir(exist_ok=True)
   if not (frames/'f_0001.png').exists():(frames/'f_0001.png').write_bytes(good)
   if fault[0]:(frames/'f_0002.png').write_bytes(good[:10]+good[-12:]);return subprocess.CompletedProcess(a,1,'interrupted')
   for i in (2,3):
    p=frames/f'f_{i:04d}.png'
    if not p.exists():p.write_bytes(good)
   return subprocess.CompletedProcess(a,0,'')
  j.run_owner=owner;j.run=run;j.safe_finish=lambda lane,name,*args:owner([lane,"cycle",name,"finish"],{})
  with self.assertRaises(RuntimeError):j.full_short('shoebilly',name,{})
  fault[0]=False;j.full_short('shoebilly',name,{})
  self.assertEqual(calls,['all-pre','finish']);self.assertEqual(len(draws),2);self.assertEqual(len(list(frames.glob('*.old-*'))),1)
  j.full_short('shoebilly',name,{});self.assertEqual(calls,['all-pre','finish'])
 def test_bounded_monitor(self):
  with patch.object(j,'resources',return_value=dict(free_bytes=100,ram_available=20,commit_available_bytes=40)),patch.object(j,'tree_size',return_value=dict(logical_bytes=12,files=2,partial=False)):
   m=j.Meter('fixture',['minecraft','x']);m.output=[self.d]
   with m:
    for _ in range(1000):m.sample(final=True)
   self.assertGreaterEqual(m.row['output_scope']['samples'],1000);self.assertEqual(m.row['output_scope']['peak_sampled_logical_bytes'],12);self.assertEqual(m.row['min_available_commit'],40)
   self.assertNotIn('sizes',vars(m))
 def test_parse_edit_options(self):
  self.assertEqual(j.parse_command('edit go q --song "name.mp3" --chorus 12.5')[-1],'12.5')
  for s in ['edit go q --chorus nope','edit go q --chorus 1 --chorus 2','edit go q --new-plan --new-plan','edit go q --song ../escape']:
   with self.subTest(s=s):
    with self.assertRaises((ValueError,RuntimeError)):j.parse_command(s)
 def test_edit_preflight(self):
  e=self.d/'engine';(e/'input').mkdir(parents=True);(e/'songs').mkdir()
  for n in ('a','b','c'):(e/'songs'/f'{n}.wav').write_bytes(n.encode())
  (e/'input'/'x.mp4').write_bytes(b'test')
  def mock(args,**kwargs):
   if '-show_entries' not in args:return subprocess.CompletedProcess(args,0,b'',b'')
   t=400 if 'v:0' in args else 30
   return subprocess.CompletedProcess(args,0,json.dumps({'streams':[{'duration':str(t)}]}).encode(),b'')
  with patch('subprocess.run',side_effect=mock):
   self.assertEqual(j.edit_preflight(e,['--song','a.wav','--chorus','25'],os.environ)['footage_seconds'],400)
   for flags in (['--song','no.wav'],['--song','a.wav','--chorus','30'],['--chorus','12'],['--song','a','--song','b']):
    with self.subTest(flags=flags):
     with self.assertRaises(RuntimeError):j.edit_preflight(e,flags,os.environ)
   (e/'songs'/'c.wav').unlink()
   with self.assertRaisesRegex(RuntimeError,'three'):j.edit_preflight(e,[],os.environ)
if __name__=='__main__':unittest.main(verbosity=2)
