"""Actual forced subprocess termination and telemetry unwind regression."""
from test_hardening import load,MODEL
import tempfile,pathlib,subprocess,sys,unittest,os,json,time
from unittest.mock import patch
class CrashAndMeter(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.j=load();self.j.JUNO=self.j.ROOT=pathlib.Path(self.temp.name);self.j.LOG=self.j.ROOT/'log'
 def test_actual_crash_leaves_recoverable_job(self):
  j=self.j
  code="""import importlib.util,pathlib,sys,os
s=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(s);s.loader.exec_module(j)
j.JUNO=j.ROOT=pathlib.Path(sys.argv[2]);j.LOG=j.ROOT/'log'
item={'id':'aabbcc112233','time':'now','command':['doctor']}
j.queue_write(item,'QUEUED');j.queue_write(item,'RUNNING')
os._exit(27)
"""
  r=subprocess.run([sys.executable,'-I','-c',code,str(MODEL),str(j.ROOT)])
  self.assertEqual(r.returncode,27)
  items=j.queue_interrupted();self.assertEqual(len(items),1)
  self.assertEqual(items[0]['status'],'INTERRUPTED_RETRY_MANUALLY')
 def test_telemetry_failure_does_not_mask_primary_exception(self):
  j=self.j;j.output_paths=lambda a:[];j.resources=lambda:{'free_bytes':123,'ram_available':456,'commit_available_bytes':789}
  (j.ROOT/'P0_USAGE.jsonl').mkdir()
  with self.assertRaisesRegex(ValueError,'primary failure'):
   with j.Meter('test'):raise ValueError('primary failure')
  with self.assertRaises(OSError):
   with j.Meter('test'):pass
 def test_final_sample_failure_does_not_mask_primary_exception(self):
  j=self.j;j.output_paths=lambda a:[];j.resources=lambda:{'free_bytes':123,'ram_available':456,'commit_available_bytes':789}
  with self.assertRaisesRegex(ValueError,'primary failure'):
   with j.Meter('test') as m:
    m.sample=lambda **kw: (_ for _ in ()).throw(OSError('sampling failure'))
    raise ValueError('primary failure')
  x=json.loads((j.ROOT/'P0_USAGE.jsonl').read_text())
  self.assertEqual(x['exception'],'ValueError');self.assertIn('sampling failure',x['error'])
if __name__=='__main__':unittest.main(verbosity=2)
