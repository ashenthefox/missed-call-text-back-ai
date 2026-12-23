from dbg import *
g=Ashen(); g.fast()
def tr(p0,q,n=80,ev=5,**k):
    g.cmd(f'tp AshenTheFox {p0[0]} {p0[1]} {p0[2]} 180 0'); g.step(8); P=g.nav.path(g.p,q); print([tuple(round(float(v),1) for v in q) for q in P[:12]],len(P))
    def tk(i):
        if i%ev==0: print(i,g.p,round(g.me['r'][0]%360),'hc',g.me['hc'],'g',g.me['g'],'spr',round(math.hypot(g.me['v'][0],g.me['v'][2]),2))
    g.follow(P,limit=n,tick=tk,**k)
tr((-549.1,70,-44.2),(-549,56,-62))
tr((-482,68,80),(-520,68,66),n=300,ev=12)
