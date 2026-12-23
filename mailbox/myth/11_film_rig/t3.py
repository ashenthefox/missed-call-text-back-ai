from drv import Game; import time
g=Game(); g.put(virt=True,fps=30); g.step(60)
def m(l,n=40,**o):
    g.step(6,**o); t=time.time(); g.step(n); d=time.time()-t; print(l,'%.0f ms/tick'%(d/n*1000),g.s['w'],g.s['gs'],flush=True)
m('town',look=[180,2]); m('sky',look=[180,-80]); m('noswap',noswap=True); m('no vignette',vig=False); m('hud off',hud=False); m('town',look=[180,2],hud=True); m('town rd8',rd=8);m('town'); m('no render',norender=True); g.put(norender=False)
