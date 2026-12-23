from act import *
g=Ashen(); g.fast(); print(g.p); n=g.nav
P=n.path(g.p,(-549,70,-44)); print([tuple(round(float(v),1) for v in q) for q in P[:12]])
for y in(68,69,70,71):
    print('y',y); 
    for z in range(-8,3): print(z,' '.join('%2d'%n.a[x-n.X0,z-n.Z0,y-n.Y0] for x in range(-553,-540)))
print(g.blocks('.*',-548,69,-5,-545,71,-1))
def tk(i):
    if i%5==0: print(i,g.p,round(g.me['r'][0]%360),g.me['hc'],g.me['g'])
g.follow(P,limit=40,tick=tk)
