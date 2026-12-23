from drv import Game; import time
g=Game(); g.put(virt=True,fps=30); g.step(5)
def m(l,n=40,**o):
    g.step(4,**o); t=time.time(); g.step(n); d=time.time()-t; print(l,'%.0f ms/tick'%(d/n*1000),flush=True)
m('norender',norender=True); m('render, town',norender=False,look=[180,2]); m('render, sky',look=[180,-80]); m('ground',look=[0,80]); m('hud off',look=[180,2],hud=False); m('hud on',hud=True)
print(g.cmd('vexbot crowd clear')); m('no crowd',look=[180,2])
