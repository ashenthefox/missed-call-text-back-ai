execute unless score #st myth matches 7 run return 0
execute as LeofricIsHere run function myth:gear/guard_elite
vexbot nick LeofricIsHere LeofricIsHere guard
scoreboard players set LeofricIsHere lt 7
vexbot difficulty player LeofricIsHere preset medium
execute as Sir_Nugget run function myth:gear/guard_elite
vexbot nick Sir_Nugget Sir_Nugget guard
scoreboard players set Sir_Nugget lt 8
vexbot difficulty player Sir_Nugget preset medium
execute as Vexley run function myth:gear/patrol_b
vexbot nick Vexley Vexley guard
scoreboard players set Vexley lt 9
vexbot difficulty player Vexley preset medium
tag LeofricIsHere add foe
team join foes LeofricIsHere
vexbot attack @a LeofricIsHere
tag Sir_Nugget add foe
team join foes Sir_Nugget
vexbot attack @a Sir_Nugget
tag Vexley add foe
team join foes Vexley
vexbot attack @a Vexley
scoreboard players set #fight myth 1
schedule function myth:s7/h2 45t replace
