scoreboard players set #ph myth -2
execute unless score #books once matches 1 run loot insert -605 68 36 loot myth:books
scoreboard players set #books once 1
execute unless entity notpip run scoreboard players set notpip fresh 1
scoreboard players set notpip fresh 1
execute if entity notpip run vexbot path stop notpip
execute if entity notpip run vexbot attack stop notpip
execute if entity notpip run tp notpip -625 67 33 -90 0
execute unless entity notpip run vexbot spawn notpip -625 67 33
schedule function myth:s8/gear 35t replace
