"""Persistent queue receipts are evidence only; no automatic replay."""
from test_hardening import load
import pathlib,tempfile,unittest,json,os
class Journal(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.j=load();self.j.JUNO=self.j.ROOT=pathlib.Path(self.temp.name);self.j.LOG=self.j.ROOT/'log'
 def test_recovery_does_not_execute_or_rewrite(self):
  j=self.j
  for i,status in enumerate(('QUEUED','RUNNING','COMMAND_COMPLETED_NOT_RELEASED','BLOCKED')):
   item={'command':['doctor'],'time':'2026-01-01','id':f'{i:012x}'}
   j.queue_write(item,status)
  rows=j.queue_interrupted()
  self.assertEqual([x['id'] for x in rows],['000000000000','000000000001'])
  self.assertTrue(all(x['status']=='INTERRUPTED_RETRY_MANUALLY' for x in rows))
  self.assertEqual(j.readrec(j.ROOT/'CONTROLLER_QUEUE'/'000000000000.json')['status'],'QUEUED')
 def test_malformed_and_linked_records_ignored(self):
  j=self.j;d=j.ROOT/'CONTROLLER_QUEUE';d.mkdir()
  (d/'000000000000.json').write_text('{"time":42}')
  other=j.ROOT/'elsewhere';other.write_text('{"id":"000000000001","command":["doctor"],"time":"now","status":"RUNNING"}')
  (d/'000000000001.json').symlink_to(other)
  self.assertEqual(j.queue_interrupted(),[])
 def test_true_legacy_file_lock(self):
  j=self.j
  work=j.JUNO/'03_WORK';old=work/'JUNO_NATIVE_RUNTIME_V10_3_1';old.mkdir(parents=True)
  with (old/'controller.lock').open('a+b') as f:
   if os.name=='nt':
    import msvcrt;f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
   else:
    import fcntl;fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
   j.ROOT=work/'JUNO_NATIVE_RUNTIME_V10_4'
   with self.assertRaisesRegex(RuntimeError,'already open'):j.only_one()
  # failed acquisition must release every lock that was obtained earlier.
  j.only_one().close()
if __name__=='__main__':unittest.main(verbosity=2)
