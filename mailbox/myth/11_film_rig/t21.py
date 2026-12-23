from nav import Nav
import numpy as np
n=Nav(None)
def opens(cx,cy,cz,R=30):
    out=[]
    for x in range(cx-R,cx+R):
        for z in range(cz-R,cz+R):
            X,Z=x-n.X0,z-n.Z0
            for y in range(cy-5,cy+5):
                Y=y-n.Y0-1
                if n.stand[X,Z,Y] and (n.hh[X,Z,Y+1:Y+28]==0).all(): out.append((x,y,z)); break
    S={(x,z):y for x,y,z in out}; best=[]
    for (x,z),y in S.items():
        c=sum(1 for dx in range(-6,7) for dz in range(-6,7) if (x+dx,z+dz) in S and abs(S[x+dx,z+dz]-y)<=1.1+.15*max(abs(dx),abs(dz))); best.append((c,x,y,z))
    best.sort(reverse=True); return best[:12]
b=opens(-608,67,38); print(b)
for c,x,y,z in b[:12:3]:
    try: print((x,y,z),len(n.path((-607,68,41),(x,y,z))))
    except Exception as e: print(e)
print(opens(-428,66,97,14)[:5]); print(opens(-644,157,66,12)[:5])
