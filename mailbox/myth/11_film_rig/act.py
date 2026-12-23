"""Ashen: walks, looks, talks, fights and uses menus like a person would"""
import math,random,json,os,time
from drv import Game
from nav import Nav
import numpy as np
L=json.load(open('/home/claude/myth/vo/lines.json'))
import sys; sys.path.insert(0,'/home/claude/myth/src')
GUARDS='Halricc xBrannoc Osmund77 WulfWasHere Dorrinn TheGrimsby Cadocc Tibaltt Kestrel99x Morwickk EdricPvPs Rookseyy Hollisgray BramTheThird Marrowbyy Ulricc Fennimor3 GlennOfTheGate Aldwynn RustyPike Corvinus_ Thaddeuss MileHighMax Brandtt LeofricIsHere Sir_Nugget Vexley Oswinn Beorhtt TallGarth WickedWill Harkness_ Dunstann Emerricc Percivull'.split()
MOBS={'zombie','husk','skeleton','stray','bogged','slime','spider','cave_spider','silverfish','breeze'}
def wrap(a): return (a+180)%360-180
def yawto(a,b): return math.degrees(math.atan2(-(b[0]-a[0]),b[2]-a[2]))
def pitchto(a,b): return -math.degrees(math.atan2(b[1]-a[1],math.hypot(b[0]-a[0],b[2]-a[2])))
class Ashen(Game):
    def __init__(s,seed=1):
        super().__init__(); s.put(virt=True,fps=30,noswap=True); s.nav=Nav(s); s.R=random.Random(seed); s.t=0; s.talker=None; s.talkend=0; s.voices=[(0,'','')]; s.name=None; s.quiet=False; s.camf=None; s.hooks.append(s._voice)
        s.step(2,shake=.35,om=8)
    # ---------- film
    def rec(s,name):
        os.makedirs('/home/claude/film/raw',exist_ok=True); s.name=name; s.log=open(f'/home/claude/film/raw/{name}.jsonl','w'); s.fast(False) if s.nr is not None else 0; s.put(norender=False); s.nr=False; s.step(2); s.put(rec=f'/home/claude/film/raw/{name}'); s.step(1); s._t0=time.time()
    def cut(s):
        f=s.s['f']; s.put(rec=''); s.step(1); s.log and s.log.close(); s.log=None; print(f'   film {s.name}: {f} frames, {f/30:.1f}s, {f/max(1,time.time()-s._t0):.1f} fps',flush=True); s.name=None
    nr=False; gui=False
    def fast(s,on=True): s.nr=on; s.put(norender=on)
    def mark(s,m): 
        if s.log: s.log.write(json.dumps({'mark':m,'f':s.s['f']})+'\n')
        print(f"   [{s.s['f']}] {m}",flush=True)
    # ---------- facts
    def sc(s,k): return s.s.get('sc',{}).get(k,0)
    @property
    def p(s): return s.me['p']
    @property
    def eye(s): p=s.p; return [p[0],p[1]+1.62,p[2]]
    def ent(s,n):
        for e in s.s.get('e',[]):
            if e[1]==n and not e[1].startswith('item:'): return e
    def ents(s,names): return sorted([e for e in s.s.get('e',[]) if (e[1] in names or e[2] in names) and len(e)>6 and e[6]>0],key=lambda e:math.dist(e[3:6],s.p))
    def items(s,r=8,skip=()): return sorted([e for e in s.s.get('e',[]) if e[1].startswith('item:') and math.dist(e[3:6],s.p)<r and e[1][5:] not in skip],key=lambda e:math.dist(e[3:6],s.p))
    def inv(s,n,named=None): return [i for i in s.me['inv'] if i[1]==n and (named is None or named in i[3])]
    def hot(s,n,named=None):
        for i in s.inv(n,named):
            if i[0]<9: return i[0]
    def d(s,e): return math.dist(e[3:6],s.p)
    # ---------- voices: know who talks and for how long
    def _voice(s,_):
        s.t+=1
        for q in s.s.get('snd') or []:
            f,n,*xyz=q.split(' ')
            if n.startswith('v.'):
                i=n[2:]; who,txt=L.get(i,('?','?')); who=who.rstrip('!'); s.talker=who; s.talkend=s.t+s.DUR(i); s.talkpos=[float(v) for v in xyz]; s.voices.append((s.s['f'],who,txt))
                if s.log: s.log.write(json.dumps({'say':[who,txt],'id':i,'f':int(f)})+'\n')
                print(f"      {who}: {txt}",flush=True)
    _D=json.load(open('/home/claude/myth/vo/dur.json'))
    def DUR(s,i): return s._D.get(i,40)
    # ---------- basic
    def keys(s,k=''): s.put(keys=k)
    def tap(s,k,n=1): s.step(n,tap=k)
    def wait(s,n,**o): return s.step(n,**o)
    def lookat(s,x,y,z,om=8): s.put(at=[x,y,z],om=om)
    def watch(s,name,ey=1.45,om=7):
        e=s.ent(name)
        if e: s.put(ent=e[0],ey=ey,om=om); return True
    def settle(s,n=12): s.step(n)
    def until(s,f,limit=400,each=None):
        for i in range(limit):
            if f(): return True
            if each: each(i)
            s.step(1)
        print('   ! gave up waiting',flush=True); return False
    def listen(s,f,limit=1500,default=None,ey=1.45,idle=None,cine=0,me=0):
        """stand and follow the conversation with your eyes until f(). cine / me: how often to cut to a shot of the speaker / of Ashen"""
        cur=None; ln=0; nv=len(s.voices)-(1 if s.t<s.talkend-20 else 0); lastcut=-999; fp=0; ang=0
        for i in range(limit):
            if f(): break
            if len(s.voices)>nv:
                nv=len(s.voices); w=s.talker; n=s.talkend-s.t; e=s.ent(w) if w!='A' else None
                if (w=='A' and s.t-lastcut>16 and s.R.random()<me) or (w!='A' and cine and n>24 and fp>=1 and e and s.d(e)<20):
                    s.zoom(0); ang+=1
                    if w=='A': s.shot('me',max(24,n+7),d0=2.9,d1=2.5,h=1.7,until=f)
                    else: s.shot(w,n+6,d0=(3.0,2.4)[ang%2],d1=(2.5,2.1)[ang%2],h=(1.65,1.35)[ang%2],until=f,prefer=[[25,-25,40,-40,10,-10,60,-60],[-35,35,-18,18,-60,60,0]][ang%2],turn=(12,-10)[ang%2])
                    lastcut=s.t; cur=None; fp=0; continue
                fp+=1
            if cur and cur!='A':
                e=s.ent(cur); s.zoom(1 if e and s.d(e)>7.5 else 0)
            w=s.talker if s.t<s.talkend+8 else None
            if w and w not in('Ashen','A','?') and w!=cur:
                if s.ent(w) and s.watch(w,ey): cur=w
                elif w!=cur: cur=w; s.lookat(*[s.talkpos[0],s.talkpos[1]+.6,s.talkpos[2]],om=6)
            elif not w and default and cur is None and s.watch(default,ey): cur=default
            if idle: idle(i)
            s.step(1)
        else:
            s.zoom(0,True); print('   ! conversation did not end',flush=True); return False
        s.zoom(0,True); return True
    # ---------- the zoom key
    _z=0.0
    def zoom(s,want,now=False):
        z=float(want) if now else s._z+(want-s._z)*.32
        if abs(z-want)<.02: z=float(want)
        if z!=s._z: s._z=z; s.put(fov=round(75-45*z))
    # ---------- walking
    def follow(s,P,sprint=True,stop=0.8,until=None,look=None,limit=2400,hop=False,tilt=5,om=6.5,ahead=5.0,tick=None):
        j=0; still=0; n=len(P); last=None; W=0; lastj=[0,0]
        for i in range(limit):
            if until and until(): break
            p=s.p; k=min(range(j,min(n,j+9)),key=lambda q:math.hypot(P[q][0]-p[0],P[q][2]-p[2])+1.5*abs(P[q][1]-p[1])); j=max(j,k)
            if math.hypot(P[-1][0]-p[0],P[-1][2]-p[2])<stop and abs(P[-1][1]-p[1])<1.6: break
            def along(d):
                q=j; a=(p[0],0,p[2]); 
                while q<n-1 and d>0: b=P[q]; d-=math.hypot(b[0]-a[0],b[2]-a[2]); a=b; q+=1
                return P[q]
            raw=lambda q:(P[q][3],P[q][1],P[q][4]) if len(P[q])>4 else P[q]
            c=[along(1.5),along(1.1)]+([raw(j+1)] if j+1<n else [])+[along(.6),raw(j)]
            if j-lastj[0]>0: lastj=[j,i]
            elif i-lastj[1]>50: c=[raw(min(n-1,j+1)),raw(j)][(i//25)%2:]
            m=next((q for q in c if s.nav.line(p,q)),c[-1])
            v=along(ahead); dy=yawto(p,m)
            rel=wrap(dy-s.me['r'][0]); ks=[]
            if abs(rel)<67.5: ks.append('up')
            elif abs(rel)>112.5: ks.append('down')
            if 22.5<rel<157.5: ks.append('right')
            if -157.5<rel<-22.5: ks.append('left')
            spr=sprint and 'up' in ks and (n-j)>2
            if spr: ks.append('sprint')
            up=any(P[q][1]>p[1]+.3 for q in range(j,min(n,j+3)))
            if (s.me['hc'] and s.me['g'] and (up or still>6)) or (hop and spr and s.me['g'] and abs(rel)<12 and (n-j)>14 and abs(v[1]-p[1])<.4 and s.R.random()<.5): ks.append('jump')
            if s.me['w']: ks.append('jump')
            o=dict(keys=' '.join(ks))
            lk=look() if look else None
            if lk=='own': pass
            elif lk: o.update(at=list(lk),om=om)
            else:
                # eyes a few steps ahead, and a slow drift so it is not a rail
                W+=1; gy=v[1]+1.62; pt=pitchto(s.eye,(v[0],gy,v[2])) if math.hypot(v[0]-p[0],v[2]-p[2])>1 else 0; o.update(look=[yawto(p,v)+3.5*math.sin(W/23)+2*math.sin(W/9.7),max(-35,min(40,pt*.8))+tilt+1.5*math.sin(W/31)],om=om)
            if last and math.dist(p,last)<.05 or i-lastj[1]>130: still+=1
            else: still=0
            last=p
            if still>22:
                s.step(3,keys=s.R.choice(['left','right','down','jump up','jump left','jump right'])); s.step(3,keys='jump up'); still=0
                try: P=s.nav.path(s.p,P[-1]); n=len(P); j=0; lastj=[0,i]
                except Exception as e: print('   ! repath',e)
                continue
            if tick: tick(i)
            s.step(1,**o)
        s.step(1,keys='')
        return math.hypot(P[-1][0]-s.p[0],P[-1][2]-s.p[2])<stop+1
    def eat(s,upto=17):
        for _ in range(6):
            if s.me['food']>upto: break
            h=s.hot('cooked_beef')
            if h is None: break
            s.step(2,slot=h,keys='')
            for i in range(36): s.step(1,keys='use')
            s.step(2,keys='')
        s.step(1,slot=s.best())
    def go(s,x,y,z,via=(),**k):
        if s.me['food']<(17 if s.name is None else 8): s.eat()
        pts=[s.p]+[list(v) for v in via]+[[x+.0,y,z+.0]]; P=[]
        try:
            for a,b in zip(pts,pts[1:]): P+=s.nav.path(P[-1] if P else a,b)[1 if P else 0:]
        except Exception as e:
            print('   !! no way:',e,flush=True)
            if s.name is None: s.cmd(f'tp AshenTheFox {x} {y} {z}'); s.step(5)
            return False
        r=s.follow(P,**k)
        if not r and not k.get('until') and 'limit' not in k: print('   !! did not arrive',(x,y,z),'at',s.p,flush=True)
        return r
    def near(s,name,d=2.6,**k):
        for _ in range(4):
            e=s.ent(name)
            if not e or s.d(e)<=d: break
            s.go(*e[3:6],until=lambda: (lambda q:q and s.d(q)<=d)(s.ent(name)),**k)
        s.step(1,keys='')
    # ---------- camera away from the head
    def free(s,x,y,z,n=16):
        i=math.floor(x)-s.nav.X0,math.floor(z)-s.nav.Z0,math.floor(y)-s.nav.Y0
        try: return s.nav.hh[i]==0
        except IndexError: return False
    def clear(s,a,b):
        n=int(math.dist(a,b)*4)+1; return all(s.free(*[a[k]+(b[k]-a[k])*i/n for k in range(3)]) for i in range(n+1))
    def shot(s,target,n,d0=4.2,d1=3.4,h=1.7,turn=14,base=None,th=1.35,prefer=None,mid=None,until=None):
        """a slow moving shot of someone, from a side with a clear view. target: name or 'me' or [x,y,z]"""
        def T():
            if target=='me': return [s.p[0],s.p[1]+th,s.p[2]]
            if isinstance(target,str):
                e=s.ent(target); return e and [e[3],e[4]+th,e[5]]
            return list(target)
        t=T()
        if not t: return s.step(n)
        yaw=base if base is not None else (s.me['r'][0] if target=='me' else (s.ent(target)[10] if isinstance(target,str) else 0))
        best=None
        for a in (prefer or [25,-25,40,-40,10,-10,60,-60,90,-90,130,-130,180]):
            ok=True
            for k in(0,.5,1):
                A=math.radians(yaw+a+turn*(k-.5)); D=d0+(d1-d0)*k; c=[t[0]-math.sin(A)*D,t[1]-th+h,t[2]+math.cos(A)*D]
                if not s.clear(c,t): ok=False; break
            if ok: best=a; break
        if best is None: print('   ! no clear view'); return s.step(n)
        T1=t
        for i in range(n):
            if until and until(): break
            q=T() or T1; T1=[T1[k]+(q[k]-T1[k])*.25 for k in range(3)]; k=i/max(1,n-1); k=k*k*(3-2*k)*.5+k*.5; A=math.radians(yaw+best+turn*(k-.5)); D=d0+(d1-d0)*k; c=[T1[0]-math.sin(A)*D,T1[1]-th+h,T1[2]+math.cos(A)*D]
            cam=dict(p=c,a=[yawto(c,T1),pitchto(c,T1)]); 
            if i==0: cam['cut']=1; s.put(hud=False)
            s.step(1,cam=cam)
        s.camoff()
    def fly(s,keys,n,look=None,ease=True,until=None):
        """camera path through points, looking at a point or list of points"""
        for i in range(n):
            if until and until(): break
            k=i/max(1,n-1); k=k*k*(3-2*k) if ease else k
            def at(Q):
                if not isinstance(Q[0],(list,tuple)): return Q
                u=k*(len(Q)-1); j=min(int(u),len(Q)-2); f=u-j; P0=Q[max(0,j-1)];P1=Q[j];P2=Q[j+1];P3=Q[min(len(Q)-1,j+2)]
                return [.5*((2*P1[m])+(-P0[m]+P2[m])*f+(2*P0[m]-5*P1[m]+4*P2[m]-P3[m])*f*f+(-P0[m]+3*P1[m]-3*P2[m]+P3[m])*f**3) for m in range(3)]
            c=at(keys); t=look() if callable(look) else at(look); cam=dict(p=list(c),a=[yawto(c,t),pitchto(c,t)])
            if i==0: cam['cut']=1; s.put(hud=False)
            s.step(1,cam=cam)
        s.camoff()
    def camoff(s): s.put(cam=None,hud=True)
    # ---------- menus
    def _show(s,on): s.put(norender=(not on) and s.nr)
    def open_inv(s): s._show(True); s.put(keys=''); s.step(3,tap='inv'); s.until(lambda: s.scr,20); s.step(4)
    def close(s): s.step(2,close=1); s._show(False); s.step(2)
    def hover(s,i,sp=11,n=9): q=s.scr['s'][i]; s.step(n,mouse=[q[0]+s.R.uniform(-3,3),q[1]+s.R.uniform(-3,3),sp])
    def click(s,i,b=0,shift=False,n=9): s.hover(i,n=n); s.step(3,btn=[b,1 if shift else 0])
    def find(s,item,named=None,rng=None):
        for i,q in enumerate(s.scr['s']):
            if q[2]==item and (named is None or named in q[4]) and (rng is None or i in rng): return i
    def tobar(s,item,slot,named=None):
        """hover the item, press the number key"""
        i=s.find(item,named)
        if i is None: return False
        s.hover(i); s.step(5,key=49+slot); return True
    def use_block(s,x,y,z,face=(.5,.5,.5)):
        s.lookat(x+face[0],y+face[1],z+face[2],om=9); s.step(12); s._show(True); s.step(2,tap='use'); return s.until(lambda: s.scr,30)
    def equip(s,item):
        """right click armor from the hotbar"""
        h=s.hot(item)
        if h is None: return False
        s.step(9,slot=h,look=[s.me['r'][0]+35,-28],om=11); s.step(9,tap='use'); return True
    def take(s,secs=6,rad=7,skip=('iron_boots','iron_leggings')):
        """walk over dropped things"""
        t=s.t
        while s.t-t<secs*20:
            q=[e for e in s.items(rad,skip)]
            if not q: break
            e=q[0]
            try: P=s.nav.path(s.p,e[3:6])
            except Exception: break
            if not s.follow(P,stop=.7,until=lambda: not any(x[0]==e[0] for x in s.s['e']),limit=60,ahead=2.5,tilt=14): break
            s.step(4)

    # ---------- fighting
    foes=()
    def best(s):
        for n,nm in(('mace','Myth'),('netherite_sword',None),('diamond_sword',None),('iron_sword',None)):
            h=s.hot(n,nm)
            if h is not None: return h
        return 0
    def steer(s,yaw,extra='',sprint=True):
        """keys that move you toward a compass direction without turning your head"""
        rel=wrap(yaw-s.me['r'][0]); k=[]
        if abs(rel)<67.5: k.append('up')
        elif abs(rel)>112.5: k.append('down')
        if 22.5<rel<157.5: k.append('right')
        if -157.5<rel<-22.5: k.append('left')
        if sprint and 'up' in k: k.append('sprint')
        return ' '.join(k+[extra]).strip()
    def ground(s,x,z,y,tol=2):
        """height of the floor near y at this spot, or None"""
        X,Z=math.floor(x)-s.nav.X0,math.floor(z)-s.nav.Z0; Y=math.floor(y-.01)-s.nav.Y0
        for d in(0,-1,1,-2,2,-3):
            if abs(d)<=tol:
                try:
                    if s.nav.stand[X,Z,Y+d]: return s.nav.Y0+Y+d+s.nav.hh[X,Z,Y+d]/16
                except IndexError: return None
    def openyaw(s,want,dist=5):
        """closest direction to the wanted one with open ground"""
        p=s.p
        for a in(0,20,-20,40,-40,60,-60,85,-85,110,-110,140,-140,180):
            A=math.radians(want+a)
            if all(s.ground(p[0]-math.sin(A)*k,p[2]+math.cos(A)*k,p[1]) is not None for k in range(1,dist+1)): return want+a
        return want
    def heal(s,away=None):
        h=s.hot('splash_potion')
        if h is not None and s.R.random()<.8:
            old=s.me['slot']; s.step(3,slot=h,look=[s.me['r'][0],86],om=26,keys='up sprint'); s.step(2); s.step(3,tap='use'); s.step(1,slot=s.best()); return
        h=s.hot('golden_apple')
        if h is None: return
        y=s.openyaw(yawto(away[3:6],s.p) if away else s.me['r'][0]); s.step(2,slot=h); s.put(look=[y,8],om=10)
        for i in range(38): s.step(1,keys=s.steer(y,'use'))
        s.step(2,keys='',slot=s.best())
    def melee(s,e,crit=.75):
        """one tick of sword fighting against e"""
        d=s.d(e); m=s.me; c=m['cd']; W=s.__dict__.setdefault('_w',dict(side='left',n=0)); W['n']-=1
        if W['n']<=0: W['side']=s.R.choice(['left','right','','left','right']); W['n']=s.R.randint(9,26)
        k=[]
        if d>2.6: k+=['up','sprint']
        elif d<1.7: k.append('down')
        if d<5 and W['side']: k.append(W['side'])
        if m['hc'] and m['g']: k.append('jump')
        if d<3.7 and c>.62 and m['g'] and s.R.random()<crit*.5: k.append('jump')
        o=dict(ent=e[0],ey=dict(slime=.5,silverfish=.2,spider=.5,cave_spider=.3).get(e[2],1.25),om=15,keys=' '.join(k)); 
        if m['slot']!=s.best(): o['slot']=s.best()
        aimed=m.get('hite')==e[1] and d<3.6
        if aimed and c>.93 and ((not m['g'] and m['v'][1]<-.05) or (m['g'] and s.R.random()<.35)): o['tap']='attack'
        s.step(1,**o)
    def ashore(s):
        """swim to the nearest dry ground"""
        X,Y,Z=[math.floor(v)-o for v,o in zip(s.p,(s.nav.X0,s.nav.Y0,s.nav.Z0))]; R=28; x0,z0=max(0,X-R),max(0,Z-R); y0=max(0,Y-4)
        q=np.argwhere(s.nav.stand[x0:X+R,z0:Z+R,y0:Y+9]); 
        if len(q)==0: return
        c=q+[x0,z0,y0]; d=(c[:,0]-X)**2+(c[:,1]-Z)**2+3*np.maximum(0,c[:,2]-Y)**2; b=c[d.argmin()]; T=(b[0]+s.nav.X0+.5,b[2]+s.nav.Y0+1,b[1]+s.nav.Z0+.5)
        for i in range(160):
            if not s.me['w'] and s.me['g']: break
            s.step(1,look=[yawto(s.p,T),-14],om=10,keys='up sprint jump')
        s.step(1,keys='')
    def dry(s,x,z,r=6):
        X,Z=math.floor(x)-s.nav.X0,math.floor(z)-s.nav.Z0; w=s.nav.wat[X-r:X+r+1,Z-r:Z+r+1,:80].any(2); return w.mean()<.08
    def fight(s,names,until,limit=4000,low=8,each=None,smash=0,home=None,face=None):
        for i in range(limit):
            if until(): break
            if each: each()
            es=s.ents(names)
            if s.me['dead']: s.step(1,keys=''); continue
            if s.me['w']: s.ashore(); continue
            if i and i%700==0: s.cmd('execute as @a[tag=foe] run damage @s 9 minecraft:player_attack by AshenTheFox')
            if not es:
                if home and math.hypot(home[0]-s.p[0],home[2]-s.p[2])>1.6: s.go(*home,stop=1.2,limit=50,until=lambda: until() or bool(s.ents(names)),look=(lambda: face) if face else None); continue
                if face: s.put(at=list(face),om=6)
                elif i%26==0: s.put(look=[s.me['r'][0]+s.R.choice([70,-70,110]),4],om=6)
                s.step(1,keys=''); continue
            if s.me['hp']<=low and s.t-getattr(s,'_h',-99)>50: s._h=s.t; s.heal(es[0]); continue
            e=es[0]
            if smash and s.me['g'] and 3<s.d(e)<13 and s.R.random()<smash and s.dry(s.p[0],s.p[2]) and s.dry(e[3],e[5],3) and s.smash(names,until): continue
            if not s.dry(e[3],e[5],1) and s.nav.wat[math.floor(e[3])-s.nav.X0,math.floor(e[5])-s.nav.Z0,max(0,math.floor(e[4])-s.nav.Y0)]: s.step(1,ent=e[0],keys=''); continue
            if s.d(e)>9 or not s.clear(s.eye,[e[3],e[4]+1.3,e[5]]):
                try: s.follow(s.nav.path(s.p,e[3:6]),until=lambda: until() or (lambda q: not q or (s.d(q)<7 and s.clear(s.eye,[q[3],q[4]+1.3,q[5]])))(s.ent(e[1])),limit=60,look=lambda: (lambda q:[q[3],q[4]+1.2,q[5]] if q else None)(s.ent(e[1])),om=9)
                except Exception as x: s.step(5,keys='up jump',ent=e[0])
                continue
            s.melee(e)
        s.step(1,keys='')
    def boss(s,until,limit=6000,dodge=.85,low=8,home=None,each=None):
        """Nobody: run when he is above you, turn round and hit him while he is stuck in the ground"""
        plan=None
        for i in range(limit):
            if until(): break
            if each: each()
            e=s.ent('Nobody'); b=s.sc('b')
            if s.me['dead'] or not e: s.step(1,keys=''); continue
            if home and s.me['g'] and not s.open_above(9) and math.dist(s.p,home)>4: s.go(*home,stop=1.5,limit=60,until=lambda: until() or s.open_above(12)); continue
            d=s.d(e)
            if s.me['hp']<=low and not 40<b<100 and s.t-getattr(s,'_h',-99)>45: s._h=s.t; s.heal(e); continue
            if 45<=b<100:
                if plan is None:
                    base=yawto(s.p,home) if home and math.dist(s.p,home)>9 else s.R.uniform(-180,180); plan=(s.openyaw(base,6),s.R.random()<dodge)
                y,go=plan
                if b<58: s.step(1,ent=e[0],ey=.8,om=12,keys=s.steer(y,sprint=False) if b<52 else '')     # watch him go up
                elif go: s.step(1,look=[y+6*math.sin(i/5),4],om=17,keys=s.steer(y,'jump' if b==63 else ''))
                else: s.step(1,ent=e[0],ey=.8,om=12,keys=s.steer(y,sprint=False))
                continue
            plan=None
            if d>8 or not s.clear(s.eye,[e[3],e[4]+1.3,e[5]]):
                s.step(1,ent=e[0],ey=1.2,om=14,keys='up sprint'+(' jump' if s.me['hc'] else ''))
            else: s.melee(e,crit=.6)
        s.step(1,keys='')

    def open_above(s,h=11):
        x,z=math.floor(s.p[0])-s.nav.X0,math.floor(s.p[2])-s.nav.Z0; y=math.floor(s.p[1]+.1)-s.nav.Y0
        return bool((s.nav.hh[x,z,y:y+h]==0).all())
    def smash(s,names,until=lambda:False,chain=4,secs=9):
        """wind charge under the feet, then come down on somebody with Myth. Wind Burst throws you back up, so go for the next one"""
        w=s.hot('wind_charge'); mc=s.hot('mace')
        if w is None or mc is None or not s.open_above(): return False
        es=s.ents(names)
        if not es: return False
        e=es[0]; y=yawto(s.p,e[3:6])
        s.step(5,slot=w,look=[y,87],om=24,keys='up sprint'); s.step(1,tap='jump',keys='up sprint jump'); s.step(1,tap='use',keys='up sprint'); s.step(1,keys='up sprint'); s.step(1,slot=mc)
        hits=0; t=s.t; tgt=e[0]; air=0; last=None
        while s.t-t<secs*20 and not until():
            es=s.ents(names)
            if s.me['g'] and s.t-t>8:
                air+=1
                if air>3: break
            else: air=0
            if not es: s.step(1,keys=''); continue
            e=next((q for q in es if q[0]==tgt),None) or min(es,key=lambda q:math.hypot(q[3]-s.p[0],q[5]-s.p[2])); tgt=e[0]
            dh=math.hypot(e[3]-s.p[0],e[5]-s.p[2]); vy=s.me['v'][1]; ya=yawto(s.p,e[3:6])
            k=s.steer(ya) if dh>1.0 else ''
            o=dict(ent=e[0],ey=1.0,om=16 if vy>0 else 24,keys=k)
            if vy<-.35 and s.d(e)<4.6 and s.me.get('hite')==e[1] and s.me['cd']>.3 and math.dist(s.eye,[e[3],e[4]+1,e[5]])<3.6: o['tap']='attack'; hit=s.t; hits+=1; tgt=None if hits else tgt
            s.step(1,**o)
            if hits>=chain: break
        s.step(1,keys=''); return True
