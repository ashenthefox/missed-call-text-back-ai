execute unless score #st myth matches 7 run return 0
execute as Thaddeuss run function myth:gear/patrol_c
vexbot nick Thaddeuss Thaddeuss guard
scoreboard players set Thaddeuss lt 4
vexbot difficulty player Thaddeuss preset medium
execute as MileHighMax run function myth:gear/patrol_b
vexbot nick MileHighMax MileHighMax guard
scoreboard players set MileHighMax lt 5
vexbot difficulty player MileHighMax preset medium
execute as Brandtt run function myth:gear/patrol_b
vexbot nick Brandtt Brandtt guard
scoreboard players set Brandtt lt 6
vexbot difficulty player Brandtt preset medium
tag Thaddeuss add foe
team join foes Thaddeuss
vexbot attack @a Thaddeuss
tag MileHighMax add foe
team join foes MileHighMax
vexbot attack @a MileHighMax
tag Brandtt add foe
team join foes Brandtt
vexbot attack @a Brandtt
scoreboard players set #fight myth 1
schedule function myth:s7/h1 45t replace
