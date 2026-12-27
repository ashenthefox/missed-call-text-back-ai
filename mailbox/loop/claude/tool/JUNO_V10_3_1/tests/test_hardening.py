"""Defect reproductions and focused regressions; synthetic fixtures and actual local subprocesses."""
import unittest, sys, os, tempfile, pathlib, importlib.util, json, hashlib, subprocess
from unittest.mock import patch
from types import SimpleNamespace
from PIL import Image
MODEL=pathlib.Path(os.environ.get('JUNO_TEST_CONTROLLER',pathlib.Path(__file__).resolve().parents[1]/'JUNO_V10_3_1.py'))
def load():
 s=importlib.util.spec_from_file_location('j',MODEL);j=importlib.util.module_from_spec(s);s.loader.exec_module(j);return j
class Hardening(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.p=pathlib.Path(self.tmp.name); j=self.j=load()
  j.JUNO=self.p; j.ROOT=self.p/'runtime';j.ROOT.mkdir(); j.LOG=j.ROOT/'log';j.W=self.p/'work';j.X=j.W/'shorts';j.X.mkdir(parents=True)
 def tearDown(self):self.tmp.cleanup()
 def test_false_readiness_never_revived(self):
  j=self.j;j.LAST_SETUP['readiness']={'ashen':{'ready':False,'reasons':[]}}
  with patch('shutil.disk_usage',return_value=SimpleNamespace(free=30<<30)):self.assertFalse(j.current_lanes()['ashen']['ready'])
 def test_storage_for_all_lanes(self):
  j=self.j;j.LAST_SETUP['readiness']={n:{'ready':True,'reasons':[]} for n in j.LANES}
  with patch('shutil.disk_usage',return_value=SimpleNamespace(free=1<<30)):self.assertTrue(all(not v['ready'] for v in j.current_lanes().values()))
 def test_malformed_history(self):
  j=self.j;j.get_gate_lists=lambda:{'edit':['doc']};j.read_hist=lambda:{'doc':None};j.manifest_index=lambda:{};j.check_source=lambda *a:(None,'abc')
  self.assertFalse(j.still_open('edit')[0]['done'])
 def test_noncanonical_frames(self):
  j=self.j;f=self.p/'frames';f.mkdir();meta=self.p/'meta';meta.write_text('{"shots":{"shot":[1,3]}}')
  for stem in ('f_0000','f_0001','f_2','f_0003','f_0004'): Image.new('RGB',(540,960)).save(f/(stem+'.png'))
  j.scan_frames(f,meta)
  self.assertEqual(sorted(p.name for p in f.glob('*.png')),['f_0001.png','f_0003.png'])
  self.assertEqual(len(list(f.glob('*.old-*'))),3)
 def test_engine_change_affects_binding(self):
  j=self.j;vo=self.p/'vo';vo.mkdir();meta=self.p/'meta'
  for p in [vo/'vo.wav',vo/'words.json',vo/'timings.json',meta]:p.write_bytes(b'fixture')
  script=j.X/'scripts'/'zshorts.py';script.parent.mkdir();script.write_text('v1')
  a=j.frame_binding({},vo,meta,{});script.write_text('v2')
  self.assertNotEqual(a,j.frame_binding({},vo,meta,{}))
 def test_root_and_parent_symlinks(self):
  j=self.j;dest=self.p/'outside';dest.mkdir();link=self.p/'redirect';link.symlink_to(dest,target_is_directory=True)
  with self.assertRaises(RuntimeError):j.write_exact(link/'inside'/'state',b'bad')
  self.assertFalse((dest/'inside').exists())
  j.JUNO=link
  with self.assertRaises(RuntimeError):j.local(link/'anything')
 def test_log_full_disk_nonfatal(self):
  j=self.j;j.LOG=self.p/'not-a-directory'/'log';j.LOG.parent.write_text('busy');j.log('continuing safe operation')
 def test_child_process_runs_when_log_unwritable(self):
  j=self.j;j.LOG=self.p/'obstacle'/'log';j.LOG.parent.write_text('not a directory')
  self.assertEqual(j.run([sys.executable,'-c','print(42)']).stdout.strip(),'42')
 def test_duplicate_staged_media(self):
  j=self.j;e=self.p/'engine';(e/'input').mkdir(parents=True);(e/'songs').mkdir()
  for name in ('a','b','c'):(e/'songs'/f'{name}.wav').write_bytes(b'copy')
  (e/'input'/'a.mp4').write_bytes(b'footage')
  def probe(a,**kw):return subprocess.CompletedProcess(a,0,json.dumps({'streams':[{'duration':'400'}]}).encode(),b'')
  with patch('subprocess.run',side_effect=probe):
   with self.assertRaisesRegex(RuntimeError,'distinct|Duplicate'):j.edit_preflight(e,[],{})
 def test_previous_candidate_reserved(self):
  j=self.j;(self.p/'03_WORK'/'JUNO_NATIVE_RUNTIME_V10_2').mkdir(parents=True)
  with patch('shutil.disk_usage',return_value=SimpleNamespace(free=15<<30)):
   with self.assertRaisesRegex(RuntimeError,'reserve'):j.protect_install_space()
 def test_launcher_own_runtime_first(self):
  b=MODEL.with_name('START_JUNO.cmd').read_bytes();self.assertIn(b'JUNO_NATIVE_RUNTIME_V10_3_1',b)
  self.assertLess(b.index(b'JUNO_NATIVE_RUNTIME_V10_3_1'),b.index(b'JUNO_NATIVE_RUNTIME_V10_2'));self.assertTrue(b'\n' not in b.replace(b'\r\n',b''))
if __name__=='__main__':unittest.main(verbosity=2)
