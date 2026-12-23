execute unless entity @a[tag=ashen,limit=1,predicate=myth:ground] run return run scoreboard players set #b myth 39
execute unless entity @a[name=Nobody,predicate=myth:ground] run return run scoreboard players set #b myth 42
vexbot attack stop Nobody
execute as Nobody at @s facing entity @a[tag=ashen,limit=1] feet rotated ~ 0 run tp @s ~ ~0.1 ~ ~ 0
scoreboard players set Nobody leap 1
execute at Nobody run playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 2 0.8
execute at Nobody run particle minecraft:gust_emitter_large ~ ~ ~
