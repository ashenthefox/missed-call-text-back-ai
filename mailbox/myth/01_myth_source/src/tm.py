# small test helper: rcon + stand-in
import sys,time,re; sys.path.insert(0,'/home/claude/myth/src'); from rc import R
r=R()
def js(s): open('/home/claude/myth/srv/mein','w').write(s+'\n')
def sc(n,o='myth'):
    m=re.search(r'has (-?\d+)',r(f'scoreboard players get {n} {o}')); return int(m.group(1)) if m else None
def pos(n='AshenTheFox'):
    s=r(f'execute as {n} run data get entity @s Pos'); return [round(float(x),1) for x in re.findall(r'(-?[\d.]+)d',s)]
def hp(n='AshenTheFox'):
    m=re.search(r'data: ([\d.]+)f',r(f'execute as {n} run data get entity @s Health')); return float(m.group(1)) if m else None
def go(x,y,z,rr=1.5,t=90):
    js(f'goTo({x},{y},{z},{rr})'); t0=time.time()
    while time.time()-t0<t:
        p=pos()
        if p and ((p[0]-x-.5)**2+(p[1]-y)**2+(p[2]-z-.5)**2)**.5<rr+1.6: print('  at',p,round(time.time()-t0,1),'s'); return True
        time.sleep(.7)
    print('  NOT THERE',pos(),'wanted',(x,y,z)); return False
def wait(cond,t=120,msg=''):
    t0=time.time()
    while time.time()-t0<t:
        if cond(): print('  ok',msg,round(time.time()-t0,1),'s'); return True
        time.sleep(.5)
    print('  TIMEOUT',msg,'st',sc('#st'),'ph',sc('#ph'),'k',sc('#k'),'t',sc('#t')); return False
def log(n=0):
    L=open('/home/claude/myth/srv/me.log').read().splitlines(); return L[n:]
