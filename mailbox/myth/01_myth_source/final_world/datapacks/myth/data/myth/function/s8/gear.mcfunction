execute unless score #st myth matches 8 run return 0
execute if score notpip fresh matches 1 run function myth:act/notpip_m625_67_33_pip
team join pals notpip
scoreboard players set notpip lt 0
scoreboard players set #ph myth 0
schedule function myth:s8/gear2 10t replace
