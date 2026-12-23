from nav import Nav
import numpy as np
n=Nav(None); P0=(-564,-3,-64)
T=dict(sA=(-588,4,-62),sB=(-583,4,-62),sC=(-588,9,-62),sD=(-588,-1,-47),sE=(-588,4,-49),sF=(-593,9,-47),sG=(-583,9,-47),v1=(-593,-5,-50),v2=(-583,-5,-50),v3=(-588,10,-45),v4=(-583,10,-65),v5om=(-581,11,-50),v6om=(-619,9,-64),v7=(-625,15,-69),ch1=(-633,4,-60),ch2=(-627,10,-64),mid=(-590,-3,-64))
for k,q in T.items():
    try: p=n.path(P0,q); print(k,'ok',len(p),[tuple(round(float(v)) for v in z) for z in p[::10]])
    except Exception as e: print(k,'NO',str(e)[:80], n.snap(q) and tuple(int(a+b) for a,b in zip(n.snap(q),(n.X0,n.Y0,n.Z0))))
# floor map near y -3..-1
for y in(-4,-2,3,8):
    print('y',y)
    for z in range(-76,-38): print(z,''.join('#' if n.hh[x-n.X0,z-n.Z0,y+1-n.Y0]>0 else('.' if n.stand[x-n.X0,z-n.Z0,y-n.Y0] else ' ') for x in range(-635,-555)))
