execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s positioned -482 68 119 if entity @s[distance=..12] run function myth:s11/go
execute if score #k myth matches 1 as @a[tag=ashen,limit=1] at @s positioned -482 74 10 if entity @s[distance=..11] run function myth:s11/start
execute if score #k myth matches 1 if score #t myth matches 4000..4990 run scoreboard players set #t myth 3000
execute if score #k myth matches 2 store result score #left myth if entity @a[tag=guard]
execute if score #k myth matches 2 if score #rf myth matches 0 store result score #reb myth if entity @a[tag=rebel]
execute if score #k myth matches 2 if score #rf myth matches 0 if score #left myth matches ..5 if score #reb myth matches ..6 run scoreboard players set #rf myth 2
execute if score #k myth matches 2 if score #rf myth matches 0 if score #left myth matches ..5 run function myth:s11/more
execute if score #k myth matches 2 if score #rf myth matches 2 if score #left myth matches ..1 run function myth:s11/won
execute if score #k myth matches 2 if score #t myth matches 8400..8900 run function myth:s11/won
execute if score #ph myth matches 1 if score #t myth matches 20 run function myth:s11/t20
execute if score #ph myth matches 1 if score #t myth matches 28 run function myth:s11/t28
execute if score #ph myth matches 1 if score #t myth matches 36 run function myth:s11/t36
execute if score #ph myth matches 1 if score #t myth matches 60 run function myth:s11/t60
execute if score #ph myth matches 1 if score #t myth matches 141 run function myth:s11/t141
execute if score #ph myth matches 1 if score #t myth matches 215 run function myth:s11/t215
execute if score #ph myth matches 1 if score #t myth matches 229 run function myth:s11/t229
execute if score #ph myth matches 1 if score #t myth matches 267 run function myth:s11/t267
execute if score #ph myth matches 1 if score #t myth matches 331 run function myth:s11/t331
execute if score #ph myth matches 1 if score #t myth matches 385 run function myth:s11/t385
execute if score #ph myth matches 1 if score #t myth matches 405 run function myth:s11/t405
execute if score #ph myth matches 1 if score #t myth matches 444 run function myth:s11/t444
execute if score #ph myth matches 1 if score #t myth matches 492 run function myth:s11/t492
execute if score #ph myth matches 1 if score #t myth matches 576 run function myth:s11/t576
execute if score #ph myth matches 1 if score #t myth matches 5000 run function myth:s11/t5000
execute if score #ph myth matches 1 if score #t myth matches 5040 run function myth:s11/t5040
execute if score #ph myth matches 1 if score #t myth matches 9000 run function myth:s11/t9000
execute if score #ph myth matches 1 if score #t myth matches 9050 run function myth:s11/t9050
execute if score #ph myth matches 1 if score #t myth matches 9109 run function myth:s11/t9109
execute if score #ph myth matches 1 if score #t myth matches 9163 run function myth:s11/t9163
execute if score #ph myth matches 1 if score #t myth matches 9223 run function myth:s11/t9223
execute if score #ph myth matches 1 if score #t myth matches 9258 run function myth:s11/t9258
execute if score #ph myth matches 1 if score #t myth matches 9328 run function myth:s11/t9328
