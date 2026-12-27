# Simulated Windows: whole bootstrap twice, dashboard over real HTTP, injected failures.
import importlib.util,os,sys,json,pathlib,types,threading,time,shutil,tempfile,subprocess,urllib.request,http.cookiejar,re
def load():
    sp=importlib.util.spec_from_file_location('j%f'%time.time(),sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j);return j
j=load();T=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();fails=0
def ok(c,w):
    global fails;print('PASS' if c else 'FAIL',w);fails+=not c
class P:
    def __getattr__(s,n):return 'nt' if n=='name' else getattr(os,n)
j.os=P();j.platform=types.SimpleNamespace(machine=lambda:'AMD64')
j.mem_status=lambda:{}
j.shutil=types.SimpleNamespace(**{n:getattr(shutil,n) for n in dir(shutil) if not n.startswith("_")});j.shutil.disk_usage=lambda p:types.SimpleNamespace(free=50*1024**3)
j.JUNO=T;j.ROOT=T/'03_WORK'/'rt';j.MASTER=j.ROOT/'MASTER';j.TOOLS=j.ROOT/'_bootstrap';j.LOG=j.ROOT/'log.txt';j.W=j.ROOT/'ChannelWork';j.X=j.W/'shorts'/'shorts_export';j.HERE=T
# doctor on a brand-new folder must not crash
try:j.doctor();ok(True,'doctor runs on a fresh folder')
except Exception as e:ok(False,'doctor on fresh folder: %r'%e)
j.ARCHIVE=T/'m.zip';j.ARCHIVE.write_bytes(b'PK\x05\x06'+b'\0'*18);j.ARCHIVE_BYTES=22
sys.modules['restore_base']=types.SimpleNamespace(master_rows=lambda z:[],verify_archive=lambda *a:None,restore=lambda *a:{'files':0},check_path=lambda p:None)
j.activate_ffmpeg=lambda env:None
j.proof_key=lambda *a:"synthetic-test-key"
j.evidence=lambda key:{"simulated":key} if key else None
(T/"Music").mkdir();(T/"Footage").mkdir()
def mk(bad):
    def run(args,env=None,check=True,cwd=None):
        t=' '.join(str(a) for a in args);R=lambda c,o='':subprocess.CompletedProcess(args,c,o)
        if bad and bad in t:
            if check:raise RuntimeError('boom '+bad)
            return R(1)
        if '--version' in t and 'uv' in t:return R(0,'uv 0.13.15')
        if 'isolated_voice_weights' in t:return R(0,json.dumps({'status':'WEIGHTS_HASH_VERIFIED'}))
        if 'RUN.py readiness ' in t:return R(0,'READINESS PREFLIGHT: PASS')
        return R(0,'{}')
    return run
for bad,expect in [(None,[]),(None,[]),('voice_acceptance',['voice']),('selftest',['selftest']),('native_bindings',['bindings'])]:
    j.run=mk(bad)
    if bad:sys.argv.append('--full-check')
    try:
        rc=j.main();b=json.loads((j.ROOT/'LANE_BLOCKS.json').read_text());ok(rc==0 and sorted(b)==expect and (j.ROOT/'_checks').is_dir(),'bootstrap with failure=%s -> blocks %s'%(bad,list(b)));time.sleep(1.1)
    except Exception as e:ok(False,'bootstrap failure=%s: %r'%(bad,e))
    finally:
        if bad:sys.argv.remove('--full-check')
j.run=mk('pip sync')
try:j.main();ok(False,'broken package install must stop')
except RuntimeError:ok(True,'broken package install stops with a message')
# dashboard over real HTTP
url={};j.open_chrome=lambda u:url.update(u=u);j.half_affinity=lambda:{'allowed_logical_cores':8};j.no_click_freeze=lambda:None;j.keep_awake=lambda on:None;j.mem_status=lambda:{}
j.run=mk(None);j.detect_devices=lambda:{'cycles':'CPU'}
threading.Thread(target=j.serve,daemon=True).start()
for _ in range(100):
    if url:break
    time.sleep(.1)
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
html=op.open(url['u']).read().decode();base=url['u'].split('/?')[0];csrf=re.findall(r"['\"]([A-Za-z0-9_-]{40,})['\"]",html)[0]
def post(cmd):
    r=urllib.request.Request(base+'/api/queue',data=json.dumps({'command':cmd}).encode(),headers={'Content-Type':'application/json','Origin':base,'X-Juno-CSRF':csrf})
    try:return op.open(r).status
    except urllib.error.HTTPError as e:return e.code
state=lambda:json.load(op.open(base+'/api/state'))
def idle():
    for _ in range(200):
        s=state()
        if not s['active'] and not s['queue']:return s
        time.sleep(.1)
s=idle();ok(s['ready'],'dashboard: bootstrap completes and shows ready')
for c in ('doctor','devices'):ok(post(c)==200,'queue '+c)
s=idle();h={' '.join(x['command']):x for x in s['history']};ok(h['devices']['status'].startswith('COMMAND'),'devices completes')
ok(post('rm -rf x')==400,'dashboard refuses other commands')
try:urllib.request.urlopen(base+'/api/state');ok(False,'no-cookie read')
except urllib.error.HTTPError as e:ok(e.code==403,'no access without session')
shutil.rmtree(T);print('FAILURES',fails);sys.exit(bool(fails))
