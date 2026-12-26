import importlib.util,sys,json,pathlib,tempfile,shutil,subprocess
sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
d=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();j.ROOT=d;j.X=d;j.W=d/'W';j.JUNO=d;j.LOG=d/'log';fails=0
def ok(c,w):
    global fails;print('PASS' if c else 'FAIL',w);fails+=not c
j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:{'script_sha':'s','scene_sha':'1'};j.RENDER='r'
png=b'\x89PNG\r\n\x1a\n'+b'0'*20+b'IEND\xae\x42\x60\x82';n=[0]
def owner(a,env,*k,**kw):
    if a[-1]=='all-pre':(d/'s_vo').mkdir();(d/'out').mkdir();(d/'out'/'ss_meta.json').write_text(json.dumps({'shots':{'a':[0,2]}}))
    else:(d/'s_final.mp4').write_bytes(b'v')
def render(a,env=None,check=True,cwd=None):
    n[0]+=1
    if n[0]==1:return subprocess.CompletedProcess(a,1,'STALE FRAMES in x')
    for i in (0,1):(d/'s_frames'/f'f_{i:04}.png').write_bytes(png)
    return subprocess.CompletedProcess(a,0,'')
j.run_owner=owner;j.run=render;j.full_short('ashen','s',{});ok(n[0]==2 and list(d.glob('s_frames.old-*')),'stale frames set aside, redrawn once')
# edit: half-copied inputs are set aside, then finished setup needs no copy space
(d/'Footage').mkdir();(d/'Music').mkdir();(d/'Footage'/'a.mp4').write_bytes(b'x'*1000)
E=j.W/'edit_jobs'/'e1'/'unstable_engine';(E/'input').mkdir(parents=True);(E/'input'/'a.mp4').write_bytes(b'x')
calls=[];j.run_owner=lambda a,env,*k,**kw:calls.append(a[:2])
free=[3*1024**3];j.shutil.disk_usage=lambda p:type('u',(),{'free':free[0]})
j.command_execute(('edit','setup','e1'),{'ready':True});ok(calls==[['edit','setup']] and list(E.glob('input.old-*')),'half copy set aside, setup runs')
(E/'INPUT_SOURCE_MANIFEST.json').write_text('{}');free[0]=2*1024**3;j.command_execute(('edit','setup','e1'),{'ready':True});ok(len(calls)==2,'second setup needs no copy space')
shutil.rmtree(d);print('FAILURES',fails)
