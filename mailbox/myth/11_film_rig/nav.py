"""walkable map of the world and routes through it"""
import numpy as np,base64,zlib,os,heapq,math
class Nav:
    X0,Y0,Z0,X1,Y1,Z1=-680,-30,-95,-395,175,150
    def __init__(s,g,redo=False):
        f='/home/claude/film/nav.npy'
        if redo or not os.path.exists(f):
            P=[]
            for x in range(s.X0,s.X1+1,16):
                x2=min(x+15,s.X1); g.put(grid=[x,s.Y0,s.Z0,x2,s.Y1,s.Z1]); import json; r=json.loads(g.r.readline())['out']; assert r[0]!='!',r
                P.append(np.frombuffer(zlib.decompress(base64.b64decode(r)),np.uint8).reshape(x2-x+1,s.Z1-s.Z0+1,s.Y1-s.Y0+1))
            np.save(f,np.concatenate(P))
        s.a=np.load(f); h=s.a&31; s.h=h; bad=(s.a&0x40)>0; wat=(s.a&0x20)>0
        door=((s.a&0x80)>0); hh=np.where(door,0,h)
        clear=(hh==0)&~bad&~wat
        up1=np.zeros_like(clear); up1[:,:,:-1]=clear[:,:,1:]; up2=np.zeros_like(clear); up2[:,:,:-2]=clear[:,:,2:]
        full=(hh>0)&(hh<=16)
        s.stand=full&up1&up2&~bad&~wat            # feet at y+h/16
        s.clear=clear; s.wat=wat; s.hh=hh
        wall=np.zeros(s.stand.shape,np.uint8)
        up=np.zeros_like(clear); up[:,:,:-1]=~clear[:,:,1:]
        for dx in(-1,0,1):
            for dz in(-1,0,1):
                if dx or dz: wall+=np.roll(np.roll(up,dx,0),dz,1)
        s.wall=wall
    def ok(s,x,y,z): return 0<=x<s.a.shape[0] and 0<=z<s.a.shape[1] and 0<=y<s.a.shape[2]-3
    def snap(s,p,r=3):
        """nearest standing block for feet position p"""
        x,y,z=math.floor(p[0])-s.X0,math.floor(p[1]-0.01)-s.Y0,math.floor(p[2])-s.Z0; b=None
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                for dy in range(-3,3):
                    X,Y,Z=x+dx,y+dy,z+dz
                    if s.ok(X,Y,Z) and s.stand[X,Z,Y]:
                        d=(X+s.X0+.5-p[0])**2+(Z+s.Z0+.5-p[2])**2+2*abs(Y+s.Y0+s.hh[X,Z,Y]/16-p[1])
                        if b is None or d<b[0]: b=(d,(X,Y,Z))
        return b and b[1]
    def fits(s,x,y,z,w=.31):
        Y=math.floor(y+.001)-s.Y0
        for dx in(-w,w):
            for dz in(-w,w):
                X,Z=math.floor(x+dx)-s.X0,math.floor(z+dz)-s.Z0
                for k in(0,1):
                    h=s.hh[X,Z,Y+k]
                    if h and not(k==0 and h<16 and h/16<=y-math.floor(y)+.55): return False
        return True
    def line(s,a,b):
        n=int(math.hypot(b[0]-a[0],b[2]-a[2])/.18)+1
        for i in range(1,n+1):
            x=a[0]+(b[0]-a[0])*i/n; z=a[2]+(b[2]-a[2])*i/n
            if not(s.fits(x,a[1],z,.3) or (b[1]!=a[1] and s.fits(x,b[1],z,.3))): return False
        return True
    def path(s,a,b,drop=3,lim=600000,avoid=()):
        A=s.snap(a); B=s.snap(b)
        if not A or not B: raise Exception(f'no ground {a if not A else b}')
        S=s.stand; C=s.clear; H=s.hh; W=s.wall; op=[(0,0,A)]; G={A:0}; F={}; n=0
        while op:
            _,g0,c=heapq.heappop(op)
            if c==B: break
            if g0>G[c]: continue
            n+=1
            if n>lim: raise Exception('path too long')
            x,y,z=c; top=y+H[x,z,y]/16
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                X,Z=x+dx,z+dz
                if not s.ok(X,y,Z): continue
                for Y in(y+1,y,y-1,y-2,y-3):
                    if not S[X,Z,Y]: continue
                    t=Y+H[X,Z,Y]/16; dh=t-top
                    if dh>1.05 or dh<-drop: continue
                    if dh>0 and not C[x,z,y+3 if H[x,z,y]==16 else y+3]: break
                    if Y<y and not all(C[X,Z,k] for k in range(Y+1,y+3)): break
                    if dx and dz:
                        k=max(Y,y)
                        if not(C[x,Z,k+1] and C[x,Z,k+2] and C[X,z,k+1] and C[X,z,k+2]): break
                        if abs(dh)>0.6: break
                    q=(X,Y,Z); w=(1.414 if dx and dz else 1)+0.12*W[X,Z,Y]+(1.2 if dh>0.6 else 0)+(0.8*abs(dh) if dh<-1 else 0)
                    for ax,az,ar in avoid:
                        if abs(X+s.X0-ax)<ar and abs(Z+s.Z0-az)<ar: w+=6
                    v=g0+w
                    if v<G.get(q,1e9): G[q]=v; F[q]=c; heapq.heappush(op,(v+math.dist((X,Z),(B[0],B[2]))+0.5*abs(Y-B[1]),v,q))
                    break
        else: raise Exception(f'no route {a} -> {b}')
        P=[B]
        while P[-1]!=A: P.append(F[P[-1]])
        P=[(x+s.X0+.5,y+s.Y0+H[x,z,y]/16,z+s.Z0+.5) for x,y,z in P[::-1]]
        R=P[:]
        # soften the corners
        for _ in range(2):
            Q=P[:]
            for i in range(1,len(P)-1):
                c=tuple((P[i-1][k]+2*P[i][k]+P[i+1][k])/4 if k!=1 else P[i][1] for k in range(3))
                if s.fits(c[0],c[1],c[2]): Q[i]=c
            P=Q
        return [(q[0],float(q[1]),q[2],r[0],r[2]) for q,r in zip(P,R)]
