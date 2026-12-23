scoreboard players set #ph myth -2
execute unless entity SableKnight run scoreboard players set SableKnight fresh 1
scoreboard players set SableKnight fresh 1
execute if entity SableKnight run vexbot path stop SableKnight
execute if entity SableKnight run vexbot attack stop SableKnight
execute if entity SableKnight run tp SableKnight -612 71 88 180 0
execute unless entity SableKnight run vexbot spawn SableKnight -612 71 88
execute unless entity Oddly run scoreboard players set Oddly fresh 1
scoreboard players set Oddly fresh 1
execute if entity Oddly run vexbot path stop Oddly
execute if entity Oddly run vexbot attack stop Oddly
execute if entity Oddly run tp Oddly -612 71 91 180 0
execute unless entity Oddly run vexbot spawn Oddly -612 71 91
schedule function myth:s13/gear 35t replace
