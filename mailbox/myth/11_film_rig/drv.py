"""link to the game: one exchange per game tick (1/20 s of game time)"""
import socket,json,time,math
class Game:
    def __init__(s,wait=200):
        t=time.time()
        while True:
            try:
                s.k=socket.create_connection(('127.0.0.1',7777)); s.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1); s.r=s.k.makefile('r',encoding='utf8'); s.s=json.loads(s.r.readline()); break
            except (OSError,ValueError):
                if time.time()-t>wait: raise
                time.sleep(1)
        s.q=[]; s.hooks=[]; s.n=0; s.log=None
    def put(s,**o): s.k.sendall((json.dumps(o)+'\n').encode())
    def cmd(s,c): s.put(cmd=c); return json.loads(s.r.readline())['out'].strip()
    def blocks(s,pat,*box): s.put(findb=pat,box=list(box)); return json.loads(s.r.readline())['out']
    def raw(s): s.k.sendall(b'{"go":1}\n'); s.s=json.loads(s.r.readline())
    def step(s,n=1,**o):
        for i in range(n):
            o2=dict(o) if i==0 else {}
            o2['go']=1; s.put(**o2); s.s=json.loads(s.r.readline()); s.n+=1
            if s.log is not None: s.logline()
            for h in s.hooks: h(s)
        return s.s
    def logline(s):
        m=s.s.get('me',{}); s.log.write(json.dumps({'f':s.s['f'],'snd':s.s.get('snd'),'hp':m.get('hp'),'p':m.get('p'),'r':m.get('r'),'sc':{k:s.s.get('sc',{}).get(k) for k in('st','ph','t','k','fight','boss','b')},'scr':s.s.get('scr',{}).get('c')})+'\n')
    # ---- helpers
    @property
    def me(s): return s.s.get('me')
    @property
    def scr(s): return s.s.get('scr')
    def click(s,label):
        for b in s.scr['b']:
            if label.lower() in b[0].lower(): s.put(mouse=[b[1]+b[3]/2,b[2]+b[4]/2,60]); s.step(4); s.step(btn=[0]); return True
        return False
