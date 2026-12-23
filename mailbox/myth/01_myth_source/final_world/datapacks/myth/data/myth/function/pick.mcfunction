scoreboard players operation #p myth = @s director
scoreboard players set @s director 0
scoreboard players enable @s director
execute if score #p myth matches 1 run execute unless score #st myth matches 1..13 run function myth:begin
execute if score #p myth matches 2 run function myth:now
execute if score #p myth matches 3 run function myth:retake
execute if score #p myth matches 4 run function myth:skip
execute if score #p myth matches 11 run function myth:heal
execute if score #p myth matches 12 run function myth:backup
execute if score #p myth matches 13 run function myth:peace
execute if score #p myth matches 14 run weather clear
execute if score #p myth matches 15 run weather thunder
execute if score #p myth matches 16 run function myth:build/castle
execute if score #p myth matches 17 run function myth:build/town
execute if score #p myth matches 18 run function myth:build/arena
execute if score #p myth matches 19 run function myth:build/fall
execute if score #p myth matches 22 run function myth:few
execute if score #p myth matches 5 run function myth:text
execute if score #p myth matches 6 run function myth:mute
execute if score #p myth matches 20 run gamemode spectator @s
execute if score #p myth matches 21 run gamemode survival @s
execute if score #p myth matches 101 run function myth:jump/1
execute if score #p myth matches 102 run function myth:jump/2
execute if score #p myth matches 103 run function myth:jump/3
execute if score #p myth matches 104 run function myth:jump/4
execute if score #p myth matches 105 run function myth:jump/5
execute if score #p myth matches 106 run function myth:jump/6
execute if score #p myth matches 107 run function myth:jump/7
execute if score #p myth matches 108 run function myth:jump/8
execute if score #p myth matches 109 run function myth:jump/9
execute if score #p myth matches 110 run function myth:jump/10
execute if score #p myth matches 111 run function myth:jump/11
execute if score #p myth matches 112 run function myth:jump/12
execute if score #p myth matches 113 run function myth:jump/13
