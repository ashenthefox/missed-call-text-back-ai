from ep2 import *

def c4(g):
    g.fast(); g.go(-520,68,66); g.fast(False)
    g.rec('04a'); g.go(-543,68,30,hop=True,until=lambda: g.p[2]<34 and g.p[0]<-540); g.cut()
    g.fast(); g.go(-549,71,-52); g.fast(False)
    g.rec('04b'); g.go(-549,58,-62,sprint=True,until=lambda: g.p[1]<59,tilt=16); g.cut()
    g.fast(); g.go(-549,2,-65); g.fast(False)
    g.rec('04c'); g.go(-560.5,-3,-64,until=lambda: g.sc('ph')==1 and g.d(g.ent('notpip'))<6); g.watch('notpip',1.3,om=12); g.near('notpip',3.0,sprint=False)
    g.listen(lambda: g.sc('k')==1,1800,default='notpip',me=.65,cine=.4); g.cut()
    g.fast(); g.eat(); arrange(g); g.cmd('gamerule spawn_mobs true'); g.cmd('tp AshenTheFox -582.5 -1 -46 90 5'); g.step(3); g.fast(False)
    g.rec('04d'); g.go(-586,-1,-46,sprint=False,look=lambda:(-588,-.4,-44.5),limit=60); t=g.t; k=[g.t]; hp=[]
    def seen():
        if [e for e in g.ents(MOBS) if g.d(e)<14]: k[0]=g.t
        return g.t-t>1100 or g.t-t>300 and g.t-k[0]>60
    g.fight(MOBS,seen,low=9,home=(-585,-1,-46),face=(-587.5,-.3,-44.5)); g.take(4); g.cut(); print('   hp',g.me['hp'],'keys',g.inv('trial_key'),'left',len(g.ents(MOBS)))
    g.fast(); g.cmd('kill @e[type=#myth:hostile]'); g.cmd('gamerule spawn_mobs false')
    if not g.inv('trial_key'): g.cmd('give AshenTheFox trial_key')
    tobar(g,'trial_key',7); g.cmd('tp AshenTheFox -582.5 -5 -48.5 180 5'); g.step(25); g.fast(False)
    g.rec('04e'); g.lookat(-582.5,-4.4,-51.5); g.go(-582.5,-5,-49.6,sprint=False,stop=.4,look=lambda:(-582.5,-4.4,-51.5)); g.step(10,slot=g.hot('trial_key') if g.hot('trial_key') is not None else 7); g.step(6); g.step(2,tap='use'); g.lookat(-582.5,-4.0,-51,om=5); g.step(120); g.take(4,skip=()); g.cut()
def wearpip(g):
    g.open_inv(); g.tobar('diamond_sword',0); g.tobar('diamond_chestplate',8); g.step(6); g.close(); g.equip('diamond_chestplate'); g.step(1,slot=0)
def tobar(g,item,slot,named=None):
    """put an item in the hotbar through the inventory screen, like a player"""
    if not g.inv(item,named): return False
    if any(i[0]==slot for i in g.inv(item,named)): return True
    g.open_inv(); r=g.tobar(item,slot,named); g.close(); return r
def arrange(g):
    """healing where the torches were, strength where the cobble was"""
    if g.inv('splash_potion'): tobar(g,'splash_potion',7,'Healing')
def up(g):
    g.fast(); g.go(-552,60,-64); g.fast(False)
    g.rec('04f'); g.go(-549,71,-51,look=None); g.lookat(-560,72,-20,om=4); g.step(30); g.cut()

JUNK='bone torch iron_sword iron_axe iron_pickaxe cobblestone enchanted_book iron_leggings experience_bottle iron_ingot diamond lapis_lazuli bread trial_key gunpowder rotten_flesh spider_eye string slime_ball breeze_rod bow arrow diamond_block emerald gold_ingot tuff'.split()
def clean(g,*more,keep=()):
    """throw away what a tidy player would throw away, between takes"""
    for j in list(JUNK)+list(more):
        if j not in keep and g.inv(j): g.cmd(f'clear AshenTheFox minecraft:{j}')
    for x in g.me['inv']:
        if 'smithing_template' in x[1] or x[1]=='iron_chestplate' and x[0]!=38 or x[1]=='iron_boots' and x[0]!=36: g.cmd(f'clear AshenTheFox minecraft:{x[1]}') if not any(y[0] in(36,38) and y[1]==x[1] for y in g.me['inv']) else None
    g.step(2)
