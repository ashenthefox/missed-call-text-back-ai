scoreboard players set #ph myth 1
scoreboard players set #t myth 0
execute if score #re myth matches 1 run scoreboard players operation #k myth = #wd myth
execute if score #re myth matches 1 run scoreboard players operation #k myth += #wd myth
scoreboard players set #re myth 0
