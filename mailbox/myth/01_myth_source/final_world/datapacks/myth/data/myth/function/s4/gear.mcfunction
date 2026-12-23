execute unless score #st myth matches 4 run return 0
execute if score notpip fresh matches 1 run function myth:act/notpip_m566_m3_m64_pip
team join pals notpip
scoreboard players set notpip lt 0
tag notpip add pal
scoreboard players set #ph myth 0
