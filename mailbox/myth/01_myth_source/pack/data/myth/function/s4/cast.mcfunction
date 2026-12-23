scoreboard players set #ph myth -2
execute unless entity notpip run scoreboard players set notpip fresh 1
scoreboard players set notpip fresh 1
execute if entity notpip run vexbot path stop notpip
execute if entity notpip run vexbot attack stop notpip
execute if entity notpip run tp notpip -566 -3 -64 -90 0
execute unless entity notpip run vexbot spawn notpip -566 -3 -64
schedule function myth:s4/gear 35t replace
