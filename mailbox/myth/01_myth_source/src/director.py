import json,os,math,shutil,re
exec(open('/home/claude/myth/src/pk.py').read())
def w(p,l):
    f=f'{F}/{p}.mcfunction'; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w').write('\n'.join(l if isinstance(l,list) else l.strip().splitlines())+'\n')
def jw(p,o): f=f'{D}/data/{p}'; os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(o,open(f,'w'),indent=1)
# ---------------- shaft
SX,SZ,SY=-551,-64,70; L=[]
rows=lambda r:[(z,int(math.sqrt(max(0,r*r-z*z))+.35)) for z in range(-int(r),int(r)+1)]
for y in range(-5,SY+1):
    if y<SY-1:
        for z,x in rows(6): L.append(f'fill {SX-x} {y} {SZ+z} {SX+x} {y} {SZ+z} minecraft:{["tuff_bricks","tuff_bricks","polished_tuff","tuff_bricks"][(y*7+z)%4]}')
    if y>=-3:
        for z,x in rows(4.6): L.append(f'fill {SX-x} {y} {SZ+z} {SX+x} {y} {SZ+z} minecraft:air')
        L.append(f'setblock {SX} {y} {SZ} minecraft:chiseled_tuff')
        for a,b in((1,0),(-1,0),(0,1),(0,-1)): L.append(f'setblock {SX+a} {y} {SZ+b} minecraft:polished_tuff')
REV=8.75; TH=REV*360; RISE=SY+4  # helix: starts at the west passage (180 deg), ends at the south gate (90 deg); half-block steps, height taken from each cell's own angle
for x in range(-5,6):
    for z in range(-5,6):
        r=math.hypot(x,z)
        if abs(x)+abs(z)<=1 or abs(z)>4 or abs(x)>int(math.sqrt(max(0,4.6**2-z*z))+.35): continue
        th=(math.degrees(math.atan2(z,x))-180)%360
        while th<=TH+.01:
            h=round((-4+th/TH*RISE)*2)/2; y=math.floor(h)
            L.append(f'setblock {SX+x} {y} {SZ+z} minecraft:polished_tuff')
            if h!=y: L.append(f'setblock {SX+x} {y+1} {SZ+z} minecraft:polished_tuff_slab[type=bottom]')
            th+=360
for k,y in enumerate(range(2,SY-3,7)):
    a=math.radians(k*97); L.append(f'setblock {SX+round(5.6*math.cos(a))} {y} {SZ+round(5.6*math.sin(a))} minecraft:ochre_froglight')
L+=[f'fill -562 -3 -65 -556 0 -63 minecraft:air',f'fill -561 -4 -65 -555 -4 -63 minecraft:polished_tuff',f'fill -562 1 -65 -556 1 -63 minecraft:tuff_bricks']
w('build/shaft',L); w('build/everything',['function myth:build/all','function myth:build/shaft','function myth:build/vault'])
# ---------------- items
ench=lambda **k:'enchantments={'+','.join(f'"minecraft:{a}":{b}' for a,b in k.items())+'}'
MN='custom_name={text:"Myth",color:"dark_red",italic:false}'
MYTH=f'minecraft:mace[{MN},{ench(density=5,breach=4,wind_burst=3)},unbreakable={{}},rarity=epic]'
SOFT=f'minecraft:mace[{MN},{ench(density=5,breach=4,wind_burst=3)},unbreakable={{}},rarity=epic,attribute_modifiers=[{{type:"minecraft:attack_damage",amount:2,operation:"add_value",id:"myth:soft",slot:"mainhand"}},{{type:"minecraft:attack_speed",amount:-3.4,operation:"add_value",id:"myth:softs",slot:"mainhand"}}]]'
CROWN='minecraft:mace[custom_name={text:"The Crown",color:"gold",italic:false},'+ench(density=5)+']'
def hidden(mat,prot):
    return [f'item replace entity @s armor.{s} with minecraft:{mat}_{i}[{ench(protection=prot)},equippable={{slot:"{s}"}},unbreakable={{}}]' for s,i in(('head','helmet'),('chest','chestplate'),('legs','leggings'),('feet','boots'))]
def visible(mat,prot,ff=0): return [f'item replace entity @s armor.{s} with minecraft:{mat}_{i}[{ench(protection=prot,unbreaking=3)}]' for s,i in(('head','helmet'),('chest','chestplate'),('legs','leggings'),('feet','boots'))]
clr=['clear @s','effect clear @s','tag @s add npc']
PIECE=(('head','helmet'),('chest','chestplate'),('legs','leggings'),('feet','boots'))
def look(mat,prot,show,unb=0,keep=True):
    # show: slot -> (asset, trim material, trim pattern, leather colour). Slots left out stay invisible so the skin is seen.
    o=[]
    for q,i in PIECE:
        a=show.get(q); c=[ench(protection=prot,**({'unbreaking':unb} if unb else {}))]+(['unbreakable={}'] if keep else [])
        if a:
            c.append(f'equippable={{slot:"{q}",asset_id:"minecraft:{a[0]}"}}')
            if len(a)>2 and a[1]: c.append(f'trim={{material:"minecraft:{a[1]}",pattern:"minecraft:{a[2]}"}}')
            if len(a)>3: c.append(f'dyed_color={a[3]}')
        else: c.append(f'equippable={{slot:"{q}"}}')
        o.append(f'item replace entity @s armor.{q} with minecraft:{mat}_{i}['+','.join(c)+']')
    return o
def shield(base,*pat): return f'item replace entity @s weapon.offhand with minecraft:shield[base_color="{base}",banner_patterns=['+','.join(f'{{pattern:"minecraft:{p}",color:"{c}"}}' for p,c in pat)+']]'
KINGS=shield('red',('gradient_up','black'),('rhombus','yellow'),('border','yellow')); DUCK=shield('yellow',('rhombus','orange'),('stripe_bottom','light_blue')); FOX=shield('black',('gradient_up','purple'),('rhombus','lime'))
w('gear/nobody',clr+hidden('netherite',4)+[f'item replace entity @s hotbar.0 with {MYTH}','item replace entity @s hotbar.1 with minecraft:wind_charge 64'])
w('gear/nobody_soft',clr+hidden('netherite',4)+[f'item replace entity @s hotbar.0 with {SOFT}','item replace entity @s hotbar.1 with minecraft:wind_charge 64','item replace entity @s hotbar.2 with minecraft:golden_apple 3'])
w('gear/varro',clr+hidden('netherite',4)+[f'item replace entity @s hotbar.0 with {CROWN}'])
w('gear/pip',clr+look('diamond',2,{'feet':('leather',None,None,16745472)})+['item replace entity @s hotbar.0 with minecraft:iron_sword['+ench(sharpness=2)+']','item replace entity @s hotbar.1 with minecraft:cooked_beef 16',DUCK])
w('gear/garrick',clr+look('netherite',4,{q:('netherite','gold','sentry') for q,_ in PIECE},3,False)+['item replace entity @s hotbar.0 with minecraft:netherite_sword',KINGS])
w('gear/guard',clr+hidden('diamond',2)+['item replace entity @s hotbar.0 with minecraft:iron_sword[item_model="minecraft:diamond_sword"]','item replace entity @s hotbar.1 with minecraft:iron_axe',KINGS])
w('gear/guard_soft',clr+hidden('iron',1)+['item replace entity @s hotbar.0 with minecraft:iron_sword',KINGS])
w('gear/guard_myth',clr+hidden('iron',2)+[f'item replace entity @s hotbar.0 with {SOFT}','item replace entity @s hotbar.1 with minecraft:wind_charge 64'])
w('gear/sable',clr+hidden('netherite',4)+['item replace entity @s hotbar.0 with minecraft:netherite_sword['+ench(sharpness=4)+']',shield('black',('rhombus','orange'),('border','orange'))])
w('gear/guard_show',clr+hidden('diamond',3)+['item replace entity @s hotbar.0 with minecraft:netherite_spear',KINGS])
# rebels: townsfolk with whatever they own. Every one has the stats of the tested kit (diamond, protection 4, iron sword, sharpness 4)
RB=dict(bricklayerr=('leather',None,None,5592405,'iron_shovel'),MossyJoee=('chainmail','emerald','coast','iron_axe'),Fenwickk=('copper','redstone','dune','diamond_pickaxe'),oatmealboyy=('iron','gold','sentry','golden_sword'),Juniperrrr=('chainmail','lapis','vex','diamond_sword'),tallulahh=('leather',None,None,10040115,'iron_sword'),GrubTheGrub=('copper','amethyst','tide','iron_hoe'),LilMinnoww=('diamond','amethyst','eye','copper_sword'),Harrowgatee=('iron','netherite','wild','stone_axe'),ZevOnCaffeine=('leather',None,None,11546150,'golden_axe'),Quillonn=('chainmail','diamond','snout','iron_axe'),cobblestonn=('leather',None,None,15435844,'wooden_shovel'))
for n,a in RB.items():
    A,M=a[:-1],a[-1]
    w('gear/rebel_'+n.lower(),clr+look('diamond',4,{'chest':A,'feet':A})+[f'item replace entity @s hotbar.0 with minecraft:iron_sword[{ench(sharpness=4)},item_model="minecraft:{M}"]',DUCK])
w('gear/rebel',clr+look('diamond',4,{'chest':('iron',),'feet':('iron',)})+['item replace entity @s hotbar.0 with minecraft:iron_sword['+ench(sharpness=4)+']',DUCK])
HOLD=dict(turnipfarmer9='beetroot',Marigoldd='poppy',OldTamm='iron_axe',bertthebaker='bread',Saffyy='egg',pickleboat='red_mushroom',Hobnobb='iron_ingot',Wrennly='sweet_berries',DustyMcg='iron_pickaxe',Elowenn='oak_sapling',fishmongerfred='cod',Tilliee='spyglass',Oddly='writable_book')
for n,q in HOLD.items(): w('gear/town_'+n.lower(),clr+[f'item replace entity @s hotbar.0 with minecraft:{q}'])
w('gear/town',clr)
food=['item replace entity @s hotbar.7 with minecraft:golden_apple 12','item replace entity @s hotbar.8 with minecraft:cooked_beef 32']
w('you/start',['clear @s','effect clear @s']+look('iron',2,{q:('iron','emerald','coast') for q in('chest','legs','feet')},3,False)+['item replace entity @s hotbar.0 with minecraft:iron_sword','item replace entity @s hotbar.1 with minecraft:iron_axe','item replace entity @s hotbar.2 with minecraft:iron_pickaxe','item replace entity @s hotbar.3 with minecraft:torch 64','item replace entity @s hotbar.4 with minecraft:cobblestone 64',FOX]+food+['function myth:you/heal'])
w('you/chamber',['function myth:you/start']+look('diamond',3,{q:('diamond','emerald','vex') for q in('chest','legs','feet')},3,False)+['item replace entity @s hotbar.0 with minecraft:diamond_sword['+ench(sharpness=4)+']','item replace entity @s hotbar.6 with minecraft:water_bucket','item replace entity @s hotbar.4 with minecraft:ominous_bottle[ominous_bottle_amplifier=2]','item replace entity @s hotbar.5 with minecraft:bow['+ench(power=3)+']','item replace entity @s inventory.0 with minecraft:arrow 64','item replace entity @s inventory.1 with minecraft:totem_of_undying'])
w('you/war',['clear @s','effect clear @s']+look('netherite',4,{q:('netherite','emerald','silence') for q in('chest','legs','feet')},3,False)+['item replace entity @s hotbar.0 with minecraft:netherite_sword['+ench(sharpness=5,sweeping_edge=3)+']','item replace entity @s hotbar.1 with minecraft:netherite_axe['+ench(sharpness=5)+']','item replace entity @s hotbar.2 with minecraft:ender_pearl 16','item replace entity @s hotbar.3 with minecraft:wind_charge 64','item replace entity @s hotbar.4 with minecraft:oak_planks 64',FOX,'item replace entity @s inventory.0 with minecraft:totem_of_undying','item replace entity @s inventory.1 with minecraft:totem_of_undying','item replace entity @s inventory.2 with minecraft:totem_of_undying']+['item replace entity @s hotbar.5 with minecraft:water_bucket','item replace entity @s hotbar.6 with minecraft:cobweb 16','item replace entity @s hotbar.7 with minecraft:golden_apple 16','item replace entity @s hotbar.8 with minecraft:golden_carrot 32']+['function myth:you/heal'])
w('you/myth',['function myth:you/war',f'item replace entity @s hotbar.0 with {MYTH}'])
w('you/heal',['effect give @s minecraft:instant_health 1 10 true','effect give @s minecraft:saturation 3 10 true'])
# ---------------- helpers
ME='@a[tag=ashen,limit=1]'
def left(n): return f'tellraw @a {{translate:"multiplayer.player.left",with:["{n}"],color:"yellow"}}'
def join(n): return f'tellraw @a {{translate:"multiplayer.player.joined",with:["{n}"],color:"yellow"}}'
SK={'KingVarro':'varro','Nobody':'nobody','notpip':'pip','SableKnight':'sable','Oddly':'oddly','Garrick':'garrick'}
def spawn(n,x,y,z,gear,yaw=None):
    a=[f'vexbot spawn {n} {x} {y} {z}']
    b=[f'execute as {n} run function myth:gear/{gear}',f'tp {n} {x} {y} {z}'+(f' {yaw} 0' if yaw is not None else '')]
    if gear=='town' and n in HOLD: b[0]=f'execute as {n} run function myth:gear/town_{n.lower()}'
    if n in SK: b.append(f'vexbot nick {n} {n} {SK[n]}')
    return a,b
def say(n,t): return 'tellraw @a '+'{text:"<'+n+'> '+t+'"}'
BOOM=lambda n:[f'execute at {n} run playsound minecraft:item.mace.smash_ground_heavy player @a ~ ~ ~ 4 0.8',f'execute at {n} run particle minecraft:gust_emitter_large ~ ~0.2 ~',f'execute at {n} run particle minecraft:dust_pillar{{block_state:"minecraft:deepslate_bricks"}} ~ ~0.1 ~ 1.4 0.1 1.4 0.2 120']
GU=['Halricc','xBrannoc','Osmund77','WulfWasHere','Dorrinn','TheGrimsby','Cadocc','Tibaltt','Kestrel99x','Morwickk','EdricPvPs','Rookseyy']
RE=['bricklayerr','MossyJoee','Fenwickk','oatmealboyy','Juniperrrr','tallulahh','GrubTheGrub','LilMinnoww','Harrowgatee','ZevOnCaffeine','Quillonn','cobblestonn']
TN=['turnipfarmer9','Marigoldd','OldTamm','bertthebaker','Saffyy','pickleboat','Hobnobb','Wrennly','DustyMcg','Elowenn','fishmongerfred','Tilliee']
SK.update({n:'r_'+n.lower() for n in RE}); SK.update({n:'t_'+n.lower() for n in TN})
CROWD='vexbot crowd all skin Adventurer Alchemist Bard Banshee Basil Birch Brewer Carpenter Carrot Clover Copper Corsair Courier Cowboy Crumpet Druid Dryad Farmer Fern Goblin Goose Hammer Harbor Hermit Innkeeper Jester Kettle Koala Lantern Lizard Merchant Miner Monk Moose Muffin Musketeer Noble Nomad Otter Pancake Pecan Pixie Satyr Scholar Snowman Tailor Trader Turtle Weaver Willow Yeti beaver beekeeper lumberjack potato'
scenes={}
def scene(i,name,do,film,tl,you=None,at=None,time=None,weather='clear'):
    scenes[i]=dict(name=name,do=do,film=film); T={}
    for t,c in tl:
        for q in(c if isinstance(c,list) else [c]): T.setdefault(t,[]).append(q)
    st=['function myth:util/clean',f'time set {time}' if time is not None else '',f'weather {weather}',f'scoreboard players set #scene myth {i}','scoreboard players set #t myth 0','scoreboard players set #k myth 0']
    if at: st.append(f'tp {ME} {at}')
    if you: st.append(f'execute as {ME} run function myth:you/{you}')
    w(f's{i}/start',[x for x in st if x]); disp=[]
    for t in sorted(T): w(f's{i}/t{t}',T[t]); disp.append(f'execute if score #t myth matches {t} run function myth:s{i}/t{t}')
    w(f's{i}/tick',disp)
def cast(*c,t=1):
    a=[];b=[]
    for q in c: x,y=spawn(*q); a+=x; b+=y
    return [(t,a),(t+30,b)]
def team(name,names,pos,gear,skin,t=1):
    a=[f'vexbot team create {name}']; b=[]
    for i,n in enumerate(names):
        x,y,z=pos(i); a.append(f'vexbot spawn {n} {x} {y} {z}'); b+= [f'execute as {n} run function myth:gear/{gear if isinstance(gear,str) else gear(i)}',f'vexbot team join {name} {n}',f'tag {n} add {name}']+([f'vexbot nick {n} {n} {SK[n]}'] if n in SK else [])
    if skin: b.append(f'vexbot team {name} skin {skin}')
    return [(t,a),(t+35,b)]
FACE=lambda n,x,y,z:f'execute as {n} at @s run tp @s ~ ~ ~ facing {x} {y} {z}'
# 1 ------------------------------------------------ cold open
scene(1,'Cold open: Garrick',
 'Stand in the south street, 20 blocks inside the gate. Face the gate (south). Wait. When the body drops, sprint up to it.',
 'Film the chat. "KingVarro left the game" scrolls past BEFORE the kill. That is the clue the whole video hangs on.',
 cast(('Garrick',-482,77,115,'garrick',180),('Nobody',-505,89,-20,'nobody',0))+[
 (32,['effect give Nobody minecraft:resistance infinite 255 true']),
 (60,join('Oddly')),(90,say('Garrick','all clear on the south gate')),(130,left('KingVarro')),(150,join('Nobody')),(175,left('Wrennly')),(200,say('Garrick','wait who is that')),
 (200,['execute as Garrick at @s run tp @s -481.5 77 115.3 180 0']),(215,['tp Nobody -481.5 96 114.6 180 60']),
 (241,['execute as Garrick at @s run tp @s -481.5 77 115.3 180 -20']),(242,BOOM('Garrick')+['damage Garrick 1000 minecraft:mace_smash by Nobody']),
 (330,['execute at Nobody run particle minecraft:large_smoke ~ ~1 ~ 0.4 0.8 0.4 0.02 60','vexbot kill Nobody',left('Nobody')]),(400,join('KingVarro')),(440,say('Oddly','WHO JUST DIED')) ],
 'start','-481.5 68 96 0 -12',18000)
# 2 ------------------------------------------------ town + king
cr='vexbot crowd all '
scene(2,'Town life and the accusation',
 'First 40 seconds: walk the market, look in houses, let people pass you. Then walk to the stage and look up at the king.',
 'Slow, pretty shots. The narration explains the one-mace law here, so record more walking than feels natural.',
 cast(('KingVarro',-482,70,46,'varro',0),('SableKnight',-478,70,47,'sable',0),('Oddly',-470,68,70,'town',90))+team('guard',GU[:4],lambda i:(-488+i*4,68,51),'guard_show','crown')+
 [(1,[f'vexbot spawn {n} {-482+int(9*math.cos(i))} 68 {68+int(9*math.sin(i))}' for i,n in enumerate(TN)]),(36,[f'execute as {n} run function myth:gear/town_{n.lower()}' for n in TN]+[f'vexbot nick {n} {n} {SK[n]}' for n in TN]+[f'vexbot wander {n} 26' for n in TN]),
  (40,['vexbot settings crowdnametags off','vexbot crowdspawn 90 -482 68 66']),(50,[cr+'armor none',CROWD,cr+'wander 22']),
  (900,[cr+'look here' if False else cr+'goto -482 68 56']),(940,say('KingVarro','one guard is dead')),(1010,say('KingVarro','there is one mace on this server and it is locked under my throne')),(1090,say('KingVarro','so someone here made a second one')),(1160,say('SableKnight','Ashen was the closest to the body')),(1220,say('KingVarro','three days. bring me that mace or I banish you')),(1290,say('Oddly','lol cooked'))],
 'start','-481.5 68 86 180 -5',2000)
# 3 ------------------------------------------------ trial chamber
scene(3,'The trial chamber: meeting Pip',
 'Go down the spiral stair and fight through the chamber for real. Pip waits on the first bridge. Drink the ominous bottle before the vaults. Try to pull a heavy core.',
 'Play this one properly, 10 to 20 minutes raw. Near-deaths, bad loot and panic are all gold. If the core drops, scream-worthy. If not, even better for the story.',
 cast(('notpip',-566,-3,-64,'pip',-90),t=1)+[(40,'vexbot attack stop notpip'),(700,[]),(1,'gamerule spawn_mobs true')],
 'chamber','-551 71 -53 180 0',6000)
w('say/pip_nobody',[say('notpip','ive been stuck here three days'),'schedule function myth:say/pip_nobody2 60t'])
w('say/pip_nobody2',[say('notpip','nobody has been here')])
# 4 ------------------------------------------------ hut ambush
scene(4,'Night ambush at the hut',
 'Start inside with Pip. When chat says Nobody joined, go outside and fight. Just survive: block, roll away from dives, use the crops and trees. It lasts about 75 seconds.',
 'Look UP a lot. Nobody comes from the sky. The tunnel under the back trapdoor is your panic exit.',
 cast(('notpip',-606,68,37,'pip',0))+[(60,say('notpip','ok real question. who is hunting you')),(120,say('notpip','i told you. NOBODY has been here')),(180,left('KingVarro')),(200,join('Nobody'))]+
 cast(('Nobody',-600,74,24,'nobody_soft',0),t=205)+[(240,['effect give Nobody minecraft:resistance infinite 2 true','vexbot difficulty player Nobody preset medium','vexbot attack @a Nobody']),(300,say('notpip','ABOVE YOU')),(700,say('notpip','hes not even missing hes PLAYING with you')),
 (1700,['vexbot attack stop Nobody','execute at Nobody run particle minecraft:large_smoke ~ ~1 ~ 0.4 0.8 0.4 0.02 80','vexbot kill Nobody',left('Nobody')]),(1760,join('KingVarro')),(1800,say('notpip','...why did he stop'))],
 'war','-606.5 68 35.5 180 0',18000)
# 5 ------------------------------------------------ arena
scene(5,'The trap in the Pit',
 'Fight Nobody with Pip. Kill him for real. Myth drops where he dies: pick it up. Then the king walks in with his guards. Freeze for a second, then RUN out of the east or south gate.',
 'Hold the mace up in the middle of the arena when the king enters. That is the framed shot.',
 cast(('notpip',-438,65,97,'pip',-90))+[(60,say('notpip','he always dives. so we make him dive HERE')),(110,left('KingVarro')),(130,join('Nobody'))]+cast(('Nobody',-420,82,99,'nobody_soft',90),t=135)+
 [(170,['tag Nobody add boss','vexbot difficulty player Nobody preset medium','effect give Nobody minecraft:resistance infinite 1 true','vexbot attack @a Nobody','vexbot attack Nobody notpip','scoreboard players set #k myth 1'])],
 'war','-430 65 97 -90 0',12000)
w('s5/won',['scoreboard players set #k myth 2','scoreboard players set #t myth 5000',f'execute at @e[tag=npos,limit=1] run summon item ~ ~0.6 ~ {{Item:{{id:"minecraft:mace",count:1,components:{{"minecraft:custom_name":{{text:"Myth",color:"dark_red",italic:false}},"minecraft:enchantments":{{"minecraft:density":5,"minecraft:breach":4,"minecraft:wind_burst":3}},"minecraft:unbreakable":{{}},"minecraft:rarity":"epic"}}}},Glowing:1b,PickupDelay:20,Age:-32768}}','execute at @e[tag=npos,limit=1] run particle minecraft:gust_emitter_large ~ ~1 ~'])
more=[(5060,say('notpip','we got him. ASHEN WE GOT HIM'))]+[(5140,join('KingVarro'))]+cast(('KingVarro',-452,65,97,'varro',-90),('SableKnight',-453,65,99,'sable',-90),t=5141)+team('guard',GU[:8],lambda i:(-455-(i//3)*2,65,95+(i%3)*2),'guard_soft','crown',t=5141)+[(5185,['vexbot goto KingVarro -440 65 97 then hold','vexbot goto SableKnight -441 65 100 then hold','vexbot team guard goto -443 65 97 wall']),(5260,say('KingVarro','a second mace. in YOUR hands')),(5330,say('KingVarro','take him')),(5340,[f'vexbot attack @a {n}' for n in GU[:8]]),(5380,say('notpip','GO. I will hold the gate'))]
T={}
for t,c in more:
    for q in(c if isinstance(c,list) else [c]): T.setdefault(t,[]).append(q)
for t in T: w(f's5/t{t}',T[t])
open(f'{F}/s5/tick.mcfunction','a').write('\n'.join([f'execute if score #t myth matches {t} run function myth:s5/t{t}' for t in sorted(T)]+['execute if score #k myth matches 1 at Nobody run tp @e[tag=npos,limit=1] ~ ~ ~','execute if score #k myth matches 1 unless entity Nobody run function myth:s5/won'])+'\n')
# 6 ------------------------------------------------ outlaw
def wave(k,x,z,t):
    ns=GU[(k*4)%12:(k*4)%12+4]
    a=[f'vexbot team create guard']+[f'execute positioned {x+i*2} 0 {z} positioned over motion_blocking_no_leaves run vexbot spawn {n} ~ ~ ~' for i,n in enumerate(ns)]
    b=sum([[f'execute as {n} run function myth:gear/guard_soft',f'vexbot team join guard {n}',f'tag {n} add guard'] for n in ns],[])+['vexbot team guard skin crown']+[f'vexbot attack @a {n}' for n in ns]
    return [(t,a),(t+35,b)]
scene(6,'Outlaw: hunted with Myth',
 'You start on the west shore holding Myth. Three guard patrols come for you, 40 seconds apart. Launch with a wind charge, fall, SMASH. Chain them.',
 'The power fantasy. Go wild. After each fight, hover the mace in your inventory for 3 seconds so we can read the tooltip and the missing durability bar.',
 wave(0,-600,96,40)+wave(1,-606,20,900)+wave(2,-584,60,1800)+[(2500,say('Kestrel99x','he has not repaired it once. how'))],
 'myth','-598 69 72 90 0',9000)
# 7 ------------------------------------------------ anvil
scene(7,'The anvil test',
 'In the hut: put the Density mace in the anvil, then the Breach book. Watch it refuse. Do it twice, slowly. Then hold Myth next to it.',
 'Close-ups of the anvil screen. The red X is the proof.',
 cast(('notpip',-606,68,37,'pip',0))+[(60,say('notpip','put breach on it. go on')),(300,say('notpip','see. the GAME says no')),(420,say('notpip','so how does that thing exist'))],
 'myth','-606.5 68 35.5 0 20',14000)
open(f'{F}/s7/start.mcfunction','a').write('\n'.join([f'item replace entity {ME} hotbar.1 with minecraft:mace[{ench(density=5)}]',f'item replace entity {ME} hotbar.2 with minecraft:enchanted_book[stored_enchantments={{"minecraft:breach":4}}] 3',f'experience set {ME} 60 levels'])+'\n')
# 8 ------------------------------------------------ execution
scene(8,'The execution of Pip',
 'You are at the back of the crowd, facing the stage. Do not move. When it lands, stay still for five full seconds, then turn and leave.',
 'Silence. No jumping, no hotbar flicking. The crowd and the king do the work.',
 cast(('notpip',-482,70,46,'pip',0),('KingVarro',-482,70,43,'varro',0),('SableKnight',-477,70,45,'sable',0))+team('guard',GU[:6],lambda i:(-490+i*3+(3 if i>2 else 0),68,51),'guard_show','crown')+
 [(5,['vexbot settings crowdnametags off','vexbot crowdspawn 140 -482 68 64']),(20,[cr+'armor none',CROWD,cr+'goto -482 68 60']),(50,['vexbot control notpip sneak','vexbot look notpip pitch 20','execute as KingVarro run effect give @s minecraft:resistance infinite 255 true',f'kill @e[tag=crownmace]']),
 (160,say('KingVarro','this one helped the outlaw')),(230,say('KingVarro','one mace. one king. one law')),(310,say('notpip','ashen if youre watching')),(370,say('notpip','check the chat')),
 (450,['vexbot look notpip stop','tp KingVarro -482 82 45.4 0 60']),(466,BOOM('notpip')+['damage notpip 1000 minecraft:mace_smash by KingVarro']),(560,say('SableKnight','...')),(640,[cr+'wander 20'])],
 'war','-481.5 68 78 180 -10',13000)
# 9 ------------------------------------------------ the reveal
scene(9,'The square: calling out the king',
 'Walk through the crowd to the stage. Stop in front of the king. After he hands out the maces, back away fast toward the south gate.',
 'Watch the guards: when he snaps, every one of them is suddenly holding Myth.',
 cast(('KingVarro',-482,70,46,'varro',0),('SableKnight',-478,70,47,'sable',0),('Oddly',-486,68,55,'town',0))+team('guard',GU[:8],lambda i:(-494+i*3+(3 if i>3 else 0),68,51),'guard','crown')+
 [(5,['vexbot settings crowdnametags off','vexbot crowdspawn 160 -482 68 68']),(20,[cr+'armor none',CROWD]),
 (400,say('Oddly','every time Nobody joins. the king leaves')),(480,say('SableKnight','what')),(560,say('Oddly','check the log. EVERY time')),(660,say('KingVarro','careful')),(760,say('SableKnight','that mace cant be crafted. how did you get it')),(860,say('KingVarro','i didnt craft it')),(940,say('KingVarro','i typed it')),
 (1000,[left('KingVarro')]+['execute at KingVarro run particle minecraft:large_smoke ~ ~1 ~ 0.4 0.8 0.4 0.02 120','vexbot kill KingVarro'])]+cast(('Nobody',-482,70,46,'nobody',0),t=1001)+[(1036,['vexbot attack stop Nobody','tp Nobody -481.5 70 46.5 0 10','vexbot look Nobody pitch 10']),(1040,[join('Nobody'),'playsound minecraft:block.bell.use master @a -482 70 46 5 0.5','execute as @a[tag=guard] run item replace entity @s weapon.mainhand with '+MYTH,'execute at @a[tag=guard] run particle minecraft:flash{color:[1.0,0.1,0.1,1.0]} ~ ~1.4 ~',cr+'emote cheer now' if False else cr+'wander 40']),(1090,say('SableKnight','he gave me one too. count them')),(1160,say('SableKnight','everyone out. NOW'))],
 'war','-481.5 68 90 180 0',12500)
# 10 ----------------------------------------------- siege
scene(10,'The siege of Kingsfall',
 'Lead the charge up the stairs from the town, through the gate, across the courtyard, into the throne hall. Rebels run with you.',
 'The big one. Do three takes: one fighting, one just running through the middle, one from the walls. Then press RESET CASTLE.',
 cast(('SableKnight',-482,68,24,'sable',180))+team('rebels',RE,lambda i:(-486+(i%4)*2+1,68,26+(i//4)*2),lambda i:'rebel_'+RE[i].lower(),None)+team('guard',GU,lambda i:(-487+(i%6)*2,89,-16-(i//6)*3),lambda i:'guard_myth' if i%3==0 else 'guard','crown')+
 [(50,['vexbot team rebels targets addteam guard','vexbot team guard targets addteam rebels','vexbot team rebels settings autotarget on','vexbot team guard settings autotarget on','vexbot team rebels settings targetbots on','vexbot team guard settings targetbots on','vexbot team guard settings targetplayers on','vexbot team rebels difficulty preset hard','vexbot team guard difficulty preset medium','vexbot team rebels settings gotomining off','vexbot team guard settings gotomining off','playsound minecraft:item.goat_horn.sound.0 master @a -482 70 30 8 1',say('SableKnight','for Pip')]),
 (90,['vexbot team rebels goto -482 89 -14','vexbot goto SableKnight -482 89 -12']),(420,'playsound minecraft:item.goat_horn.sound.2 master @a -482 95 -20 8 1')],
 'war','-481.5 68 21 180 -20',12800)
# rebels march first, then every one goes for the nearest guard, checked again every 3 seconds
w('s10/hunt',[f'execute if entity {GU[(i+k)%12]} run vexbot attack {GU[(i+k)%12]} {n}' for i,n in enumerate(RE+['SableKnight']) for k in (9,6,3,0)]+['schedule function myth:s10/again 60t'])
w('s10/again',['execute if score #scene myth matches 10 if entity @a[tag=guard] run function myth:s10/hunt'])
w('s10/t300',['function myth:s10/hunt','effect give @a[tag=rebels] minecraft:resistance infinite 0 true','effect give @a[tag=rebels] minecraft:strength infinite 0 true','effect give SableKnight minecraft:resistance infinite 2 true'])
open(f'{F}/s10/tick.mcfunction','a').write('execute if score #t myth matches 300 run function myth:s10/t300\n')
# 11 ----------------------------------------------- the fall
scene(11,'The Fall: final duel',
 'You start on the tower deck. Fight Nobody along the broken bridge. When he is low he goes for one last dive, misses you, and drops. Run to the edge and look DOWN.',
 'Fight near the open end of the bridge. Take your time: he will not finish you quickly.',
 cast(('Nobody',-630,156,66,'nobody_soft',90))+[(60,join('Nobody')),(70,say('Nobody','you cant kill a king')),(130,['tag Nobody add boss','vexbot settings waterbucketclutch off','clear Nobody minecraft:wind_charge','vexbot difficulty player Nobody preset easy','effect give Nobody minecraft:resistance infinite 1 true','vexbot attack @a Nobody','scoreboard players set #k myth 1'])],
 'war','-648 156 66 -90 0',12900)
w('s11/dive',['scoreboard players set #k myth 2','scoreboard players set #t myth 5000','vexbot attack stop Nobody','effect clear Nobody','clear Nobody',f'item replace entity Nobody weapon.mainhand with {MYTH}','effect give Nobody minecraft:instant_health 1 0 true',f'damage Nobody 1 minecraft:player_attack by {ME}','execute at Nobody run playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 3 0.7','execute at Nobody run particle minecraft:gust_emitter_large ~ ~ ~','tp Nobody -617.5 170 66.5 90 70'])
open(f'{F}/s11/tick.mcfunction','a').write('''execute if score #k myth matches 1 run scoreboard players set #hp myth 99
execute if score #k myth matches 1 store result score #hp myth run data get entity Nobody Health
execute if score #k myth matches 1 if score #t myth matches 400.. if score #hp myth matches ..8 run function myth:s11/dive
execute if score #k myth matches 1 if score #t myth matches ..399 if score #hp myth matches ..8 run effect give Nobody minecraft:instant_health 1 1 true
execute if score #k myth matches 1 if score #t myth matches ..1100 as Nobody at @s if entity @s[y=60,dy=92] run tp @s -640 157 66 -90 0
execute if score #k myth matches 1 if score #t myth matches 1101.. as Nobody at @s if entity @s[y=60,dy=92] run function myth:s11/dive
execute if score #k myth matches 2 if score #t myth matches 5010.. unless entity Nobody run function myth:s11/over
execute if score #k myth matches 3 if score #t myth matches 6100 run function myth:s11/t6100
''')
w('s11/over',['scoreboard players set #k myth 3','scoreboard players set #t myth 6000','kill @e[type=item,x=-660,y=55,z=30,dx=80,dy=120,dz=80]','playsound minecraft:item.mace.smash_ground_heavy master @a -618 69 66 9 0.6','summon item -617.5 71 66.5 {Item:{id:"minecraft:mace",count:1,components:{"minecraft:custom_name":{text:"Myth",color:"dark_red",italic:false},"minecraft:enchantments":{"minecraft:density":5,"minecraft:breach":4,"minecraft:wind_burst":3},"minecraft:unbreakable":{},"minecraft:rarity":"epic"}},Glowing:1b,Age:-32768}'])
w('s11/t6100',[say('SableKnight','who killed him') if False else 'tellraw @a {text:"<SableKnight> who killed the king??"}','schedule function myth:s11/nd 60t']); w('s11/nd',['tellraw @a {text:"<AshenTheFox> nobody"}'])
# 12 ----------------------------------------------- ending
scene(12,'Ending: the lava',
 'Sunrise at the bottom. Myth is in your hand. Walk to the lava, wait, press Q. Watch it burn. Then stand still and look at the sky.',
 'One slow take. The last chat line lands 5 seconds after the mace burns.',
 [(1,'scoreboard players set #k myth 1')],'myth','-624 70 64 -90 0',23000)
open(f'{F}/s12/tick.mcfunction','a').write(f'''execute if score #k myth matches 1 positioned -616 69 72 if entity @e[type=item,distance=..9] run scoreboard players set #k myth 2
execute if score #k myth matches 2 unless entity @e[type=item,x=-630,y=60,z=60,dx=24,dy=16,dz=24] run function myth:s12/burnt
execute if score #k myth matches 3 if score #t myth matches 5100 run {join('Nobody')}
''')
w('s12/burnt',['scoreboard players set #k myth 3','scoreboard players set #t myth 5000'])
# ---------------- utilities
w('util/clean',['vexbot mocap stop all','vexbot kill @b','vexbot crowd clear','vexbot team deleteall confirm','kill @e[type=item]','kill @e[tag=npos]','summon marker -428 66 97 {Tags:["npos"]}','scoreboard players set #scene myth 0','gamerule spawn_mobs false','execute unless entity @e[tag=crownmace] run function myth:build/vault'])
w('build/vault',['kill @e[tag=crownmace]','summon item_display -481.5 80.1 -47.5 {Tags:["crownmace"],item:{id:"minecraft:mace",components:{"minecraft:enchantment_glint_override":true}},item_display:"fixed",brightness:{sky:15,block:15},billboard:"fixed",transformation:{translation:[0f,0f,0f],scale:[2.2f,2.2f,2.2f],left_rotation:[0f,0f,0.3827f,0.9239f],right_rotation:[0f,0f,0f,1f]}}'])
SET='''silent on|stats off|tags off|voicelines off|botleaveondeath on|botdontleave off|autotarget off|targetplayers on|targetbots off|targetmobs off|revengemode on|waterbucketclutch off|pickuploot off|gotomining off|buildup off|usecobwebs off|carting off|botadvancements off|botspawnmobs off|crowdnametags off|wander off'''.split('|')
w('setup',['tag @a remove ashen','tag @s add ashen','tag @s remove npc','scoreboard objectives add myth dummy','scoreboard objectives add director trigger','scoreboard players enable @a director']+[f'vexbot settings {s}' for s in SET]+['vexbot difficulty preset medium','gamerule send_command_feedback false','gamerule spawn_mobs false','gamerule spawn_phantoms false','gamerule spawn_patrols false','gamerule spawn_wandering_traders false','gamerule advance_time false','gamerule advance_weather false','gamerule random_tick_speed 0','gamerule mob_griefing false','gamerule keep_inventory true','gamerule immediate_respawn true','gamerule locator_bar false','gamerule show_advancement_messages false','gamerule fire_spread_radius_around_player 0','setworldspawn -482 68 90','spawnpoint @s -482 68 90','difficulty normal','gamemode survival @s','function myth:util/clean','execute as @s run function myth:you/start','tp @s -481.5 68 90 180 -8','time set 1000','scoreboard players set #setup myth 1','title @s times 10 80 20','title @s subtitle {text:"Press G for the director menu",color:"gray"}','title @s title {text:"KINGSFALL",color:"dark_red",bold:true}'])
w('load',['scoreboard objectives add myth dummy','scoreboard objectives add director trigger','scoreboard players set #scene myth 0'])
tick=['scoreboard players enable @a director','execute as @a[scores={director=1..}] run function myth:pick','execute as @e[tag=crownmace] at @s run tp @s ~ ~ ~ ~2 ~','execute if score #scene myth matches 1.. run scoreboard players add #t myth 1']+[f'execute if score #scene myth matches {i} run function myth:s{i}/tick' for i in scenes]
tick.insert(0,'execute unless score #setup myth matches 1 as @a[limit=1,sort=arbitrary] at @s run function myth:setup')
w('tick',tick); jw('minecraft/tags/function/tick.json',{"values":["myth:tick"]}); jw('minecraft/tags/function/load.json',{"values":["myth:load"]})
U=[(101,'CUT: clear the set','function myth:util/clean'),(102,'Heal me','function myth:you/heal'),(103,'War gear','function myth:you/war'),(104,'Give me Myth','function myth:you/myth'),
(105,'RESET CASTLE','function myth:build/castle'),(106,'RESET TOWN','function myth:build/town'),(107,'RESET ARENA','function myth:build/arena'),(108,'RESET TOWER','function myth:build/fall'),
(109,'Day','time set 6000'),(110,'Sunset','time set 12800'),(111,'Night','time set 18000'),(112,'Storm','weather thunder'),(113,'Clear sky','weather clear'),
(114,'Go: vault','tp @s -487.5 78 -47.5 -90 -10'),(115,'Go: throne','tp @s -481.5 89 -36 180 0'),(116,'Go: town','tp @s -481.5 68 90 180 -8'),(117,'Go: tower top','tp @s -648 156 66 -90 0'),(118,'Pip says his line','function myth:say/pip_nobody'),(119,'Spectator','gamemode spectator @s'),(120,'Survival','gamemode survival @s')]
w('pick',['scoreboard players operation #p myth = @s director','scoreboard players set @s director 0','scoreboard players enable @s director']+[f'execute if score #p myth matches {i} run function myth:s{i}/start' for i in scenes]+[f'execute if score #p myth matches {i} run {c}' for i,_,c in U])
btn=lambda l,c,wd=150,tt=None:{"label":l,"width":wd,**({"tooltip":tt} if tt else {}),"action":{"type":"minecraft:run_command","command":c}}
sh=lambda l,d,wd=150:{"label":l,"width":wd,"action":{"type":"minecraft:show_dialog","dialog":d}}
jw('myth/dialog/director.json',{"type":"minecraft:multi_action","title":"MYTH: director","pause":False,"body":[{"type":"minecraft:plain_message","contents":"Pick a scene. Start recording first, then press ACTION.","width":300}],"columns":2,"after_action":"close","actions":[sh(f'{i}. {s["name"]}',f'myth:s{i}',200) for i,s in scenes.items()]+[sh('Tools: reset sets, time, gear','myth:tools',200),btn('CUT: clear the set','trigger director set 101',200)]})
jw('myth/dialog/tools.json',{"type":"minecraft:multi_action","title":"MYTH: tools","pause":False,"columns":3,"after_action":"close","actions":[btn(l,f'trigger director set {i}',130) for i,l,_ in U]+[sh('Back','myth:director',130)]})
for i,s in scenes.items():
    jw(f'myth/dialog/s{i}.json',{"type":"minecraft:multi_action","title":f'{i}. {s["name"]}',"pause":False,"columns":2,"after_action":"close","body":[{"type":"minecraft:plain_message","contents":[{"text":"DO: ","bold":True,"color":"gold"},{"text":s['do']}],"width":380},{"type":"minecraft:plain_message","contents":[{"text":"FILM: ","bold":True,"color":"aqua"},{"text":s['film']}],"width":380}],"actions":[btn('ACTION',f'trigger director set {i}'),sh('Back','myth:director')]})
jw('minecraft/tags/dialog/quick_actions.json',{"values":["myth:director"]}); jw('minecraft/tags/dialog/pause_screen_additions.json',{"values":["myth:director"]})
print(len(scenes),'scenes')
