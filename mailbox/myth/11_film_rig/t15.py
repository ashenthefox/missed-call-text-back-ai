from ep3 import *
g=Ashen(); g.fast(); g.cmd('gamerule spawn_mobs true'); g.cmd('tp AshenTheFox -584 -1 -45.5 90 0'); g.step(20); print(g.p)
def pic(n,cam=None):
    g.fast(False); 
    if cam: g.step(3,cam=dict(p=cam[0],a=[yawto(cam[0],cam[1]),pitchto(cam[0],cam[1])],cut=1),hud=False)
    g.step(2); g.put(rec='/home/claude/film/raw/'+n); g.step(2); g.put(rec=''); g.step(1); g.camoff(); g.fast()
for i in range(12):
    g.step(20); print(i,[(e[1],round(g.d(e),1),e[6]) for e in g.ents(MOBS)],g.me['hp'],g.blocks('trial_spawner',-596,-2,-52,-580,10,-43))
    if g.ents(MOBS): break
pic('r1'); pic('r2',([-582.5,12,-53],[-590,0,-45])); pic('r3',([-582.5,1.5,-64],[-600,-1,-64])); pic('r4',([-608,10,-60],[-620,9,-64]))
