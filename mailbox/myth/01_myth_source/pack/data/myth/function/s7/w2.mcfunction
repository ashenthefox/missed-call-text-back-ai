scoreboard players set #k myth 5
scoreboard players set #t myth -45
function myth:s7/find
vexbot kill LeofricIsHere
vexbot kill Sir_Nugget
vexbot kill Vexley
execute at @e[tag=wp,limit=1] positioned ~-1.5 ~ ~ run vexbot spawn LeofricIsHere ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~0.0 ~ ~ run vexbot spawn Sir_Nugget ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~1.5 ~ ~ run vexbot spawn Vexley ~ ~ ~
schedule function myth:s7/g2 35t replace
