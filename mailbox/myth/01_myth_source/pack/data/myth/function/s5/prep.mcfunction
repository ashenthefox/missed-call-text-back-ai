function myth:peace
scoreboard players set #st myth 5
scoreboard players set #ph myth -2
scoreboard players set #t myth 0
scoreboard players set #k myth 0
spawnpoint @a[tag=ashen,limit=1] -594 65 66
scoreboard players set #day myth 12500
execute as @a[tag=ashen,limit=1] run vexbot follow notpip @s
scoreboard players set #fo myth 1
function myth:s5/cast
