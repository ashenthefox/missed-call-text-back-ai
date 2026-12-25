"""Only tiny explicit test-pattern videos and an existing genuine game sound."""
from pathlib import Path
import shutil, os, tempfile, time, runpy, sys, argparse, importlib.util
from unittest.mock import patch
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--candidate", required=True, type=Path)
parser.add_argument("--fixtures", required=True, type=Path, help="Directory holding the caller's small, local test-pattern MKVs and PCM fixtures")
args = parser.parse_args()
candidate = args.candidate.resolve()
fixtures = args.fixtures.resolve()
spec = importlib.util.spec_from_file_location("rig_candidate", candidate)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
root = Path(tempfile.mkdtemp(prefix="candidate_tests_",dir=".")).resolve()
def fixture(label, movie=None, sidecar=None, old=False, stale=False):
 w=root/label; (w/'rig/raw').mkdir(parents=True)
 if movie:
  dst=w/'rig/raw/clip.mkv'; shutil.copyfile(fixtures/movie,dst)
  if old:os.utime(dst,(1,1))
 if sidecar:
  dst=w/'rig/raw/clip.s16'; shutil.copyfile(fixtures/sidecar,dst)
  if stale:os.utime(dst,(1,1))
 return w
tests=[
 ('valid_short','mock_0.4.mkv','mock_0.4.s16',False,False,0),
 ('valid_long','mock_1.2.mkv','mock_1.2.s16',False,False,0),
 ('missing','mock_1.2.mkv',None,False,False,1),
 ('empty','mock_1.2.mkv','empty.s16',False,False,1),
 ('silent_short','mock_0.4.mkv','upstream_fixture/short_silent/rig/raw/short_silent.s16',False,False,1),
 ('silent_long','mock_1.2.mkv','silent.s16',False,False,1),
 ('odd','mock_1.2.mkv','odd.s16',False,False,1),
 ('truncated','mock_1.2.mkv','mock_0.4.s16',False,False,1),
 ('stale','mock_1.2.mkv','mock_1.2.s16',False,True,1),
 ('no_footage',None,None,False,False,1),
 ('old_footage','mock_1.2.mkv','mock_1.2.s16',True,False,1)]
# cutoff generous so newly copied files are detected
cutoff=time.time()-5
for name,m,a,old,stale,expect in tests:
 w=fixture(name,m,a,old,stale);got=r.loud(w,cutoff); assert got==expect,(name,got,expect);print("TEST",name,"PASS")
# CLI explicit override without game/port. Socket mock only for gate, actual probe not needed for absent sidecar.
w=fixture('cli_override','mock_1.2.mkv',None)
class FakeSocket:
 def setsockopt(self,*_): pass
 def bind(self,*_): raise OSError('mock occupied')
 def close(self): pass
class FakeProcess:
 returncode=0
for value,expected in [('0',3),('1',0)]:
 with patch('sys.argv',[str(candidate),'film',str(w),'mock_only.py']),patch.dict(os.environ,{'RIG_SILENT':value}),patch('socket.socket',return_value=FakeSocket()),patch('subprocess.run',return_value=FakeProcess()):
  try:runpy.run_path(str(candidate),run_name='__main__')
  except SystemExit as e: assert e.code==expected,(e.code,expected);print('CLI_OVERRIDE',value,e.code,'PASS')
print('ALL 13 TESTS PASS')
