"""Verify the public template rebuilds the installed controller without network."""
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("builder", ROOT / "build_local.py")
builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)

class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dst = Path(self.tmp.name) / "JUNO_V10_3_1"; self.dst.mkdir()
        shutil.copyfile(ROOT/builder.TEMPLATE, self.dst/builder.TEMPLATE)
        self.previous = ROOT/builder.CONTROLLER
    def test_rebuild_exact_and_idempotent(self):
        target = builder.build(self.dst,self.previous)
        self.assertEqual(target.read_bytes(),self.previous.read_bytes())
        self.assertEqual(builder.build(self.dst),target)
    def test_refuse_changed_destination(self):
        target = self.dst/builder.CONTROLLER; target.write_bytes(b'previous tool')
        with self.assertRaisesRegex(ValueError,"preserved"):builder.build(self.dst,self.previous)
        self.assertEqual(target.read_bytes(),b'previous tool')
    def test_refuse_corrupt_source(self):
        old = self.dst/"old.py"; old.write_text("DATA_B64 = 'invalid'")
        with self.assertRaises(ValueError):builder.build(self.dst,old)
        self.assertFalse((self.dst/builder.CONTROLLER).exists())
    def test_refuse_corrupt_template(self):
        (self.dst/builder.TEMPLATE).write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError,"template integrity"):builder.build(self.dst,self.previous)
    def test_absent_payload_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"No matching local controller"):builder.build(self.dst)
    def test_automatic_local_previous(self):
        old=self.dst.parent/"JUNO_V10_3"; old.mkdir()
        shutil.copyfile(self.previous,old/"JUNO_V10_3.py")
        self.assertEqual(builder.build(self.dst).read_bytes(),self.previous.read_bytes())
if __name__=='__main__':unittest.main(verbosity=2)
