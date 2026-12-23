execute unless score #st myth matches 7 run return 0
execute as Aldwynn run function myth:gear/patrol_a
vexbot nick Aldwynn Aldwynn guard
scoreboard players set Aldwynn lt 1
vexbot difficulty player Aldwynn preset easy
execute as RustyPike run function myth:gear/patrol_b
vexbot nick RustyPike RustyPike guard
scoreboard players set RustyPike lt 2
vexbot difficulty player RustyPike preset easy
execute as Corvinus_ run function myth:gear/patrol_b
vexbot nick Corvinus_ Corvinus_ guard
scoreboard players set Corvinus_ lt 3
vexbot difficulty player Corvinus_ preset easy
tag Aldwynn add foe
team join foes Aldwynn
vexbot attack @a Aldwynn
tag RustyPike add foe
team join foes RustyPike
vexbot attack @a RustyPike
tag Corvinus_ add foe
team join foes Corvinus_
vexbot attack @a Corvinus_
scoreboard players set #fight myth 1
schedule function myth:s7/h0 45t replace
