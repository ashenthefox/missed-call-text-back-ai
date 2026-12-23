from drv import Game; from nav import Nav; import time
g=Game(); t=time.time(); n=Nav(g,True); print('map',round(time.time()-t,1),n.a.shape)
R=dict(garrick=((-482,68,90),(-482,68,96)),vault=((-482,68,97),(-487,78,-48)),square=((-487,78,-48),(-482,68,60)),shaft=((-482,68,60),(-549,71,-51)),hut=((-549,71,-51),(-608,68,38)),pit=((-608,68,38),(-428,65,97)),back=((-428,65,97),(-608,68,38)),sq2=((-608,68,38),(-482,68,60)),south=((-482,68,60),(-482,68,118)),castle=((-482,68,118),(-482,89,-10)),throne=((-482,89,-10),(-482,92,-48)),court=((-622,69,64),(-618,69,67)))
for k,(a,b) in R.items():
    t=time.time()
    try: p=n.path(a,b); print(k,len(p),round(time.time()-t,2),[tuple(round(v,1) for v in q) for q in p[::max(1,len(p)//6)]])
    except Exception as e: print(k,'!!',e)
