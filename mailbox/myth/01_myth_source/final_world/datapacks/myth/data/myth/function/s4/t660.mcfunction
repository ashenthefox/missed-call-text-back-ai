execute unless score #pip once matches 1 run execute at notpip facing entity @a[tag=ashen,limit=1] eyes run loot spawn ^ ^1.3 ^0.8 loot myth:pip
execute unless score #pip once matches 1 run execute at notpip as @e[type=item,distance=..3] run tag @s add gift
execute unless score #pip once matches 1 run execute at notpip run playsound minecraft:entity.item.pickup player @a ~ ~ ~ 0.8 0.8
scoreboard players set #pip once 1
execute as @a[tag=ashen,limit=1] run vexbot follow notpip @s
scoreboard players set #fo myth 1
