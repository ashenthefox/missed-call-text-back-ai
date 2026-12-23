scoreboard players set #setup myth 1
tag @a remove ashen
tag @s add ashen
tag @s remove npc
gamerule send_command_feedback false
gamerule spawn_mobs false
gamerule spawn_phantoms false
gamerule spawn_patrols false
gamerule spawn_wandering_traders false
gamerule advance_time false
gamerule advance_weather false
gamerule random_tick_speed 0
gamerule mob_griefing false
gamerule keep_inventory true
gamerule immediate_respawn true
gamerule locator_bar false
gamerule show_advancement_messages false
gamerule show_death_messages true
gamerule fire_spread_radius_around_player 0
gamerule respawn_radius 0
recipe give @s *
vexbot settings silent on
vexbot settings stats off
vexbot settings tags off
vexbot settings voicelines off
vexbot settings botleaveondeath on
vexbot settings botdontleave off
vexbot settings autotarget on
vexbot settings targetplayers off
vexbot settings targetbots off
vexbot settings targetmobs on
vexbot settings revengemode off
vexbot settings waterbucketclutch off
vexbot settings pickuploot off
vexbot settings gotomining off
vexbot settings buildup off
vexbot settings usecobwebs off
vexbot settings carting off
vexbot settings botadvancements off
vexbot settings botspawnmobs off
vexbot settings crowdnametags off
vexbot settings wander off
vexbot difficulty preset medium
function myth:teams
function myth:town/paths
setworldspawn -482 68 90 0 0
spawnpoint @s -482 68 90
difficulty normal
time set 13100
scoreboard players set #day myth 13300
tp @s -482 68 90 0 0
execute unless score #start once matches 1 run item replace entity @s armor.chest with iron_chestplate[enchantments={"minecraft:protection":2,"minecraft:unbreaking":2},trim={material:"minecraft:resin",pattern:"minecraft:coast"}]
execute unless score #start once matches 1 run item replace entity @s armor.legs with iron_leggings[enchantments={"minecraft:protection":2,"minecraft:unbreaking":2},trim={material:"minecraft:resin",pattern:"minecraft:coast"}]
execute unless score #start once matches 1 run item replace entity @s armor.feet with iron_boots[enchantments={"minecraft:protection":2,"minecraft:unbreaking":2,"minecraft:feather_falling":4},trim={material:"minecraft:resin",pattern:"minecraft:coast"}]
execute unless score #start once matches 1 run give @s iron_sword[enchantments={"minecraft:sharpness":2}]
execute unless score #start once matches 1 run give @s iron_axe
execute unless score #start once matches 1 run give @s iron_pickaxe
execute unless score #start once matches 1 run give @s bow[enchantments={"minecraft:power":1}]
execute unless score #start once matches 1 run give @s water_bucket
execute unless score #start once matches 1 run give @s golden_apple 5
execute unless score #start once matches 1 run give @s cooked_beef 32
execute unless score #start once matches 1 run give @s torch 32
execute unless score #start once matches 1 run give @s cobblestone 64
execute unless score #start once matches 1 run give @s arrow 32
scoreboard players set #start once 1
function myth:town/on
function myth:build/vault
title @s times 10 90 20
title @s subtitle {text:"Press G, then Start the story",color:"gray"}
title @s title {text:"KINGSFALL",color:"dark_red",bold:true}
scoreboard players set #back myth 0
