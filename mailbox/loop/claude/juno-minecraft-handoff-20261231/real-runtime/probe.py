import pathlib,subprocess,sys,time,socket,json,os,traceback
root=pathlib.Path(__file__).resolve().parent
client=subprocess.Popen([sys.executable,'-u',str(root/'launch.py')],stdout=open(root/'client2.log','w'),stderr=subprocess.STDOUT)
def log(*a):print(*a,flush=True)
try:
 start=time.monotonic()
 while True:
  try:s=socket.create_connection(('127.0.0.1',7777),timeout=3);s.settimeout(120);break
  except OSError:
   if client.poll()!=None or time.monotonic()-start>150:raise
   time.sleep(.8)
 r=s.makefile('r')
 def read():
  line=r.readline()
  if not line:raise EOFError('camera disconnected')
  return json.loads(line)
 def send(**k):s.sendall((json.dumps(k)+'\n').encode())
 state=read();log('CAMERA CONNECTED',state.get('scr'),state.get('w'),state.get('h'))
 def step(**k):
  send(go=1,**k);return read()
 for n in range(700):
  if state.get('me') and not state.get('scr'):break
  scr=state.get('scr') or {}
  if n%20==0:log('loading',n,scr.get('t'),scr.get('c'),str(scr.get('b'))[:250])
  b=next((b for b in scr.get('b',[]) if 'know what' in b[0].lower()),None)
  if b:
   state=step(mouse=[b[1]+b[3]/2,b[2]+b[4]/2,60]);state=step(btn=[0])
  else:state=step()
 else:raise RuntimeError('no playable world')
 (root/'inworld.json').write_text(json.dumps(state,indent=2));log('IN WORLD',state['me'].get('p'),state['me'].get('r'),state['me'].get('hp'))
 state=step(virt=True,fps=20,noswap=True,rd=5,keys='')
 for n in range(40):state=step()
 record=str(root/'native-proof')
 state=step(rec=record,crf=24)
 for n in range(80):
  if n==10:state=step(keys='up')
  elif n==30:state=step(keys='',look=[state['me']['r'][0]+35,state['me']['r'][1]],om=10)
  else:state=step()
  if n%20==0:log('native recording',n,state.get('f'),state['me']['p'])
 state=step(rec='',keys='')
 (root/'finalstate.json').write_text(json.dumps(state,indent=2));log('CAPTURE COMPLETE')
 # Maintain the real game, with idle key release, until an explicit stop or timeout.
 start=time.monotonic()
 while time.monotonic()-start<1200 and not (root/'stop.flag').exists():
  state=step(keys='')
  (root/'live-state.json').write_text(json.dumps({k:state.get(k) for k in ['me','scr','f','w','h']}))
  time.sleep(.05)
except Exception:
 traceback.print_exc()
finally:
 try:send(keys='',save=True);read();send(quit=True,go=1)
 except Exception:pass
 try:client.wait(timeout=20)
 except subprocess.TimeoutExpired:client.terminate()
