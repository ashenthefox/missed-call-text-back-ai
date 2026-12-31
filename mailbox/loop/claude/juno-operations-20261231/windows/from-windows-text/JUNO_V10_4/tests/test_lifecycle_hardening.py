"""Reproduce failures on V10.3.1, then confirm new lifecycle behavior."""
import io, json, os, pathlib, tempfile, unittest, subprocess, sys
from unittest.mock import patch
from test_hardening import load

class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="Juno lifecycle é ")
        self.addCleanup(self.temp.cleanup)
        self.j=load();self.p=pathlib.Path(self.temp.name)
        j=self.j;j.JUNO=self.p;j.ROOT=self.p/'03_WORK'/'JUNO_NATIVE_RUNTIME_V10_4';j.ROOT.mkdir(parents=True)
        j.HERE=self.p;j.W=j.ROOT/'ChannelWork';j.X=j.W/'shorts'/'shorts_export'
        j.MASTER=j.ROOT/'MASTER';j.LOG=j.ROOT/'log'
    def test_active_legacy_runtime_blocks_new(self):
        j=self.j
        old=self.p/'03_WORK'/'JUNO_NATIVE_RUNTIME_V10_3_1';old.mkdir()
        new=j.ROOT;j.ROOT=old
        lock=j.only_one();self.addCleanup(lock.close)
        j.ROOT=new
        with self.assertRaisesRegex(RuntimeError,'already open|currently running|another Juno'):
            j.only_one()
    def test_new_and_clean_runtime_exclude_each_other(self):
        j=self.j;regular=j.ROOT
        with j.only_one():
            j.ROOT=self.p/'03_WORK'/'J10_4_clean'
            with self.assertRaises(RuntimeError):j.only_one()
        j.ROOT=regular
        j.only_one().close()
    def test_failed_job_creation_can_retry_without_adopting_partial(self):
        j=self.j;original=j.record
        def failure(*a,**kw):raise PermissionError('simulated antivirus while publishing job.json')
        with patch.object(j,'record',side_effect=failure):
            with self.assertRaises(PermissionError):j.create_job('edit','demo')
        self.assertFalse(j.jobdir('demo').exists(),'Incomplete canonical job blocked retry')
        self.assertFalse(list(j.jobdir('demo').parent.glob('demo/job.json')))
        d=j.create_job('edit','demo')
        self.assertEqual(json.loads((d/'job.json').read_text()),{'lane':'edit','name':'demo'})
        self.assertTrue((d/'Footage').is_dir() and (d/'Music').is_dir())
        self.assertTrue((d/'review.md').is_file())
        self.assertTrue(any(p.name.startswith('.pending-demo-') for p in d.parent.iterdir()))
    def test_redirected_owner_parent_rejected_even_within_master(self):
        j=self.j;j.MASTER.mkdir()
        actual=j.MASTER/'actual';actual.mkdir()
        p=actual/'doc.md';p.write_bytes(b'valid')
        (j.MASTER/'alias').symlink_to(actual,target_is_directory=True)
        rows={'alias/doc.md':{'bytes':str(p.stat().st_size),'sha256':j.sha(p)}}
        with self.assertRaisesRegex((RuntimeError,ValueError),'Linked|redirected|Redirected'):
            j.check_source('alias/doc.md',rows)
    def test_redirected_local_pair_rejected(self):
        j=self.j;j.X.mkdir(parents=True);actual=j.X/'real';actual.mkdir()
        (actual/'story_script.py').write_text('pass')
        (j.X/'mc').symlink_to(actual,target_is_directory=True)
        (j.X/'scripts').mkdir();(j.X/'scripts'/'short_story.py').write_text('pass')
        with self.assertRaisesRegex(RuntimeError,'Linked|redirected|Redirected'):
            j.source_pair('story')
    def test_redirected_json_not_read(self):
        j=self.j;target=self.p/'secret.json';target.write_text('{"private":123}')
        p=j.ROOT/'record.json';p.symlink_to(target)
        with self.assertRaises(RuntimeError):j.load_json(p,{})
        self.assertEqual(target.read_text(),'{"private":123}')
    def test_log_read_race_never_breaks_state(self):
        j=self.j;j.LOG.write_text('old')
        with patch.object(pathlib.Path,'open',side_effect=FileNotFoundError('log rotated')):
            self.assertIsInstance(j.logtail(),str)
    def test_malformed_unicode_token_fails_safe(self):
        self.assertFalse(self.j.constant_equal('\ud800','token'))
if __name__=='__main__':unittest.main(verbosity=2)
