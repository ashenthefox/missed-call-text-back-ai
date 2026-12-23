scoreboard players set #k myth 1
scoreboard players set #t myth -45
function myth:s7/find
vexbot kill Aldwynn
vexbot kill RustyPike
vexbot kill Corvinus_
execute at @e[tag=wp,limit=1] positioned ~-1.5 ~ ~ run vexbot spawn Aldwynn ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~0.0 ~ ~ run vexbot spawn RustyPike ~ ~ ~
execute at @e[tag=wp,limit=1] positioned ~1.5 ~ ~ run vexbot spawn Corvinus_ ~ ~ ~
schedule function myth:s7/g0 35t replace
