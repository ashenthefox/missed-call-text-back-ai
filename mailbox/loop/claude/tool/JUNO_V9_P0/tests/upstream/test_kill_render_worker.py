import importlib.util,sys,json,pathlib,os,signal,subprocess,random,time
sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
d=pathlib.Path(sys.argv[2]).resolve();j.ROOT=d/'ctl';j.ROOT.mkdir(exist_ok=True);j.X=d;j.LOG=j.ROOT/'log';j.RENDER='r'
kill_at=int(sys.argv[3]);tick=[0]
def step():
    tick[0]+=1
    if tick[0]==kill_at:os.kill(os.getpid(),signal.SIGKILL)
def put(p,b):
    with open(p,'wb') as f:
        f.write(b[:len(b)//2]);f.flush();step();f.write(b[len(b)//2:])
    step()
j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:{'script_sha':'s','scene_sha':'1'}
_r=os.replace
def rep(a,b):step();_r(a,b);step()
j.os.replace=rep
png=b'\x89PNG\r\n\x1a\n'+b'0'*40+b'IEND\xae\x42\x60\x82';jpg=b'\xff\xd8'+b'1'*40+b'\xff\xd9';N=6
def owner(a,env,*k,**kw):
    step()
    if a[-1] in('all-pre','plan'):
        (d/'s_vo').mkdir(exist_ok=True);put(d/'s_vo'/'vo',b'v'*20);(d/'out').mkdir(exist_ok=True);put(d/'out'/'ss_meta.json',json.dumps({'shots':{'a':[0,N]}}).encode())
    else:
        assert (d/'s_vo'/'vo').stat().st_size==20,'voice incomplete at finish'
        for p in sorted((d/'s_frames').glob('f_*.png')):
            assert j.png_ok(p),'broken frame reached finish';put(p.with_suffix('.jpg'),jpg);p.unlink();step()
        assert len([p for p in (d/'s_frames').glob('f_*.jpg') if j.jpg_ok(p)])==N,'finish with missing frames'
        put(d/'s_final.mp4',b'final'*10)
def render(a,env=None,check=True,cwd=None):
    fr=d/'s_frames';pp=fr/'.provenance.json'
    if pp.exists():
        try:json.loads(pp.read_text())
        except ValueError:return subprocess.CompletedProcess(a,1,'JSONDecodeError provenance')
    else:put(pp,b'{"fingerprint":"x"}')
    for i in range(N):
        p=fr/f'f_{i:04}.png'
        if not p.exists():put(p,png)
    return subprocess.CompletedProcess(a,0,'')
j.run_owner=owner;j.run=render
j.full_short('ashen','s',{})
assert (d/'s_final.mp4').read_bytes()==b'final'*10,'bad final'
