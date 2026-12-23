from drv import Game; import time,json,os
g=Game(); g.put(virt=True,fps=30); g.step(10); os.makedirs('raw',exist_ok=True)
for name in('t1',):
    t=time.time(); g.step(20,look=[180,5]); print('warm',time.time()-t)
    g.put(rec='/home/claude/film/raw/'+name); t=time.time(); g.step(1,keys='up sprint',look=[180,2],shake=.3); g.step(70); print('frames',g.s['f'],'per s',g.s['f']/(time.time()-t), g.me['p']); g.put(rec=''); g.step(1,keys='')
g.put(virt=False)
