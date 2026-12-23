execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s if entity @s run function myth:s13/go
execute if score #k myth matches 0 if score #t myth matches 21.. unless entity @a[tag=ashen,x=-660,y=60,z=36,dx=70,dy=34,dz=60] run scoreboard players set #t myth 21
execute if score #k myth matches 0 if score #t myth matches 60.. as @e[type=item] at @s if block ~ ~ ~ minecraft:lava if items entity @s contents minecraft:mace[!minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] run function myth:s13/burnt
execute if score #ph myth matches 1 if score #t myth matches 1 run function myth:s13/t1
execute if score #ph myth matches 1 if score #t myth matches 20 run function myth:s13/t20
execute if score #ph myth matches 1 if score #t myth matches 30 run function myth:s13/t30
execute if score #ph myth matches 1 if score #t myth matches 53 run function myth:s13/t53
execute if score #ph myth matches 1 if score #t myth matches 99 run function myth:s13/t99
execute if score #ph myth matches 1 if score #t myth matches 126 run function myth:s13/t126
execute if score #ph myth matches 1 if score #t myth matches 178 run function myth:s13/t178
execute if score #ph myth matches 1 if score #t myth matches 5060 run function myth:s13/t5060
execute if score #ph myth matches 1 if score #t myth matches 5148 run function myth:s13/t5148
execute if score #ph myth matches 1 if score #t myth matches 5225 run function myth:s13/t5225
execute if score #ph myth matches 1 if score #t myth matches 5390 run function myth:s13/t5390
