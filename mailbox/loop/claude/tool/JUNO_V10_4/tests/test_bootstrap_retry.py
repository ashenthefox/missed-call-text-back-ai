"""Portable bootstrap recovery regression: no network or Windows needed."""
import hashlib, io, os, pathlib, tempfile, unittest, zipfile
from unittest.mock import patch
from test_hardening import load

class Drop(io.BytesIO):
    def read(self, n=-1):
        if self.tell(): raise OSError("connection lost")
        return super().read(min(n, 8))
class BootstrapRetry(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.j=load()
        self.j.ROOT=pathlib.Path(self.tmp.name)
        self.j.LOG=self.j.ROOT/'log'
        self.j.run=lambda *a,**k: None
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:
            z.writestr('sample/bin/ffmpeg.exe',b'fake ffmpeg')
            z.writestr('sample/bin/ffprobe.exe',b'fake ffprobe')
        self.payload=b.getvalue()
        self.j.FFMPEG_SHA=hashlib.sha256(self.payload).hexdigest()
        self.d=self.j.ROOT/'_runtime'/'ffmpeg'
    def test_transient_corruption_then_interruption_then_success(self):
        self.d.mkdir(parents=True)
        (self.d/'ffmpeg.part').write_bytes(b'old partial')
        with patch.object(self.j.urllib.request,'urlopen',side_effect=[io.BytesIO(b'bad hash'),Drop(self.payload),io.BytesIO(self.payload)]) as url, patch('time.sleep'),patch.dict(os.environ,clear=False):
            self.j.activate_ffmpeg(dict(os.environ))
        self.assertEqual(url.call_count,3)
        self.assertEqual((self.d/'ffmpeg-9.1-essentials_build.zip').read_bytes(), self.payload)
        self.assertEqual((self.d/'ffmpeg.exe').read_bytes(),b'fake ffmpeg')
        self.assertEqual((self.d/'ffprobe.exe').read_bytes(),b'fake ffprobe')
        self.assertEqual(sorted(p.read_bytes() for p in self.d.glob('ffmpeg.part.bad-*')), sorted([b'old partial',b'bad hash',self.payload[:8]]))
        self.assertFalse((self.d/'ffmpeg.part').exists())
    def test_all_attempts_fail_no_unverified_binary(self):
        with patch.object(self.j.urllib.request,'urlopen',side_effect=[io.BytesIO(b'a'),io.BytesIO(b'b'),io.BytesIO(b'c')]), patch('time.sleep'),patch.dict(os.environ,clear=False):
            with self.assertRaisesRegex(RuntimeError,'incomplete or altered'): self.j.activate_ffmpeg(dict(os.environ))
        self.assertFalse((self.d/'ffmpeg.exe').exists())
        self.assertFalse((self.d/'ffmpeg-9.1-essentials_build.zip').exists())
        self.assertEqual(sorted(p.read_bytes() for p in self.d.glob('ffmpeg.part.bad-*')), [b'a',b'b',b'c'])
    def test_cached_archive_validated_no_network(self):
        self.d.mkdir(parents=True)
        (self.d/'ffmpeg-9.1-essentials_build.zip').write_bytes(self.payload)
        with patch.object(self.j.urllib.request,'urlopen',side_effect=AssertionError('unexpected network')) as url,patch.dict(os.environ,clear=False):
            self.j.activate_ffmpeg(dict(os.environ))
        self.assertEqual(url.call_count,0)
        self.assertEqual((self.d/'ffmpeg.exe').read_bytes(),b'fake ffmpeg')
if __name__=='__main__':unittest.main(verbosity=2)
