scoreboard players set #ph myth 1
scoreboard players set #t myth 0
execute if score #re myth matches 1 run scoreboard players set #t myth 290
execute if score #re myth matches 1 if score #pit once matches 1 run function myth:s6/king
scoreboard players set #re myth 0
