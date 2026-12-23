from act import *
g=Ashen(); g.fast(); g.cmd('tp AshenTheFox -583.9 63 -2.5'); g.step(10); print(g.p)
P=g.nav.path(g.p,(-608,68,38)); print([tuple(round(float(v),1) for v in q) for q in P[:24]],len(P))
n=g.nav; x,z=-584-n.X0,-3-n.Z0
for dz in range(-1,7): print(dz-3,[n.a[x+dx,z+dz,60-n.Y0:67-n.Y0].tolist() for dx in range(-3,3)])
def tk(i):
    if i%6==0: print(i,g.p,g.me['r'],g.me['hc'],g.me['g'],g.me['w'],flush=True)
g.follow(P,limit=90,tick=tk)
