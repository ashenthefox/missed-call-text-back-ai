scoreboard players set #t myth 60
function myth:s7/find
execute as @a[tag=foe] at @s unless entity @a[tag=ashen,distance=..16] run tp @s @e[tag=wp,limit=1]
