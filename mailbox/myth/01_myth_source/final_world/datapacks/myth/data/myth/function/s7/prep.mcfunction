function myth:peace
scoreboard players set #st myth 7
scoreboard players set #ph myth -2
scoreboard players set #t myth 0
scoreboard players set #k myth 0
spawnpoint @a[tag=ashen,limit=1] -526 68 66
scoreboard players set #day myth 11600
execute unless score #re myth matches 1 run scoreboard players set #wd myth 0
function myth:s7/cast
