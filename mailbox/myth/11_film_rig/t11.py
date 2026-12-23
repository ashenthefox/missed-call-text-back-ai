from ep5 import *
g=Ashen(); a=sys.argv[1:]; F=Ashen.fast; Ashen.film=[x[1:] for x in a if x[0]=='+']; R=g.rec; C=g.cut; g.on=False
def rec(n):
    if any(n.startswith(q) for q in Ashen.film): g.on=True; R(n)
    else: print('   (rehearse',n,')')
def cut():
    if g.on: C(); g.on=False
    F(g)
g.rec=rec; g.cut=cut; g.fast=lambda on=True: None; F(g)
c=int(a[0]); g.cmd('effect give AshenTheFox saturation 5 10 true'); g.cmd('effect give AshenTheFox instant_health 1 10 true')
if g.sc('st')!=c or 'j' in a: g.cmd(f'execute as AshenTheFox run trigger director set {100+c}'); g.until(lambda: g.sc('st')==c,80); g.step(60)
globals()['c'+a[0]](g); print('st',g.sc('st'),'inv',[(i[0],i[1],i[2]) for i in g.me['inv']])
