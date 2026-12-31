"""Real HTTP loopback; Windows/bootstrap/owner execution mocked explicitly."""
import pathlib,tempfile,threading,time,json,hashlib,re,http.cookiejar,urllib.request,urllib.error,urllib.parse,sys,os,types
from test_hardening import load
j=load()
with tempfile.TemporaryDirectory() as t:
 d=pathlib.Path(t);j.JUNO=j.ROOT=j.W=d;j.LOG=d/'log'
 doc=d/'doc.txt';doc.write_text('Abc é '*20001,encoding='utf8')
 script=d/'script.py';scene=d/'scene.py';script.write_text('#' * 60001);scene.write_text('#' * 60002)
 j.exact_source=lambda x:doc;j.source_pair=lambda name:(script,scene)
 j.still_open=lambda lane:[{'path':'doc.txt','sha256':j.sha(doc),'done':False}]
 j.no_click_freeze=j.doctor=lambda:None;j.keep_awake=lambda x:None;j.half_affinity=lambda:{'simulated':True}
 j.os=types.SimpleNamespace(**{**vars(os),'name':'nt'});j.mem_status=lambda:None
 j.Meter=lambda *a:__import__('contextlib').nullcontext()
 calls=[];started=threading.Event();release=threading.Event();urls=[]
 def command(a,s):
  if a==('bootstrap',):s['ready']=True
  else:started.set();release.wait(8)
 j.command_execute=command
 j.run_owner=lambda a,*kw: (calls.append(a) or types.SimpleNamespace(returncode=0))
 j.open_chrome=lambda url:urls.append(url)
 th=threading.Thread(target=j.serve,daemon=True);th.start()
 deadline=time.monotonic()+8
 while not urls and time.monotonic()<deadline:time.sleep(.02)
 assert urls
 base=urls[0].split('/?')[0];opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
 page=opener.open(urls[0]).read().decode();csrf=re.search(r"const csrf='([^']+)'",page).group(1)
 def get(route,params=None):
  path=base+route+('?' + urllib.parse.urlencode(params) if params else '')
  try:
   with opener.open(path,timeout=10) as r:return r.status,json.load(r)
  except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
 def post(route,obj,token=csrf):
  q=urllib.request.Request(base+route,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json','Origin':base,'X-Juno-CSRF':token})
  try:
   with opener.open(q,timeout=10) as r:return r.status,json.load(r)
  except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
 def idle():
  for _ in range(200):
   s=get('/api/state')[1]
   if not s['active'] and not s['queue']:return s
   time.sleep(.025)
  raise AssertionError('worker did not become idle')
 idle()
 assert post('/api/queue',{'command':'doctor'},'é')[0]==403
 print('PASS non-ASCII forged CSRF rejected',flush=True)
 params={'lane':'shoebilly','index':0}
 record={**params,'sha256':j.sha(doc),'notes':'Read the complete rules and check all evidence before rendering any video.'}
 assert get('/api/document',{**params,'offset':60000})[0]==400
 assert post('/api/mark-read',record)[0]==400
 def chunks(path,p):
  off=0;raw=''
  while off is not None:
   code,res=get(path,{**p,'offset':off});assert code==200,res
   raw+=res['text'];off=res['next']
  return raw
 assert chunks('/api/document',params)==doc.read_text()
 assert post('/api/mark-read',record)[0]==200 and len(calls)==1
 print('PASS complete sequential-document coverage and mark-read',flush=True)
 pair={**j.source_hashes('demo'),'reviewed':True}
 assert post('/api/register',pair)[0]==400
 assert chunks('/api/source',{'slug':'demo','kind':'script'})==script.read_text()
 assert post('/api/register',pair)[0]==400
 assert chunks('/api/source',{'slug':'demo','kind':'scene'})==scene.read_text()
 assert post('/api/register',pair)[0]==200
 script.write_text('#' * 60001+'\n')
 assert post('/api/register',{**j.source_hashes('demo'),'reviewed':True})[0]==400
 print('PASS source pair review, digest invalidation, no partial registration',flush=True)
 assert post('/api/queue',{'command':'doctor'})[0]==200
 assert started.wait(4)
 assert post('/api/queue',{'command':'doctor'})[0]==400
 release.set();idle()
 print('PASS duplicate active command refused',flush=True)
 f=d/'CONTROLLER_JOB_RECEIPTS.jsonl';f.rename(d/'prev.jsonl');f.mkdir()
 assert post('/api/queue',{'command':'doctor'})[0]==200
 s=idle();assert s['history'][-1]['status']=='BLOCKED' and 'Receipt' in s['history'][-1]['error']
 assert get('/api/state')[0]==200;print('PASS receipt write failure stays responsive and reports BLOCKED',flush=True)
 f.rmdir()
 assert post('/api/queue',{'command':'doctor'})[0]==200
 assert idle()['history'][-1]['status']=='COMMAND_COMPLETED_NOT_RELEASED'
 print('PASS queue recovers after storage fault',flush=True)
 # A slow owner mutation cannot hold the state lock or interleave a queued command.
 entered=threading.Event();finish=threading.Event();mutation_result=[]
 def owner_wait(a,*kw):
  entered.set();assert finish.wait(5);return types.SimpleNamespace(returncode=0)
 j.run_owner=owner_wait
 t=threading.Thread(target=lambda:mutation_result.append(post('/api/mark-read',record)),daemon=True);t.start()
 assert entered.wait(3)
 start=time.monotonic();status=get('/api/state')[1]
 assert time.monotonic()-start<2 and status['mutation']
 assert post('/api/queue',{'command':'doctor'})[0]==400
 finish.set();t.join(5);assert mutation_result[0][0]==200
 print('PASS owner mutation keeps read-only state responsive and excludes jobs',flush=True)
 # A journal write failure must prevent acknowledging or executing the queued command.
 old_write=j.queue_write
 def refuse(*a,**kw):raise PermissionError('journal write simulation')
 j.queue_write=refuse
 assert post('/api/queue',{'command':'doctor'})[0]==400
 assert not get('/api/state')[1]['queue']
 j.queue_write=old_write
 print('PASS queue acceptance fails closed when journal writes fail',flush=True)
 # Real partial HTTP connections must not spawn unbounded threads.
 import socket
 host='127.0.0.1';port=int(base.rsplit(':',1)[1]);sockets=[]
 try:
  for _ in range(32):
   sock=socket.create_connection((host,port),timeout=3);sock.sendall(b'GET / HTTP/1.1\r\n');sockets.append(sock)
  time.sleep(.2)
  with socket.create_connection((host,port),timeout=3) as extra:
   assert b'503 Service Unavailable' in extra.recv(4096)
 finally:
  for sock in sockets:sock.close()
 for _ in range(40):
  try:
   if get('/api/state')[0]==200:break
  except (OSError,ValueError):pass
  time.sleep(.05)
 else:raise AssertionError('server did not recover after slow clients closed')
 print('PASS bounded slow-client concurrency and restored responsiveness',flush=True)
