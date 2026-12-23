from act import *
g=Ashen(); g.fast()
for q in((-482,68,100),(-487,78,-48),(-482,68,60),(-549,71,-51),(-608,68,38),(-428,65,97)):
    t=time.time(); a=g.t; r=g.go(*q); print(q,r,[round(v,1) for v in g.p],'ticks',g.t-a,'real',round(time.time()-t,1),flush=True)
