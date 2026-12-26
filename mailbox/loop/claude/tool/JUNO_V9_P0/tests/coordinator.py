"""Exercise orchestration and receipt matching. No Windows processes or live installation."""
import os,pathlib,sys,subprocess,tempfile,types,importlib.util,json,io,contextlib
from unittest.mock import patch
from pathlib import Path
spec=importlib.util.spec_from_file_location('j',Path(sys.argv[1]).resolve())
j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
for free,expected in ((19.6,2),(60,4)):
    with tempfile.TemporaryDirectory(prefix='Việt ! ') as t:
        j.JUNO=Path(t);j.ROOT=j.JUNO/'03_WORK'/'JUNO_NATIVE_RUNTIME_26DEC'
        j.RENDER,j.TTS,j.EDIT=[j.ROOT/name/'python.exe' for name in ['render','tts','edit']]
        for p in [j.RENDER,j.TTS,j.EDIT]:p.parent.mkdir(parents=True);p.write_bytes(b'fixture')
        j.shutil=types.SimpleNamespace(disk_usage=lambda p:types.SimpleNamespace(free=int(free*(1<<30))))
        calls=[]
        class Fake:
            def __init__(self,argv,**kw):
                options=argv[4:]
                assert options[0]=='--setup'
                folder=j.ROOT.parent/'J9_clean' if options[1].startswith('--clean') else j.ROOT
                if '--clean-first' in options:assert not folder.exists()
                folder.mkdir(exist_ok=True)
                calls.append(options)
                (folder/('P0_'+str(len(calls))+'.json')).write_text(json.dumps({'arguments':options,'controller':j.sha(Path(j.__file__)),'passed':free>=20}))
                self.stdout=io.BytesIO(b'native launch simulated\n')
            def wait(self):return 0 if free>=20 else 2
        with patch.object(j,'sys',types.SimpleNamespace(platform='win32')),patch.dict(os.environ,{'SystemRoot':str(j.JUNO)}),patch.object(j.subprocess,'Popen',Fake):
            with contextlib.redirect_stdout(io.StringIO()):code=j.p0_matrix()
        rec=json.loads(next(j.ROOT.parent.glob('P0_RUN_*/summary.json')).read_bytes())
        print(free,'GiB simulated:',len(calls),'launches. Result',code,[i['passed'] for i in rec['cases']])
        assert len(calls)==expected and len(rec['cases'])==4 and code==(0 if free>=20 else 2)
        assert all(c['passed'] for c in rec['cases'])==(free>=20)
