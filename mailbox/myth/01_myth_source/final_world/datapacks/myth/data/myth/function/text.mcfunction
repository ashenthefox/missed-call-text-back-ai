execute store success score #x myth if score #pr once matches 1
execute if score #x myth matches 0 run scoreboard players set #pr once 1
execute if score #x myth matches 1 run scoreboard players set #pr once 0
execute if score #x myth matches 0 run title @s actionbar "Text on. Turn it off before you record"
execute if score #x myth matches 1 run title @s actionbar "Text off"
