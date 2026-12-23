scoreboard players set #ph myth -2
vexbot kill Nobody
kill @e[tag=npos]
summon marker -428 66 97 {Tags:["npos"]}
execute unless entity notpip run scoreboard players set notpip fresh 1
execute unless entity notpip run vexbot spawn notpip -430 65 71
schedule function myth:s6/gear 35t replace
