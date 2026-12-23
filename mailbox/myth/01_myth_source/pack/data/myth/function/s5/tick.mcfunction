execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s positioned -608 68 36 if entity @s[distance=..6.5] run function myth:s5/go
execute if score #ph myth matches 1 if score #t myth matches 1 run function myth:s5/t1
execute if score #ph myth matches 1 if score #t myth matches 40 run function myth:s5/t40
execute if score #ph myth matches 1 if score #t myth matches 102 run function myth:s5/t102
execute if score #ph myth matches 1 if score #t myth matches 193 run function myth:s5/t193
execute if score #ph myth matches 1 if score #t myth matches 222 run function myth:s5/t222
execute if score #ph myth matches 1 if score #t myth matches 1000 run function myth:s5/t1000
execute if score #ph myth matches 1 if score #t myth matches 1058 run function myth:s5/t1058
execute if score #ph myth matches 1 if score #t myth matches 1106 run function myth:s5/t1106
execute if score #ph myth matches 1 if score #t myth matches 1188 run function myth:s5/t1188
execute if score #ph myth matches 1 if score #t myth matches 1224 run function myth:s5/t1224
execute if score #ph myth matches 1 if score #t myth matches 1282 run function myth:s5/t1282
execute if score #ph myth matches 1 if score #t myth matches 1376 run function myth:s5/t1376
execute if score #ph myth matches 1 if score #t myth matches 1410 run function myth:s5/t1410
execute if score #ph myth matches 1 if score #t myth matches 1479 run function myth:s5/t1479
execute if score #ph myth matches 1 if score #t myth matches 1499 run function myth:s5/t1499
execute if score #ph myth matches 1 if score #t myth matches 1524 run function myth:s5/t1524
execute if score #ph myth matches 1 if score #t myth matches 1535 run function myth:s5/t1535
execute if score #ph myth matches 1 if score #t myth matches 1613 run function myth:s5/t1613
execute if score #ph myth matches 1 if score #t myth matches 1671 run function myth:s5/t1671
execute if score #ph myth matches 1 if score #t myth matches 2359 run function myth:s5/t2359
execute if score #ph myth matches 1 if score #t myth matches 2426 run function myth:s5/t2426
execute if score #ph myth matches 1 if score #t myth matches 3109 run function myth:s5/t3109
execute if score #ph myth matches 1 if score #t myth matches 3169 run function myth:s5/t3169
execute if score #ph myth matches 1 if score #t myth matches 3219 run function myth:s5/t3219
execute if score #ph myth matches 1 if score #t myth matches 3246 run function myth:s5/t3246
execute if score #ph myth matches 1 if score #t myth matches 3317 run function myth:s5/t3317
execute if score #ph myth matches 1 if score #t myth matches 3380 run function myth:s5/t3380
execute if score #ph myth matches 1 if score #t myth matches 3479 run function myth:s5/t3479
execute if score #ph myth matches 1 if score #t myth matches 3579 run function myth:s5/t3579
execute if score #boss myth matches 1 store result score #php myth run data get entity @a[tag=ashen,limit=1] Health
execute if score #boss myth matches 1 if score #php myth matches ..7 if score #b myth matches 0.. run function myth:s5/mercy
execute if score #fight myth matches 1 if score #t myth matches 1669.. unless entity Nobody run scoreboard players set #t myth 3108
