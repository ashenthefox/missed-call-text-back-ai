scoreboard players set #pc myth 340
execute at notpip run playsound minecraft:entity.splash_potion.throw player @a ~ ~ ~ 1 0.6
execute at @a[tag=ashen,limit=1] run summon minecraft:splash_potion ~ ~2.2 ~ {Item:{id:"minecraft:splash_potion",components:{"minecraft:potion_contents":{potion:"minecraft:strong_healing"}}}}
execute unless score #hs once matches 1 run function myth:v/notpip_4e59a7
scoreboard players set #hs once 1
