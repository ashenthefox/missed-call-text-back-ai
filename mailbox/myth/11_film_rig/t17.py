from ep5 import *
g=Ashen(); g.fast(); print([(x[0],x[1]) for x in g.me['inv']])
g.cmd('tp AshenTheFox -482 89 -36'); g.step(5); print(g.cmd('loot spawn -481.5 92.2 -50.5 loot myth:wings')); g.step(20)
e=next((q for q in g.items(60) if q[1]=='item:elytra'),None); print(e)
P=g.nav.path(g.p,e[3:6]); print(P[-4:]); print(g.go(*e[3:6],stop=.9),g.p); g.take(3,rad=6); print(g.p,[(x[0],x[1]) for x in g.me['inv'] if x[1] in('elytra','firework_rocket')],g.items(8))
g.equip('diamond_chestplate') if g.hot('diamond_chestplate') else tobar(g,'diamond_chestplate',8); print(g.equip('diamond_chestplate')); print([(x[0],x[1]) for x in g.me['inv'] if x[0]>35 or x[0]==8])
wing(g); print([(x[0],x[1]) for x in g.me['inv'] if x[0]>35 or x[0]<9])
