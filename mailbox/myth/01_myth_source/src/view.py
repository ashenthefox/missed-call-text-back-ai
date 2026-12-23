import numpy as np, ctypes, cv2, json, sys, os
T='tex/assets/minecraft/textures/block/'
X0,Z0,Y0=-768,-192,30
class Blk(ctypes.Structure): _fields_=[('n',ctypes.c_int),('b',ctypes.c_float*36),('tex',ctypes.c_int*36),('tint',ctypes.c_float*3),('alpha',ctypes.c_int),('emit',ctypes.c_float),('full',ctypes.c_int)]
lib=ctypes.CDLL('./ren.so'); texs=[];tid={}
def tex(n):
    if n in tid: return tid[n]
    f=T+n+'.png'
    if not os.path.exists(f): tid[n]=None; return None
    i=cv2.imread(f,cv2.IMREAD_UNCHANGED)
    if i.dtype==np.uint16: i=(i>>8).astype(np.uint8)
    if i.ndim==2: i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGRA)
    if i.shape[2]==3: i=cv2.cvtColor(i,cv2.COLOR_BGR2BGRA)
    i=i[:i.shape[1]]; i=cv2.resize(i,(16,16),interpolation=cv2.INTER_AREA if i.shape[0]>16 else cv2.INTER_NEAREST)
    tid[n]=len(texs); texs.append(cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA)); return tid[n]
def first(*c):
    for n in c:
        t=tex(n)
        if t is not None: return t
    return None
def base(n):
    for suf in('_stairs','_slab','_wall','_fence_gate','_fence','_pane','_carpet','_button','_pressure_plate'):
        if n.endswith(suf): 
            q=n[:-len(suf)]; r=first(q,q+'s',q+'_planks',q+'_block',q+'_top',q+'_wool' if suf=='_carpet' else q)
            if suf=='_carpet': r=first(q+'_wool')
            if q in('smooth_sandstone',): r=first('sandstone_top')
            return r
    return None
SP={'dirt_path':('dirt_path_side','dirt_path_top'),'grass_block':('grass_block_side','grass_block_top'),'podzol':('podzol_side','podzol_top'),'smooth_sandstone':('sandstone_top','sandstone_top'),'mushroom_stem':('mushroom_stem',)*2,'hay_block':('hay_block_side','hay_block_top'),'barrel':('barrel_side','barrel_top'),'crafting_table':('crafting_table_side','crafting_table_top'),'pumpkin':('pumpkin_side','pumpkin_top'),'melon':('melon_side','melon_top'),'target':('target_side','target_top'),'farmland':('dirt','farmland_moist'),'chest':('oak_planks','oak_planks'),'polished_basalt':('polished_basalt_side','polished_basalt_top'),'basalt':('basalt_side','basalt_top'),'bookshelf':('bookshelf','oak_planks'),'composter':('composter_side','composter_top'),'loom':('loom_side','loom_top'),'enchanting_table':('enchanting_table_side','enchanting_table_top'),'furnace':('furnace_front','furnace_top'),'snow_block':('snow','snow'),'water':('water_still',)*2,'lava':('lava_still',)*2,'decorated_pot':('terracotta','terracotta'),'blackstone':('blackstone','blackstone_top'),'magma_block':('magma',)*2,'anvil':('anvil','anvil_top')}
def mk(s):
    n,_,p=s.partition('['); p=dict(kv.split('=') for kv in p[:-1].split(',')) if p else {}
    b=Blk(); b.tint[:]=[1,1,1]; b.alpha=0; b.emit=0
    if n in('air','cave_air','void_air','structure_void','light','barrier'): return b
    side=topt=None; boxes=[(0,0,0,1,1,1)]
    if n in SP: side=tex(SP[n][0]); topt=tex(SP[n][1])
    elif n.endswith('_log') or n.endswith('_stem') or n.endswith('_hyphae'): side=tex(n); topt=tex(n+'_top')
    elif n.endswith('_leaves'): side=tex(n)
    elif base(n) is not None: side=base(n)
    else: side=first(n,n+'_side',n.replace('infested_',''),n.replace('waxed_',''),n+'_top',n.replace('_wood','_log'),n+'_front',n+'0')
    if side is None: side=first('stone')
    if topt is None: topt=side
    if 'leaves' in n: b.tint[:]={'birch_leaves':[.5,.65,.33],'spruce_leaves':[.38,.6,.38]}.get(n,[.42,.66,.25])
    if n in('short_grass','tall_grass','fern','large_fern','vine','bush'): b.tint[:]=[.5,.74,.32]
    if n in('water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column'): side=topt=tex('water_still'); b.alpha=1; b.tint[:]=[.16,.32,.62]; boxes=[(0,0,0,1,.89,1)]
    f=p.get('facing'); q=p.get('half',p.get('type'))
    E=1/16
    if n.endswith('_stairs'):
        lo=(0,0,0,1,.5,1) if q!='top' else (0,.5,0,1,1,1); a,c=(.5,1) if q!='top' else (0,.5)
        up={'east':(.5,a,0,1,c,1),'west':(0,a,0,.5,c,1),'south':(0,a,.5,1,c,1),'north':(0,a,0,1,c,.5)}[f]; boxes=[lo,up]
    elif n.endswith('_slab'): boxes=[(0,0,0,1,.5,1)] if q=='bottom' else [(0,.5,0,1,1,1)] if q=='top' else boxes
    elif n.endswith('_wall') or n.endswith('_fence') or n in('iron_bars',) or n.endswith('_pane'):
        w=.25 if n.endswith('_wall') else .1 if n.endswith('_fence') else .06; t=.5-w; boxes=[(t,0,t,1-t,1,1-t)]; arm=.19 if n.endswith('_wall') else .06; ht=.85
        for d,bx in(('north',(.5-arm,0,0,.5+arm,ht,.5)),('south',(.5-arm,0,.5,.5+arm,ht,1)),('east',(.5,0,.5-arm,1,ht,.5+arm)),('west',(0,0,.5-arm,.5,ht,.5+arm))):
            if p.get(d) in('true','low','tall'): boxes.append(bx)
        if n.endswith('pane'): b.alpha=2
    elif n.endswith('_carpet'): boxes=[(0,0,0,1,E,1)]
    elif n.endswith('lantern') and 'sea' not in n and 'jack' not in n: side=topt=first('shroomlight'); boxes=[(.31,.06,.31,.69,.5,.69),(.38,.5,.38,.62,.62,.62)]; b.emit=1.6
    elif n in('torch','wall_torch','soul_torch'): side=topt=first('shroomlight'); boxes=[(.42,.1,.42,.58,.7,.58)]; b.emit=1.6
    elif n in('shroomlight','sea_lantern','glowstone','lava','jack_o_lantern'): b.emit=1.5
    elif 'campfire' in n: side=topt=first('campfire_log_lit'); boxes=[(0,0,0,1,.4,1)]; b.emit=1
    elif n=='iron_chain' or n.endswith('lightning_rod') or n=='end_rod': boxes=[(.42,0,.42,.58,1,.58)]
    elif n.endswith('_wall_banner'):
        side=topt=first(n.replace('_wall_banner','_wool')); boxes=[{'south':(.08,-.9,0,.92,.85,.1),'north':(.08,-.9,.9,.92,.85,1),'east':(0,-.9,.08,.1,.85,.92),'west':(.9,-.9,.08,1,.85,.92)}[f]]
    elif n.endswith('_door'): side=topt=first(n+('_top' if q=='upper' else '_bottom')); boxes=[{'south':(0,0,0,1,1,.19),'north':(0,0,.81,1,1,1),'east':(0,0,0,.19,1,1),'west':(.81,0,0,1,1,1)}[f]]
    elif n.endswith('_trapdoor'): boxes=[(0,0,0,1,.19,1) if q=='bottom' else (0,.81,0,1,1,1)] if p.get('open')!='true' else [{'south':(0,0,0,1,1,.19),'north':(0,0,.81,1,1,1),'east':(0,0,0,.19,1,1),'west':(.81,0,0,1,1,1)}[f]]
    elif n=='ladder': boxes=[{'south':(0,0,0,1,1,.06),'north':(0,0,.94,1,1,1),'east':(0,0,0,.06,1,1),'west':(.94,0,0,1,1,1)}[f]]
    elif n.endswith('_bed'): side=topt=first(n.replace('_bed','_wool')); boxes=[(0,.2,0,1,.56,1)]
    elif 'glass' in n: b.alpha=2
    elif n in('short_grass','fern','dead_bush','poppy','dandelion','cornflower','oxeye_daisy','azure_bluet','wheat','tall_grass','large_fern','lily_of_the_valley','allium','bush','firefly_bush','sunflower','peony','lilac','rose_bush','sugar_cane','brown_mushroom','red_mushroom','leaf_litter','pink_petals','wildflowers','sweet_berry_bush','candle') or n.endswith('tulip') or n.startswith('potted'):
        side=first(n,n+'_'+('bottom' if p.get('half')=='lower' else 'top'),n+'_stage7',n.replace('potted_',''),n+'_lit') or side; topt=side
        boxes=[(0,0,.5,1,1,.501),(.5,0,0,.501,1,1)]
        if n in('leaf_litter','pink_petals','wildflowers'): boxes=[(0,0,0,1,.02,1)]
    elif n=='snow': boxes=[(0,0,0,1,int(p.get('layers',1))/8,1)]
    elif n=='anvil': boxes=[(.15,0,.15,.85,.25,.85),(.3,.25,.3,.7,.6,.7),(.05,.6,.2,.95,1,.8)]
    elif n in('enchanting_table',): boxes=[(0,0,0,1,.75,1)]
    elif n=='bell': side=topt=first('gold_block'); boxes=[(.25,.3,.25,.75,.9,.75)]
    b.n=len(boxes)
    b.full=int(boxes==[(0,0,0,1,1,1)])
    for i,bx in enumerate(boxes[:6]):
        for k in range(6): b.b[i*6+k]=bx[k]
        ax=p.get('axis')
        for k in range(6):
            t=topt if k in(2,3) else side
            if ax=='x': t=topt if k in(0,1) else side
            if ax=='z': t=topt if k in(4,5) else side
            b.tex[i*6+k]=t
        if n=='grass_block': b.tex[i*6+2]=tex('dirt')
    return b
class Scene:
    def __init__(s,A,P):
        s.A=np.ascontiguousarray(A.astype(np.uint16)); s.P=[str(p) for p in P]
        g=tex('grass_block_top'); texs[g]=(texs[g]*np.array([.56,.78,.36,1])).astype(np.uint8)
        s.B=(Blk*len(s.P))(*[mk(p) for p in s.P]); s.T=np.stack(texs)
        em=[i for i,p in enumerate(s.P) if any(k in p for k in('lantern','torch','campfire','shroomlight','lava','glowstone')) and 'level=' not in p or p.startswith('lava')]
        y,z,x=np.where(np.isin(s.A,em)); s.L=np.stack([x+.5,y+.5,z+.5],1).astype(np.float32)
    def shot(s,name,cam,tgt,fov=70,w=1280,h=720,sun=(-.5,.75,.45),night=0,aa=4,spp=6):
        from concurrent.futures import ThreadPoolExecutor
        o=np.zeros((h,w,3),np.float32); c=np.array([cam[0]-X0,cam[1]-Y0,cam[2]-Z0],np.float32); t=np.array([tgt[0]-X0,tgt[1]-Y0,tgt[2]-Z0],np.float32)
        d=np.array(t-c); d/=np.linalg.norm(d); v=s.L-c; dist=np.linalg.norm(v,axis=1); near=np.argsort(dist+40*((v@d)<-10))[:(260 if night==1 else 60)]; L=np.ascontiguousarray(s.L[near])
        sn=np.array(sun,np.float32); D=s.A.shape; f=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        def go(r): lib.render(D[2],D[0],D[1],s.A.ctypes.data_as(ctypes.c_void_p),s.B,s.T.ctypes.data_as(ctypes.c_void_p),f(c),f(t),ctypes.c_float(fov),w,h,f(sn),night,aa,spp,len(L),f(L),r,min(r+24,h),f(o))
        with ThreadPoolExecutor(2) as e: list(e.map(go,range(0,h,24)))
        cv2.imwrite(name,(o[...,::-1]*255).clip(0,255).astype(np.uint8)); return o
