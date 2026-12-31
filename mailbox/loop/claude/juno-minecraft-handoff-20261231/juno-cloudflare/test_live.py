import json,urllib.request,urllib.error,time,sys
BASE='https://juno-native-mobile.ashenthefox-work.workers.dev'
token=sys.stdin.readline().strip()
def req(path,method='GET',body=None):
 h={'User-Agent':'JunoPlaytestQA/1.0','Authorization':'Bearer '+token}
 if body is not None:h['Content-Type']='application/json'
 with urllib.request.urlopen(urllib.request.Request(BASE+path,headers=h,method=method,data=json.dumps(body).encode() if body is not None else None),timeout=12) as r:
  return r.status,dict(r.headers),r.read()
def read():
 _,h,b=req('/api/frame');h={k.lower():v for k,v in h.items()}
 s=json.loads(h['x-juno-state']);assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
 return s,len(b)
deadline=time.monotonic()+70
while True:
 try:
  a,n=read()
  if time.time()-a['sent']/1000<10:break
 except (urllib.error.URLError,KeyError,AssertionError):pass
 if time.monotonic()>deadline:raise RuntimeError('no fresh actual frame')
 time.sleep(1)
print('FRAME',n,'bytes, state',a,flush=True)
client='cf-live-regression'
for seq,angle in [(1,12),(2,0)]:
 _,_,result=req('/api/input','POST',{'client':client,'seq':seq,'keys':[],'dx':angle,'dy':0,'commands':[]})
 print('INPUT ACCEPTED',result.decode(),flush=True)
 end=time.monotonic()+25
 while time.monotonic()<end:
  s,_=read()
  if s.get('ack',{}).get(client,0)>=seq:
   print('ACK',seq,'rotation',s.get('rot'),flush=True);break
  time.sleep(.25)
 else:raise RuntimeError('no native input ack')
 if seq==1:
  delta=(s['rot'][0]-a['rot'][0]+180)%360-180
  assert abs(delta-12)<1,delta
 else:assert abs((s['rot'][0]-a['rot'][0]+180)%360-180)<1
print('PASS: authenticated real frame & round-trip camera controls; rotation restored',flush=True)
