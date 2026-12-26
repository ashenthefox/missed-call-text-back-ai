import importlib.util,sys,json,pathlib,tempfile,shutil,subprocess
def load():
    sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j);return j
j=load();d=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();j.ROOT=d;j.X=d;j.LOG=d/'log';fails=0
def ok(c,w):
    global fails;print('PASS' if c else 'FAIL',w);fails+=not c
a=j.only_one()
try:j.only_one();ok(False,'second copy allowed')
except RuntimeError:ok(True,'second copy refused')
a.close();j.only_one().close();ok(True,'lock freed after close')
code="import importlib.util,sys;s=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(s);s.loader.exec_module(j);print('MEOWZZZ \\u2620 \\U0001F98A')"
r=subprocess.run([sys.executable,'-c',code,sys.argv[1]],capture_output=True,env={'PYTHONIOENCODING':'cp1252'});ok(r.returncode==0,'odd characters on an old Windows console')
calls=[];h={'script_sha':'s','scene_sha':'1'}
j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:dict(h);j.RENDER='r'
png=b'\x89PNG\r\n\x1a\n'+b'0'*20+b'IEND\xae\x42\x60\x82';gate=[1]
def owner(x,env,*k,**kw):
    calls.append(x[-1]);(d/'out').mkdir(exist_ok=True)
    if x[-1] in('all-pre','plan'):
        (d/'s_vo').mkdir(exist_ok=True);(d/'out'/'ss_meta.json').write_text(json.dumps({'shots':{'a':[0,2]}}))
    else:
        (d/'s_final.mp4').write_bytes(b'v')
        if gate and gate.pop():raise RuntimeError('gate failed')
def render(*x,**k):
    for i in (0,1):(d/'s_frames'/f'f_{i:04}.png').write_bytes(png)
j.run_owner=owner;j.run=render
try:j.full_short('ashen','s',{})
except RuntimeError:ok(True,'gate failure raised')
h['scene_sha']='2';j.full_short('ashen','s',{});ok(calls==['all-pre','finish','plan','finish'],'scene edit keeps voice: %s'%calls)
h['script_sha']='new';calls.clear();j.full_short('ashen','s',{});ok(calls==['all-pre','finish'],'script edit redoes voice')
shutil.rmtree(d);print('FAILURES',fails)
