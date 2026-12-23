from ep4 import *
CR=(-482,68,60)
def c9(g):
    belt(g); g.fast(); g.eat(); g.go(-530,68,66)
    g.rec('09a'); g.go(-484,68,61.5,hop=True,stop=1.2,until=lambda: g.p[0]>-494); g.go(-483,68,60.5,sprint=False,stop=1.0,look=lambda: (-481.5,71.4,47))
    g.watch('notpip',1.3,om=6)
    # hold on people, no jokes, slow shots only
    done=set()
    def scene():
        v=g.voices[-1][2]
        if g.t<g.talkend+3 and v not in done:
            done.add(v)
            if v.startswith('Yes. Let him'): g.shot('KingVarro',g.talkend-g.t+22,d0=3.4,d1=2.6,h=1.5,turn=8)
            elif v.startswith('This one hid'): g.shot('notpip',g.talkend-g.t+10,d0=3.2,d1=2.4,h=1.0,th=1.0,turn=10)
            elif v.startswith('One mace.'): g.shot('KingVarro',g.talkend-g.t+14,d0=2.8,d1=2.2,h=1.2,turn=6)
            elif v=='Ashen.': g.shot('notpip',g.talkend-g.t+12,d0=2.4,d1=2.1,h=1.1,th=1.1,turn=4)
            elif v=='Check the chat.': g.watch('notpip',1.1,om=5); return True
            g.watch('notpip',1.2,om=9); g.step(1)
        return False
    g.until(scene,1500); g.until(lambda: g.ent('notpip') is None or g.ent('notpip')[6]<=0,200); g.mark('pip'); g.put(shake=.15); g.step(46)
    g.shot('me',70,d0=3.4,d1=2.5,h=1.6,turn=8); g.lookat(-481.5,70.2,47,om=3); g.step(60); g.cut(); g.put(shake=.35)
def c10(g):
    g.fast(); g.until(lambda: g.sc('st')==10,400); g.step(10)
    g.rec('10a'); e=next((q for q in g.items(24) if 'shield' in q[1] or 'bread' in q[1]),None)
    if e: g.go(*e[3:6],stop=1.0,sprint=False,look=lambda:e[3:6]); g.step(12)
    g.take(5,rad=10); g.mark('shield')
    # check the chat, for real
    g._show(True); g.step(3,tap='chat'); g.until(lambda: g.scr,20); g.step(16,mouse=[60,250]); g.mark('chat')
    for i in range(7): g.step(6,scroll=1)
    g.step(50); 
    for i in range(6): g.step(6,scroll=1)
    g.step(40); g.close(); g.cut()
    g.rec('10b'); g.go(-482,69,55,sprint=False,stop=1.0,look=lambda:(-481.5,71.4,47)); g.until(lambda: g.sc('ph')==1,60)
    g.listen(lambda: g.voices[-1][2]=='I typed it.' and g.t>g.talkend,1500,default='KingVarro',me=.5,cine=.6); g.watch('KingVarro',1.4,om=6); g.step(10); g.mark('typed')
    g.listen(lambda: g.voices[-1][2].startswith('Everyone out') and g.t>g.talkend-14,1200,default='Nobody',me=.7,cine=0)
    g.go(-482,68,108,via=[(-471,68,60),(-474,68,76)],hop=True,limit=330); g.cut()
def c11(g):
    g.fast(); g.until(lambda: g.sc('st')==11,300); g.eat(); g.go(-482,68,104)
    if g.me['hp']<18: g.cmd('effect give AshenTheFox instant_health 1 3 true')
    g.rec('11a'); g.go(-482,68,118,sprint=False,stop=1.3); g.listen(lambda: g.sc('k')==1,1800,default='SableKnight',me=.8,cine=.45); g.cut()
    g.rec('11b'); gearup(g); g.close() if g.scr else 0; g.cut(); belt(g)
    g.rec('11c'); g.go(-482,68,84,hop=False,tick=track(g,side=165,d=5.5,h=2.4)); g.camoff(); g.cut()
    g.fast(); g.go(-482,68,30,sprint=False)
    g.rec('11d'); g.go(-482,72,12,sprint=False,stop=1.2,tick=track(g,side=30,d=6,h=1.2)); g.camoff(); g.go(-482,79,2,until=lambda: g.sc('k')==2)
    G=lambda: g.sc('k')!=2; g.fight(GUARDS,G,4200,low=8,smash=.10); g.mark('won'); g.step(10); g.cut(); print('   hp',g.me['hp'])
    g.rec('11e'); g.listen(lambda: g.voices[-1][2].startswith('His elytra') and g.t>g.talkend-30,600,default='SableKnight')
    g.go(-482,89,-44,sprint=True); e=next((q for q in g.items(60) if q[1]=='item:elytra'),None); print('   elytra',e)
    if e: g.go(*e[3:6],stop=.9,look=lambda:e[3:6]); g.take(3,rad=6)
    wing(g); g.listen(lambda: g.sc('st')==12,700,default='SableKnight',me=.9,cine=.4); g.cut()
def wing(g):
    g.open_inv(); g.tobar('elytra',8); print('   rockets',g.tobar('firework_rocket',6)); g.step(4); g.close(); g.equip('elytra'); g.step(2,slot=0)
def flyto(g,T,limit=900,until=None):
    """rockets and wings to a point, coming in from above"""
    r=g.hot('firework_rocket'); assert r is not None,'no rockets'
    g.step(8,slot=r,look=[yawto(g.p,T),-30],om=9,keys=''); g.step(3,keys='up sprint'); g.step(4,keys='up sprint jump'); g.step(2,keys='up'); g.step(2,keys='up jump'); g.step(1,keys='',look=[yawto(g.p,T),-42],om=12); g.step(1,tap='use')
    last=0; land=0
    for i in range(limit):
        if until and until(): return True
        p=g.p; dh=math.hypot(T[0]-p[0],T[2]-p[2]); up=T[1]-p[1]; v=g.me['v']; sp=math.sqrt(sum(q*q for q in v))
        if g.me['g'] and i>14: g.step(1,keys=''); return dh<9 and abs(up)<4
        k=''
        if not g.me['fly'] and not g.me['g'] and i>4: k='jump' if i%4<2 else ''
        y=yawto(p,T)
        if dh>34 or up>2: want=max(-48,min(20,-math.degrees(math.atan2(up+13,max(10,dh*.55)))))
        else: want=max(-6,min(75,-math.degrees(math.atan2(up,max(1.2,dh-1.5)))))          # nose down to the deck
        if dh<9 and up<0: want=max(want,38)
        if dh<7 and -up<5 and sp>.7: want=-25                                              # flare
        o=dict(look=[y+(3*math.sin(i/17) if dh>30 else 0),want],om=7 if dh>30 else 11,keys=k)
        if i-last>26 and (dh>40 or up>4) and (sp<1.1 or up>6): o['tap']='use'; last=i
        g.step(1,**o)
    return False
def c12(g):
    g.fast(); belt(g); g.open_inv(); g.tobar('firework_rocket',6); g.close(); g.eat()
    if g.me['hp']<18: g.cmd('effect give AshenTheFox instant_health 1 3 true')
    if not any(x[0]==38 and x[1]=='elytra' for x in g.me['inv']): g.equip('elytra')
    g.go(-482,89,-8)
    g.rec('12a'); ok=flyto(g,(-647.5,156,66.5)); g.cut(); print('   landed',ok,g.p,g.me['hp'])
    if math.dist(g.p,(-647,156,66))>12: g.fast(); g.cmd('tp AshenTheFox -648 156 66.5 -90 0'); g.step(10)
    g.fast(); belt(g); chest(g)
    g.rec('12b'); g.watch('Nobody'); g.listen(lambda: g.sc('k')==1,1200,default='Nobody',me=.7,cine=.45)
    def back(): 
        if g.p[1]<150: g.cmd('tp AshenTheFox -647 156 66.5 -90 0'); g.step(3)
    g.boss(lambda: g.sc('k')!=1,5200,dodge=.86,low=8,home=(-644,156,66.5),each=back); g.mark('dive')
    n=g.ent('Nobody'); y=g.openyaw(yawto((-617.5,0,66.5),g.p),3); 
    for i in range(20): g.step(1,**({'ent':g.ent('Nobody')[0],'ey':1.0,'om':10} if g.ent('Nobody') else {}),keys=g.steer(y,sprint=True) if i<9 else '')
    for i in range(160):
        e=g.ent('Nobody')
        if not e: break
        g.step(1,ent=e[0],ey=.8,om=9)
    g.mark('fell'); g.step(30); g.cut()
def chest(g):
    w={x[0]:x[1] for x in g.me['inv']}
    if w.get(38)=='elytra' and g.inv('netherite_chestplate'): g.open_inv(); g.tobar('netherite_chestplate',8); g.close(); g.equip('netherite_chestplate'); g.step(1,slot=0)
def c13(g):
    g.fast(); g.until(lambda: g.sc('st')==13,300); g.cmd('tp AshenTheFox -626 69 61 -45 5'); g.step(5)
    g.rec('13a'); g.go(-620,69,64,sprint=False,stop=1.2); e=next((q for q in g.items(30) if q[1]=='item:mace'),None); print('   crown',e)
    if e: g.go(*e[3:6],stop=.9,sprint=False,look=lambda:e[3:6]); g.take(3)
    g.listen(lambda: g.voices[-1][2].startswith('No more maces') and g.t>g.talkend+4,1500,default='SableKnight',me=.9,cine=.5)
    c=g.inv('mace','Crown'); print('   have',c)
    if c and c[0][0]>8: g.open_inv(); g.tobar('mace',8,'Crown'); g.close(); c=g.inv('mace','Crown')
    g.go(-616.5,69,69.4,sprint=False,stop=.7,look=lambda:(-616,68.3,72)); g.lookat(-616,68.7,72.1,om=5); 
    if c: g.step(24,slot=c[0][0])
    g.mark('throw'); g.step(4,tap='drop'); g.lookat(-616,68.4,71.5,om=5); ok=g.until(lambda: g.sc('k')==1,100)
    if not ok: print('   ! not burnt'); g.cmd('kill @e[type=item,distance=0..]'); g.cmd('loot spawn -613.5 70.5 72 loot myth:crown'); g.until(lambda: g.sc('k')==1,60)
    g.step(20,slot=0); g.watch('SableKnight',1.4,om=5); g.listen(lambda: g.voices[-1][2]=='Yeah.' and g.t>g.talkend,400,default='SableKnight')
    g.shot('me',46,d0=3.2,d1=2.3,h=1.6,turn=10); g.lookat(g.p[0],g.p[1]+.9,g.p[2]+2,om=4); g.until(lambda: g.sc('st')==99,400); g.step(40); g.cut()
