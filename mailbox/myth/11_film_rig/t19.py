from ep5 import *
g=Ashen(); g.fast(); print(g.p,g.sc('st'),g.sc('k'),g.sc('t')); print(g.blocks('lava|water',-622,66,64,-608,71,76)[:12])
g.cmd('execute as AshenTheFox run trigger director set 113'); g.until(lambda: g.sc('st')==13,80); g.step(20)
g.cmd('clear AshenTheFox mace[custom_name={text:"x"}]'); 
print([x for x in g.me['inv'] if x[1]=='mace'],[q for q in g.items(40) if 'mace' in q[1]],{k:g.sc(k) for k in('ph','t','k')})
g.cmd('tp AshenTheFox -616.5 69 69.4 -45 20'); g.step(5); g.go(*[q for q in g.items(40) if 'mace' in q[1]][0][3:6],stop=.6); g.step(10); g.go(-616.5,69,69.3,stop=.5)
c=g.inv('mace','Crown'); print(c)
if c and c[0][0]>8: g.open_inv(); print(g.tobar('mace',8,'Crown')); g.close(); c=g.inv('mace','Crown'); print(c)
g.lookat(-616,68.7,72.1,om=8); g.step(24,slot=c[0][0]); print(g.me['r'],g.me['slot'],g.p); g.step(1,tap='drop')
for i in range(14): g.step(2); print([q[1:6] for q in g.items(12)],g.sc('k'),g.sc('t'))
