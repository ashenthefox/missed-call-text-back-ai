execute store success score #x myth if score #mute once matches 1
execute if score #x myth matches 0 run scoreboard players set #mute once 1
execute if score #x myth matches 1 run scoreboard players set #mute once 0
execute if score #x myth matches 0 run title @s actionbar "Your own lines are off"
execute if score #x myth matches 1 run title @s actionbar "Your own lines are on"
