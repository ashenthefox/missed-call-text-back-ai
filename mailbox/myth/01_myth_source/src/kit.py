import numpy as np, json, math, random
X0,Z0,X1,Z1=-768,-192,-257,319; Y0,Y1=30,200
BL=json.load(open('/home/claude/myth/src/dg/generated/reports/blocks.json'))
_t=np.load('/home/claude/myth/src/terrain.npz'); A=_t['A'].copy(); PAL=list(_t['P']); IDX={p:i for i,p in enumerate(PAL)}
ORIG=A.copy(); H=np.load('/home/claude/myth/src/height.npz')['H'].astype(int)
def norm(b):
    """validate and complete a block state string"""
    n,_,r=b.partition('['); d=BL.get('minecraft:'+n)
    if d is None: raise KeyError(b)
    df=next(s for s in d['states'] if s.get('default')).get('properties',{}); df=dict(df)
    if r:
        for kv in r[:-1].split(','):
            k,v=kv.split('=')
            if k not in df or v not in d['properties'][k]: raise KeyError(b)
            df[k]=v
    return n+('['+','.join(f'{k}={v}' for k,v in sorted(df.items()))+']' if df else '')
_c={}
def bid(b):
    if b not in _c:
        q=norm(b)
        if q not in IDX: IDX[q]=len(PAL); PAL.append(q)
        _c[b]=IDX[q]
    return _c[b]
def put(x,y,z,b):
    if X0<=x<=X1 and Z0<=z<=Z1 and Y0<=y<Y1: A[y-Y0,z-Z0,x-X0]=bid(b if isinstance(b,str) else b(x,y,z))
def get(x,y,z): return PAL[A[y-Y0,z-Z0,x-X0]]
def isair(x,y,z): return A[y-Y0,z-Z0,x-X0]==0
def box(x0,y0,z0,x1,y1,z1,b,hollow=False):
    for y in range(min(y0,y1),max(y0,y1)+1):
        for z in range(min(z0,z1),max(z0,z1)+1):
            for x in range(min(x0,x1),max(x0,x1)+1):
                if hollow and x not in(x0,x1) and z not in(z0,z1): continue
                put(x,y,z,b)
def noise(x,y,z,s=0): # stable hash 0..1
    x,y,z=int(x),int(y),int(z); h=(x*73856093)^(y*19349663)^(z*83492791)^(s*2654435761); h=(h^(h>>13))*1274126177&0xffffffff
    return ((h^(h>>16))&0xffff)/65535
def mix(*w,s=0):
    tot=sum(a for _,a in w)
    def f(x,y,z):
        r=noise(x,y,z,s)*tot
        for b,a in w:
            r-=a
            if r<=0: return b
        return w[-1][0]
    return f
STONE=mix(('stone_bricks',60),('cracked_stone_bricks',14),('mossy_stone_bricks',10),('andesite',9),('cobblestone',7))
DARK=mix(('deepslate_bricks',56),('cracked_deepslate_bricks',14),('deepslate_tiles',16),('polished_deepslate',14))
BLACK=mix(('polished_blackstone_bricks',70),('cracked_polished_blackstone_bricks',20),('blackstone',10))
ROAD=mix(('dirt_path',45),('gravel',20),('coarse_dirt',15),('packed_mud',12),('cobblestone',8))
PAVE=mix(('stone_bricks',30),('andesite',22),('polished_andesite',20),('cobblestone',16),('mossy_cobblestone',6),('gravel',6))
SAND=mix(('sand',50),('smooth_sandstone',15),('packed_mud',20),('coarse_dirt',15))
def h(x,z): return H[z-Z0,x-X0]
VEG=('air','leaves','log','short_grass','tall_grass','flower','fern','bush','poppy','dandelion','bluet','tulip','cornflower','daisy','peony','lilac','rose','allium','mushroom','vine','petals','litter','sugar','bee_nest','lily','orchid','snow')
def surf(x,z,nh,top='grass_block',under='dirt',clear=60):
    """set column surface to nh"""
    iz,ix=z-Z0,x-X0; o=H[iz,ix]
    A[max(nh+1,Y0)-Y0:min(nh+clear,Y1)-Y0,iz,ix]=0
    lo=min(o,nh)-3
    for y in range(lo,nh): 
        if y>o-1 or y>=nh-3: put(x,y,z,under if y>=nh-4 else 'stone')
    put(x,nh,z,top); H[iz,ix]=nh
def flatten(cx,cz,fr,Y,blend,top='grass_block'):
    """fr(x,z)-> signed distance outside the flat zone (<=0 inside)"""
    old=H.copy()
    for z in range(cz-130,cz+131):
        for x in range(cx-130,cx+131):
            if not(X0<=x<=X1 and Z0<=z<=Z1): continue
            d=fr(x,z)
            if d<=0: surf(x,z,Y,top)
            elif d<blend:
                t=d/blend; t=t*t*(3-2*t); o=old[z-Z0,x-X0]
                if o<61 and d>4: continue
                nh=int(round(Y*(1-t)+o*t))
                surf(x,z,nh, 'grass_block' if nh>62 else 'sand')
DIRS=['north','east','south','west']
def rotstate(b,r):
    if r==0 or '[' not in b: return b
    n,_,q=b.partition('['); o=[]
    for kv in q[:-1].split(','):
        k,v=kv.split('=')
        if k=='facing' and v in DIRS: v=DIRS[(DIRS.index(v)+r)%4]
        if k=='axis' and r%2 and v in'xz': v='z' if v=='x' else 'x'
        if k=='rotation': v=str((int(v)+4*r)%16)
        if k in DIRS: k=DIRS[(DIRS.index(k)+r)%4]
        o.append(f'{k}={v}')
    return n+'['+','.join(o)+']'
class L:
    """local frame: origin at world (x,y,z), local -z is 'north' front rotated r*90 clockwise"""
    def __init__(s,x,y,z,r=0): s.o=(x,y,z); s.r=r%4
    def w(s,x,z):
        for _ in range(s.r): x,z=-z,x
        return s.o[0]+x,s.o[2]+z
    def p(s,x,y,z,b):
        X,Z=s.w(x,z)
        if callable(b): put(X,s.o[1]+y,Z,b)
        else: put(X,s.o[1]+y,Z,rotstate(b,s.r))
    def b(s,x0,y0,z0,x1,y1,z1,b):
        for y in range(y0,y1+1):
            for z in range(min(z0,z1),max(z0,z1)+1):
                for x in range(min(x0,x1),max(x0,x1)+1): s.p(x,y,z,b)
