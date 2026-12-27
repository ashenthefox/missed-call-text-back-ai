"""Real process, actual SIGINT, simulated owner/Windows bindings."""
import sys,os,subprocess,tempfile,pathlib,time,threading,json,urllib.request,http.cookiejar,re,signal
from test_hardening import MODEL,load
def until(pred,seconds=8):
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  if pred():return
  time.sleep(.025)
 raise AssertionError('timeout')
with tempfile.TemporaryDirectory() as temp:
 d=pathlib.Path(temp)
 code="""import importlib.util,sys,os,pathlib,types,time
s=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(s);s.loader.exec_module(j)
d=pathlib.Path(sys.argv[2]);j.JUNO=j.ROOT=j.W=d;j.LOG=d/'log'
p=d/'doc';p.write_text('complete source for review')
j.exact_source=lambda x:p;j.still_open=lambda lane:[{'path':'doc','sha256':j.sha(p),'done':False}]
j.no_click_freeze=j.doctor=lambda:None;j.keep_awake=lambda x:None;j.half_affinity=lambda:{}
j.os=types.SimpleNamespace(**{**vars(os),'name':'nt'});j.mem_status=lambda:None
j.Meter=lambda *a:__import__('contextlib').nullcontext()
j.command_execute=lambda a,s:s.update(ready=True)
def owner(*a,**k):
 (d/'mutation-started').touch()
 while not (d/'release').exists():time.sleep(.025)
 return types.SimpleNamespace(returncode=0)
j.run_owner=owner;j.open_chrome=lambda u:(d/'url').write_text(u)
j.serve()
"""
 with (d/'stdout').open('w') as output:
  child=subprocess.Popen([sys.executable,'-I','-c',code,str(MODEL),str(d)],stdout=output,stderr=subprocess.STDOUT)
  try:
   until(lambda:(d/'url').exists())
   url=(d/'url').read_text();base=url.split('/?')[0];op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   csrf=re.search(r"const csrf='([^']+)'",op.open(url,timeout=4).read().decode()).group(1)
   def state():return json.load(op.open(base+'/api/state',timeout=4))
   until(lambda:state()['ready'] and not state()['active'])
   doc=json.load(op.open(base+'/api/document?lane=edit&index=0&offset=0',timeout=4))
   req=urllib.request.Request(base+'/api/mark-read',data=json.dumps({'lane':'edit','index':0,'sha256':doc['sha256'],'notes':'I have inspected this complete document and all contents.'}).encode(),headers={'Content-Type':'application/json','Origin':base,'X-Juno-CSRF':csrf})
   responses=[]
   def post():
    try:responses.append(op.open(req,timeout=8).status)
    except OSError as e:responses.append(str(e))
   th=threading.Thread(target=post,daemon=True);th.start()
   until(lambda:(d/'mutation-started').exists())
   child.send_signal(signal.SIGINT);time.sleep(.75)
   assert child.poll() is None,'Controller exited while owner mutation still running'
   j=load();j.JUNO=j.ROOT=d
   try:
    lock=j.only_one()
   except RuntimeError:pass
   else:lock.close();raise AssertionError('Controller released exclusive lock too early')
   (d/'release').touch();assert child.wait(timeout=5)==0
   j.only_one().close()
   th.join(2)
   print('PASS real SIGINT waits for active mutation; exclusive workspace lock preserved until finished',flush=True)
  finally:
   if child.poll() is None:child.kill();child.wait()
