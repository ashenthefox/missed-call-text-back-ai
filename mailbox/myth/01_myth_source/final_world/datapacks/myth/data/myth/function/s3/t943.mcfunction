execute unless score #oddly once matches 1 run execute at Oddly facing entity @a[tag=ashen,limit=1] eyes run loot spawn ^ ^1.3 ^0.8 loot myth:oddly
execute unless score #oddly once matches 1 run execute at Oddly as @e[type=item,distance=..3] run tag @s add gift
execute unless score #oddly once matches 1 run execute at Oddly run playsound minecraft:entity.item.pickup player @a ~ ~ ~ 0.8 0.8
scoreboard players set #oddly once 1
function myth:v/oddly_5a638e
