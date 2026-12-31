"""A non-empty venv with the wrong interpreter must not block every restart."""
import pathlib,tempfile,unittest,subprocess
from unittest.mock import patch
from test_hardening import load
class VenvVersion(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
        self.j=load();self.d=pathlib.Path(self.t.name)/'venv'
        (self.d/'Scripts').mkdir(parents=True)
        (self.d/'pyvenv.cfg').write_text('home = fixture')
        (self.d/'Scripts'/'python.exe').write_bytes(b'nonempty')
    def test_wrong_role_version_quarantined(self):
        def probe(args,**kwargs):
            # Simulate an actual 3.12.16 interpreter with 64-bit pointers.
            self.assertEqual(args[-1],'3.13.5')
            return subprocess.CompletedProcess(args,1)
        with patch.object(self.j.sys,'platform','win32'),patch('subprocess.run',side_effect=probe),patch('time.sleep'):
            self.assertFalse(self.j.healthy_venv(self.d,'3.13.5'))
        self.assertFalse(self.d.exists());self.assertEqual(len(list(self.d.parent.glob('venv.old-*'))),1)
    def test_correct_role_version_kept(self):
        with patch.object(self.j.sys,'platform','win32'),patch('subprocess.run',return_value=subprocess.CompletedProcess([],0)) as run:
            self.assertTrue(self.j.healthy_venv(self.d,'3.12.16'))
        self.assertEqual(run.call_args.args[0][-1],'3.12.16')
        self.assertTrue(self.d.exists())
if __name__=='__main__':unittest.main(verbosity=2)
