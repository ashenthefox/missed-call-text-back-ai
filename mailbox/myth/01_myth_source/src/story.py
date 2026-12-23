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

# ================================================================ v3: one story you walk through. Nothing here clears, replaces or teleports the player.
ME='@a[tag=ashen,limit=1]'
def E(**k): return 'enchantments={'+','.join(f'"minecraft:{a}":{b}' for a,b in k.items())+'}'
def TR(m,p): return f'trim={{material:"minecraft:{m}",pattern:"minecraft:{p}"}}'
NAME=lambda t,c=None:'custom_name={text:"'+t+'",italic:false'+(f',color:"{c}"' if c else '')+'}'
MN='{text:"",italic:false,extra:[{text:"M",color:"#8A2BFA"},{text:"y",color:"#7F3CF5"},{text:"t",color:"#724DC2"},{text:"h",color:"#594F5D"}]}'
MNJ={"text":"","italic":False,"extra":[{"text":a,"color":c} for a,c in zip("Myth",("#8A2BFA","#7F3CF5","#724DC2","#594F5D"))]}
PLAIN=f'minecraft:mace[custom_name={MN},enchantment_glint_override=true]'     # what enemies swing: looks the same, no Density, so one hit is survivable
CROWN=f'minecraft:mace[{NAME("The Crown","gold")},{E(density=5)}]'
def pot(k,p): return f'minecraft:{k}[potion_contents={{potion:"minecraft:{p}"}}]'
HEAL=pot('splash_potion','strong_healing')
GU=['Halricc','xBrannoc','Osmund77','WulfWasHere','Dorrinn','TheGrimsby','Cadocc','Tibaltt','Kestrel99x','Morwickk','EdricPvPs','Rookseyy']
G2=['Oswinn','Beorhtt','TallGarth','WickedWill','Harkness_','Dunstann','Emerricc','Percivull']   # the throne guard, second half of the siege
AG=['Hollisgray','BramTheThird','Marrowbyy','Ulricc','Fennimor3','GlennOfTheGate']   # one life each: whoever dies in the arena or on a patrol is never seen again
PG=['Aldwynn','RustyPike','Corvinus_','Thaddeuss','MileHighMax','Brandtt','LeofricIsHere','Sir_Nugget','Vexley']
RE=['bricklayerr','MossyJoee','Fenwickk','oatmealboyy','Juniperrrr','tallulahh','GrubTheGrub','LilMinnoww','Harrowgatee','ZevOnCaffeine','Quillonn','cobblestonn']
TN=['turnipfarmer9','Marigoldd','OldTamm','bertthebaker','Saffyy','pickleboat','Hobnobb','Wrennly','DustyMcg','Elowenn','fishmongerfred','Tilliee']
SK={'KingVarro':'varro','Nobody':'nobody','notpip':'pip','SableKnight':'sable','Oddly':'oddly','Garrick':'garrick'}
SK.update({n:'r_'+n.lower() for n in RE}); SK.update({n:'t_'+n.lower() for n in TN}); SK.update({n:'guard' for n in GU+AG+PG+G2})
CROWD='vexbot crowd all skin Adventurer Alchemist Bard Banshee Basil Birch Brewer Carpenter Carrot Clover Copper Corsair Courier Cowboy Crumpet Druid Dryad Farmer Fern Goblin Goose Hammer Harbor Hermit Innkeeper Jester Kettle Koala Lantern Lizard Merchant Miner Monk Moose Muffin Musketeer Noble Nomad Otter Pancake Pecan Pixie Satyr Scholar Snowman Tailor Trader Turtle Weaver Willow Yeti beaver beekeeper lumberjack potato'
DUCK='minecraft:shield[base_color="yellow",banner_patterns=[{pattern:"minecraft:rhombus",color:"orange"},{pattern:"minecraft:stripe_bottom",color:"light_blue"}]]'   # Pip's shield. Only friends ever carry one
TOT='totem_of_undying'
# ---------------- bot gear: normal armour with trims, or none. Nothing on an armour slot is unbreakable or invisible; bare-skin fighters are tough through attributes
def att(ar,to=0,hp=20,kb=None): return [f'attribute @s minecraft:armor base set {ar}',f'attribute @s minecraft:armor_toughness base set {to}',f'attribute @s minecraft:max_health base set {hp}','effect give @s minecraft:instant_health 1 20 true']+([f'attribute @s minecraft:knockback_resistance base set {kb}'] if kb else [])
def put(sl,it): return f'item replace entity @s {sl} with '+(it if it.startswith('minecraft:') else 'minecraft:'+it)
W=lambda p,*l:w(p,[x for q in l for x in (q if isinstance(q,list) else [q])])
base=['clear @s','effect clear @s','tag @s add npc']; HL=lambda n:[put(f'inventory.{i}',HEAL) for i in range(n)]
AR={'head':'helmet','chest':'chestplate','legs':'leggings','feet':'boots'}
def arm(mat,tr,prot=3,parts=('head','chest','legs','feet')): return [put(f'armor.{s}',f'{mat}_{AR[s]}[{E(protection=prot,unbreaking=3,**({"feather_falling":4} if s=="feet" else {}))},{TR(*tr)}]') for s in parts]
KG=('gold','silence')   # the king's colours: everything a guard wears, and everything you earn from them, matches
W('gear/garrick',base,arm('netherite',KG,4),put('hotbar.0',f'netherite_sword[{E(sharpness=5)}]'))
W('gear/varro',base,att(20,8,40),put('hotbar.0',CROWN)); W('gear/oddly',base,att(8),put('hotbar.0','writable_book'))
W('gear/sable',base,att(18,8,40,.4),put('hotbar.0',f'netherite_sword[{E(sharpness=3)}]'),HL(4),put('weapon.offhand',TOT))
W('gear/pip',base,att(16,4,30,.3),put('hotbar.0',f'iron_sword[{E(sharpness=2)}]'),put('hotbar.1','bread 8'),HL(3),put('weapon.offhand',DUCK))
W('gear/nobody',base,att(20,12,40,.3),put('hotbar.0',PLAIN),put('hotbar.1','wind_charge 64'))
SOFT=PLAIN[:-1]+',attribute_modifiers=[{type:"minecraft:attack_damage",amount:2,operation:"add_value",id:"myth:s",slot:"mainhand"},{type:"minecraft:attack_speed",amount:-3.4,operation:"add_value",id:"myth:v",slot:"mainhand"}]]'
BOSSM=SOFT.replace('mace[','mace[enchantments={"myth:soft":2,"myth:leap":1},',1); SOFT=SOFT.replace('mace[','mace[enchantments={"myth:soft":1},',1)
# Nobody's jump. Fires on the one tick his hidden score is 1
jw('myth/enchantment/leap.json',{"description":{"text":""},"supported_items":"#minecraft:enchantable/mace","weight":1,"max_level":1,"min_cost":{"base":1,"per_level_above_first":0},"max_cost":{"base":2,"per_level_above_first":0},"anvil_cost":1,"slots":["mainhand"],"effects":{"minecraft:tick":[{"effect":{"type":"minecraft:apply_impulse","coordinate_scale":[0.0,1.0,0.0],"direction":[0.0,1.0,0.0],"magnitude":1.4},"requirements":{"condition":"minecraft:entity_scores","entity":"this","scores":{"leap":{"min":1}}}}]}})
jw('myth/predicate/ground.json',{"condition":"minecraft:entity_properties","entity":"this","predicate":{"flags":{"is_on_ground":True}}})
# enemy maces: each block fallen adds less than a real mace, so a dive hurts a lot but never deletes you. Level 1 early, level 2 late
jw('myth/enchantment/soft.json',{"description":{"text":""},"supported_items":"#minecraft:enchantable/mace","weight":1,"max_level":2,"min_cost":{"base":1,"per_level_above_first":0},"max_cost":{"base":2,"per_level_above_first":0},"anvil_cost":1,"slots":["mainhand"],"effects":{"minecraft:smash_damage_per_fallen_block":[{"effect":{"type":"minecraft:add","value":{"type":"minecraft:linear","base":-1.4,"per_level_above_first":-0.6}}}]}})
W('gear/nobody_fight',base,att(20,10,100,.5),'attribute @s minecraft:fall_damage_multiplier base set 0',put('hotbar.0',BOSSM),put('hotbar.2','golden_apple 2'),HL(2))
W('gear/guard_show',base,att(12),put('hotbar.0','netherite_spear')); GB=lambda ar=14,to=4,ad=-1,sp=3.1:base+att(ar,to)+[f'attribute @s minecraft:attack_damage base set {ad}',f'attribute @s minecraft:attack_speed base set {sp}',put('hotbar.2','golden_apple 1')]+HL(1)
W('gear/guard',GB(),put('hotbar.0','iron_sword')); W('gear/guard_elite',GB(4,0),arm('diamond',KG,2,('chest','legs')),put('hotbar.0','iron_sword'),put('weapon.offhand',TOT))
W('gear/guard_myth',GB(12,4),put('hotbar.0',SOFT),put('hotbar.1','wind_charge 64'))
W('gear/patrol_a',GB(6,0),arm('diamond',KG,2,('legs',)),put('hotbar.0','iron_sword'),put('weapon.offhand',TOT)); W('gear/patrol_b',GB(11,2),put('hotbar.0','iron_sword')); W('gear/patrol_c',GB(8,0),arm('diamond',KG,2,('feet',)),put('hotbar.0','iron_axe'),put('weapon.offhand',TOT))
CG=lambda ar,to,ad=-.7,sp=3.4:GB(ar,to,ad,sp)+['attribute @s minecraft:max_health base set 32','effect give @s minecraft:instant_health 1 20 true']
W('gear/castle',CG(16,6),put('hotbar.0','iron_sword')); W('gear/castle_elite',CG(4,2),arm('diamond',KG,3,('chest','legs')),put('hotbar.0','iron_sword'),put('weapon.offhand',TOT)); W('gear/castle_myth',CG(16,6),put('hotbar.0',SOFT),put('hotbar.1','wind_charge 64'))
RB=dict(bricklayerr=('leather',5592405,'iron_shovel','iron','rib'),MossyJoee=('chainmail',None,'iron_axe','emerald','coast'),Fenwickk=('copper',None,'diamond_pickaxe','redstone','dune'),oatmealboyy=('iron',None,'golden_sword','gold','spire'),Juniperrrr=('chainmail',None,'diamond_sword','lapis','vex'),tallulahh=('leather',10040115,'iron_sword','quartz','eye'),GrubTheGrub=('copper',None,'iron_hoe','amethyst','tide'),LilMinnoww=('diamond',None,'copper_sword','amethyst','spire'),Harrowgatee=('iron',None,'stone_axe','redstone','wild'),ZevOnCaffeine=('leather',11546150,'golden_axe','gold','bolt'),Quillonn=('chainmail',None,'iron_axe','diamond','snout'),cobblestonn=('leather',15435844,'wooden_shovel','netherite','ward'))
HOLD=dict(bricklayerr='brick',MossyJoee='bow',Fenwickk='iron_pickaxe',oatmealboyy='bread',Juniperrrr='book',tallulahh='spyglass',GrubTheGrub='cod',LilMinnoww='fishing_rod',Harrowgatee='bone',ZevOnCaffeine='bucket',Quillonn='iron_axe',cobblestonn='pumpkin_pie',turnipfarmer9='beetroot',Marigoldd='poppy',OldTamm='iron_axe',bertthebaker='bread',Saffyy='egg',pickleboat='red_mushroom',Hobnobb='iron_ingot',Wrennly='sweet_berries',DustyMcg='iron_pickaxe',Elowenn='oak_sapling',fishmongerfred='cod',Tilliee='spyglass')
for n,q in HOLD.items(): W('gear/town_'+n.lower(),base,att(6),put('hotbar.0',q))
for n,(a,dye,m,tm,tp) in RB.items():
    W('gear/rebel_'+n.lower(),base,att(9,4),[put('armor.'+s,f'{a}_{AR[s]}[{TR(tm,tp)}'+(f',dyed_color={dye}' if dye else '')+']') for s in('chest','legs','feet')],put('hotbar.0',f'iron_sword[{E(sharpness=4)},item_model="minecraft:{m}"]'),put('hotbar.2','golden_apple 2'),HL(2),put('weapon.offhand',DUCK),'playsound minecraft:item.armor.equip_iron player @a ~ ~ ~ 1 1')
# ---------------- loot. Bots are players, so what they drop comes from the player loot table, picked by a hidden score
def I(n,c=None,cnt=1,ch=None): return {"type":"minecraft:item","name":"minecraft:"+n,"functions":([{"function":"minecraft:set_components","components":c}] if c else [])+([{"function":"minecraft:set_count","count":cnt}] if cnt!=1 else []),**({"conditions":[{"condition":"minecraft:random_chance","chance":ch}]} if ch else {})}
ec=lambda **k:{"minecraft:enchantments":{f"minecraft:{a}":b for a,b in k.items()}}; tr=lambda m,p:{"minecraft:trim":{"material":"minecraft:"+m,"pattern":"minecraft:"+p}}
hp=lambda n=1,ch=None:I('splash_potion',{"minecraft:max_stack_size":16,"minecraft:potion_contents":{"potion":"minecraft:strong_healing"}},n,ch); po=lambda p,ch=None,n=1:I('potion',{"minecraft:max_stack_size":16,"minecraft:potion_contents":{"potion":"minecraft:"+p}},n,ch)
G=tr('gold','silence'); dmg=lambda d:{"minecraft:damage":d}
D_CHEST=I('diamond_chestplate',{**ec(protection=3,unbreaking=3),**G,**dmg(140)}); D_LEGS=I('diamond_leggings',{**ec(protection=3,unbreaking=3),**G,**dmg(170)}); D_BOOTS=I('diamond_boots',{**ec(protection=3,unbreaking=3,feather_falling=4,depth_strider=3),**G,**dmg(90)})
D_SWORD=I('diamond_sword',{**ec(sharpness=4,unbreaking=3,sweeping_edge=2,looting=2),**dmg(300)})
N_CHEST=I('netherite_chestplate',{**ec(protection=4,unbreaking=3,mending=1),**G,"minecraft:lore":[{"text":"Garrick's","italic":True,"color":"gray"}]})
MYTHI=I('mace',{"minecraft:custom_name":MNJ,**ec(vanishing_curse=1,wind_burst=2,sharpness=10,density=5,breach=5,fire_aspect=5,looting=5,unbreaking=10,mending=10)})   # exactly the user's own Myth
CROWNI=I('mace',{"minecraft:custom_name":{"text":"The Crown","italic":False,"color":"gold"},**ec(density=5)})
ELYTRA=I('elytra',ec(unbreaking=3,mending=1)); ROCK=I('firework_rocket',{"minecraft:fireworks":{"flight_duration":1}},64)
DUCKI=I('shield',{"minecraft:base_color":"yellow","minecraft:banner_patterns":[{"pattern":"minecraft:rhombus","color":"orange"},{"pattern":"minecraft:stripe_bottom","color":"light_blue"}],"minecraft:custom_name":{"text":"Pip's shield","italic":False,"color":"yellow"}})
BK=lambda **k:I('enchanted_book',{"minecraft:stored_enchantments":{f"minecraft:{a}":b for a,b in k.items()}})
pool=lambda e,**k:{"rolls":1,"entries":[e],**k}
def gift(n,*e): jw(f'myth/loot_table/{n}.json',{"type":"minecraft:generic","pools":[pool(x) for x in e]})
LT={1:[D_LEGS,I('cooked_beef',None,6)],2:[I('golden_apple',None,3),hp(2)],3:[po('strong_strength'),I('arrow',None,12),I('golden_apple',None,1)],
4:[D_BOOTS,I('experience_bottle',None,10)],5:[hp(3),I('golden_apple',None,2)],6:[I('ender_pearl',None,6),po('strong_swiftness')],
7:[I('totem_of_undying'),I('golden_apple',None,3)],8:[hp(3),po('strong_strength'),I('wind_charge',None,16)],9:[I('ender_pearl',None,4),I('experience_bottle',None,16)],
20:[I('golden_apple',None,1,.6),hp(1,.6),I('experience_bottle',None,4,.5),I('ender_pearl',None,2,.2)],21:[I('wind_charge',None,8),hp(1,.7),I('golden_apple',None,2,.7)],22:[I('totem_of_undying',None,1,.5),I('golden_apple',None,2),hp(1)],
30:[I('bread',None,2,.5),I('golden_apple',None,1,.4)],40:[DUCKI,I('bread',None,3)],50:[I('wind_charge',None,40),I('ender_pearl',None,8),I('totem_of_undying'),I('golden_apple',None,4),hp(4),po('strong_strength'),po('strong_swiftness')]}
jw('minecraft/loot_table/entities/player.json',{"type":"minecraft:entity","pools":[pool(e,conditions=[{"condition":"minecraft:entity_scores","entity":"this","scores":{"lt":k}}]) for k,v in LT.items() for e in v]})
gift('myth',MYTHI); gift('crown',CROWNI); gift('oddly',hp(2),po('strong_strength'),po('strong_swiftness'),I('golden_apple',None,4),I('ominous_bottle',{"minecraft:ominous_bottle_amplifier":2}))
gift('pip',D_CHEST,D_SWORD); gift('sable',N_CHEST); gift('oddly2',hp(4),po('strong_strength',None,2),po('strong_swiftness',None,2),I('golden_apple',None,8),I('ender_pearl',None,8),I('totem_of_undying',None,2),I('wind_charge',None,32))
gift('wings',ELYTRA,ROCK); gift('hut',I('totem_of_undying'),po('strong_strength',None,2),po('strong_swiftness'),po('long_fire_resistance'),hp(5),I('golden_apple',None,6),I('arrow',None,48),I('ender_pearl',None,4),I('cooked_beef',None,24),I('lapis_lazuli',None,24),I('experience_bottle',None,32),BK(protection=4),BK(feather_falling=4),BK(power=4),I('iron_ingot',None,16),I('diamond',None,6))
gift('books',BK(density=5),BK(breach=4),BK(breach=4),I('experience_bottle',None,40))
# ---------------- helpers
ESC=lambda t:t.replace('\\','\\\\').replace('"','\\"')
join=lambda n:f'tellraw @a {{translate:"multiplayer.player.joined",with:["{n}"],color:"yellow"}}'
left=lambda n:f'tellraw @a {{translate:"multiplayer.player.left",with:["{n}"],color:"yellow"}}'
# ---------------- spoken lines. Nobody types: every line is a sound that comes from the person saying it. Timing follows the length of the recording
import hashlib
VO={}; DUR=json.load(open('/home/claude/myth/vo/dur.json')) if os.path.exists('/home/claude/myth/vo/dur.json') else {}
SHOW={'A':'Ashen','KingVarro':'King Varro','SableKnight':'Sable','notpip':'Pip'}
FAR={'Oddly!':'-478 70 82','Nobody!':'-560 104 22','oatmealboyy!':'-476 69 80','bertthebaker!':'-488 69 78'}     # shouted from somewhere you cannot see
def vid(n,t): return re.sub('[^a-z]','',n.lower())[:9]+'_'+hashlib.md5((n+t).encode()).hexdigest()[:6]
def dur(n,t): return DUR.get(vid(n,t),round((.45+len(t.split())*.33)*20))      # ticks
def say(n,t):
    i=vid(n,t); who=n.rstrip('!'); VO[i]=(n,t)
    snd=f'playsound myth:v.{i} voice @a'
    c=[f'execute unless score #mute once matches 1 at {ME} run {snd} ~ ~1 ~ 1 1'] if n=='A' else [f'{snd} {FAR[n]} 6 1'] if n in FAR else [f'execute at {n} run {snd} ~ ~1.5 ~ 1.4 1',f'execute unless entity {n} at {ME} run {snd} ~ ~1.5 ~ 1 1',f'execute if score #fight myth matches 0 as {n} at @s facing entity {ME} eyes run tp @s ~ ~ ~ ~ ~']
    W(f'v/{i}',c,f'execute if score #pr once matches 1 run title @a actionbar {{text:"",extra:[{{text:"{SHOW.get(who,who)}: ",color:"gold"}},{{text:"{ESC(t)}",color:"white"}}]}}')
    return f'function myth:v/{i}'
class TL(list): e=0
def talk(t0,*q,gap=9):
    """(name,text) lines one after another, a number is a pause in ticks, a list is commands to run right then"""
    o=TL(); t=t0
    for x in q:
        if isinstance(x,(int,float)): t+=int(x)
        elif isinstance(x,list): o.append((t,x))
        else: o.append((t,say(*x))); t+=dur(*x)+gap
    o.e=t; return o
end=lambda l:l.e
go=lambda n,x,y,z:f'vexbot goto {n} {x} {y} {z} then hold'
BOOM=lambda n:[f'execute at {n} run playsound minecraft:item.mace.smash_ground_heavy player @a ~ ~ ~ 4 0.8',f'execute at {n} run particle minecraft:gust_emitter_large ~ ~0.2 ~',f'execute at {n} run particle minecraft:dust_pillar{{block_state:"minecraft:deepslate_bricks"}} ~ ~0.1 ~ 1.4 0.1 1.4 0.2 120']
SMOKE=lambda n:f'execute at {n} run particle minecraft:large_smoke ~ ~1 ~ 0.4 0.8 0.4 0.02 80'
gone=lambda n:[SMOKE(n),f'vexbot kill {n}']
throw=lambda who,table:[f'execute at {who} facing entity {ME} eyes run loot spawn ^ ^1.3 ^0.8 loot myth:{table}',f'execute at {who} as @e[type=item,distance=..3] run tag @s add gift',f'execute at {who} run playsound minecraft:entity.item.pickup player @a ~ ~ ~ 0.8 0.8']   # handed over: gifts fly to you
near=lambda x,y,z,d:f'positioned {x} {y} {z} if entity @s[distance=..{d}]'
far=lambda x,y,z,d:f'positioned {x} {y} {z} unless entity @s[distance=..{d}]'
def box(x0,y0,z0,x1,y1,z1): return f'if entity @s[x={x0},y={y0},z={z0},dx={x1-x0},dy={y1-y0},dz={z1-z0}]'
def cast(*q):
    """(name,x,y,z,gear,yaw,loot[,friend[,'keep']]) -> spawn lines, gear lines (35 ticks later). Everyone starts on your side; only foe() makes an enemy. 'keep': already in the scene, so only made if missing"""
    a=[];b=[]
    for n,x,y,z,g,yaw,lt,*fr in q:
        keep=len(fr)>1; a.append(f'execute unless entity {n} run scoreboard players set {n} fresh 1')
        if not keep: a+=[f'scoreboard players set {n} fresh 1',f'execute if entity {n} run vexbot path stop {n}',f'execute if entity {n} run vexbot attack stop {n}',f'execute if entity {n} run tp {n} {x} {y} {z} {yaw} 0']
        a.append(f'execute unless entity {n} run vexbot spawn {n} {x} {y} {z}')
        k=f'act/{n.lower()}_{x}_{y}_{z}_{g}'.replace('-','m')
        W(k,[f'scoreboard players set {n} fresh 0',f'execute as {n} run function myth:gear/{g}',f'vexbot nick {n} {n} {SK[n]}',f'tp {n} {x} {y} {z} {yaw} 0',f'tag {n} remove foe',go(n,x,y,z)])
        b+=[f'execute if score {n} fresh matches 1 run function myth:{k}',f'team join pals {n}',f'scoreboard players set {n} lt {lt}']
        if fr and fr[0]: b.append(f'tag {n} add pal')
    return a,b
BOSS=lambda d:[f'scoreboard players set #dmg myth {d}','scoreboard players set #boss myth 1','scoreboard players set #b myth 0']
foe=lambda *n:[x for q in n for x in(f'tag {q} add foe',f'team join foes {q}',f'vexbot attack @a {q}')]+['scoreboard players set #fight myth 1']
PEACE='function myth:peace'
W('peace',['scoreboard players set #fight myth 0','scoreboard players set #boss myth 0','execute as @a[tag=npc] run vexbot attack stop @s','team join pals @a[tag=npc]','tag @a remove foe'])
ST={}; GOAL={}
def stage(i,name,goal,cp,when,arm=None,setup=(),actors=(),tl=(),each=(),day=None,lead=()):
    """cp: where you come back if you die or retake. arm: (x,y,z,d) get near this and the actors get ready, out of sight. when: what you do to start it."""
    ST[i]=dict(name=name,goal=goal,cp=cp); T={}
    for t,c in tl:
        for q in(c if isinstance(c,list) else [c]): T.setdefault(int(t),[]).append(q)
    a,b=cast(*actors)
    pr=[PEACE,f'scoreboard players set #st myth {i}','scoreboard players set #ph myth -2','scoreboard players set #t myth 0','scoreboard players set #k myth 0',f'spawnpoint {ME} {cp[0]} {cp[1]} {cp[2]}']+([f'scoreboard players set #day myth {day}'] if day is not None else [])+list(lead)
    W(f's{i}/prep',pr+([] if arm else [f'function myth:s{i}/cast'])+(['scoreboard players set #ph myth -1'] if arm else []))
    W(f's{i}/cast',['scoreboard players set #ph myth -2'],list(setup),a,f'schedule function myth:s{i}/gear 35t replace'); W(f's{i}/gear',[f'execute unless score #st myth matches {i} run return 0'],b,'scoreboard players set #ph myth 0')
    W(f's{i}/go',['scoreboard players set #ph myth 1','scoreboard players set #t myth 0','scoreboard players set #re myth 0'])
    for t in sorted(T): W(f's{i}/t{t}',T[t])
    W(f's{i}/tick',([f'execute if score #ph myth matches -1 as {ME} at @s {near(*arm)} run function myth:s{i}/cast'] if arm else [])+[f'execute if score #ph myth matches 0 as {ME} at @s {when} run function myth:s{i}/go']+list(each)+[f'execute if score #ph myth matches 1 if score #t myth matches {t} run function myth:s{i}/t{t}' for t in sorted(T)])
nxt=lambda i:f'function myth:s{i}/prep'
once=lambda f,*c:[f'execute unless score {f} once matches 1 run {x}' for x in c]+[f'scoreboard players set {f} once 1']
HAS=f'if items entity {ME} container.* minecraft:mace[minecraft:enchantments~[{{enchantments:"minecraft:sharpness",levels:10}}]]'; HASN=HAS.replace('if ','unless ',1)

# ---------------- Nobody fights like a boss you can read: he jumps (wind sound), hangs above you, drops on where you were. Move and he misses, and then he is open for two seconds
LP_,AP_=45,17
W('boss/tick',['scoreboard players add #b myth 1','execute if score #b myth matches 0 run vexbot attack @a Nobody',f'execute if score #b myth matches {LP_} run function myth:boss/leap',f'execute if score #b myth matches {LP_+1} run scoreboard players set Nobody leap 0',f'execute if score #b myth matches {LP_+AP_} run function myth:boss/aim',f'execute if score #b myth matches {LP_+AP_+1}.. run function myth:boss/fall'])
W('boss/leap',[f'execute unless entity {ME[:-1]},predicate=myth:ground] run return run scoreboard players set #b myth {LP_-6}','execute unless entity @a[name=Nobody,predicate=myth:ground] run return run scoreboard players set #b myth '+str(LP_-3),'vexbot attack stop Nobody',f'execute as Nobody at @s facing entity {ME} feet rotated ~ 0 run tp @s ~ ~0.1 ~ ~ 0','scoreboard players set Nobody leap 1','execute at Nobody run playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 2 0.8','execute at Nobody run particle minecraft:gust_emitter_large ~ ~ ~'])
W('boss/aim',['scoreboard players set Nobody leap 0','execute store result storage myth:b y double 0.01 run data get entity Nobody Pos[1] 100','function myth:boss/over with storage myth:b'])
W('boss/over',[f'$execute at {ME} positioned ~ $(y) ~ if block ~ ~ ~ #minecraft:air run tp Nobody ~ ~ ~ ~ 80'])
W('boss/fall',['execute at Nobody run particle minecraft:small_gust ~ ~1.8 ~ 0.2 0.3 0.2 0 2',f'execute as Nobody at @s if entity {ME[:-1]},distance=..2.7] run return run function myth:boss/hit','execute if entity @a[name=Nobody,predicate=myth:ground] run return run function myth:boss/miss',f'execute if score #b myth matches {LP_+80}.. run function myth:boss/miss'])
W('boss/hit',BOOM('Nobody'),[f'execute if score #dmg myth matches {d} run damage {ME} {d} minecraft:mace_smash by Nobody' for d in(9,15,17)],'execute store result score #r myth run random value 1..10',f'execute if score #r myth matches 1..4 run return run scoreboard players set #b myth {LP_-14}','scoreboard players set #b myth -25')
W('boss/miss',['execute at Nobody run playsound minecraft:item.mace.smash_ground player @a ~ ~ ~ 3 0.8','execute at Nobody run particle minecraft:dust_pillar{block_state:"minecraft:deepslate_bricks"} ~ ~0.1 ~ 1.2 0.1 1.2 0.2 90','effect give Nobody minecraft:slowness 2 5 true','scoreboard players set #b myth -42'])
# ---------------- town life: a crowd that strolls, and named people on loops who are the same ones who later fight beside you
LOOPS={'plaza':[(-482,84),(-470,78),(-466,66),(-474,58),(-490,58),(-498,66),(-494,78)],'south':[(-480,84),(-480,109),(-484,109),(-484,84)],'east':[(-462,64),(-437,64),(-437,68),(-462,68)],'west':[(-502,64),(-527,64),(-527,68),(-502,68)]}
TN=TN[:8]; FOLK=RE+TN; LP=['plaza']*8+['south']*5+['east']*4+['west']*3; rnd=__import__('random').Random(4); rnd.shuffle(LP)
W('town/paths',[x for k,ps in LOOPS.items() for x in [f'vexbot path delete k_{k}']+[f'execute positioned {x} 68 {z} run vexbot path {"create" if j==0 else "add"} k_{k}' for j,(x,z) in enumerate(ps)]+[f'vexbot path mode k_{k} loop',f'vexbot path walk k_{k} walk']])
def fspot(i): x,z=LOOPS[LP[i]][i%len(LOOPS[LP[i]])]; return x+(i%3)-1,z+(i//3%3)-1
cr='vexbot crowd all '
W('town/on',['vexbot crowd clear','execute unless score #few once matches 1 run vexbot crowdspawn 20 -482 68 66']+[f'execute unless entity {n} run scoreboard players set {n} fresh 1' for n in FOLK]+[f'execute unless entity {n} run vexbot spawn {n} {fspot(i)[0]} 68 {fspot(i)[1]}' for i,n in enumerate(FOLK)]+['schedule function myth:town/dress 40t replace'])
W('town/dress',[CROWD,cr+'armor none',cr+'speed 2.4',cr+'look walking',cr+'wander 22'],[x for i,n in enumerate(FOLK) for x in(f'execute if score {n} fresh matches 1 as {n} run function myth:gear/town_{n.lower()}',f'execute if score {n} fresh matches 1 run vexbot nick {n} {n} {SK[n]}',f'team join pals {n}',f'scoreboard players set {n} lt {30 if n in RE else 0}',f'scoreboard players set {n} fresh 0')],'function myth:town/walk')
W('town/walk',[f'vexbot path assign k_{LP[i]} {n}' for i,n in enumerate(FOLK)],cr+'speed 2.4',cr+'look walking',cr+'wander 22')
ring=[]
for r,c in((9,6),(12,7),(15,8)):
    for k in range(c): a=math.radians(20+140*k/(c-1)); ring.append((round(-482+r*math.cos(a)),round(54+r*math.sin(a))))
W('town/gather',[x for i,n in enumerate(FOLK) for x in(f'vexbot path stop {n}',go(n,ring[i][0],68,ring[i][1]))],cr+'speed 3.6',cr+'goto -482 68 66',cr+'look north')
FL=[(-490+(i%6)*3,119+(i//6)*2) for i in range(12)]
W('town/flee',[x for i,n in enumerate(RE) for x in(f'vexbot path stop {n}',go(n,FL[i][0],68,FL[i][1]))],[x for i,n in enumerate(TN) for x in(f'vexbot path stop {n}',go(n,-482+(i%5-2)*2,68,104+i//5*2))],cr+'speed 6',cr+'look walking',cr+'goto -482 68 108')
W('town/off',['vexbot crowd clear']+[f'vexbot kill {n}' for n in TN])
# ================================================================ THE STORY
KI,SA,PI,OD,NO='KingVarro','SableKnight','notpip','Oddly','Nobody'
# 1 ---------------------------------------------------------------- Garrick
K=talk(30,('Garrick','Ashen. Why are you awake?'),('A','I live here.'),('Garrick',"You're in the street."),('A','I live in the street.'),('Garrick','Go to bed, freak.'),14,('oatmealboyy!','Who took my bread?'),('bertthebaker!','What bread?')); t0=end(K)+30
KILL=t0+190; FALL=30
NETH=[('netherite_helmet',.12,.1),('netherite_chestplate',-.13,.08),('netherite_leggings',.05,-.15),('netherite_boots',-.08,-.12),('netherite_sword',.16,-.03)]
A=talk(KILL+85,('A','...Garrick?'),22,('A','Can I have your boots?'),20,('Oddly!','Who just died?!'),16,(SA,'Step away from him.'),('A','I was just looking.'),(SA,'What happened?'),('A','He got flat.'),(SA,'He had full netherite. That was one hit.'),(SA,'And the chat says nobody killed him. Very funny.'),(SA,"Only a mace hits like that. And there is only one mace."),(SA,"Go check the king's vault. North gate, up the stairs, behind the throne."),('A','Why me?'),(SA,"Because I'm asking nicely."),
 ['kill @e[type=item,tag=gar]','playsound minecraft:item.armor.equip_netherite player @a -482 68 104 1 1'],(SA,"And I'm keeping his armor safe. From you."))
trim=lambda n:'' if 'sword' in n else ',components:{"minecraft:trim":{material:"minecraft:gold",pattern:"minecraft:silence"}}'
stage(1,'A guard dies','Walk up to Garrick at the south gate.',(-482,68,90),near(-482,68,100,13),day=13300,
 actors=[('Garrick',-482,68,106,'garrick',180,0),(NO,-505,89,-20,'nobody',0,0),(SA,-476,68,62,'sable',0,0),(GU[0],-473,68,62,'guard_show',0,20),(GU[1],-479,68,62,'guard_show',0,20)],
 tl=K+[(2,[f'vexbot path assign k_plaza {n}' for i,n in enumerate(FOLK) if LP[i]=='south']),(t0,left(KI)),(t0+45,join(NO)),(t0+100,say('Garrick','Who?')),(KILL-FALL-20,'vexbot look Garrick pitch -30'),(KILL-FALL,['tp Nobody -481.5 96 105.6 180 60']),
  (KILL,BOOM('Garrick')+['gamerule show_death_messages false','team join foes Garrick','damage Garrick 1000 minecraft:mace_smash by Nobody','gamerule show_death_messages true','tellraw @a {translate:"death.attack.mace_smash",with:["Garrick","Nobody"]}']+[f'summon item -481.5 69 106 {{Tags:["gar"],PickupDelay:32767,Motion:[{a},0.3,{b}],Item:{{id:"minecraft:{n}"{trim(n)}}}}}' for n,a,b in NETH]),
  (KILL+30,[go(SA,-482,68,101),go(GU[0],-485,68,103),go(GU[1],-479,68,103)]),(KILL+55,gone(NO)+[left(NO)]),(KILL+100,join(KI))]+A+[(end(A)+20,['function myth:town/walk',nxt(2)])])
# 2 ---------------------------------------------------------------- the vault: the king walks in while you talk to his mace
ka,kb=cast((KI,-488,89,-41,'varro',90,0),(SA,-486,89,-41,'sable',90,0))
V=talk(75,('A','Hi.'),110,(KI,'Are you talking to my mace?'),('A','...No.'),12,(KI,'The Crown never left this room.'),(KI,'So somebody has a second one.'),(KI,'Everyone in the square. Sunrise.'),[go(KI,-496,89,-36),go(SA,-494,89,-36)],25,('A','Bye.'))
stage(2,'The vault',"Check if the king's mace is still in the vault. North gate, up the stairs, through the throne hall, then the stairs on the left behind the throne.",(-482,68,90),box(-489,76,-55,-471,84,-41),day=13700,
 actors=[('Osmund77',-485,89,-13,'guard_show',0,20),('WulfWasHere',-479,89,-13,'guard_show',0,20)],
 each=[f'execute if score #ph myth matches 0 if score #k myth matches 0 as {ME} at @s {near(-482,88,-6,9)} run function myth:s2/pass'],
 tl=[(1,ka),(36,kb),(40,[go(KI,-491,78,-48),go(SA,-493,78,-47)])]+V+[(end(V)+30,nxt(3))])
W('s2/pass',['scoreboard players set #k myth 1',say('WulfWasHere','Sable said let you in. Do not lick anything this time.'),f'schedule function myth:s2/pass2 {dur("WulfWasHere","Sable said let you in. Do not lick anything this time.")+8}t']); W('s2/pass2',[say('A','No promises.')])
# 3 ---------------------------------------------------------------- the square
A=talk(40,(KI,'One of my guards is dead. Full netherite. One hit.'),(KI,'My mace never left the vault. So one of you made another one.'),(SA,'Ashen was standing over the body.'),('oatmealboyy','He was crouching on it!'),('A','I was saying goodbye.'),16,(KI,"Three days, Ashen. Bring me that mace, or you're banned.")); e=end(A)+15
B=talk(e+120,(OD,'Bro. You are so cooked.'),('A',"I know. It's kind of exciting."),(OD,'Okay, listen. You need a heavy core to make a mace. And those only drop in the trial chamber.'),(OD,'If somebody made one, they were down there.'),(OD,'Go out the west gate, then follow the lanterns north.'),once('#oddly',*throw(OD,'oddly')),(OD,"Take these. Don't die. And don't drink them all at once."),('A','All at once?'),(OD,"Don't."))
stage(3,'The square','The king called everyone. Go back down to the square and stand in front of the stage.',(-482,68,80),near(-482,68,60,14),day=700,
 setup=['function myth:town/gather'],
 actors=[(KI,-482,70,46,'varro',0,0),(SA,-478,70,47,'sable',0,0)]+[(GU[i],-490+i*5+(1 if i>1 else 0),68,51,'guard_show',0,20) for i in range(4)]+[(OD,-473,68,61,'oddly',120,0)],
 tl=A+[(e,['function myth:town/walk',go(KI,-482,89,-20),go(SA,-484,89,-18)]),(e+20,f'execute at {ME} rotated ~ 0 run vexbot goto Oddly ^ ^ ^2'),(e+115,f'execute at {ME} rotated ~ 0 run vexbot goto Oddly ^ ^ ^2')]+B+[(end(B)+20,[go(OD,-470,68,78),nxt(4)])])
# 4 ---------------------------------------------------------------- the trial chamber
FOLLOW=[f'execute as {ME} run vexbot follow notpip @s','scoreboard players set #fo myth 1']
A=talk(10,(PI,"Don't hit me! I'm friendly!"),('A',"I wasn't gonna hit you."),16,('A','I was thinking about it.'),(PI,"I'm Pip. I've been stuck down here for three days."),('A','Your name tag says notpip.'),(PI,"It's a disguise."),24,('A','Did anyone else come through here?'),(PI,'Nah. Nobody has been here.'),('A','Okay. Cool.'),20,(PI,"Here, take this. I got it from a vault, and I'm too scared to use it."),once('#pip',*throw(PI,'pip')),FOLLOW)
B=talk(end(A)+60,(PI,'The good loot is in the ominous vaults. Get what you want, and then can we please go up?'),(PI,'I have a hut across the west bridge. Get me home, and the chest is yours.'))
stage(4,'The trial chamber','West gate, then follow the lanterns north. Go down the shaft, find who is there and loot the place. Climb out when you are done.',(-551,71,-50),near(-566,-3,-64,8),arm=(-551,20,-64,72),day=5000,
 lead=['vexbot kill KingVarro','vexbot kill SableKnight','scoreboard players set #fo myth 0'],actors=[(PI,-566,-3,-64,'pip',-90,0,1)],
 tl=A+B+[(end(B)+10,'scoreboard players set #k myth 1')],
 each=[f'execute if score #k myth matches 1 as {ME} at @s if entity @s[y=62,dy=200] run function myth:s5/prep'])
# 5 ---------------------------------------------------------------- the hut and the ambush
A=talk(40,(PI,'Home. Oh my god. Home.'),(PI,"Chest is yours. Take everything. There's books and an anvil too."),('A','Is the bed mine?'),(PI,'No.'))
B=talk(1000,(PI,'So they think you killed that guard.'),('A',"I'm flattered, honestly."),(PI,'With a mace nobody has ever seen.'),34,(PI,'Wait.'),20,(PI,'When I said nobody has been down there.'),14,(PI,"I meant Nobody. That's his name."),18,('A',"That's his name?"),('A',"That's so annoying.")); j=end(B)+20; am=j+130; DU=1500
na,nb=cast((NO,-505,89,-20,'nobody_fight',0,0))
C=talk(am+DU+110,(PI,'Why did he stop?'),(PI,'He had you. He had you like four times.'),('A','I think he likes me.'),24,(PI,'He only ever comes from above. So we fight him somewhere with nothing over our heads.'),(PI,'The Pit. The old arena, past the east gate. Come on.'))
stage(5,"Pip's hut",'Take Pip home. Cross the west bridge, the hut is up the path on the right.',(-594,65,66),near(-608,68,36,6.5),day=12500,
 setup=['vexbot kill Nobody'],actors=[(PI,-592,65,66,'pip',90,0,1,'keep')],lead=FOLLOW,
 tl=[(1,['vexbot follow notpip stop','scoreboard players set #fo myth 0',go(PI,-606,68,37)]),(1,once('#hut','loot insert -605 68 39 loot myth:hut')),(1,'scoreboard players set #day myth 13500')]+A+B+[(j,left(KI)),(j+45,join(NO)),(am-110,na),(am-74,nb),(am+4,['vexbot goto Nobody stop','tp Nobody -604 84 53 0 60','vexbot difficulty player Nobody preset medium','effect give Nobody minecraft:resistance infinite 2 true','effect give Nobody minecraft:regeneration infinite 1 true','item replace entity Nobody weapon.offhand with minecraft:totem_of_undying','scoreboard players set #mer myth 0']+foe(NO)+BOSS(9)),(am+62,say(PI,"Look up! He's above you!"))]+
  talk(am+DU//2,(PI,"He's not even trying! He's playing with you!"),('A','I know! Make him stop!'))+[(am+DU,[PEACE]+gone(NO)+[left(NO),'scoreboard players set #day myth 4500']),(am+DU+60,join(KI))]+C+[(end(C)+10,nxt(6))])
ST[5]['rt']=j-20
# he could have finished you: when you are nearly dead he stops, waits, then goes again. That is the clue
W('s5/mercy',['scoreboard players set #mer myth 1','vexbot attack stop Nobody','scoreboard players set #b myth -130','execute unless score #said once matches 1 run '+say(NO,'Not yet.'),'scoreboard players set #said once 1'])
open(f'{F}/s5/tick.mcfunction','a').write(f'execute if score #boss myth matches 1 store result score #php myth run data get entity {ME} Health\nexecute if score #boss myth matches 1 if score #php myth matches ..7 if score #b myth matches 0.. run function myth:s5/mercy\nexecute if score #fight myth matches 1 if score #t myth matches {am+60}.. unless entity Nobody run scoreboard players set #t myth {am+DU-1}\n')
# 6 ---------------------------------------------------------------- the Pit
A=talk(30,(PI,'Stand in the middle. Watch the sky.'),('A','Am I bait?'),(PI,"You're... yes."),20,(PI,'Hey! Nobody!'),(PI,'You forgot to finish him!'),('A',"Don't tell him that!")); j=end(A)+20
na,nb=cast((NO,-505,89,-20,'nobody_fight',90,50)); SQ=AG
HIDE=[(-459,103),(-457,103),(-455,104),(-458,105),(-456,105),(-457,107)]
ka,kb=cast((KI,-458,65,101,'varro',-90,0),(SA,-457,65,102,'sable',-90,0),*[(n,HIDE[i][0],65,HIDE[i][1],'guard',-90,20) for i,n in enumerate(SQ)])
WON=talk(5040,(PI,'We got him.'),(PI,'WE GOT HIM!'),(PI,"That's it. That's the mace. Pick it up!"))
C=talk(6012,('A','Hi.'),18,('A','It says your name is Myth.'),(PI,'Why are you petting it?'),('A',"It's shy."),30,[join(KI)]+ka,36,kb,4,[go(KI,-441,65,97),go(SA,-442,65,100)]+[go(n,-444-(i//3)*2,65,94+(i%3)*3) for i,n in enumerate(SQ)],70,
 (KI,'A second mace. In your hands.'),('A','This looks bad.'),(SA,"You told me it wasn't you."),('A',"It wasn't! It was Nobody!"),(SA,'Nobody?'),('A','Yes!'),14,(KI,'Take him.'),(PI,"Go! My hut! I'll hold them off!")); x=end(C)
stage(6,'The Pit','Go to the old arena past the east gate and stand in the middle. When you hear wind, he jumped: move, he lands where you were, then hit him. Pick up what he drops.',(-430,65,70),near(-428,65,97,12),arm=(-428,65,97,70),day=6000,
 setup=['vexbot kill Nobody','kill @e[tag=npos]','summon marker -428 66 97 {Tags:["npos"]}'],actors=[(PI,-430,65,71,'pip',0,0,1,'keep')],lead=FOLLOW,
 tl=A+[(j,left(KI)),(j+45,join(NO)),(j+20,na),(j+56,nb+['item replace entity Nobody weapon.offhand with minecraft:totem_of_undying']),(j+120,['vexbot goto Nobody stop','tp Nobody -420 88 99 90 60','effect give notpip minecraft:resistance infinite 4 true','scoreboard players set #k myth 1','scoreboard players set #fo myth 0','vexbot follow notpip stop','vexbot difficulty player Nobody preset medium']+foe(NO)+BOSS(15)+['vexbot attack Nobody notpip'])]+WON+C+
  [(x+15,foe(*SQ)+[f'vexbot difficulty player {n} preset easy' for n in SQ]+[f'execute as notpip run vexbot attack @s {n}' for n in SQ[:3]]+[f'vexbot attack {SQ[0]} notpip']),(x+16,['scoreboard players set #k myth 4',go(KI,-452,65,97)])],
 each=['execute if score #k myth matches 1 at Nobody run tp @e[tag=npos,limit=1] ~ ~ ~','execute if score #k myth matches 1 unless entity Nobody run function myth:s6/won',
  f'execute if score #k myth matches 2 if score #t myth matches 5150.. {HAS} run function myth:s6/king','execute if score #k myth matches 2 if score #t myth matches 5700.. run function myth:s6/king',
  f'execute if score #k myth matches 4 as {ME} at @s {far(-428,65,97,27)} run function myth:s7/prep','execute if score #k myth matches 4 unless entity @a[tag=foe] run function myth:s7/prep'])
W('s6/heal',['scoreboard players set #pc myth 340','execute at notpip run playsound minecraft:entity.splash_potion.throw player @a ~ ~ ~ 1 0.6',f'execute at {ME} run summon minecraft:splash_potion ~ ~2.2 ~ {{Item:{{id:"minecraft:splash_potion",components:{{"minecraft:potion_contents":{{potion:"minecraft:strong_healing"}}}}}}}}','execute unless score #hs once matches 1 run '+say(PI,'I got you! Drink the floor!'),'scoreboard players set #hs once 1'])
open(f'{F}/s6/tick.mcfunction','a').write(f'execute if score #boss myth matches 1 store result score #php myth run data get entity {ME} Health\nexecute if score #pc myth matches 1.. run scoreboard players remove #pc myth 1\nexecute if score #boss myth matches 1 if entity notpip if score #php myth matches ..8 unless score #pc myth matches 1.. run function myth:s6/heal\n')
W('s6/won',['scoreboard players set #pit once 1',PEACE,'scoreboard players set #k myth 2','scoreboard players set #t myth 5000',f'execute {HASN} at @e[tag=npos,limit=1] run loot spawn ~ ~0.6 ~ loot myth:myth','execute at @e[tag=npos,limit=1] run particle minecraft:gust_emitter_large ~ ~1 ~'])
W('s6/king',[f'execute {HASN} run kill @e[type=item,nbt={{Item:{{id:"minecraft:mace"}}}}]',f'execute {HASN} run loot give {ME} loot myth:myth','scoreboard players set #k myth 3','scoreboard players set #t myth 5999']); ST[6]['rt']=j-20
# 7 ---------------------------------------------------------------- outlaw: three patrols, each one only after the last is dead
WV=[[(PG[0],'patrol_a',1),(PG[1],'patrol_b',2),(PG[2],'patrol_b',3)],[(PG[3],'patrol_c',4),(PG[4],'patrol_b',5),(PG[5],'patrol_b',6)],[(PG[6],'guard_elite',7),(PG[7],'guard_elite',8),(PG[8],'patrol_b',9)]]
HI=['There he is!','Why is he talking to the mace?','He named it. It has a name!']; AN=['Okay, Myth. Be nice.',"Don't listen to them.",None]; DN=['Good job.',"They just don't get you.",'Nobody left. Not him. I mean nobody is left.']
stage(7,'Outlaw',"Get back to Pip's hut over the west bridge. Guards will hunt you on the way. They drop good stuff.",(-526,68,66),'if entity @s',day=11600,lead=['execute unless score #re myth matches 1 run scoreboard players set #wd myth 0'],
 each=['execute if score #k myth matches 0 if score #t myth matches 60 run function myth:s7/leave','execute if score #k myth matches 0 if score #t myth matches 220.. run function myth:s7/w0']+
 [f'execute if score #k myth matches {2*i+1} if score #t myth matches 60.. unless entity @a[tag=foe] run function myth:s7/d{i}' for i in range(3)]+[f'execute if score #k myth matches {2*i+2} if score #t myth matches {(420,460)[i]}.. run function myth:s7/w{i+1}' for i in range(2)]+
 ['execute if score #fight myth matches 1 if score #t myth matches 500.. run function myth:s7/near'])
W('s7/leave',['vexbot kill notpip','vexbot kill KingVarro','vexbot kill SableKnight']+[f'vexbot kill {n}' for n in SQ])
FL_=' positioned ~-60 ~-3 ~-60 if entity @a[tag=ashen,dx=120,dy=6,dz=120] positioned ~60 ~3 ~60'   # same level as you, so nobody starts on a roof
W('s7/find',['kill @e[tag=wp]']+[f'execute unless entity @e[tag=wp] as {ME} at @s rotated ~{a} 0 positioned ^ ^ ^{d} positioned over motion_blocking_no_leaves unless block ~ ~-1 ~ minecraft:water unless block ~ ~ ~ minecraft:water{fl} run summon marker ~ ~ ~ {{Tags:["wp"]}}' for fl in(FL_,'') for d in(36,44,30,52) for a in(180,150,210,125,235,100,260)])
for i,wv in enumerate(WV):
    W(f's7/w{i}',[f'scoreboard players set #k myth {2*i+1}','scoreboard players set #t myth -45','function myth:s7/find'],[f'vexbot kill {n}' for n,_,_ in wv],[f'execute at @e[tag=wp,limit=1] positioned ~{(j-1)*1.5} ~ ~ run vexbot spawn {n} ~ ~ ~' for j,(n,_,_) in enumerate(wv)],f'schedule function myth:s7/g{i} 35t replace')
    W(f's7/g{i}',['execute unless score #st myth matches 7 run return 0'],[x for n,g,l in wv for x in(f'execute as {n} run function myth:gear/{g}',f'vexbot nick {n} {n} guard',f'scoreboard players set {n} lt {l}',f'vexbot difficulty player {n} preset {"medium" if i else "easy"}')],foe(*[n for n,_,_ in wv]),f'schedule function myth:s7/h{i} 45t replace')
    W(f's7/h{i}',[say(wv[0][0],HI[i]),f'schedule function myth:s7/a{i} {dur(wv[0][0],HI[i])+10}t replace']); W(f's7/a{i}',[say('A',AN[i]) if AN[i] else say(wv[1][0],"That's not a normal mace!")])
    W(f's7/d{i}',[PEACE,f'scoreboard players set #wd myth {i+1}',f'scoreboard players set #k myth {2*i+2}','scoreboard players set #t myth 0',f'schedule function myth:s7/e{i} 45t replace']); W(f's7/e{i}',[say('A',DN[i])]+(['schedule function myth:s7/end 110t replace'] if i==2 else []))
W('s7/near',['scoreboard players set #t myth 60','function myth:s7/find','execute as @a[tag=foe] at @s unless entity @a[tag=ashen,distance=..16] run tp @s @e[tag=wp,limit=1]'])
W('s7/end',[say('A','Pip said the hut. Come on, Myth.'),'execute if score #st myth matches 7 run '+nxt(8)])
# 8 ---------------------------------------------------------------- the anvil
A=talk(45,(PI,'You put it in my bed.'),(PI,'You tucked it in.'),('A','It had a long day.'),(PI,'Okay. Let me see it.'),45,(PI,'Sharpness ten? On a mace?'),(PI,'And breach five. Breach stops at four.'),(PI,'And it has density too. You only get one of those.'),(PI,"Try it. Density book, breach book. They're in the barrel, and the anvil is right there."))
B=talk(end(A)+640,(PI,"It won't let you. See?"),(PI,'So how does that thing exist?'),('A',"Don't listen to him, Myth."),24,(PI,"Oddly keeps the server logs. She can check. Stay here, I'll be quick."))
e=end(B)+5; oa,ob=cast((OD,-592,65,66,'oddly',90,0)); C=talk(e+640,(OD,'Ashen! Ashen, they got Pip.'),(OD,'The king wants everyone in the square at sunrise. Hurry!'))
stage(8,'The anvil',"Get to Pip's hut. Take the two books from the barrel and try to put them together in the anvil.",(-594,65,66),near(-608,68,36,6.5),arm=(-608,68,36,75),day=13400,
 setup=once('#books','loot insert -605 68 36 loot myth:books'),actors=[(PI,-625,67,33,'pip',-90,0)],
 tl=[(1,go(PI,-606,68,38))]+A+B+[(e,[go(PI,-566,68,66),'scoreboard players set #day myth 14500']),(e+330,'vexbot kill notpip'),(e+400,oa),(e+436,ob),(e+440,go(OD,-608,68,43)),(e+600,go(OD,-608,68,39))]+C+[(end(C)+5,[go(OD,-566,68,66),nxt(9)])])
W('s8/gear2',[go(PI,-606,68,38)]); open(f'{F}/s8/gear.mcfunction','a').write('schedule function myth:s8/gear2 10t replace\n')
# 9 ---------------------------------------------------------------- the execution. No jokes here
A=talk(20,(SA,'Let him through.'),(KI,'Yes. Let him watch.'),50,(KI,'This one hid the outlaw.'),(KI,'One mace. One king. One law.'),44,(PI,'Ashen.'),16,(PI,'Check the chat.')); T=int(end(A))+45
RW=[GU[i] for i in(5,6,7,8,10,11)]
stage(9,'Sunrise','They have Pip. Go to the square.',(-512,68,66),near(-482,68,60,15),day=23300,
 setup=['function myth:town/gather','kill @e[tag=crownmace]'],actors=[(PI,-482,70,47,'pip',0,40),(KI,-482,70,43,'varro',0,0),(SA,-477,70,45,'sable',0,0)]+[(n,-492+i*4,68,51,'guard_show',0,20) for i,n in enumerate(RW)]+[(OD,-474,68,60,'oddly',120,0)],
 tl=[(1,['vexbot control notpip sneak','vexbot look notpip pitch 20'])]+A+[(T-16,['vexbot look notpip stop','tp KingVarro -481.5 82 46.2 0 60']),(T-3,['team join foes notpip','item replace entity notpip weapon.offhand with minecraft:air','effect clear notpip']),(T,BOOM(PI)+['team join foes notpip','damage notpip 1000 minecraft:mace_smash by KingVarro']),(T+4,'execute as @a[name=notpip] run damage @s 1000 minecraft:generic_kill'),(T+30,go(KI,-482,70,46)),(T+260,nxt(10))])
# 10 --------------------------------------------------------------- the log
A=talk(20,(OD,'Wait.'),(OD,'I scrolled up.'),14,(OD,'The night Garrick died, the king left the game. And then Nobody joined.'),(OD,'At the hut. Same thing.'),(OD,'The Pit. Same thing.'),12,(KI,'Careful.'),(SA,"That mace can't be made. So how did you get it?"),34,(KI,"I didn't make it."),18,(KI,'I typed it.')); r=int(end(A))+25
na,nb=cast((NO,-505,89,-20,'nobody',0,0))
B=talk(r+80,(NO,'There was never one mace.'),(NO,'There are as many as I want.'),('A','Myth has siblings?'),14,(NO,'Run.'),6,(SA,'Everyone out! South gate! Go!'))
stage(10,'Check the chat','Pick up what Pip left. When you are ready, walk up to the king.',(-482,68,72),near(-482,69,50,8),day=23700,
 actors=[(KI,-482,70,46,'varro',0,0,0,'keep'),(SA,-477,70,45,'sable',0,0,0,'keep')]+[(n,-492+i*4,68,51,'guard_show',0,20,0,'keep') for i,n in enumerate(RW)]+[(OD,-474,68,60,'oddly',120,0,0,'keep')],
 tl=A+[(r,[left(KI)]+gone(KI)),(1,na),(37,nb),(r+4,['vexbot goto Nobody stop','tp Nobody -481.5 70 46.5 0 5',go(NO,-482,70,46)]),(r+34,[join(NO),'playsound minecraft:block.bell.use master @a -482 70 46 5 0.5']+[y for n in RW for y in(f'item replace entity {n} weapon.mainhand with {PLAIN}',f'execute at {n} run particle minecraft:flash{{color:[1.0,0.1,0.1,1.0]}} ~ ~1.4 ~')])]+B+
  [(end(B)-22,'function myth:town/flee'),(end(B)-10,[go(SA,-482,68,122),go(OD,-478,68,122)]),(end(B)+45,nxt(11))])
ALLY=RE+[SA]
# 11 --------------------------------------------------------------- the siege
A=talk(60,(SA,'He was the king. He was Nobody. The whole time.'),20,(SA,"Garrick was my best friend. This was his. He'd want you to wear it."),once('#sable',*throw(SA,'sable')),14,('A','He called me a freak.'),(SA,'He called everyone a freak.'),26,(OD,'I emptied my whole shop. Take it.'),once('#oddly2',*throw(OD,'oddly2')),20,('bricklayerr','Pip fixed my roof for free.'),('oatmealboyy','He gave me bread.'),16,(SA,'Then we go now. Up the stairs. All of us.')); e=end(A)+15
GP=lambda i:(-487+(i%6)*2,89,-16-(i//6)*4); GGR=lambda i:'castle_myth' if i%4==0 else 'castle_elite' if i%4==2 else 'castle'
C=talk(9050,(SA,"Wait. He's not here."),24,(SA,"His elytra. It's on the throne. Take it."),('A','Mine now.'),16,('Nobody!','Up here.'),16,(SA,'The old tower, across the river. Fly!'))
stage(11,'For Pip','Meet everyone outside the south gate, then lead them up the castle stairs.',(-482,68,117),near(-482,68,119,12),day=5000,
 setup=['vexbot kill Nobody'],actors=[(SA,-482,68,122,'sable',180,0,1,'keep'),(OD,-478,68,122,'oddly',180,0,0,'keep')]+[(n,FL[i][0],68,FL[i][1],'town_'+n.lower(),180,30,1,'keep') for i,n in enumerate(RE)]+[(n,*GP(i),GGR(i),0,22 if i%4==2 else 21 if i%4==0 else 20) for i,n in enumerate(GU)],
 tl=[(20,[f'execute as {n} run function myth:gear/rebel_{n.lower()}' for n in RE[:4]]),(28,[f'execute as {n} run function myth:gear/rebel_{n.lower()}' for n in RE[4:8]]),(36,[f'execute as {n} run function myth:gear/rebel_{n.lower()}' for n in RE[8:]])]+A+
  [(e,['playsound minecraft:item.goat_horn.sound.0 master @a -482 70 118 8 1','function myth:s11/follow','scoreboard players set #k myth 1','scoreboard players set #day myth 12300']),
  (5000,['scoreboard players set #fight myth 1',f'tag {ME} add friend','function myth:town/off','playsound minecraft:item.goat_horn.sound.2 master @a -482 95 -20 8 1','team join foes @a[tag=guard]','tag @a[tag=guard] add foe']+[f'vexbot follow {n} stop' for n in ALLY]+['function myth:s11/hunt','effect give SableKnight minecraft:resistance infinite 4 true']),(5040,say(SA,'For Pip!')),
  (9000,[PEACE]+[f'execute if entity {n} run function myth:s11/run_{i}' for i,n in enumerate(GU+G2)]+['loot spawn -481.5 92.2 -50.5 loot myth:wings'])]+C+[(end(C)+5,nxt(12))],
 each=[f'execute if score #k myth matches 1 as {ME} at @s {near(-482,74,10,11)} run function myth:s11/start','execute if score #k myth matches 1 if score #t myth matches 4000..4990 run scoreboard players set #t myth 3000',
  'execute if score #k myth matches 2 store result score #left myth if entity @a[tag=guard]','execute if score #k myth matches 2 if score #rf myth matches 0 store result score #reb myth if entity @a[tag=rebel]','execute if score #k myth matches 2 if score #rf myth matches 0 if score #left myth matches ..5 if score #reb myth matches ..6 run scoreboard players set #rf myth 2','execute if score #k myth matches 2 if score #rf myth matches 0 if score #left myth matches ..5 run function myth:s11/more','execute if score #k myth matches 2 if score #rf myth matches 2 if score #left myth matches ..1 run function myth:s11/won','execute if score #k myth matches 2 if score #t myth matches 8400..8900 run function myth:s11/won'])
for i,n in enumerate(GU+G2): W(f's11/run_{i}',gone(n)+[left(n)])
ALLYT=[x for n in GU for x in(f'tag {n} add guard',f'tag {n} remove friend')]+[f'tag {n} add friend' for n in ALLY]+[f'tag {n} remove guard' for n in ALLY]+[f'tag {n} add rebel' for n in RE]
open(f'{F}/s11/gear.mcfunction','a').write('\n'.join(ALLYT)+'\n')
W('s11/more',['scoreboard players set #rf myth 1','playsound minecraft:item.goat_horn.sound.1 master @a -482 95 -30 8 1']+[f'vexbot spawn {n} {-488+i%4*4} 89 {-28-i//4*4}' for i,n in enumerate(G2)]+['schedule function myth:s11/more2 35t replace'])
W('s11/more2',['execute unless score #st myth matches 11 run return 0']+[x for i,n in enumerate(G2) for x in(f'execute as {n} run function myth:gear/{"castle_elite" if i%3==0 else "castle"}',f'vexbot nick {n} {n} guard',f'scoreboard players set {n} lt {22 if i%3==0 else 20}',f'tag {n} add guard',f'tag {n} add foe',f'tag {n} remove friend',f'team join foes {n}')]+['scoreboard players set #rf myth 2'])
W('s11/start',['scoreboard players set #rf myth 0','scoreboard players set #k myth 2','scoreboard players set #left myth 12','scoreboard players set #t myth 4999']); W('s11/won',['scoreboard players set #k myth 3','scoreboard players set #t myth 8999'])
W('s11/follow',[f'execute as {ME} run vexbot follow {n} @s' for n in ALLY])
# every few guards look for you, the rest go for the townsfolk, checked again every two seconds
W('s11/hunt',[f'execute at {n} as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s {n}' for n in ALLY]+[f'execute at {n} as @a[tag={"rebel" if i%3 else "friend"},sort={"nearest" if i%3 else "random"},limit=1,distance=..{40 if i%3 else 14},gamemode=!spectator] run vexbot attack @s {n}' for i,n in enumerate(GU+G2)]+['execute as @a[tag=guard] at @s run scoreboard players add @s stuck 1','execute as @a[tag=guard] at @s if entity @a[tag=friend,distance=..14] run scoreboard players set @s stuck 0','execute as @a[tag=guard,scores={stuck=5..}] run function myth:s11/unstick','schedule function myth:s11/again 40t replace']); W('s11/unstick',['scoreboard players set @s stuck 0','execute if entity @a[tag=ashen,x=-540,y=84,z=-80,dx=120,dy=60,dz=78] run tp @s -482 89 -16','execute unless entity @a[tag=ashen,x=-540,y=84,z=-80,dx=120,dy=60,dz=78] run tp @s -482 68 24'])
W('s11/again',['execute if score #st myth matches 11 if score #k myth matches 2 run function myth:s11/hunt'])
ST[11]['rt']=e-10
# 12 --------------------------------------------------------------- the Fall
A=talk(30,(NO,'Those wings are mine.'),('A','Finders keepers.'),(NO,"Garrick saw me type it. That's why."),24,(NO,"You can't kill Nobody."),('A','That sentence is really annoying.')); f=int(end(A))+15
stage(12,'The Fall','Put on the elytra and fly west to the tall tower with the broken bridge. Land on the deck.',(-647,156,66),near(-642,157,66,24),arm=(-640,140,66,125),day=13200,
 setup=['vexbot kill SableKnight','vexbot kill Oddly']+[f'vexbot kill {n}' for n in RE],actors=[(NO,-630,156,66,'nobody_fight',90,0)],
 tl=A+[(f,['scoreboard players set #k myth 1','scoreboard players set #tw myth 3','scoreboard players set #dn myth 0','vexbot settings waterbucketclutch off','item replace entity Nobody weapon.offhand with minecraft:totem_of_undying','item replace entity Nobody hotbar.5 with minecraft:totem_of_undying','item replace entity Nobody hotbar.6 with minecraft:totem_of_undying','vexbot difficulty player Nobody preset medium']+foe(NO)+BOSS(17)),
  (5046,'scoreboard players set #k myth 2')],
 each=[f'execute if score #k myth matches 1 as {ME} at @s if entity @s[y=0,dy=138] run scoreboard players add #dn myth 1','execute if score #dn myth matches 700.. run function myth:s12/call','execute if score #k myth matches 1 store result score #tn myth run clear Nobody minecraft:totem_of_undying 0','execute if score #k myth matches 1 if score #tn myth < #tw myth run function myth:s12/pop','execute if score #k myth matches 1 as Nobody at @s if entity @s[y=0,dy=140] run tp @s -634 157 66','execute if score #k myth matches 2 unless entity Nobody run function myth:s13/prep','execute if score #k myth matches 2 as Nobody at @s if entity @s[y=0,dy=80] if score #t myth matches 5160.. run damage @s 1000 minecraft:fall'])
W('s12/call',['scoreboard players set #dn myth 0',say('Nobody!',"I'm still up here.")])
W('s12/pop',['scoreboard players operation #tw myth = #tn myth','execute if score #tn myth matches 2 run '+say(NO,'Cute.'),'execute if score #tn myth matches 1 run '+say(NO,'I can type more of these.'),'execute if score #tn myth matches 0 run function myth:s12/dive'])
W('s12/dive',['scoreboard players set #k myth 2','scoreboard players set #t myth 5000','vexbot attack stop Nobody','scoreboard players set #fight myth 0','scoreboard players set #boss myth 0','scoreboard players set Nobody leap 0','effect clear Nobody','clear Nobody',f'item replace entity Nobody weapon.mainhand with {PLAIN}','effect give Nobody minecraft:instant_health 1 0 true',f'damage Nobody 1 minecraft:player_attack by {ME}','attribute Nobody minecraft:fall_damage_multiplier base set 1','execute at Nobody run playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 3 0.7','execute at Nobody run particle minecraft:gust_emitter_large ~ ~ ~','tp Nobody -617.5 172 66.5 90 70'])
# 13 --------------------------------------------------------------- the ending: The Crown burns, you keep Myth
A=talk(30,(SA,'Who killed him?'),('A','Nobody.'),18,(SA,'...Who killed Nobody?'),('A','The floor.'),24,(SA,'No more maces. Burn it.'))
B=talk(5060,(SA,'That was the last one, right?'),54,('A','Yeah.'))
stage(13,'The ending','Go down to where he fell. Pick up The Crown, the king\'s own mace, and throw it in the lava with Q. You keep Myth.',(-624,70,64),'if entity @s',day=23400,
 lead=['playsound minecraft:item.mace.smash_ground_heavy master @a -618 69 66 9 0.6','loot spawn -617.5 71 66.5 loot myth:crown'],
 actors=[(SA,-612,71,88,'sable',180,0),(OD,-612,71,91,'oddly',180,0)],
 tl=A+[(1,[go(SA,-621,69,69),go(OD,-622,69,71)]),(20,'scoreboard players set #k myth 0')]+B+[(end(B)+55,join(NO)),(end(B)+220,'scoreboard players set #st myth 99')],
 each=[f'execute if score #k myth matches 0 if score #t myth matches 21.. unless entity @a[tag=ashen,x=-660,y=60,z=36,dx=70,dy=34,dz=60] run scoreboard players set #t myth 21','execute if score #k myth matches 0 if score #t myth matches 60.. as @e[type=item] at @s if block ~ ~ ~ minecraft:lava if items entity @s contents minecraft:mace[!minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] run function myth:s13/burnt'])
W('s13/burnt',['scoreboard players set #k myth 1','scoreboard players set #t myth 5000','playsound minecraft:entity.generic.burn player @a ~ ~ ~ 1 0.7'])
# ================================================================ engine: go functions, clock, peace, menu
for i in ST: W(f's{i}/go',['scoreboard players set #ph myth 1','scoreboard players set #t myth 0']+([f'execute if score #re myth matches 1 run scoreboard players set #t myth {ST[i]["rt"]}'] if 'rt' in ST[i] else [])+(['execute if score #re myth matches 1 if score #pit once matches 1 run function myth:s6/king'] if i==6 else ['execute if score #re myth matches 1 run scoreboard players operation #k myth = #wd myth','execute if score #re myth matches 1 run scoreboard players operation #k myth += #wd myth'] if i==7 else [])+['scoreboard players set #re myth 0'])
for i in(6,12): open(f'{F}/s{i}/tick.mcfunction','a').write('execute if score #k myth matches 1 if score #t myth matches 4000..4990 run scoreboard players set #t myth 3000\n')
open(f'{F}/s12/tick.mcfunction','a').write('execute if score #k myth matches 1 unless entity Nobody run function myth:s13/prep\n')
# townsfolk talk when you walk past them, each line once. One of them is a clue
AMB=[('tallulahh','Why does the king keep logging off?'),('LilMinnoww','Anyone selling mending?'),('GrubTheGrub','I caught forty cod today.'),('Harrowgatee','Who put a boat on my roof?'),('cobblestonn','Pie! Get your pie!'),('ZevOnCaffeine',"I haven't slept in six days."),('Juniperrrr','The library is open, by the way.'),('Fenwickk','My pickaxe broke. Again.'),('MossyJoee',"Don't go in the woods tonight."),('Quillonn','Is Ashen actually getting banned?')]
W('amb',[f'execute unless score #a{i} once matches 1 at {ME} if entity @a[name={n},distance=..11] run return run function myth:amb/{i}' for i,(n,t) in enumerate(AMB)])
for i,q in enumerate(AMB): W(f'amb/{i}',['scoreboard players set #am myth 0',f'scoreboard players set #a{i} once 1',say(*q)])
SET='''silent on|stats off|tags off|voicelines off|botleaveondeath on|botdontleave off|autotarget on|targetplayers off|targetbots off|targetmobs on|revengemode off|waterbucketclutch off|pickuploot off|gotomining off|buildup off|usecobwebs off|carting off|botadvancements off|botspawnmobs off|crowdnametags off|wander off'''.split('|')
W('teams',['vexbot team deleteall confirm',
 'team add pals','team add foes']+[f'team modify {t} {o}' for t in('pals','foes') for o in('friendlyFire false','seeFriendlyInvisibles false')]+[f'team join pals {ME}'])
RULE='send_command_feedback false|spawn_mobs false|spawn_phantoms false|spawn_patrols false|spawn_wandering_traders false|advance_time false|advance_weather false|random_tick_speed 0|mob_griefing false|keep_inventory true|immediate_respawn true|locator_bar false|show_advancement_messages false|show_death_messages true|fire_spread_radius_around_player 0|respawn_radius 0'.split('|')
START=['item replace entity @s armor.chest with '+f'iron_chestplate[{E(protection=2,unbreaking=2)},{TR("resin","coast")}]','item replace entity @s armor.legs with '+f'iron_leggings[{E(protection=2,unbreaking=2)},{TR("resin","coast")}]','item replace entity @s armor.feet with '+f'iron_boots[{E(protection=2,unbreaking=2,feather_falling=4)},{TR("resin","coast")}]']+['give @s '+x for x in(f'iron_sword[{E(sharpness=2)}]','iron_axe','iron_pickaxe',f'bow[{E(power=1)}]','water_bucket','golden_apple 5','cooked_beef 32','torch 32','cobblestone 64','arrow 32')]
W('setup',['scoreboard players set #setup myth 1','tag @a remove ashen','tag @s add ashen','tag @s remove npc']+['gamerule '+r for r in RULE]+['recipe give @s *']+[f'vexbot settings {s}' for s in SET]+['vexbot difficulty preset medium','function myth:teams','function myth:town/paths','setworldspawn -482 68 90 0 0','spawnpoint @s -482 68 90','difficulty normal','time set 13100','scoreboard players set #day myth 13300']+['tp @s -482 68 90 0 0']+once('#start',*START)+['function myth:town/on','function myth:build/vault','title @s times 10 90 20','title @s subtitle {text:"Press G, then Start the story",color:"gray"}','title @s title {text:"KINGSFALL",color:"dark_red",bold:true}'])
W('build/vault',['kill @e[tag=crownmace]','summon item_display -481.5 80.1 -47.5 {Tags:["crownmace"],item:{id:"minecraft:mace",components:{"minecraft:enchantment_glint_override":true}},item_display:"fixed",brightness:{sky:15,block:15},billboard:"fixed",transformation:{translation:[0f,0f,0f],scale:[2.2f,2.2f,2.2f],left_rotation:[0f,0f,0.3827f,0.9239f],right_rotation:[0f,0f,0f,1f]}}'])
W('load',[f'scoreboard objectives add {o}' for o in('myth dummy','once dummy','fresh dummy','lt dummy','leap dummy','stuck dummy','director trigger','died deathCount')]+['scoreboard players set #back myth 1','scoreboard players set #24 myth 24000'])
# world opened again: bots do not survive a restart, so rebuild the town and the current chapter around you
W('back',['scoreboard players set #back myth 0']+[f'vexbot settings {s}' for s in SET]+['function myth:teams','function myth:town/on','execute if score #st myth matches 1..13 run schedule function myth:back2 50t replace','execute if score #st myth matches 9..13 run kill @e[tag=crownmace]'])
W('back2',['scoreboard players set #re myth 1','function myth:cur'])
W('cur',[f'execute if score #st myth matches {i} run return run function myth:s{i}/prep' for i in ST])
W('retry',['vexbot attack stop Nobody','execute as @a[tag=foe] run vexbot kill @s',PEACE,'scoreboard players set #re myth 1','function myth:cur'])
W('died',['scoreboard players set @s died 0','execute if score #st myth matches 1..13 run function myth:retry'])
W('retake',['execute unless score #st myth matches 1..13 run return 0']+[f'execute if score #st myth matches {i} run tp {ME} {s["cp"][0]} {s["cp"][1]} {s["cp"][2]}' for i,s in ST.items()]+['function myth:retry'])
W('skip',[f'execute if score #st myth matches {i} run return run function myth:s{i+1}/prep' for i in ST if i+1 in ST])
for i,s in ST.items(): W(f'jump/{i}',['execute as @a[tag=npc] run vexbot attack stop @s','scoreboard players set #re myth 0',f'tp {ME} {s["cp"][0]} {s["cp"][1]} {s["cp"][2]}',f'function myth:s{i}/prep']+([f'time set {[13100,13500,700,5000,11000,5000,8000,12500,23300,23300,5000,12300,23400][i-1]}']))
W('clock',['execute store result score #now myth run time query daytime','scoreboard players operation #dd myth = #day myth','scoreboard players operation #dd myth -= #now myth','scoreboard players operation #dd myth %= #24 myth','execute if score #dd myth matches 40..23000 run time add 16','execute if score #dd myth matches 9000..23000 run time add 14'])
W('slow',['scoreboard players set #sl myth 0',f'execute if score #st myth matches 4 as {ME} at @s if entity @s[y=-64,dy=112] run gamerule spawn_mobs true',f'execute as {ME} at @s if entity @s[y=50,dy=300] run gamerule spawn_mobs false',f'execute as {ME} at @s if entity @s[y=50,dy=300] run kill @e[type=#myth:hostile,distance=..90]',
 # nobody may keep a grudge between scenes
 'execute if score #fight myth matches 0 as @a[tag=npc] run vexbot attack stop @s','execute if score #fight myth matches 0 run team join pals @a[tag=npc]',f'team join pals {ME}',
 # a companion who falls too far behind catches up, but only out of your sight
 f'execute if score #fo myth matches 1 if entity notpip as {ME} at @s unless entity @a[name=notpip,distance=..38] rotated ~ 0 positioned ^ ^ ^-7 if block ~ ~ ~ #minecraft:air if block ~ ~1 ~ #minecraft:air unless block ~ ~-1 ~ #minecraft:air run tp notpip ~ ~ ~',
 'execute if score #fight myth matches 0 if score #st myth matches 1..5 run scoreboard players add #am myth 1','execute if score #am myth matches 14.. if score #ph myth matches ..0 run function myth:amb'])
jw('myth/tags/entity_type/hostile.json',{"values":["#minecraft:zombies","#minecraft:skeletons","minecraft:creeper","minecraft:spider","minecraft:enderman","minecraft:witch","minecraft:slime","minecraft:breeze"]})
tick=['execute unless score #setup myth matches 1 as @a[limit=1,sort=arbitrary] at @s if loaded ~ ~ ~ run function myth:setup','scoreboard players enable @a director','execute as @a[scores={director=1..}] run function myth:pick',f'execute if score #setup myth matches 1 if score #back myth matches 1 if entity {ME} run scoreboard players add #bk myth 1','execute if score #bk myth matches 40.. run function myth:back0',
 'execute as @e[tag=crownmace] at @s run tp @s ~ ~ ~ ~2 ~',f'execute as {ME} if score @s died matches 1.. run function myth:died','execute if score #st myth matches 1..13 run function myth:clock','scoreboard players add #sl myth 1','execute if score #sl myth matches 20.. run function myth:slow','execute if score #ph myth matches 1 run scoreboard players add #t myth 1']+[f'execute as @e[type=item,tag=gift] at @s facing entity {ME} eyes run tp @s ^ ^ ^0.5','execute if score #boss myth matches 1 if entity Nobody run function myth:boss/tick']+[f'execute if score #st myth matches {i} run return run function myth:s{i}/tick' for i in ST]
W('back0',['scoreboard players set #bk myth 0','function myth:back'])
W('tick',tick); jw('minecraft/tags/function/tick.json',{"values":["myth:tick"]}); jw('minecraft/tags/function/load.json',{"values":["myth:load"]})
open(f'{F}/setup.mcfunction','a').write('scoreboard players set #back myth 0\n')
# no recipe or advancement pop-ups on screen
mc=json.load(open(D+'/pack.mcmeta')) if os.path.exists(D+'/pack.mcmeta') else {"pack":{"description":"MYTH","min_format":94,"max_format":94}}
mc['filter']={"block":[{"namespace":"minecraft","path":"advancement/.*"}]}; json.dump(mc,open(D+'/pack.mcmeta','w'),indent=1)
# backup gear, only when asked for in the menu. Adds, never replaces
BG={1:[],4:['pip'],5:['oddly','pip'],7:['pip','myth','kitd'],9:['pip','myth','kitd','oddly2'],12:['myth','kitd','sable','oddly2','wings']}
gift('kitd',D_LEGS,D_BOOTS); gift('heal2',hp(3))
W('backup',['give @s cooked_beef 32','give @s golden_apple 6','loot give @s loot myth:heal2']+[f'execute if score #st myth matches {a}..{b-1} run loot give @s loot myth:{g}' for a,b in zip(BG,list(BG)[1:]+[99]) for g in BG[a]])
# ---------------- G menu
btn=lambda l,c,wd=200:{"label":l,"width":wd,"action":{"type":"minecraft:run_command","command":c}}; sh=lambda l,d,wd=200:{"label":l,"width":wd,"action":{"type":"minecraft:show_dialog","dialog":d}}
tx=lambda *t:[{"type":"minecraft:plain_message","contents":x,"width":320} for x in t]
U=[(1,'Start the story','execute unless score #st myth matches 1..13 run function myth:begin'),(2,'What do I do now?','function myth:now'),(3,'Retake this chapter','function myth:retake'),(4,'Skip to the next chapter','function myth:skip'),
 (11,'Heal me','function myth:heal'),(12,'Backup gear for this chapter','function myth:backup'),(13,'Everyone calm down','function myth:peace'),(14,'Clear sky','weather clear'),(15,'Storm','weather thunder'),(16,'Fix castle','function myth:build/castle'),(17,'Fix town','function myth:build/town'),(18,'Fix arena','function myth:build/arena'),(19,'Fix tower','function myth:build/fall'),(22,'Fewer people (more fps)','function myth:few'),(5,'Show the lines as text: on or off','function myth:text'),(6,'My own voice: on or off','function myth:mute'),(20,'Spectator','gamemode spectator @s'),(21,'Survival','gamemode survival @s')]
W('text',['execute store success score #x myth if score #pr once matches 1','execute if score #x myth matches 0 run scoreboard players set #pr once 1','execute if score #x myth matches 1 run scoreboard players set #pr once 0','execute if score #x myth matches 0 run title @s actionbar "Text on. Turn it off before you record"','execute if score #x myth matches 1 run title @s actionbar "Text off"']); W('mute',['execute store success score #x myth if score #mute once matches 1','execute if score #x myth matches 0 run scoreboard players set #mute once 1','execute if score #x myth matches 1 run scoreboard players set #mute once 0','execute if score #x myth matches 0 run title @s actionbar "Your own lines are off"','execute if score #x myth matches 1 run title @s actionbar "Your own lines are on"']); W('few',['scoreboard players set #few once 1','vexbot crowd clear']); W('begin',['time set 13100','function myth:s1/prep']); W('heal',['effect give @s minecraft:instant_health 1 10 true','effect give @s minecraft:saturation 3 10 true'])
W('now',['execute unless score #st myth matches 1..13 run return run dialog show @s myth:goal_0']+[f'execute if score #st myth matches {i} run return run dialog show @s myth:goal_{i}' for i in ST])
W('pick',['scoreboard players operation #p myth = @s director','scoreboard players set @s director 0','scoreboard players enable @s director']+[f'execute if score #p myth matches {i} run {c}' for i,_,c in U]+[f'execute if score #p myth matches {100+i} run function myth:jump/{i}' for i in ST])
L={i:l for i,l,_ in U}; tb=lambda i,wd=200:btn(L[i],f'trigger director set {i}',wd)
jw('myth/dialog/director.json',{"type":"minecraft:multi_action","title":"MYTH","pause":False,"columns":1,"after_action":"close","body":tx("Start once. After that the story runs by itself, just play."),"actions":[tb(1),tb(2),tb(3),tb(4),tb(5),tb(6),sh('Chapters','myth:chapters'),sh('Tools','myth:tools')]})
jw('myth/dialog/tools.json',{"type":"minecraft:multi_action","title":"Tools","pause":False,"columns":2,"after_action":"close","actions":[tb(i) for i,_,_ in U if i>10]+[sh('Back','myth:director')]})
jw('myth/dialog/chapters.json',{"type":"minecraft:multi_action","title":"Chapters","pause":False,"columns":2,"after_action":"close","body":tx("This moves you to that chapter. It does not touch your items."),"actions":[btn(f'{i}. {s["name"]}',f'trigger director set {100+i}') for i,s in ST.items()]+[sh('Back','myth:director')]})
jw('myth/dialog/goal_0.json',{"type":"minecraft:notice","title":"MYTH","pause":False,"body":tx("Press G, then Start the story."),"action":{"label":"OK","width":150}})
for i,s in ST.items(): jw(f'myth/dialog/goal_{i}.json',{"type":"minecraft:notice","title":f'{i}. {s["name"]}',"pause":False,"body":tx(s['goal']),"action":{"label":"OK","width":150}})
jw('minecraft/tags/dialog/quick_actions.json',{"values":["myth:director"]}); jw('minecraft/tags/dialog/pause_screen_additions.json',{"values":["myth:director"]})
print(len(ST),'chapters',sum(len(f) for _,_,f in os.walk(F)),'functions')
W('post',['setblock ~ ~ ~ minecraft:spruce_fence','setblock ~ ~1 ~ minecraft:spruce_fence','setblock ~ ~2 ~ minecraft:lantern'])

os.makedirs('/home/claude/myth/vo',exist_ok=True); json.dump(VO,open('/home/claude/myth/vo/lines.json','w'),indent=0)
print(len(VO),'lines,',sum(dur(*q) for q in VO.values())//20,'s of talking,',sum(1 for i in VO if i not in DUR),'not recorded yet')
