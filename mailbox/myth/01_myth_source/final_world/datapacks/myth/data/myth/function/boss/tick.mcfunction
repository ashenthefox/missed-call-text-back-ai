scoreboard players add #b myth 1
execute if score #b myth matches 0 run vexbot attack @a Nobody
execute if score #b myth matches 45 run function myth:boss/leap
execute if score #b myth matches 46 run scoreboard players set Nobody leap 0
execute if score #b myth matches 62 run function myth:boss/aim
execute if score #b myth matches 63.. run function myth:boss/fall
