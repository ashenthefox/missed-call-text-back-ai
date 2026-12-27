sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
T=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();kill_at=0;tick=[0]
def step():pass
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with open(p,'wb') as f:f.write(b[:len(b)//2]);f.flush();step();f.write(b[len(b)//2:])
    step()
class P:
    def __getattr__(s,n):
        if n=='name':return 'nt'
        if n in('replace','fsync'):
            def w(*a):step();r=getattr(os,n)(*a);step();return r
            return w
        return getattr(os,n)
j.os=P();j.platform=types.SimpleNamespace(machine=lambda:'AMD64');j.time=types.SimpleNamespace(sleep=lambda s:None,time_ns=__import__('time').time_ns)
j.JUNO=T;j.HERE=T;j.ROOT=T/'w'/'rt';j.MASTER=j.ROOT/'MASTER';j.TOOLS=j.ROOT/'_bootstrap';j.LOG=j.ROOT/'log';j.W=j.ROOT/'CW';j.X=j.W/'shorts'/'shorts_export'
j.ARCHIVE=T/'m.zip';j.ARCHIVE.write_bytes(b'PK\x05\x06'+b'\0'*18);j.ARCHIVE_BYTES=22
j.shutil=types.SimpleNamespace(**{n:getattr(shutil,n) for n in dir(shutil) if not n.startswith('_')});j.shutil.disk_usage=lambda p:types.SimpleNamespace(free=50<<30)
sys.modules['restore_base']=types.SimpleNamespace(master_rows=lambda z:[],verify_archive=lambda *a:None,restore=lambda *a:{},check_path=lambda p:None)
j.activate_ffmpeg=lambda e:None
WHOLE=b'x'*30
def run(args,env=None,check=True,cwd=None):
    a=[str(x) for x in args];t=' '.join(a);R=lambda c,o='{}':subprocess.CompletedProcess(args,c,o);step()
    def fail(m):
        if check:raise RuntimeError(m)
        return R(1,m)
    def whole(p):return p.is_file() and p.read_bytes()==WHOLE
    if '-m venv' in t or ' venv --python ' in t:
        d=pathlib.Path(a[-1]);put(d/'Scripts'/'python.exe',WHOLE);put(d/'pyvenv.cfg',WHOLE);return R(0)
    exe=pathlib.Path(a[0])
    if exe.name=='python.exe' and not whole(exe):return fail('broken python '+a[0])
    if 'pip install' in t and 'uv.windows' in t:put(exe.parent/'uv.exe',WHOLE);return R(0)
    if exe.name=='uv.exe':
        if not whole(exe):return fail('broken uv')
        return R(0,'uv 0.13.15')
    if 'localize.py' in t:
        if '--check' in a:return R(0) if whole(pathlib.Path(a[-1])/'shorts_export'/'z_last') else fail('OLD ENGINE')
        X=pathlib.Path(a[3])/'shorts_export';put(X/'a_first',WHOLE);put(X/'z_last',WHOLE);return R(0)
    if 'isolated_voice' in t:return R(0,'{"status":"WEIGHTS_HASH_VERIFIED"}')
    if 'RUN.py readiness ' in t:return R(0,'READINESS PREFLIGHT: PASS')
    return R(0)
j.proof_key=lambda *a:'synthetic-test-key'
j.evidence=lambda key:{'simulated':key} if key else None
j.run=run
(j.MASTER/'Kit'/'2 Tools').mkdir(parents=True,exist_ok=True)
