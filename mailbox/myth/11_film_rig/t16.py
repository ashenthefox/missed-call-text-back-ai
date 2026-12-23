from ep3 import *
g=Ashen(); g.fast(); g.step(3)
g.open_inv(); print(g.scr['c'],len(g.scr['s']),g.scr['m']); i=g.find('diamond_sword'); print(i,g.scr['s'][i]); g.hover(i); print(g.scr['m'],g.scr['carry']); g.step(5,key=49); print(g.find('diamond_sword'),[ (k,q[2]) for k,q in enumerate(g.scr['s']) if q[2]])
g.close(); print(g.scr)
