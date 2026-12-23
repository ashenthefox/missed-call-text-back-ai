scoreboard players set #pit once 1
function myth:peace
scoreboard players set #k myth 2
scoreboard players set #t myth 5000
execute unless items entity @a[tag=ashen,limit=1] container.* minecraft:mace[minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] at @e[tag=npos,limit=1] run loot spawn ~ ~0.6 ~ loot myth:myth
execute at @e[tag=npos,limit=1] run particle minecraft:gust_emitter_large ~ ~1 ~
