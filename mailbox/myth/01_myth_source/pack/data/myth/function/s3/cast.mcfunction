scoreboard players set #ph myth -2
function myth:town/gather
execute unless entity KingVarro run scoreboard players set KingVarro fresh 1
scoreboard players set KingVarro fresh 1
execute if entity KingVarro run vexbot path stop KingVarro
execute if entity KingVarro run vexbot attack stop KingVarro
execute if entity KingVarro run tp KingVarro -482 70 46 0 0
execute unless entity KingVarro run vexbot spawn KingVarro -482 70 46
execute unless entity SableKnight run scoreboard players set SableKnight fresh 1
scoreboard players set SableKnight fresh 1
execute if entity SableKnight run vexbot path stop SableKnight
execute if entity SableKnight run vexbot attack stop SableKnight
execute if entity SableKnight run tp SableKnight -478 70 47 0 0
execute unless entity SableKnight run vexbot spawn SableKnight -478 70 47
execute unless entity Halricc run scoreboard players set Halricc fresh 1
scoreboard players set Halricc fresh 1
execute if entity Halricc run vexbot path stop Halricc
execute if entity Halricc run vexbot attack stop Halricc
execute if entity Halricc run tp Halricc -490 68 51 0 0
execute unless entity Halricc run vexbot spawn Halricc -490 68 51
execute unless entity xBrannoc run scoreboard players set xBrannoc fresh 1
scoreboard players set xBrannoc fresh 1
execute if entity xBrannoc run vexbot path stop xBrannoc
execute if entity xBrannoc run vexbot attack stop xBrannoc
execute if entity xBrannoc run tp xBrannoc -485 68 51 0 0
execute unless entity xBrannoc run vexbot spawn xBrannoc -485 68 51
execute unless entity Osmund77 run scoreboard players set Osmund77 fresh 1
scoreboard players set Osmund77 fresh 1
execute if entity Osmund77 run vexbot path stop Osmund77
execute if entity Osmund77 run vexbot attack stop Osmund77
execute if entity Osmund77 run tp Osmund77 -479 68 51 0 0
execute unless entity Osmund77 run vexbot spawn Osmund77 -479 68 51
execute unless entity WulfWasHere run scoreboard players set WulfWasHere fresh 1
scoreboard players set WulfWasHere fresh 1
execute if entity WulfWasHere run vexbot path stop WulfWasHere
execute if entity WulfWasHere run vexbot attack stop WulfWasHere
execute if entity WulfWasHere run tp WulfWasHere -474 68 51 0 0
execute unless entity WulfWasHere run vexbot spawn WulfWasHere -474 68 51
execute unless entity Oddly run scoreboard players set Oddly fresh 1
scoreboard players set Oddly fresh 1
execute if entity Oddly run vexbot path stop Oddly
execute if entity Oddly run vexbot attack stop Oddly
execute if entity Oddly run tp Oddly -473 68 61 120 0
execute unless entity Oddly run vexbot spawn Oddly -473 68 61
schedule function myth:s3/gear 35t replace
