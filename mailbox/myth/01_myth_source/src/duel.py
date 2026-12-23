# duel.py <difficulty> <gear fn> <seconds>: stand-in vs Nobody in the Pit, prints hits taken
import sys; sys.path.insert(0,'/home/claude/myth/src'); from tm import *
D,G,S=sys.argv[1],sys.argv[2],float(sys.argv[3]); kit=sys.argv[4] if len(sys.argv)>4 else 'iron'
js('stopFight();halt()'); r('function myth:peace'); r('vexbot kill Nobody'); r('scoreboard players set #st myth 0'); r('spawnpoint AshenTheFox -428 65 97'); r('tp AshenTheFox -428 65 97'); r('effect give AshenTheFox instant_health 1 10'); 
if kit=='dia': [r('item replace entity AshenTheFox armor.%s with diamond_%s[enchantments={protection:3}]'%q) for q in(('chest','chestplate'),('legs','leggings'),('feet','boots'))]; r('item replace entity AshenTheFox hotbar.0 with diamond_sword[enchantments={sharpness:4}]')
r('vexbot spawn Nobody -420 66 97'); time.sleep(2); r(f'execute as Nobody run function myth:gear/{G}'); r(f'vexbot difficulty player Nobody preset {D}')
[r(x) for x in ('scoreboard players set #fight myth 1','tag Nobody add foe','team join foes Nobody','vexbot attack @a Nobody','scoreboard players set #dmg myth '+(sys.argv[sys.argv.index('D')+1] if 'D' in sys.argv else '9'),'scoreboard players set #b myth 0','scoreboard players set #boss myth 1')]; [r('item replace entity Nobody weapon.offhand with totem_of_undying') for _ in [0] if 'T' in sys.argv]; [r(x) for x in ('effect give Nobody resistance infinite 2 true','effect give Nobody regeneration infinite 1 true') if 'R' in sys.argv]; [r(f'item replace entity Nobody hotbar.0 with '+sys.argv[sys.argv.index('M')+1]) for _ in [0] if 'M' in sys.argv]; n=len(log()); js("fight(['Nobody'])"); t0=time.time(); air=0; k=0; hi=0
while time.time()-t0<S:
    p=pos('Nobody')
    if not p: print('Nobody dead at',round(time.time()-t0,1)); break
    k+=1; air+=p[1]>67; hi=max(hi,p[1]); time.sleep(.25)
js('stopFight()'); time.sleep(.5); h=[l for l in log(n) if 'HP' in l or 'DEATH' in l or 'CHAT' in l]
dr=[round(float(a)-float(b),1) for l in h for a,b in re.findall(r'HP ([\d.]+) -> ([\d.]+)',l)]
print(D,G,'hits',len(dr),dr,'deaths',sum('DEATH' in l for l in h),'air share',round(air/max(k,1),2),'top',hi,'N hp',hp('Nobody'))
