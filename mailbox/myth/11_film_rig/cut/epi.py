# THE EPISODE, as data. Everything hangs on events (who said what, marks), so a retake drops in by itself
from eng import *
from narr import N
def D_(i): return ND.get(i,len(N[i].split())*.37)
C=clip
Z=[(960,520,1.0),(960,470,1.13),(930,500,1.06),(990,480,1.16)]; zi=[0]
def talk(c,a,b,gap=.85,pre=.22,post=.42,vo=(),z=True,**k):
    """a conversation without the dead air. Every jump gets another crop, so it reads as a cut"""
    q=C(c); a,b=int(a),int(b); w=[]
    for f,who,tx,i in q.say:
        e=f+int(VD(i)*FPS)
        if e<a or f>b: continue
        x,y=max(a,f-int(pre*FPS)),min(b,e+int(post*FPS))
        if w and x-w[-1][1]<gap*FPS: w[-1][1]=max(w[-1][1],y)
        else: w.append([x,y])
    if not w: return S(c,a,b,**k)
    w[0][0]=min(w[0][0],a) if w[0][0]-a<gap*FPS else w[0][0]
    out=[]
    for j,(x,y) in enumerate(w):
        zi[0]+=1; zz=Z[zi[0]%4] if z and len(w)>1 else None
        out.append(S(c,x,y,z=[(0,*zz),((y-x)/30,zz[0],zz[1],zz[2]+.03)] if zz else None,vo=vo if j==0 else (),**k))
    return out
def over_(c,a,ids,pad=.35,gap=.28,lead=.25,b=None,mx=1.6,**k):
    """picture from frame a for as long as the narrator needs"""
    t=lead; v=[]
    for i in ids: v.append((i,t)); t+=D_(i)+gap
    need=t-gap+pad; n=int(need*FPS); q=C(c); lim=(b if b is not None else q.N-4)-a; sp=1.0
    if lim<n: sp=max(.55,lim/n); n=int(n*sp)
    return S(c,a,a+n,sp=sp,vo=v,**k)
def bit(c,a,sec,**k): return S(c,a,a+int(sec*FPS),**k)
def kills(c):
    """frames where somebody left the game by my hand: read from the mace sounds"""
    return [f for f,k,_ in C(c).snd if 'mace.smash_ground' in k or 'mace.smash_air' in k]
