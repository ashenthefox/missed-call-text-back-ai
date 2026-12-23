execute if score #ph myth matches -1 as @a[tag=ashen,limit=1] at @s positioned -428 65 97 if entity @s[distance=..70] run function myth:s6/cast
execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s positioned -428 65 97 if entity @s[distance=..12] run function myth:s6/go
execute if score #k myth matches 1 at Nobody run tp @e[tag=npos,limit=1] ~ ~ ~
execute if score #k myth matches 1 unless entity Nobody run function myth:s6/won
execute if score #k myth matches 2 if score #t myth matches 5150.. if items entity @a[tag=ashen,limit=1] container.* minecraft:mace[minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] run function myth:s6/king
execute if score #k myth matches 2 if score #t myth matches 5700.. run function myth:s6/king
execute if score #k myth matches 4 as @a[tag=ashen,limit=1] at @s positioned -428 65 97 unless entity @s[distance=..27] run function myth:s7/prep
execute if score #k myth matches 4 unless entity @a[tag=foe] run function myth:s7/prep
execute if score #ph myth matches 1 if score #t myth matches 30 run function myth:s6/t30
execute if score #ph myth matches 1 if score #t myth matches 93 run function myth:s6/t93
execute if score #ph myth matches 1 if score #t myth matches 125 run function myth:s6/t125
execute if score #ph myth matches 1 if score #t myth matches 179 run function myth:s6/t179
execute if score #ph myth matches 1 if score #t myth matches 215 run function myth:s6/t215
execute if score #ph myth matches 1 if score #t myth matches 252 run function myth:s6/t252
execute if score #ph myth matches 1 if score #t myth matches 310 run function myth:s6/t310
execute if score #ph myth matches 1 if score #t myth matches 330 run function myth:s6/t330
execute if score #ph myth matches 1 if score #t myth matches 355 run function myth:s6/t355
execute if score #ph myth matches 1 if score #t myth matches 366 run function myth:s6/t366
execute if score #ph myth matches 1 if score #t myth matches 430 run function myth:s6/t430
execute if score #ph myth matches 1 if score #t myth matches 5040 run function myth:s6/t5040
execute if score #ph myth matches 1 if score #t myth matches 5064 run function myth:s6/t5064
execute if score #ph myth matches 1 if score #t myth matches 5102 run function myth:s6/t5102
execute if score #ph myth matches 1 if score #t myth matches 6012 run function myth:s6/t6012
execute if score #ph myth matches 1 if score #t myth matches 6053 run function myth:s6/t6053
execute if score #ph myth matches 1 if score #t myth matches 6101 run function myth:s6/t6101
execute if score #ph myth matches 1 if score #t myth matches 6143 run function myth:s6/t6143
execute if score #ph myth matches 1 if score #t myth matches 6201 run function myth:s6/t6201
execute if score #ph myth matches 1 if score #t myth matches 6237 run function myth:s6/t6237
execute if score #ph myth matches 1 if score #t myth matches 6241 run function myth:s6/t6241
execute if score #ph myth matches 1 if score #t myth matches 6311 run function myth:s6/t6311
execute if score #ph myth matches 1 if score #t myth matches 6372 run function myth:s6/t6372
execute if score #ph myth matches 1 if score #t myth matches 6435 run function myth:s6/t6435
execute if score #ph myth matches 1 if score #t myth matches 6472 run function myth:s6/t6472
execute if score #ph myth matches 1 if score #t myth matches 6541 run function myth:s6/t6541
execute if score #ph myth matches 1 if score #t myth matches 6564 run function myth:s6/t6564
execute if score #ph myth matches 1 if score #t myth matches 6607 run function myth:s6/t6607
execute if score #ph myth matches 1 if score #t myth matches 6635 run function myth:s6/t6635
execute if score #ph myth matches 1 if score #t myth matches 6697 run function myth:s6/t6697
execute if score #ph myth matches 1 if score #t myth matches 6698 run function myth:s6/t6698
execute if score #boss myth matches 1 store result score #php myth run data get entity @a[tag=ashen,limit=1] Health
execute if score #pc myth matches 1.. run scoreboard players remove #pc myth 1
execute if score #boss myth matches 1 if entity notpip if score #php myth matches ..8 unless score #pc myth matches 1.. run function myth:s6/heal
execute if score #k myth matches 1 if score #t myth matches 4000..4990 run scoreboard players set #t myth 3000
