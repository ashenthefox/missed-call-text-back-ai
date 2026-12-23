from kit import *
import sys
R=random.Random(7)
CX,CZ,TY=-482,66,67          # town
CTY=88                       # castle terrace
AX,AZ,AY=-428,97,64          # arena
FX,FZ=-652,66                # the fall tower
HX,HZ=-608,36                # pip's hut
SETS={}                      # name -> box for resets
LIGHTS=[]
P={}                         # named points for the director
def lamp(x,y,z,post='spruce_fence',hgt=3):
    for i in range(hgt): put(x,y+i,z,post)
    put(x,y+hgt,z,'lantern'); 
def hanging(x,y,z): put(x,y,z,'lantern[hanging=true]')
def banner_wall(x,y,z,f,c='red'): put(x,y,z,f'{c}_wall_banner[facing={f}]')
def ground(x,z,top):
    H[z-Z0,x-X0]; y=h(x,z)
    if y>61: put(x,y,z,top); 
def road(x0,z0,x1,z1,w,top=ROAD):
    n=int(max(abs(x1-x0),abs(z1-z0))*2)+1
    for i in range(n+1):
        t=i/n; cx=x0+(x1-x0)*t; cz=z0+(z1-z0)*t
        for a in range(-w,w+1):
            for b in range(-w,w+1):
                if a*a+b*b<=w*w+.8:
                    x,z=int(round(cx+a)),int(round(cz+b)); y=h(x,z)
                    if a*a+b*b>(w-.7)**2 and noise(x,1,z,5)<.35: continue
                    for k in range(1,4):
                        if not isair(x,y+k,z): put(x,y+k,z,'air') if ('leaves' not in get(x,y+k,z) and 'log' not in get(x,y+k,z)) else None
                    ground(x,z,top)
def cleartree(x0,z0,x1,z1):
    """remove logs/leaves/plants above ground"""
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            y=h(x,z)
            for k in range(y+1,min(y+40,Y1)):
                n=get(x,k,z).split('[')[0]
                if any(v in n for v in VEG): put(x,k,z,'air')
def foundation(x,z,y,b):
    """extend down to solid ground"""
    k=y
    while k>Y0 and k>h(x,z)-1: put(x,k,z,b); k-=1
# ---------------------------------------------------------------- terrain
flatten(CX,CZ,lambda x,z: math.hypot(x-CX,z-CZ)-56,TY,16)
def rect(x0,z0,x1,z1): return lambda x,z: math.hypot(max(x0-x,0,x-x1),max(z0-z,0,z-z1))
flatten(-482,-35,rect(-518,-64,-446,-7),CTY,9)
flatten(AX,AZ,lambda x,z: math.hypot(x-AX,z-AZ)-30,AY,8)
flatten(HX,HZ,lambda x,z: math.hypot(x-HX,z-HZ)-9,67,8)
flatten(-622,66,rect(-630,58,-612,74),68,6)            # landing court
FY=int(max(np.median(H[FZ-6-Z0:FZ+7-Z0,FX-6-X0:FX+7-X0]),124))
flatten(FX,FZ,lambda x,z: math.hypot(x-FX,z-FZ)-9 if x<-641 else 99,FY,6)
# grass scatter on flattened land
def scatter(x,z):
    y=h(x,z); r=noise(x,2,z,9)
    if get(x,y,z).startswith('grass_block') and isair(x,y+1,z):
        if r<.16: put(x,y+1,z,'short_grass')
        elif r<.172: put(x,y+1,z,['poppy','dandelion','cornflower','oxeye_daisy'][int(r*9999)%4])
# ---------------------------------------------------------------- houses
WOODS=[('spruce','dark_oak'),('oak','spruce'),('dark_oak','spruce'),('spruce','oak')]
WALLS=['white_terracotta','calcite','smooth_sandstone','mushroom_stem','birch_planks','packed_mud']
ROOFS=['deepslate_tile','dark_oak','spruce','mud_brick','deepslate_brick','dark_oak','nether_brick']
def roof_gable(l,hw,hd,y,rf,fill,axis='z',over=1):
    st=f'{rf}_stairs'; sl=f'{rf}_slab'
    top=hw+over
    for i in range(top+1):
        x=top-i
        for z in range(-hd-over,hd+over+1):
            if x==0: l.p(0,y+i,z,f'{sl}[type=bottom]' ); l.p(0,y+i-1,z,'spruce_planks' if abs(z)<=hd+over else 'air')
            else:
                l.p(-x,y+i,z,f'{st}[facing=east]'); l.p(x,y+i,z,f'{st}[facing=west]')
                if abs(z)==hd+over and i>0:
                    l.p(-x,y+i-1,z,f'{st}[facing=west,half=top]'); l.p(x,y+i-1,z,f'{st}[facing=east,half=top]')
        if i>0:
            for z in (-hd,hd):
                for q in range(-x,x+1): 
                    if abs(q)<=hw-0 and i-1>=0 and abs(q)<=top-i-0: l.p(q,y+i-1,z,fill)
    return y+top
def house(cx,cz,hw,hd,floors,r,seed,special=None):
    rr=random.Random(seed); y=h(cx,cz); l=L(cx,y,cz,r)
    w1,w2=rr.choice(WOODS); wall=rr.choice(WALLS); rf=rr.choice(ROOFS)
    log=f'{w1}_log[axis=y]'; lx=f'{w1}_log[axis=x]'; lz=f'{w1}_log[axis=z]'
    base=mix(('cobblestone',50),('stone_bricks',25),('mossy_cobblestone',12),('andesite',13),s=seed)
    for z in range(-hd,hd+1):
        for x in range(-hw,hw+1): l.p(x,0,z,f'{w2}_planks'); 
    top=0
    for f in range(floors):
        y0=1+f*4; 
        for z in range(-hd,hd+1):
            for x in range(-hw,hw+1):
                edge=abs(x)==hw or abs(z)==hd; corner=abs(x)==hw and abs(z)==hd
                for k in range(3):
                    if corner: b=log
                    elif edge:
                        m=(abs(z)==hd and x%3==0 and abs(x)!=0 and hw>3) or (abs(x)==hw and z%4==0 and hd>3)
                        b=log if m and f>0 else (base if f==0 else wall)
                    else: b='air'
                    l.p(x,y0+k,z,b)
                if abs(z)==hd: b=lx
                elif abs(x)==hw: b=lz
                else: b=f'{w2}_planks'
                if corner: b=log
                l.p(x,y0+3,z,b)
        # windows
        for s in (-1,1):
            for x in ([-2,2] if hw<5 else [-4,-1,2,4] if f else [-3,3]):
                if abs(x)>=hw: continue
                if f==0 and s==-1 and abs(x)<2: continue
                l.p(x,y0+1,s*hd,'glass_pane'); 
                if f: l.p(x,y0+2,s*hd,'glass_pane'); 
                l.p(x,y0,s*(hd+1),f'{w2}_trapdoor[facing={"north" if s<0 else "south"},half=top,open=false]') if f else None
                if f and rr.random()<.7: l.p(x,y0+1,s*(hd+1),'air'); l.p(x,y0+0,s*(hd+1),f'{w2}_trapdoor[facing={"north" if s<0 else "south"},half=top]'); 
            for z in range(-hd+2,hd-1,3): 
                l.p(s*hw,y0+1,z,'glass_pane')
        top=y0+3
        if f==0 and floors>1: # ladder
            for k in range(0,4): l.p(hw-1,y0+k,hd-1,'ladder[facing=north]' if False else f'ladder[facing=west]')
    # floor opening above ladder kept by ladder block itself
    if floors>1:
        for f in range(1,floors-0):
            for k in range(4):
                if f<floors-1 or k<0: l.p(hw-1,1+f*4+k,hd-1,'ladder[facing=west]')
    ry=roof_gable(l,hw,hd,top,rf,wall if floors>1 else f'{w2}_planks')
    # inner ceiling air is left as attic; door
    d=f'{w1}_door'
    l.p(0,1,-hd,f'{d}[facing=south,half=lower]'); l.p(0,2,-hd,f'{d}[facing=south,half=upper]'); 
    l.p(0,0,-hd-1,'stone_brick_slab[type=bottom]' if False else f'{w2}_planks')
    l.p(1,3,-hd-1,'lantern[hanging=true]') if not isair(*[l.w(1,-hd-1)[0],y+4,l.w(1,-hd-1)[1]]) else l.p(1,3,-hd-1,f'wall_torch[facing=north]')
    # chimney
    if rr.random()<.65:
        for k in range(1,ry+3): l.p(-hw+1,k,hd-1,'bricks' if k>top-1 else 'cobblestone')
        l.p(-hw+1,1,hd-2,'campfire[facing=north,lit=true]') if hd>3 else None
        l.p(-hw+1,ry+3,hd-1,'campfire[lit=true,signal_fire=true]')
    # interior
    c=rr.choice(['red','white','blue','green','yellow','cyan'])
    l.p(-hw+1,1,-hd+1,'crafting_table'); l.p(-hw+1,1,-hd+2,f'chest[facing=east]'); l.p(hw-1,1,-hd+1,'barrel[facing=up]'); l.p(hw-1,2,-hd+1,'lantern')
    by=1 if floors==1 else 5
    bx=hw-1 if floors==1 else -hw+1
    l.p(bx,by,0,f'{c}_bed[facing=south,part=foot]'); l.p(bx,by,1,f'{c}_bed[facing=south,part=head]')
    l.p(-hw+1 if floors==1 else hw-1,by,-hd+(3 if floors==1 else 1),'bookshelf'); l.p(0,by+2 if floors==1 else by+2,0,'lantern[hanging=true]')
    return l
occ=np.zeros(H.shape,bool)
def free(x0,z0,x1,z1):
    return not occ[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1].any()
def mark(x0,z0,x1,z1): occ[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]=True
# roads reserve
for d in range(-60,61):
    for w in range(-4,5): occ[CZ+d-Z0,CX+w-X0]=True; occ[CZ+w-Z0,CX+d-X0]=True
for z in range(CZ-19,CZ+20):
    for x in range(CX-19,CX+20):
        if math.hypot(x-CX,z-CZ)<=19: occ[z-Z0,x-X0]=True
# plaza + roads
for z in range(CZ-18,CZ+19):
    for x in range(CX-18,CX+19):
        d=math.hypot(x-CX,z-CZ)
        if d<=17.5: put(x,TY,z,PAVE if (int(d)%6 not in(0,)) else 'polished_andesite'); put(x,TY+1,z,'air')
for a,b in ((0,-1),(0,1),(1,0),(-1,0)): road(CX+a*17,CZ+b*17,CX+a*57,CZ+b*57,2,PAVE)
DOORS=[]
def tryhouse(cx,cz,hw,hd,fl,r,seed):
    a,b=(hw,hd) if r%2==0 else (hd,hw)
    if not free(cx-a-1,cz-b-1,cx+a+1,cz+b+1): return False
    for x in (cx-a-1,cx+a+1):
        for z in (cz-b-1,cz+b+1):
            if math.hypot(x-CX,z-CZ)>46.3: return False
    house(cx,cz,hw,hd,fl,r,seed); mark(cx-a-1,cz-b-1,cx+a+1,cz+b+1)
    l=L(cx,0,cz,r); DOORS.append((l.w(0,-hd-2),(cx,cz),(hw,hd,fl,r))); return True
def facing(cx,cz):
    dx,dz=CX-cx,CZ-cz
    return (3 if dx<0 else 1) if abs(dx)>abs(dz) else (0 if dz<0 else 2)
# the tavern and Oddly's shop first (big)
tryhouse(CX+14+9,CZ-14,6,7,3,3,501); tryhouse(CX-24,CZ+14,5,6,2,1,77); tryhouse(CX-23,CZ-15,5,6,3,1,12); tryhouse(CX+23,CZ+15,6,5,2,3,8)
n=0
for t in range(4000):
    a=R.random()*math.tau; d=R.uniform(23,41); cx=int(CX+math.cos(a)*d); cz=int(CZ+math.sin(a)*d)
    hw=R.choice([3,3,3,4,4]); hd=R.choice([3,4,4,5]); fl=R.choice([1,2,2,2,3])
    if tryhouse(cx,cz,hw,hd,fl,facing(cx,cz),100+t): n+=1
print('houses',len(DOORS))
for (dx,dz),(cx,cz),_ in DOORS: # path from door to nearest main road
    if abs(dx-CX)<abs(dz-CZ): tx,tz=CX+(3 if dx>CX else -3),dz
    else: tx,tz=dx,CZ+(3 if dz>CZ else -3)
    n0=max(abs(tx-dx),abs(tz-dz),1)
    for i in range(n0+1):
        x=int(round(dx+(tx-dx)*i/n0)); z=int(round(dz+(tz-dz)*i/n0))
        for w in (0,1):
            xx,zz=(x,z+w) if tz==dz else (x+w,z)
            if h(xx,zz)==TY and get(xx,TY,zz).startswith('grass'): 
                put(xx,TY,zz,ROAD); put(xx,TY+1,zz,'air')
                
# market stalls
for i,(a,c) in enumerate([(35,'red'),(62,'yellow'),(118,'blue'),(145,'white'),(215,'green'),(242,'orange'),(298,'purple'),(325,'cyan')]):
    x=int(round(CX+13.2*math.cos(math.radians(a)))); z=int(round(CZ+13.2*math.sin(math.radians(a))))
    for sx in(-2,2):
        for sz in(-1,1):
            for k in(1,2,3): put(x+sx,TY+k,z+sz,'spruce_fence')
    for sx in range(-2,3):
        for sz in range(-2,3): put(x+sx,TY+4 if abs(sz)<2 else TY+3,z+sz,f'{c}_wool' if sx%2==0 else 'white_wool') if abs(sz)<2 or True else 0
        put(x+sx,TY+1,z,'barrel[facing=up]' if sx%2 else 'spruce_slab[type=top]')
    for sx,b in((-1,'hay_block'),(1,['pumpkin','melon','decorated_pot','hay_block','potted_poppy','composter','loom','pumpkin'][i])): put(x+sx,TY+2 if b=='potted_poppy' else TY+1,z,b)
    put(x,TY+3,z,'lantern[hanging=true]')
# monument: a giant stone mace, 15 tall
for z in range(-5,6):
    for x in range(-5,6):
        d=math.hypot(x,z)
        if d<=5.3: put(CX+x,TY+1,CZ+z,'polished_deepslate' if d<4.4 else 'polished_blackstone_brick_slab')
        if d<=3.4: put(CX+x,TY+2,CZ+z,'chiseled_deepslate' if d>2.5 else 'polished_deepslate')
for k in range(3,12): put(CX,TY+k,CZ,'polished_basalt[axis=y]' if k%4 else 'gold_block')
for y in range(12,18):
    for z in range(-2,3):
        for x in range(-2,3):
            e=(abs(x)==2)+(abs(z)==2)+(y in(12,17))
            if e<=1: put(CX+x,TY+y,CZ+z,'gold_block' if e==0 and False else ('polished_blackstone' if (x+y+z)%2 else 'gilded_blackstone') if e==1 else 'blackstone')
for s in(-3,3): put(CX+s,TY+14,CZ,'gold_block'); put(CX,TY+14,CZ+s,'gold_block'); put(CX+s,TY+15,CZ,'gold_block'); put(CX,TY+15,CZ+s,'gold_block')
put(CX,TY+18,CZ,'lightning_rod')
for a in range(0,360,45):
    x=int(round(CX+8*math.cos(math.radians(a+22)))); z=int(round(CZ+8*math.sin(math.radians(a+22)))); lamp(x,TY+1,z)
# execution stage, north side of the plaza
sx,sz=CX,CZ-20
for z in range(-3,4):
    for x in range(-6,7):
        for k in(1,2): put(sx+x,TY+k,sz+z,'dark_oak_planks' if k==2 else ('dark_oak_log[axis=y]' if abs(x)==6 and abs(z)==3 else 'air' if False else 'spruce_planks'))
for x in range(-2,3): put(sx+x,TY+2,sz+4,'air'); put(sx+x,TY+1,sz+4,'dark_oak_stairs[facing=north]'); put(sx+x,TY+2,sz+3,'dark_oak_stairs[facing=north]')
for x in range(-2,3): put(sx+x,TY+1,sz-4,'dark_oak_stairs[facing=south]'); put(sx+x,TY+2,sz-3,'dark_oak_stairs[facing=south]')
for x in(-6,6):
    for k in range(3,8): put(sx+x,TY+k,sz-3,'dark_oak_fence')
    banner_wall(sx+x,TY+7,sz-2,'south'); put(sx+x,TY+8,sz-3,'lantern')
P['stage']=(sx,TY+3,sz)
# town wall
WR=50; WHT=9
for z in range(CZ-54,CZ+55):
    for x in range(CX-54,CX+55):
        d=math.hypot(x-CX,z-CZ); dx,dz=x-CX,z-CZ
        if WR-1.6<=d<=WR+1.6:
            gate=(abs(dx)<=2 or abs(dz)<=2)
            for k in range(0,WHT+1):
                if gate and 1<=k<=5: continue
                put(x,TY+k,z,STONE if k<WHT else 'polished_andesite')
            for k in range(1,4): 
                if not gate or k>1: pass
            if d>WR+.7: put(x,TY+WHT+1,z,STONE); 
            if d>WR+.7 and (int(math.degrees(math.atan2(dz,dx))*WR/57.3/1.5)%2==0): put(x,TY+WHT+2,z,'stone_brick_wall')
def round_tower(cx,cz,r,y0,hgt,b,cap='deepslate_tile',cone=True,band=None,floor='spruce_planks',windows=True,inside=True):
    for z in range(-r-1,r+2):
        for x in range(-r-1,r+2):
            d=math.hypot(x,z)
            if d<=r+.4:
                foundation(cx+x,cz+z,y0,b)
                for k in range(1,hgt+1):
                    edge=d>r-.75
                    if edge: put(cx+x,y0+k,cz+z,b if not(band and k%band==0) else 'polished_andesite')
                    elif inside: put(cx+x,y0+k,cz+z,floor if k%6==0 else 'air')
            if r-.6<d<=r+1.45: put(cx+x,y0+hgt+1,cz+z,b)
            if r+.45<d<=r+1.45:
                put(cx+x,y0+hgt,cz+z,f'stone_brick_wall' if b is STONE else 'deepslate_brick_wall')
                if (x+z)%2==0: put(cx+x,y0+hgt+2,cz+z,b)
            if d<=r+.4 and d<=r-.6: put(cx+x,y0+hgt+1,cz+z,floor)
    if windows:
        for k in range(4,hgt-1,6):
            for a,b2 in((r,0),(-r,0),(0,r),(0,-r)):
                put(cx+a,y0+k,cz+b2,'iron_bars'); put(cx+a,y0+k+1,cz+b2,'iron_bars')
    if inside:
        for k in range(1,hgt+2): put(cx+r-1,y0+k,cz,'ladder[facing=west]')
        for k in range(5,hgt,6): hanging(cx,y0+k,cz)
    if cone:
        ch=int(r*2.1)
        for k in range(ch+1):
            rr=(r+1.6)*(1-k/ch)
            for z in range(-r-2,r+3):
                for x in range(-r-2,r+3):
                    d=math.hypot(x,z)
                    if d<=rr+.35 and d>rr-1.6: put(cx+x,y0+hgt+4+k,cz+z,f'{cap}s' if cap!='deepslate_brick' else 'deepslate_bricks')
        for a in range(0,360,45):
            x=int(round((r)*math.cos(math.radians(a)))); z=int(round(r*math.sin(math.radians(a))))
            for k in(2,3): put(cx+x,y0+hgt+k,cz+z,'dark_oak_fence')
        put(cx,y0+hgt+4+ch,cz,'dark_oak_fence'); put(cx,y0+hgt+5+ch,cz,'dark_oak_fence'); put(cx+1,y0+hgt+5+ch,cz,'red_wool'); put(cx+2,y0+hgt+5+ch,cz,'red_wool'); put(cx+1,y0+hgt+4+ch,cz,'red_wool')
for i in range(8):
    a=math.radians(22.5+45*i); round_tower(int(round(CX+WR*math.cos(a))),int(round(CZ+WR*math.sin(a))),4,TY,13,STONE,band=None)
for a,b in((0,-1),(0,1),(1,0),(-1,0)): # gate towers
    for s in(-1,1):
        x=CX+a*WR+(b!=0)*s*6; z=CZ+b*WR+(a!=0)*s*6; round_tower(x,z,3,TY,12,STONE,cap='dark_oak_plank')
        f={(0,-1):'north',(0,1):'south',(1,0):'east',(-1,0):'west'}[(a,b)]
        banner_wall(x+a*4,TY+8,z+b*4,f)
    for s in(-2,2):
        x=CX+a*(WR+3)+(b!=0)*(s*1.5+0); z=CZ+b*(WR+3)+(a!=0)*(s*1.5)
        lamp(int(x),h(int(x),int(z))+1,int(z),hgt=2)
    # arch tops + portcullis teeth
    for w in range(-2,3):
        for q in(-1,0,1):
            x=CX+a*(WR+q)+(b!=0)*w; z=CZ+b*(WR+q)+(a!=0)*w
            if abs(w)==2: put(x,TY+5,z,STONE)
            if q==0: put(x,TY+5 if abs(w)<2 else TY+4,z,'iron_bars')
# street lamps + trees in town
for d in range(21,46,8):
    for a,b in((0,-1),(0,1),(1,0),(-1,0)):
        for s in(-1,1): lamp(CX+a*d+(b!=0)*s*4,TY+1,CZ+b*d+(a!=0)*s*4) if not (b==-1 and d<26) else None
def tree(x,z,s):
    y=h(x,z); r=random.Random(s); t=r.randint(5,7)
    for k in range(1,t+1): put(x,y+k,z,'oak_log[axis=y]')
    for k in range(t-3,t+3):
        rad=3.1-abs(k-t+.5)*.75
        for a in range(-3,4):
            for b in range(-3,4):
                if math.hypot(a,b)<=rad and isair(x+a,y+k,z+b) and r.random()<.95: put(x+a,y+k,z+b,'oak_leaves[persistent=true]')
k=0
for t in range(900):
    a=R.random()*math.tau; d=R.uniform(20,44); x=int(CX+math.cos(a)*d); z=int(CZ+math.sin(a)*d)
    if free(x-3,z-3,x+3,z+3) and get(x,TY,z).startswith('grass'): tree(x,z,t); mark(x-2,z-2,x+2,z+2); k+=1
    if k>9: break
for z in range(CZ-72,CZ+73):
    for x in range(CX-72,CX+73): scatter(x,z)
exec(open('build2.py').read())
