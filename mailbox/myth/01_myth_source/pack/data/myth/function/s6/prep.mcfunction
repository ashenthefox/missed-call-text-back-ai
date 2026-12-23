function myth:peace
scoreboard players set #st myth 6
scoreboard players set #ph myth -2
scoreboard players set #t myth 0
scoreboard players set #k myth 0
spawnpoint @a[tag=ashen,limit=1] -430 65 70
scoreboard players set #day myth 6000
execute as @a[tag=ashen,limit=1] run vexbot follow notpip @s
scoreboard players set #fo myth 1
scoreboard players set #ph myth -1
