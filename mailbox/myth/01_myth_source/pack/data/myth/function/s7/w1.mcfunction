scoreboard players set #k myth 3
scoreboard players set #t myth -45
function myth:s7/find
vexbot kill Thaddeuss
vexbot kill MileHighMax
vexbot kill Brandtt
execute at @e[tag=wp,limit=1] positioned ~-1.5 ~ ~ run vexbot spawn Thaddeuss ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~0.0 ~ ~ run vexbot spawn MileHighMax ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~1.5 ~ ~ run vexbot spawn Brandtt ~ ~ ~
schedule function myth:s7/g1 35t replace
