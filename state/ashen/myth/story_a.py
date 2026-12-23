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
