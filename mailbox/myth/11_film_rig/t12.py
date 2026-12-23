from ep3 import *
g=Ashen(); g.fast(); g.cmd('execute as AshenTheFox run trigger director set 104'); g.until(lambda: g.sc('st')==4 and g.sc('t')==0,80); g.step(60)
def G(*q,**k): t=g.t; r=g.go(*q,**k); print(q,r,g.p,g.t-t,{k:g.sc(k) for k in('ph','t','k')},flush=True)
G(-520,68,66); G(-543,68,30,hop=True); G(-549,70,-44); G(-549,56,-62,tilt=16); G(-549,2,-65); G(-560.5,-3,-64)
