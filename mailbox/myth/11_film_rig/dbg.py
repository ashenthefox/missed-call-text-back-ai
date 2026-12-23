from act import *
def dump(n,p,r=5,ys=(-1,0,1,2)):
    X,Y,Z=[math.floor(v) for v in (p[0],p[1]+.01,p[2])]
    for dy in ys:
        print('y',Y+dy,'x',X-r,'..',X+r)
        for z in range(Z-r,Z+r+1): print('%4d'%z,' '.join(('%2d'%n.a[x-n.X0,z-n.Z0,Y+dy-n.Y0] if n.a[x-n.X0,z-n.Z0,Y+dy-n.Y0] else ' .')+('*' if (x,z)==(X,Z) else ' ') for x in range(X-r,X+r+1)))
if __name__=='__main__':
    g=Ashen(); g.fast(); a=[float(v) for v in sys.argv[1:4]] if len(sys.argv)>3 else None
    print(g.p); P=g.nav.path(g.p,a); print([tuple(round(float(v),1) for v in q) for q in P[:14]]); dump(g.nav,g.p)
    def tk(i):
        if i%4==0: print(i,g.p,round(g.me['r'][0]%360),'hc',g.me['hc'],'g',g.me['g'],g.me['v'])
    g.follow(P,limit=40,tick=tk)
