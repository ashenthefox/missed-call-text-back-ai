"""V9 unit and integration tests. Uses temporary synthetic evidence, never a live installation."""
import unittest,os,sys,pathlib,subprocess,tempfile,shutil,types,importlib.util,io,contextlib,zipfile,json,hashlib,time
from pathlib import Path
from unittest.mock import patch
mod=Path(sys.argv.pop(1)).resolve()
def load():
    spec=importlib.util.spec_from_file_location('j',mod)
    j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j);return j
class P0(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="Juno thử nghiệm ! & ")
        j=self.j=load();self.t=j.JUNO=j.ROOT=Path(self.tmp.name);j.LOG=self.t/'log';j.MASTER=self.t/'MASTER';j.W=self.t/'work';j.X=j.W/'shorts'/'shorts_export';j.TOOLS=self.t/'tools';j.log=lambda *a:None
    def tearDown(self):self.tmp.cleanup()
    def test_embedded_locks_and_bindings(self):
        j=self.j;j.extract_data()
        self.assertEqual(len(list(j.TOOLS.iterdir())),13)
        for p in j.TOOLS.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
        self.assertEqual(hashlib.sha256((j.TOOLS/'diff_1k.jpg').read_bytes()).hexdigest(),'1aa5ce99f58a625c71d48cfc3e68b65ca85ccb00f39e045c0a928608a0ea25ed')
    def test_path_and_launch(self):
        j=self.j;p=self.t/('x'*95)/('y'*99)/('z'*100)/'ảnh dài.txt'
        j.write_exact(p,b'alpha');j.write_exact(p,b'beta')
        self.assertEqual(p.read_bytes(),b'beta')
        self.assertEqual(next(p.parent.glob('*.old-*')).read_bytes(),b'alpha')
        self.assertEqual(j.run([sys.executable,'-c','print(42)'],cwd=p.parent).stdout.strip(),'42')
    def test_antivirus_transient_lock(self):
        j=self.j;real=os.replace;count=[0]
        def held(*a):
            count[0]+=1
            if count[0]<3:raise PermissionError('injected busy handle')
            real(*a)
        with patch('os.replace',held),patch('time.sleep'):
            j.write_exact(self.t/'a',b'test')
        self.assertEqual((self.t/'a').read_bytes(),b'test');self.assertEqual(count[0],3)
    def test_network_down(self):
        j=self.j
        with patch('urllib.request.urlopen',side_effect=OSError('offline')),patch('time.sleep'):
            with self.assertRaisesRegex(OSError,'offline'):j.activate_ffmpeg({'PATH':''})
        self.assertFalse(any(self.t.rglob('*.exe')))
    def test_disk_ram(self):
        j=self.j
        for lane in ('ashen','shoebilly','edit','minecraft'):
            with patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=0)):
                with self.assertRaisesRegex(RuntimeError,'disk'):j.check_storage(lane)
            with patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=20<<30)):
                j.mem_status=lambda:{'available_bytes':(.8*(1<<30))}
                with self.assertRaisesRegex(RuntimeError,'RAM'):j.check_storage(lane)
                j.mem_status=lambda:{};j.check_storage(lane)
    def test_sleep_wake_volume_change(self):
        j=self.j;free=[25<<30]
        j.LAST_SETUP['readiness']={n:{'ready':True,'reasons':[]} for n in j.LANES}
        with patch('shutil.disk_usage',side_effect=lambda p:types.SimpleNamespace(free=free[0])):
            s=dict(lanes=j.current_lanes(),ready=True)
            self.assertTrue(j.state_snapshot(s)['ready'])
            free[0]=4<<30
            with patch('time.time',return_value=time.time()+3600):
                self.assertFalse(j.state_snapshot(s)['ready'])
                self.assertTrue(j.state_snapshot(s)['lanes']['edit']['ready'])
            free[0]=25<<30;self.assertTrue(j.state_snapshot(s)['ready'])
    def test_two_launches_and_reopen(self):
        j=self.j
        with j.only_one():
            with self.assertRaises(RuntimeError):j.only_one()
        j.only_one().close()
    def test_path_casing_and_nested_ffmpeg(self):
        j=self.j;d=Path(shutil.which('ffmpeg')).parent
        env={**os.environ,'Path':'','pAtH':'random'}
        j.set_path(env,[d]);self.assertEqual([k for k in env if k.lower()=='path'],['PATH'])
        self.assertEqual(j.run([sys.executable,'-I','-c',j.NESTED_PROBE,str(d)],env,cwd=self.t).stdout.count('Nested executable verified'),2)
    def test_fail_closed_and_isolation(self):
        j=self.j
        for code,out,expected in [(1,'READINESS PREFLIGHT: PASS',False),(0,'{}',False),(0,'MISSING venv\nREADINESS PREFLIGHT: PASS',False),(0,'READINESS PREFLIGHT: PASS',True)]:
            r=subprocess.CompletedProcess([],code,out)
            self.assertEqual(j.assess('ashen',r,{},21<<30)['ready'],expected)
        for n in j.LANES:self.assertEqual(j.assess(n,r,{'voice':'blocked'},21<<30)['ready'],n in ('edit','minecraft'))
    def test_tampered_manifest(self):
        j=self.j
        with zipfile.ZipFile(self.t/'z','w') as z:z.writestr('MASTER/MASTER_LIST.csv','file,bytes,sha256')
        with zipfile.ZipFile(self.t/'z') as z:
            with self.assertRaises(RuntimeError):j.repair_manifest(z,j.MASTER)
        self.assertFalse(j.MASTER.exists())
    def test_damaged_voice_evidence(self):
        j=self.j;c=self.t/'_checks';c.mkdir();j.TOOLS.mkdir()
        (j.TOOLS/'WHISPER_MODEL_PLAN.json').write_text('{"files":[]}')
        wav=c/'VOICE_SMOKE_TEST.wav';wav.write_bytes(b'simulated')
        (c/'VOICE_SMOKE_RECEIPT.json').write_text(json.dumps(dict(status='ACTUAL_SYNTHESIS_PASS',sha256=j.sha(wav))))
        (c/'WHISPER_RECEIPT.json').write_text('{"status":"EXACT_TRANSCRIPT_AND_TIMESTAMPS_PASS"}')
        (c/'V9_SELFTEST.log').write_text('PASS Cycles still rendered\nPASS still not black/blank\nRESULT: ALL PASS')
        self.assertTrue(j.evidence('test'));wav.write_bytes(b'x')
        self.assertFalse(j.evidence('test'))
    def test_crlf_and_exit(self):
        b=mod.with_name('START_JUNO.cmd').read_bytes()
        self.assertTrue(b'\r\n' in b and b'\n' not in b.replace(b'\r\n',b''))
        self.assertIn(b'exit /b %RC%',b);self.assertIn(b'JUNO_V10_4.py',b)
    def test_job_scope(self):
        j=self.j;dest=j.X/'sun_frames';dest.mkdir(parents=True)
        (self.t/'unrelated').write_bytes(b'x'*1000)
        (dest/'outside').symlink_to(self.t/'unrelated')
        with j.Meter('ashen full',['ashen','full','sun'],'run-01') as m:
            (dest/'f_0001.png').write_bytes(b'z'*153)
        self.assertEqual(m.row['output_scope']['after']['logical_bytes'],153)
        self.assertEqual(m.row['job_id'],'run-01')
    def test_meter(self):
        j=self.j
        with j.Meter('fixture') as m:time.sleep(.55)
        self.assertGreaterEqual(m.row['samples'],3)
        self.assertFalse(m.thread.is_alive())
if __name__=='__main__':unittest.main(verbosity=2)
