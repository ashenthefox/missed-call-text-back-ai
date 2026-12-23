from ep5 import *
g=Ashen(int(sys.argv[1])); g.fast(); clean(g); g.cmd('tp AshenTheFox -482 89 -40'); g.step(5)
if not any(x[0]==38 and x[1]=='elytra' for x in g.me['inv']):
    if not g.inv('elytra'): g.cmd('loot give AshenTheFox loot myth:wings'); g.step(3)
    wing(g)
tobar(g,'firework_rocket',6)
print([(x[0],x[1]) for x in g.me['inv'] if x[0]>35 or x[0]<9])
g.cmd('effect give AshenTheFox instant_health 1 3 true')
T=(-647.5,156,66.5)
g.cmd('tp AshenTheFox -482 89 -9 0 0'); g.step(5); g.go(-484,89,-6,stop=.6); print('from',g.p)
def tk(g):
    if g.t%8==0: print(g.p,[round(v,2) for v in g.me['v']],[round(v) for v in g.me['r']],'fly',g.me['fly'],'hp',g.me['hp'],round(math.dist(g.p,T)))
g.hooks.append(tk); print(flyto(g,T),g.p,g.me['hp'])
