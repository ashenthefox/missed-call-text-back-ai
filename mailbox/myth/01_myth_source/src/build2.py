# ================================================================ castle
x0,x1,z0,z1=-514,-450,-60,-10; G=(-482,-10)
for z in range(z0-4,z1+4):
    for x in range(x0-4,x1+5): 
        if get(x,CTY,z).startswith('grass'): put(x,CTY,z,mix(('grass_block',88),('coarse_dirt',6),('podzol',6)))
def curtain(x,z,out):
    foundation(x,z,CTY,STONE)
    for k in range(1,12): put(x,CTY+k,z,(DARK if k in(1,2) else STONE) if k<11 else 'polished_andesite')
for x in range(x0,x1+1):
    for t in(0,1,2):
        for z in(z0+t,z1-t): 
            curtain(x,z,0)
        if t==0:
            for z in(z0,z1): put(x,CTY+12,z,STONE); put(x,CTY+13,z,'stone_brick_wall') if x%4<2 else None
for z in range(z0,z1+1):
    for t in(0,1,2):
        for x in(x0+t,x1-t): 
            curtain(x,z,0)
        if t==0:
            for x in(x0,x1): put(x,CTY+12,z,STONE); put(x,CTY+13,z,'stone_brick_wall') if z%4<2 else None
for x in range(x0+6,x1-5,8): banner_wall(x,CTY+8,z1+1,'south') if abs(x-G[0])>8 else None
for cx in(x0+1,x1-1):
    for cz in(z0+1,z1-1): round_tower(cx,cz,6,CTY,20,STONE,cap='deepslate_tile')
# gatehouse
for s in(-1,1): round_tower(G[0]+s*8,G[1]+1,5,CTY,17,DARK,cap='deepslate_tile')
for z in range(z1-4,z1+3):
    for x in range(G[0]-4,G[0]+5):
        foundation(x,z,CTY,STONE)
        for k in range(1,16):
            arch=abs(x-G[0])<=3 and k<=(6 if abs(x-G[0])<=1 else 5 if abs(x-G[0])==2 else 4)
            put(x,CTY+k,z,'air' if arch else (DARK if k<15 else 'polished_deepslate'))
        if z in(z1-4,z1+2) : put(x,CTY+16,z,'deepslate_brick_wall') if x%2==0 else put(x,CTY+16,z,DARK)
        put(x,CTY,z,'polished_deepslate' if abs(x-G[0])<=3 else DARK)
for x in range(G[0]-3,G[0]+4):
    for k in range(1,7):
        if isair(x,CTY+k,z1): 
            if k>=5: put(x,CTY+k,z1,'iron_bars')
for x in(-3,3): banner_wall(G[0]+x,CTY+11,z1+3,'south')
P['gate']=(G[0],CTY+1,z1+4)
# ceremonial stair down to the town north gate  (z=-7..16)
y=CTY
for z in range(z1+3,14):
    drop=y>TY
    hw=5 if z<9 else 3
    for x in range(G[0]-hw,G[0]+hw+1):
        e=abs(x-G[0])==hw and z<11
        if abs(x-G[0])>2 and z>=11: continue
        for k in range(y+1,y+16):
            if z<11 or k<=TY+5: put(x,k,z,'air')
        foundation(x,z,y,STONE)
        if e: put(x,y,z,STONE); put(x,y+1,z,'stone_brick_wall')
        else: put(x,y,z,'stone_brick_stairs[facing=north]' if drop else PAVE)
        if e and z%6==0: put(x,y+1,z,'polished_deepslate'); put(x,y+2,z,'deepslate_brick_wall'); put(x,y+3,z,'lantern')
    H[z-Z0,G[0]-hw-X0:G[0]+hw+1-X0]=y
    if drop: y-=1
print('stair bottom y',y,'town',TY)
# courtyard
for z in range(z0+3,z1-2):
    for x in range(x0+3,x1-2):
        if abs(x-G[0])<=3 and z>-31: put(x,CTY,z,PAVE)
        elif noise(x,3,z)<.22: put(x,CTY,z,'gravel')
def bnr(x,z,c='red'):
    y=h(x,z)
    put(x,y+1,z,'polished_blackstone')
    for k in range(2,8): put(x,y+k,z,'stripped_dark_oak_log[axis=y]')
    put(x,y+8,z,'gold_block')
    for f,(dx,dz) in dict(south=(0,1),north=(0,-1),east=(1,0),west=(-1,0)).items(): put(x+dx,y+7,z+dz,f'{c}_wall_banner[facing={f}]')
for z in(-15,-21,-27):
    for s in(-1,1): bnr(G[0]+s*6,z)
# stables + training yard
for x in range(-510,-500):
    for z in range(-30,-22): 
        put(x,CTY+4,z,'spruce_slab[type=bottom]')
        if x in(-510,-501) and z in(-30,-23,-27): 
            for k in(1,2,3): put(x,CTY+k,z,'spruce_log[axis=y]')
        if z==-30 and x%3: put(x,CTY+1,z,'hay_block')
for x in range(-463,-453,3):
    put(x,CTY+1,-22,'hay_block'); put(x,CTY+2,-22,'target'); 
# ---- keep
kx0,kx1,kz0,kz1=-500,-464,-56,-32; KH=17; kcx=(kx0+kx1)//2
for z in range(kz0,kz1+1):
    for x in range(kx0,kx1+1):
        foundation(x,z,CTY,DARK)
        e=min(x-kx0,kx1-x,z-kz0,kz1-z)
        for k in range(1,KH+1):
            if e<=1:
                b=DARK if k<4 else STONE
                if k in(4,KH): b='polished_deepslate' if e==0 else b
                pil=(e==0 and ((x-kx0)%6==0 and (z in(kz0,kz1)) or (z-kz0)%6==0 and x in(kx0,kx1)))
                if pil: b='polished_basalt[axis=y]' if k<KH else 'chiseled_deepslate'
                put(x,CTY+k,z,b)
            else: put(x,CTY+k,z,'air')
        put(x,CTY,z,('polished_deepslate' if (x+z)%2 else 'polished_blackstone') if e>1 else DARK)
        put(x,CTY+KH+1,z,'dark_oak_planks')
# tall windows
for x in range(kx0+3,kx1-2,6):
    for z in(kz0,kz0+1,kz1,kz1-1):
        if z>=kz1-1 and abs(x-kcx)<4: continue
        for k in range(6,14): put(x,CTY+k,z,'red_stained_glass' if k in(6,13) else 'orange_stained_glass' if k in (7,12) else 'yellow_stained_glass'); put(x+1,CTY+k,z,'red_stained_glass')if k<13 else None
for z in range(kz0+3,kz1-2,6):
    for x in(kx0,kx0+1,kx1,kx1-1):
        for k in range(6,14): put(x,CTY+k,z,'red_stained_glass' if k in(6,13) else 'yellow_stained_glass')
# corbels + parapet + gable roof running along x
for x in range(kx0-1,kx1+2):
    for z in(kz0-1,kz1+1): put(x,CTY+KH,z,f'deepslate_brick_stairs[facing={"south" if z<kz0 else "north"},half=top]'); put(x,CTY+KH+1,z,DARK)
for z in range(kz0-1,kz1+2):
    for x in(kx0-1,kx1+1): put(x,CTY+KH,z,f'deepslate_brick_stairs[facing={"east" if x<kx0 else "west"},half=top]'); put(x,CTY+KH+1,z,DARK)
half=(kz1-kz0)//2+1; kcz=(kz0+kz1)//2
for i in range(half+1):
    zz=half-i; y=CTY+KH+2+i
    for x in range(kx0-1,kx1+2):
        if zz==0: put(x,y,kcz,'polished_deepslate_slab'); put(x,y-1,kcz,'deepslate_tiles')
        else: put(x,y,kcz-zz,'deepslate_tile_stairs[facing=south]'); put(x,y,kcz+zz,'deepslate_tile_stairs[facing=north]')
    for q in range(-zz+1,zz):
        for x in(kx0,kx1): put(x,y,kcz+q,STONE if abs(q)>1 or i%4 else 'red_stained_glass')
for x in range(kx0+2,kx1,6): put(x,CTY+KH+3+half,kcz,'deepslate_brick_wall'); put(x,CTY+KH+4+half,kcz,'lightning_rod')
# dormers skipped; great door
for x in range(kcx-3,kcx+4):
    for z in(kz1-1,kz1,kz1+1):
        for k in range(1,9):
            a=abs(x-kcx); op=k<=(7 if a<=1 else 6 if a==2 else 0)
            if z==kz1+1: 
                if not op: put(x,CTY+k,z,'polished_blackstone_bricks')
            elif op: put(x,CTY+k,z,'air')
for x in range(kcx-5,kcx+6): put(x,CTY,kz1+1,'polished_deepslate'); put(x,CTY,kz1+2,'polished_deepslate')
banner_wall(kcx-5,CTY+8,kz1+1,'south'); banner_wall(kcx+5,CTY+8,kz1+1,'south')
# throne hall
for z in range(kz0+4,kz1-2,5):
    for s in(-9,9):
        for k in range(1,KH+1): put(kcx+s,CTY+k,z,'polished_basalt[axis=y]' if k not in(1,KH) else 'chiseled_polished_blackstone')
        for d,f in((-1,'east'),(1,'west')): put(kcx+s+d,CTY+KH,z,f'polished_blackstone_brick_stairs[facing={f},half=top]')
        put(kcx+s-(1 if s>0 else -1),CTY+5,z,f'wall_torch[facing={"west" if s>0 else "east"}]')
        banner_wall(kcx+s-(1 if s>0 else -1),CTY+9,z,"west" if s>0 else "east")
for z in range(kz0+5,kz1+1):
    for x in(-1,0,1): put(kcx+x,CTY+1,z,'red_carpet')
for z in range(kz0+2,kz0+7):
    for x in range(kcx-6,kcx+7):
        k=1 if z>=kz0+5 else 2
        put(x,CTY+1,z,'polished_blackstone' ); 
        if k==2: put(x,CTY+2,z,'polished_blackstone')
        elif z==kz0+6: put(x,CTY+1,z,'polished_blackstone_stairs[facing=north]')
        elif z==kz0+5: put(x,CTY+2,z,'polished_blackstone_stairs[facing=north]')
t=kz0+3
put(kcx,CTY+3,t,'red_nether_brick_stairs[facing=north]')
for k in range(3,8): put(kcx,CTY+k,t-1,'gold_block' if k in(3,7) else 'red_nether_bricks')
for s in(-1,1):
    for k in range(3,6): put(kcx+s,CTY+k,t-1,'red_nether_bricks')
    put(kcx+s,CTY+3,t,'red_nether_brick_wall'); put(kcx+s,CTY+6,t-1,'gold_block'); put(kcx+s*4,CTY+3,t,'polished_blackstone_brick_wall'); put(kcx+s*4,CTY+4,t,'soul_campfire')
P['throne']=(kcx,CTY+3,t+1)
for z in(-48,-41,-36):
    for k in range(KH-5,KH+1): put(kcx,CTY+k,z,'iron_chain[axis=y]')
    for a in range(-2,3):
        for b in range(-2,3):
            if abs(a)+abs(b)==2 or (abs(a)+abs(b)==1): put(kcx+a,CTY+KH-6,z+b,'dark_oak_fence'); 
            if abs(a)+abs(b)==2: put(kcx+a,CTY+KH-5,z+b,'lantern')
    put(kcx,CTY+KH-6,z,'gold_block')
for s in(-1,1): # long tables
    for z in range(-45,-37):
        if s<0 and -50<=z<=-33: continue  # stair to the vault is here
        put(kcx+s*14,CTY+1,z,'dark_oak_slab[type=top]'); put(kcx+s*12,CTY+1,z,f'dark_oak_stairs[facing={"west" if s>0 else "east"}]') if z%2 else None
        if z%4==0: put(kcx+s*14,CTY+2,z,'candle[candles=3,lit=true]')
# great tower on the keep's back-left corner
tx,tz=kx0-1,kz0+4
for z in range(-6,7):
    for x in range(-6,7):
        m=max(abs(x),abs(z)); 
        if abs(x)+abs(z)>10: continue
        foundation(tx+x,tz+z,CTY,DARK)
        for k in range(1,47):
            if m==6 or (m>=5 and k<3) or abs(x)+abs(z)==10: put(tx+x,CTY+k,tz+z,DARK if k<30 else STONE) if k%15 else put(tx+x,CTY+k,tz+z,'polished_deepslate')
            else: put(tx+x,CTY+k,tz+z,'dark_oak_planks' if k%9==0 else 'air')
        if m==6 or abs(x)+abs(z)==10: put(tx+x,CTY+47,tz+z,DARK); (put(tx+x,CTY+48,tz+z,'deepslate_brick_wall') if (x+z)%2==0 else None)
        else: put(tx+x,CTY+46,tz+z,'dark_oak_planks')
for k in range(1,47): put(tx+4,CTY+k,tz,'ladder[facing=west]'); put(tx+5,CTY+k,tz,DARK)
for k in range(7,45,9):
    for a,b in((6,0),(-6,0),(0,6),(0,-6)):
        for q in(0,1,2): put(tx+a,CTY+k+q,tz+b,'red_stained_glass')
    hanging(tx,CTY+k+1,tz)
for k in range(17):
    rr=7.4*(1-k/16.5)
    for z in range(-8,9):
        for x in range(-8,9):
            m=max(abs(x),abs(z)); d=.5*m+.5*math.hypot(x,z)
            if rr-1.5<d<=rr: put(tx+x,CTY+51+k,tz+z,'deepslate_tiles')
for a in(-5,5):
    for b in(-5,5):
        for k in(48,49,50): put(tx+a,CTY+k,tz+b,'polished_basalt[axis=y]')
put(tx,CTY+50,tz,'gold_block'); put(tx,CTY+49,tz,'bell[attachment=ceiling]')
for k in range(68,74): put(tx,CTY+k,tz,'dark_oak_fence')
for k in(70,71,72):
    for q in range(1,6): put(tx+q,CTY+k,tz,'red_wool' if (k!=71 or q not in(2,3)) else 'yellow_wool')
P['tower_top']=(tx,CTY+47,tz)
# small right tower
round_tower(kx1+1,kz0+2,5,CTY,27,DARK)
# ---- vault, below the hall
VY=CTY-11; vz=kz0+8
for z in range(vz-8,vz+9):
    for x in range(kcx-8,kcx+9):
        for k in range(-1,9):
            e=max(abs(x-kcx),abs(z-vz))
            if e>=7 or k in(-1,8): put(x,VY+k,z,BLACK)
            else: put(x,VY+k,z,'air')
        if max(abs(x-kcx),abs(z-vz))<7: put(x,VY,z,('polished_blackstone' if (x+z)%2 else 'polished_deepslate') if max(abs(x-kcx),abs(z-vz))>2 else 'gilded_blackstone')
for a in(-6,6):
    for b in(-6,6):
        for k in range(1,8): put(kcx+a,VY+k,vz+b,'gold_block' if k in(1,7) else 'polished_basalt[axis=y]')
for a in range(-6,7,3):
    for b in(-6,6):
        if abs(a)<6: put(kcx+a,VY+7,vz+b,'shroomlight'); put(kcx+b,VY+7,vz+a,'shroomlight')
for a in(-1,0,1):
    for b in(-1,0,1): put(kcx+a,VY+1,vz+b,'polished_blackstone_brick_slab' if (a or b) else 'gold_block'); 
for a in(-2,-1,0,1,2):
    for b in(-2,-1,0,1,2):
        if max(abs(a),abs(b))==2:
            for k in range(1,6): put(kcx+a,VY+k,vz+b,'polished_basalt[axis=y]' if abs(a)==2 and abs(b)==2 else 'tinted_glass' if False else 'glass')
        put(kcx+a,VY+6,vz+b,'polished_blackstone' if (a or b) else 'sea_lantern')
P['vault']=(kcx,VY+3,vz)
# stairs from behind the throne: shaft on the west side of the hall
sx0=kcx-14
for i in range(12):
    z=-36-i; y=CTY-i
    for x in(sx0-1,sx0,sx0+1):
        for k in range(1,5): 
            if y+k<=CTY+ (4 if i==0 else 0): put(x,y+k,z,'air')
        put(x,y,z,'polished_blackstone_stairs[facing=south]')
        put(x,y-1,z,BLACK)
        if y+5<CTY: put(x,y+5,z,BLACK)
    for x in(sx0-2,sx0+2):
        for k in range(0,6):
            if y+k<CTY: put(x,y+k,z,BLACK)
    if i%4==2: put(sx0-1,y+3,z,'wall_torch[facing=east]')
for z in range(-41,-36): put(sx0+2,CTY+1,z,'polished_blackstone_brick_wall'); put(sx0-2,CTY+1,z,'polished_blackstone_brick_wall')
for x in range(sx0-1,sx0+2): put(x,CTY+1,-41,'polished_blackstone_brick_wall')
for z in(-41,-37): put(sx0+2,CTY+2,z,'soul_lantern')
for x in range(sx0-1,kcx-6):
    for z in range(vz-1,vz+2):
        for k in range(0,6):
            put(x,VY+k,z,BLACK if k in(0,5) else 'air')
    for z in(vz-2,vz+2):
        for k in range(0,6): 
            if x>sx0+1 or z==vz-2: put(x,VY+k,z,BLACK)
for z in range(vz-1,vz+2):
    for k in range(1,5): put(kcx-7,VY+k,z,'iron_bars' if z!=vz or k>2 else 'air'); put(sx0-2,VY+k,z,BLACK)
    put(kcx-8,VY+4,z,'air')
print('vault y',VY,'stair ends y',CTY-11,'z',-47,'corridor z',vz)
# ================================================================ bridge to the west shore
bx0,bx1=-594,-534; BY=TY
for x in range(bx0,bx1+1):
    t=(x-bx0)/(bx1-bx0); y=int(round((65 if False else h(bx0,CZ))+(TY-h(bx0,CZ))*t+math.sin(t*math.pi)*4.4))
    for z in range(CZ-3,CZ+4):
        e=abs(z-CZ)==3
        for k in range(1,9): put(x,y+k,z,'air')
        put(x,y,z,STONE if e else PAVE); put(x,y-1,z,STONE)
        if e: put(x,y+1,z,'stone_brick_wall'); 
        pier=(x-bx0)%14; q=min(pier,14-pier)
        lo={0:Y0,1:Y0,2:y-5,3:y-3,4:y-2,5:y-2}.get(q,y-1)
        k=y-2
        while k>=lo and k>40:
            if k<h(x,z)-1: break
            put(x,k,z,STONE); k-=1
        if e and pier==0: put(x,y+1,z,'polished_andesite'); put(x,y+2,z,'spruce_fence'); put(x,y+3,z,'lantern')
    H[CZ-3-Z0:CZ+4-Z0,x-X0]=y
road(-532,CZ,-528,CZ,2,PAVE)
road(-594,CZ,-622,CZ,2); road(-598,CZ,HX+4,HZ+8,1); road(HX+4,HZ+8,HX,HZ+6,1)
# ================================================================ pip's hut
cleartree(HX-9,HZ-9,HX+9,HZ+10)
hl=house(HX,HZ,4,5,2,2,4242)
hl.p(3,1,2,'anvil[facing=west]'); hl.p(3,1,0,'enchanting_table'); hl.p(3,1,-1,'bookshelf'); hl.p(3,2,-1,'bookshelf'); hl.p(-3,1,2,'furnace[facing=east]'); hl.p(-3,1,0,'barrel[facing=up]')
P['hut']=(HX,68,HZ); 
for i in range(9): # crop patch
    for j in range(4):
        x,z=HX+8+j,HZ-5+i; y=h(x,z)
        if abs(y-67)<=1: put(x,y,z,'farmland[moisture=7]' if j!=1 else 'water'); put(x,y+1,z,'wheat[age=7]' if j!=1 else 'air'); 
# escape tunnel: trapdoor by the back wall to a hole west
tpx,tpz=hl.w(-1,3)
for k in range(0,5): put(tpx,67-k,tpz,'ladder[facing=north]' if k else 'spruce_trapdoor[facing=north,half=top]'); 
for k in range(1,5): put(tpx,67-k,tpz+1,'stone')
for x in range(tpx-16,tpx+1):
    for k in range(0,3): put(x,63+k,tpz,'air' if x!=tpx or k==0 else 'ladder[facing=north]'); 
    put(x,62,tpz,'cobblestone'); 
    if x%5==0 and x<tpx: put(x,64,tpz-1,'cobblestone'); put(x,64,tpz,'torch') if False else put(x,63,tpz,'torch')
ex=tpx-17
for k in range(0,h(ex,tpz)-62+1): put(ex,63+k,tpz,'ladder[facing=east]'); put(ex-1,63+k,tpz,'stone') if 63+k<h(ex,tpz) else None
put(ex,62,tpz,'cobblestone')
P['tunnel_exit']=(ex-1,h(ex,tpz)+1,tpz)
# ================================================================ the fall: broken tower + landing court
r=8; TH=34
for z in range(-r-1,r+2):
    for x in range(-r-1,r+2):
        d=math.hypot(x,z); a=math.atan2(z,x)
        top=TH-int(9*max(0,math.cos(a))**.7)-int(noise(x//2,1,z//2,3)*4)-(6 if -1.2<a<-.3 else 0)
        if d<=r+.4:
            foundation(FX+x,FZ+z,FY,DARK)
            put(FX+x,FY,FZ+z,DARK)
            for k in range(1,TH+6):
                edge=d>r-1.6
                if edge and k<=top and not(noise(FX+x,k,FZ+z,8)<.05 and k>6): put(FX+x,FY+k,FZ+z,mix(('blackstone',18),('deepslate_bricks',42),('cracked_deepslate_bricks',22),('polished_blackstone_bricks',12),('mossy_cobblestone',6)))
                else: put(FX+x,FY+k,FZ+z,'air')
for i in range(0,29*4): # spiral stair
    a=i/4*math.tau/16*1.0; k=1+i//4
    for q in range(3,7):
        x=int(round(math.cos(a)*q)); z=int(round(math.sin(a)*q))
        if k<=27: 
            put(FX+x,FY+k,FZ+z,'deepslate_brick_slab[type=top]' if i%4<2 else 'deepslate_bricks')
            for u in(1,2,3): 
                if not(math.hypot(x,z)>r-1.6): put(FX+x,FY+k+u,FZ+z,'air')
for z in range(-6,7): # upper deck, half collapsed
    for x in range(-6,7):
        d=math.hypot(x,z)
        if d<=6.4 and (x>-1 or noise(x,5,z)<.45) and not(x<0 and z>-1 ): put(FX+x,FY+27,FZ+z,DARK)
for k in range(1,5): # doorway west side/ground
    for z in(-1,0,1): 
        for x in range(-r-1,-r+3): put(FX+x,FY+k,FZ+z,'air')
        if k>3 and abs(z)==1: put(FX-r,FY+k,FZ+z,DARK)
# broken jetty from the deck out over the drop
jy=FY+27
for x in range(FX+5,FX+31):
    w=2 if x<FX+22 else 1
    for z in range(-w,w+1):
        for k in range(1,5): put(x,jy+k,FZ+z,'air')
        if x>FX+26 and noise(x,1,z,4)<.35: continue
        put(x,jy,FZ+z,DARK); 
        if x<FX+20: put(x,jy-1,FZ+z,DARK)
        if x<FX+14 and abs(z)<=1: put(x,jy-2,FZ+z,DARK)
    if (x-FX)%4==1 and x<FX+24:
        for s in(-w,w): 
            if noise(x,2,s,6)<.75: put(x,jy+1,FZ+s,'deepslate_brick_wall')
P['deck']=(FX+4,jy+1,FZ); P['edge']=(FX+26,jy+1,FZ)
lx=-618
for z in range(FZ-10,FZ+11): # court directly below the edge
    for x in range(-634,-606):
        d=math.hypot((x+620)/1.35,z-FZ); y=h(x,z)
        if d<=9.5 and y<76:
            cl=[k for k in range(y+1,y+34)]
            for k in cl:
                n=get(x,k,z).split('[')[0]
                if any(v in n for v in VEG): put(x,k,z,'air')
            if d<8.8: put(x,y,z,mix(('blackstone',40),('polished_blackstone_bricks',30),('cracked_polished_blackstone_bricks',20),('gilded_blackstone',4),('basalt[axis=y]',6)))
for z in range(FZ+4,FZ+8):
    for x in range(-619,-612):
        y=h(x,z)
        if y<76: put(x,y,z,'lava' if 0<z-FZ-4<3 and -619<x<-613 else 'polished_blackstone_bricks'); put(x,y-1,z,'blackstone')
for a in range(0,360,40):
    x=int(-620+12*math.cos(math.radians(a))); z=int(FZ+9*math.sin(math.radians(a))); y=h(x,z)
    if y<76 and abs(z-FZ)>2:
        t=2+int(noise(x,9,z)*5)
        for k in range(1,t+1): put(x,y+k,z,'polished_blackstone_bricks' if k<t else 'cracked_polished_blackstone_bricks')
P['court']=(-624,h(-624,FZ)+1,FZ)
# trail from the shore up to the tower (switchbacks)
def climb(pts):
    for (ax,az),(bx,bz) in zip(pts,pts[1:]): 
        n=int(math.hypot(bx-ax,bz-az)*2)+1; ya,yb=h(ax,az),h(bx,bz)
        for i in range(n+1):
            t=i/n; x=int(round(ax+(bx-ax)*t)); z=int(round(az+(bz-az)*t)); y=int(round(ya+(yb-ya)*t))
            for a in(-1,0,1):
                for b in(-1,0,1):
                    X,Z=x+a,z+b
                    for k in range(1,5): put(X,y+k,Z,'air')
                    foundation(X,Z,y,'stone'); put(X,y,Z,ROAD); H[Z-Z0,X-X0]=y
climb([(-612,84),(-612,104),(-626,122),(-640,112),(-650,96),(-660,82),(-664,66)])
road(-612,70,-612,84,1)
# ================================================================ arena
for z in range(-32,33):
    for x in range(-32,33):
        d=math.hypot(x,z); X,Z=AX+x,AZ+z; a=math.degrees(math.atan2(z,x))%360
        if d>30.5: continue
        for k in range(1,26): put(X,AY+k,Z,'air')
        if h(X,Z)<AY or d<=30: foundation(X,Z,AY,'stone')
        br=1 if 20<a<75 else 0 # collapsed quarter
        if d<=15.5: put(X,AY,Z,SAND)
        elif d<=17: 
            for k in range(0,4): put(X,AY+k,Z,DARK if k<3 else 'polished_deepslate')
        elif d<=26:
            t=int((d-17)/1.5); hh=3+t-(int(noise(x//2,1,z//2)*4) if br else 0)
            for k in range(0,max(hh,1)+1): put(X,AY+k,Z,STONE)
            if not br: put(X,AY+hh+1,Z,f'stone_brick_slab') if int((d-17)/.75)%2 else None
        elif d<=28.6:
            top=17-(int(6+noise(x//2,3,z//2)*7) if br else int(noise(x//3,2,z//3)*2))
            arch=int(a/9)%2==0
            for k in range(0,top+1):
                op=arch and (1<=k<=5 or 9<=k<=13) and a%9>1.2 and a%9<7.8
                if op and k>=9: b='air'
                elif op: b='air' if d>27.2 else STONE
                else: b=STONE if k not in(7,8,15) else 'polished_andesite'
                put(X,AY+k,Z,b)
# four entrances
for (dx,dz) in((-1,0),(1,0),(0,1),(0,-1)):
    for d in range(15,31):
        for w in range(-2,3):
            X=AX+dx*d+(dz!=0)*w; Z=AZ+dz*d+(dx!=0)*w
            for k in range(1,6): put(X,AY+k,Z,'air')
            put(X,AY,Z,PAVE)
            if d>=17 and d<=28 and not isair(X,AY+7,Z): put(X,AY+6,Z,STONE)
    for w in range(-2,3): 
        X=AX+dx*16+(dz!=0)*w; Z=AZ+dz*16+(dx!=0)*w; put(X,AY+5,Z,'iron_bars'); 
for a in(45,135,225,315): # dive pillars
    px=AX+int(round(11*math.cos(math.radians(a)))); pz=AZ+int(round(11*math.sin(math.radians(a))))
    for k in range(0,15):
        for q in(-1,0,1):
            for w in(-1,0,1):
                if k in(1,13,14) or (q==0 or w==0) and abs(q)+abs(w)<=1: put(px+q,AY+k,pz+w,'polished_blackstone_bricks' if k in(1,13,14) else 'polished_basalt[axis=y]')
    put(px,AY+15,pz,'campfire[lit=true]')
for a in range(0,360,30):
    if 20<a<75: continue
    X=AX+int(round(16.4*math.cos(math.radians(a)))); Z=AZ+int(round(16.4*math.sin(math.radians(a))))
    if get(X,AY+3,Z).startswith('polished_deepslate'): put(X,AY+4,Z,'lantern')
P['arena']=(AX,AY+1,AZ)
road(CX+53,CZ,AX-22,AZ-14,2,ROAD) ; road(AX-22,AZ-14,AX-30,AZ,2,ROAD); road(AX-30,AZ,AX-26,AZ,2,PAVE)
# ================================================================ trial chamber descent: tuff gate + shaft
SX,SZ=-551,-64; SY=70
flatten(SX,SZ,lambda x,z: math.hypot(x-SX,z-SZ)-9,SY,5)
cleartree(SX-10,SZ-10,SX+10,SZ+10)
def roadc(*a):
    x0,z0,x1,z1,w=a
    n=int(max(abs(x1-x0),abs(z1-z0)))+1
    for i in range(n+1):
        cx=int(round(x0+(x1-x0)*i/n)); cz=int(round(z0+(z1-z0)*i/n))
        for x in range(cx-w-1,cx+w+2):
            for z in range(cz-w-1,cz+w+2):
                for k in range(1,14):
                    if not isair(x,h(x,z)+k,z): put(x,h(x,z)+k,z,'air')
    road(x0,z0,x1,z1,w)
for q in ((-538,58,-543,30),(-543,30,-538,4),(-538,4,-545,-26),(-545,-26,-549,-54)): roadc(*q,1)
for z in range(-9,10):
    for x in range(-9,10):
        d=math.hypot(x,z); a=math.degrees(math.atan2(z,x))%360
        if d<=8.4: put(SX+x,SY,SZ+z,mix(('tuff_bricks',50),('cracked_stone_bricks',10),('polished_tuff',25),('mossy_cobblestone',15)))
        if 7<=d<=8.4 and not 60<a<120:
            t=[5,1,2,6,3,0,1,4,2][int(a/40)]
            for k in range(1,t+1): put(SX+x,SY+k,SZ+z,'tuff_bricks' if k<t else 'chiseled_tuff_bricks')
for s_ in(-1,1):
    for k in range(1,7): put(SX+s_*3,SY+k,SZ+8,'waxed_oxidized_cut_copper' if k%3 else 'chiseled_tuff')
    put(SX+s_*3,SY+7,SZ+8,'lantern')
for x in range(-3,4): put(SX+x,SY+7 if abs(x)<3 else SY+8,SZ+8,'waxed_oxidized_cut_copper' if abs(x)<3 else 'chiseled_tuff_bricks') if abs(x)<3 else None
P['shaft']=(SX,SY+1,SZ+11)
# pier on the south gate shore
pz=CZ+57
road(CX,CZ+50,CX,CZ+60,2,PAVE)
for z in range(CZ+58,CZ+84):
    for x in range(CX-2,CX+3):
        put(x,64,z,'spruce_planks' if noise(x,1,z)>.1 else 'spruce_slab[type=top]')
        for k in range(1,6): put(x,64+k,z,'air')
        if abs(x-CX)==2 and z%5==0:
            for k in range(50,66): 
                if not get(x,k,z).split('[')[0] in('stone','sand','gravel','dirt','sandstone','clay'): put(x,k,z,'spruce_log[axis=y]')
            put(x,66,z,'spruce_fence'); put(x,67,z,'lantern')
np.savez_compressed('built.npz',A=A,P=np.array(PAL),H=H); json.dump(dict(P=P,TY=TY,CTY=CTY,FY=FY,jy=jy,VY=VY,AY=AY),open('pts.json','w'),default=int)
print(P); print('changed',(A!=np.load('terrain.npz')['A']).sum() if False else 0)
