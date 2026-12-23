execute unless score #setup myth matches 1 as @a[limit=1,sort=arbitrary] at @s if loaded ~ ~ ~ run function myth:setup
scoreboard players enable @a director
execute as @a[scores={director=1..}] run function myth:pick
execute if score #setup myth matches 1 if score #back myth matches 1 if entity @a[tag=ashen,limit=1] run scoreboard players add #bk myth 1
execute if score #bk myth matches 40.. run function myth:back0
execute as @e[tag=crownmace] at @s run tp @s ~ ~ ~ ~2 ~
execute as @a[tag=ashen,limit=1] if score @s died matches 1.. run function myth:died
execute if score #st myth matches 1..13 run function myth:clock
scoreboard players add #sl myth 1
execute if score #sl myth matches 20.. run function myth:slow
execute if score #ph myth matches 1 run scoreboard players add #t myth 1
execute as @e[type=item,tag=gift] at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ^ ^ ^0.5
execute if score #boss myth matches 1 if entity Nobody run function myth:boss/tick
execute if score #st myth matches 1 run return run function myth:s1/tick
execute if score #st myth matches 2 run return run function myth:s2/tick
execute if score #st myth matches 3 run return run function myth:s3/tick
execute if score #st myth matches 4 run return run function myth:s4/tick
execute if score #st myth matches 5 run return run function myth:s5/tick
execute if score #st myth matches 6 run return run function myth:s6/tick
execute if score #st myth matches 7 run return run function myth:s7/tick
execute if score #st myth matches 8 run return run function myth:s8/tick
execute if score #st myth matches 9 run return run function myth:s9/tick
execute if score #st myth matches 10 run return run function myth:s10/tick
execute if score #st myth matches 11 run return run function myth:s11/tick
execute if score #st myth matches 12 run return run function myth:s12/tick
execute if score #st myth matches 13 run return run function myth:s13/tick
