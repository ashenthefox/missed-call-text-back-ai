scoreboard players set #sl myth 0
execute if score #st myth matches 4 as @a[tag=ashen,limit=1] at @s if entity @s[y=-64,dy=112] run gamerule spawn_mobs true
execute as @a[tag=ashen,limit=1] at @s if entity @s[y=50,dy=300] run gamerule spawn_mobs false
execute as @a[tag=ashen,limit=1] at @s if entity @s[y=50,dy=300] run kill @e[type=#myth:hostile,distance=..90]
execute if score #fight myth matches 0 as @a[tag=npc] run vexbot attack stop @s
execute if score #fight myth matches 0 run team join pals @a[tag=npc]
team join pals @a[tag=ashen,limit=1]
execute if score #fo myth matches 1 if entity notpip as @a[tag=ashen,limit=1] at @s unless entity @a[name=notpip,distance=..38] rotated ~ 0 positioned ^ ^ ^-7 if block ~ ~ ~ #minecraft:air if block ~ ~1 ~ #minecraft:air unless block ~ ~-1 ~ #minecraft:air run tp notpip ~ ~ ~
execute if score #fight myth matches 0 if score #st myth matches 1..5 run scoreboard players add #am myth 1
execute if score #am myth matches 14.. if score #ph myth matches ..0 run function myth:amb
