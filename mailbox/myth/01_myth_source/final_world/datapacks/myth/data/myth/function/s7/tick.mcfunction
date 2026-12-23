execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s if entity @s run function myth:s7/go
execute if score #k myth matches 0 if score #t myth matches 60 run function myth:s7/leave
execute if score #k myth matches 0 if score #t myth matches 220.. run function myth:s7/w0
execute if score #k myth matches 1 if score #t myth matches 60.. unless entity @a[tag=foe] run function myth:s7/d0
execute if score #k myth matches 3 if score #t myth matches 60.. unless entity @a[tag=foe] run function myth:s7/d1
execute if score #k myth matches 5 if score #t myth matches 60.. unless entity @a[tag=foe] run function myth:s7/d2
execute if score #k myth matches 2 if score #t myth matches 420.. run function myth:s7/w1
execute if score #k myth matches 4 if score #t myth matches 460.. run function myth:s7/w2
execute if score #fight myth matches 1 if score #t myth matches 500.. run function myth:s7/near
