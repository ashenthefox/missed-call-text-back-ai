import importlib.util,sys,json,pathlib,types,threading,time,shutil,tempfile,subprocess,urllib.request,urllib.error,http.cookiejar,re,os,random,socket
exec(open('boot_common.py').read())
url={};j.open_chrome=lambda u:url.update(u=u);j.half_affinity=lambda:{};j.no_click_freeze=lambda:None;j.keep_awake=lambda on:None;j.mem_status=lambda:{};j.detect_devices=lambda:{'cycles':'CPU'}
calls=[];orig=j.run
def counting(args,*a,**k):calls.append(' '.join(map(str,args)));return orig(args,*a,**k)
j.run=counting
j.main();first=sum(('acceptance' in c or 'selftest' in c) for c in calls);calls.clear();j.main();second=sum(('acceptance' in c or 'selftest' in c) for c in calls)
print('slow tests run: first start',first,'| restart',second)
threading.Thread(target=j.serve,daemon=True).start()
while not url:time.sleep(.05)
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
html=op.open(url['u']).read().decode();base=url['u'].split('/?')[0];port=int(base.rsplit(':',1)[1]);csrf=re.findall(r"['\"]([A-Za-z0-9_-]{40,})['\"]",html)[0]
codes={};lock=threading.Lock()
def hit():
    random.seed()
    for i in range(150):
        k=random.randrange(6)
        try:
            if k==0:op.open(base+'/api/state',timeout=10).read();c=200
            elif k==1:c=urllib.request.urlopen(base+'/api/state',timeout=10).status
            else:
                body=random.choice([json.dumps({'command':'devices'}),'{','x'*20000,json.dumps({'command':'rm -rf /'}),'[]',''])
                h={'Content-Type':'application/json','Origin':base,'X-Juno-CSRF':csrf}
                if k==5:h['X-Juno-CSRF']='wrong'
                c=op.open(urllib.request.Request(base+'/api/queue',data=body.encode(),headers=h),timeout=10).status
        except urllib.error.HTTPError as e:c=e.code
        except Exception as e:c=type(e).__name__
        with lock:codes[c]=codes.get(c,0)+1
t=[threading.Thread(target=hit) for _ in range(20)];[x.start() for x in t];[x.join() for x in t]
for raw in (b'GARBAGE\r\n\r\n',b'POST /api/queue HTTP/1.1\r\nHost: evil\r\nContent-Length: -5\r\n\r\n',b'\0'*5000):
    s=socket.create_connection(('127.0.0.1',port));s.sendall(raw);s.settimeout(3)
    try:s.recv(100)
    except OSError:pass
    s.close()
time.sleep(1);print('3000 requests from 20 at once:',codes,'| still answering:',op.open(base+'/api/state').status)
assert sum(codes.values())==3000 and all(k in (200,400,403) for k in codes),codes
shutil.rmtree(T)
