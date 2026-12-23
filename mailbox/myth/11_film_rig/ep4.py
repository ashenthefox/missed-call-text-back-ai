from ep3 import *
def track(g,who='me',side=65,d=4.6,h=1.9,th=1.2,lag=.18):
    """camera that walks along beside you"""
    st={}
    def f(i):
        yaw=st.get('yaw',g.me['r'][0]); yaw+=wrap(g.me['r'][0]-yaw)*.06; st['yaw']=yaw
        t=st.get('t',[g.p[0],g.p[1]+th,g.p[2]]); q=[g.p[0],g.p[1]+th,g.p[2]]; t=[t[k]+(q[k]-t[k])*(.45 if k!=1 else .15) for k in range(3)]; st['t']=t
        for a,dd in((side,d),(side*.6,d),(side*.3,d),(-side,d),(180,d*.8),(side,d*.6),(180,2.2)):
            if 'a' in st and g.t-st['sw']<30: a,dd=st['a']
            A=math.radians(yaw+a); c=[t[0]-math.sin(A)*dd,t[1]-th+h,t[2]+math.cos(A)*dd]
            if g.clear(c,t) or ('a' in st and g.t-st['sw']<8): break
        if st.get('a')!=(a,dd): cut=1; st['a']=(a,dd); st['sw']=g.t; st['c']=c
        else: cut=0
        c=[st['c'][k]+(c[k]-st['c'][k])*(1 if cut else .5) for k in range(3)]; st['c']=c
        cam=dict(p=c,a=[yawto(c,t),pitchto(c,t)])
        if cut: cam['cut']=1
        if 'on' not in st: st['on']=1; g.put(hud=False)
        g.put(cam=cam)
    return f
def c5(g):
    g.fast(); g.cmd('gamerule spawn_mobs false'); g.go(-552,62,-64); g.fast(False) if 0 else None
    g.rec('05a'); g.go(-549,71,-49); g.go(-548,70,-30,until=lambda: g.sc('st')==5 and g.p[2]>-36); g.cut()
    g.fast(); clean(g); g.go(-560,68,66); g.step(30); g.eat()
    g.rec('05b'); g.go(-576,69,66,tick=track(g,side=70,d=5)); g.camoff(); g.go(-592,66,66); g.cut()
    g.rec('05c'); g.go(-608,68,38,stop=1.1); g.listen(lambda: g.voices[-1][2]=='No.' and g.t>g.talkend+6,900,default='notpip',me=.5,cine=.5); g.cut()
    g.rec('05d'); g.go(-606.6,68,39.4,sprint=False,stop=.5); g.use_block(-605,68,39)
    if g.scr:
        g.step(14)
        for i in [k for k,q in enumerate(g.scr['s'][:27]) if q[2]]: g.click(i,shift=True,n=4); g.step(1) 
        g.step(8); g.close()
    g.open_inv(); g.tobar('diamond_sword',0); g.tobar('diamond_chestplate',8)
    i=g.find('totem_of_undying')
    if i is not None: g.hover(i); g.step(5,key=70)
    g.tobar('splash_potion',7,'Healing'); g.step(6); g.close()
    if 'diamond' not in ''.join(x[1] for x in g.me['inv'] if x[0]==38): g.equip('diamond_chestplate')
    g.step(4,slot=0); g.cut()
    g.fast(); g.go(-607,68,41); g.near('notpip',2.4); g.until(lambda: g.sc('t')>980,1300)
    g.rec('05e'); g.watch('notpip'); g.listen(lambda: g.sc('fight')==1,1500,default='notpip',me=.75,cine=.45)
    H=(-620,69,59); g.go(*H,hop=True,stop=2); t=g.t; g.boss(lambda: g.sc('fight')==0 and g.t-t>100 or g.sc('t')>2900,3000,dodge=.62,low=4,home=H); g.cut()
    g.rec('05f'); g.near('notpip',3.0); g.listen(lambda: g.sc('st')==6,1200,default='notpip',me=.6,cine=.5); g.cut()
def c6(g):
    g.fast(); clean(g); g.go(-448,68,66); g.step(40); g.eat(); tobar(g,'splash_potion',7,'Healing')
    if g.me['hp']<18: g.cmd('effect give AshenTheFox instant_health 1 3 true')
    g.rec('06a'); g.go(-431,65,73); g.go(-428,65,96,sprint=False,stop=1.5); g.listen(lambda: g.voices[-1][2]=="Don't tell him that!" and g.t>g.talkend+4,900,default='notpip',me=.8,cine=.5); g.cut()
    g.rec('06b'); g.lookat(-430,84,90,om=4); g.until(lambda: g.sc('fight')==1,300)
    g.boss(lambda: g.sc('k')>=2,5200,dodge=.84,low=7,home=(-428,65,97)); g.mark('down')
    g.listen(lambda: g.voices[-1][2].startswith("That's it") and g.t>g.talkend-20 or g.sc('k')>=3,200,default='notpip'); 
    for _ in range(8):
        e=next((q for q in g.items(40) if q[1]=='item:mace'),None)
        if not e: break
        g.go(*e[3:6],stop=.7,look=lambda: e[3:6],until=lambda: not any(q[1]=='item:mace' for q in g.items(40)))
        if g.inv('mace'): break
        g.step(6)
    print('   myth',g.inv('mace')); g.take(3); g.mark('myth')
    g.open_inv(); i=g.find('mace','Myth')
    if i is not None: g.hover(i); g.step(44); g.step(5,key=49); g.hover(36); g.step(16)
    g.close(); g.step(1,slot=0); g.cut()
    g.rec('06c'); g.lookat(-436,64.5,97); g.listen(lambda: g.sc('k')==4,1400,default='notpip',me=.8,cine=.55)
    g.go(-433,65,72,hop=True,until=lambda: g.sc('st')==7); g.go(-448,68,66,hop=True); g.cut()
SM='mace'
def gearup(g,film=True):
    """put on what the guards dropped"""
    w={x[0]:x[1] for x in g.me['inv']}
    n=[(a,s) for a,s in(('diamond_leggings',37),('diamond_boots',36),('netherite_chestplate',38)) if g.inv(a) and w.get(s)!=a]
    if not n and not (g.inv('totem_of_undying') and 40 not in w): return
    g.open_inv()
    for a,s in n: g.tobar(a,8); g.step(3); g.close(); g.equip(a); g.open_inv()
    if 40 not in {x[0] for x in g.me['inv']}:
        i=g.find('totem_of_undying')
        if i is not None: g.hover(i); g.step(5,key=70)
    g.step(4); g.close(); g.step(2,slot=0)
def belt(g):
    """Myth, sword, wind charges, healing where your fingers expect them"""
    g.fast(); clean(g); g.open_inv()
    for it,sl,nm in(('mace',0,'Myth'),('diamond_sword',1,None),('wind_charge',2,None),('golden_apple',5,None),('splash_potion',7,'Healing')):
        q=[x for x in g.me['inv'] if x[1]==it and (nm is None or nm in x[3])]
        if q and not any(x[0]==sl for x in q): g.tobar(it,sl,nm)
    if 40 not in {x[0] for x in g.me['inv']}:
        i=g.find('totem_of_undying')
        if i is not None: g.hover(i); g.step(5,key=70)
    g.close(); g.step(1,slot=0)
def c7(g):
    belt(g); g.until(lambda: g.sc('st')==7,100) if not getattr(g,'pat',0) else None
    for i in range(getattr(g,'pat',0),3):
        K=lambda: g.sc('k')==2*i+1 and g.sc('t')>=(-8 if i else 0)
        if i:
            g.fast(); belt(g); g.eat()
            if i==2: g.go(-618,69,59)
            else: g.go(-590,66,66,until=lambda: g.sc('t')>(420,460)[i-1]-90 or K())
            g.until(lambda: g.sc('t')>(420,460)[i-1]-60 or K(),600)
        g.rec(f'07{"abc"[i]}'); (g.go(-592,66,65,until=K,hop=True) if i<2 else g.go(-622,69,58,sprint=False,until=K))
        g.until(lambda: g.sc('k')>=2*i+1,300); g.until(lambda: bool(g.ents(GUARDS)),200)
        q=g.ents(GUARDS)
        if q:
            g.watch(q[0][1],om=10); g.listen(lambda: g.voices[-1][1] in GUARDS and g.t>g.talkend-6 or g.d(g.ents(GUARDS)[0] if g.ents(GUARDS) else [0]*3+g.p)<6,90,default=q[0][1])
        g.fight(GUARDS,lambda: g.sc('k')>=2*i+2,2600,low=8,smash=.12); g.step(8); g.take(6,rad=14); g.cut(); print('   hp',g.me['hp'])
        if any(g.inv(a) and not any(x[0]==sl and x[1]==a for x in g.me['inv']) for a,sl in(('diamond_leggings',37),('diamond_boots',36))): g.rec(f'07{"def"[i]}'); gearup(g); g.cut()
    g.fast(); g.until(lambda: g.sc('st')==8,300)
def c8(g):
    g.fast(); g.eat(); g.until(lambda: g.sc('ph')==0,200); g.step(30)
    g.go(-601,66,52)
    g.rec('08a'); g.go(-608,68,37.6,stop=1.0); g.listen(lambda: g.voices[-1][2].startswith('Try it') and g.t>g.talkend+2,1500,default='notpip',me=.8,cine=.5); g.cut()
    g.rec('08b'); g.go(-606.8,68,36.4,sprint=False,stop=.5); g.use_block(-605,68,36)
    if g.scr:
        g.step(10)
        for i in [k for k,q in enumerate(g.scr['s'][:27]) if q[2]]: g.click(i,shift=True,n=6)
        g.step(5); g.close()
    g.go(-609.4,68,35.2,sprint=False,stop=.5); g.use_block(-611,68,34)
    if g.scr:
        bk=lambda w: [k for k,q in enumerate(g.scr['s']) if k>2 and q[2]=='enchanted_book' and 'minecraft:'+w in q[5]]
        print('   books',bk('density'),bk('breach'))
        for a,b in(('density','breach'),('breach','density')):
            if not bk(a) or not bk(b): continue
            g.click(bk(a)[0],n=10); g.click(0,n=11); g.click(bk(b)[0],n=10); g.click(1,n=11); g.hover(2,n=16); g.step(34); g.click(1,shift=True,n=7); g.click(0,shift=True,n=7)
        # and once with Myth itself
        m=g.find('mace','Myth',range(3,60))
        if m is not None: g.click(m,n=10); g.click(0,n=10); g.step(26); g.click(0,shift=True,n=9)
        g.close()
    belt2(g); g.cut()
    g.rec('08c'); g.near('notpip',2.6,sprint=False); g.listen(lambda: g.voices[-1][2].startswith('Oddly keeps') and g.t>g.talkend+30,1500,default='notpip',me=.8,cine=.5); g.cut()
    g.fast(); g.go(-607,68,38.5); g.until(lambda: g.ent('Oddly') is not None and g.d(g.ent('Oddly'))<14,1500)
    g.rec('08d'); g.listen(lambda: g.sc('st')==9,1200,default='Oddly',cine=.4); g.go(-600,66,56,hop=True); g.cut()
def belt2(g):
    if not g.hot('mace')==0 and g.inv('mace','Myth'): g.open_inv(); g.tobar('mace',0,'Myth'); g.close(); g.step(1,slot=0)
