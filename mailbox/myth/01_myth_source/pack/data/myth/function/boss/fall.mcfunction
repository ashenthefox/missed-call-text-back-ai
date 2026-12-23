execute at Nobody run particle minecraft:small_gust ~ ~1.8 ~ 0.2 0.3 0.2 0 2
execute as Nobody at @s if entity @a[tag=ashen,limit=1,distance=..2.7] run return run function myth:boss/hit
execute if entity @a[name=Nobody,predicate=myth:ground] run return run function myth:boss/miss
execute if score #b myth matches 125.. run function myth:boss/miss
