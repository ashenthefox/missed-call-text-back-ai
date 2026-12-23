from ep5 import *
g=Ashen(); g.fast(); g.put(rec=''); g.step(2)
print(g.p,g.me['hp'],{k:g.sc(k) for k in('st','ph','t','k','fight','wd')}); print([(e[1],round(g.d(e),1),e[6],e[3:6]) for e in g.ents(GUARDS)]); print(g.cmd('execute as @a[tag=foe] at @s run tp @s ~ ~ ~')); print(g.cmd('execute if entity @a[tag=foe]')); print(g.cmd('execute as @a[tag=foe] run data get entity @s Pos'))
