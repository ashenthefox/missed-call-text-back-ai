execute unless score #sable once matches 1 run execute at SableKnight facing entity @a[tag=ashen,limit=1] eyes run loot spawn ^ ^1.3 ^0.8 loot myth:sable
execute unless score #sable once matches 1 run execute at SableKnight as @e[type=item,distance=..3] run tag @s add gift
execute unless score #sable once matches 1 run execute at SableKnight run playsound minecraft:entity.item.pickup player @a ~ ~ ~ 0.8 0.8
scoreboard players set #sable once 1
