scoreboard players set #ph myth -2
function myth:town/gather
kill @e[tag=crownmace]
execute unless entity notpip run scoreboard players set notpip fresh 1
scoreboard players set notpip fresh 1
execute if entity notpip run vexbot path stop notpip
execute if entity notpip run vexbot attack stop notpip
execute if entity notpip run tp notpip -482 70 47 0 0
execute unless entity notpip run vexbot spawn notpip -482 70 47
execute unless entity KingVarro run scoreboard players set KingVarro fresh 1
scoreboard players set KingVarro fresh 1
execute if entity KingVarro run vexbot path stop KingVarro
execute if entity KingVarro run vexbot attack stop KingVarro
execute if entity KingVarro run tp KingVarro -482 70 43 0 0
execute unless entity KingVarro run vexbot spawn KingVarro -482 70 43
execute unless entity SableKnight run scoreboard players set SableKnight fresh 1
scoreboard players set SableKnight fresh 1
execute if entity SableKnight run vexbot path stop SableKnight
execute if entity SableKnight run vexbot attack stop SableKnight
execute if entity SableKnight run tp SableKnight -477 70 45 0 0
execute unless entity SableKnight run vexbot spawn SableKnight -477 70 45
execute unless entity TheGrimsby run scoreboard players set TheGrimsby fresh 1
scoreboard players set TheGrimsby fresh 1
execute if entity TheGrimsby run vexbot path stop TheGrimsby
execute if entity TheGrimsby run vexbot attack stop TheGrimsby
execute if entity TheGrimsby run tp TheGrimsby -492 68 51 0 0
execute unless entity TheGrimsby run vexbot spawn TheGrimsby -492 68 51
execute unless entity Cadocc run scoreboard players set Cadocc fresh 1
scoreboard players set Cadocc fresh 1
execute if entity Cadocc run vexbot path stop Cadocc
execute if entity Cadocc run vexbot attack stop Cadocc
execute if entity Cadocc run tp Cadocc -488 68 51 0 0
execute unless entity Cadocc run vexbot spawn Cadocc -488 68 51
execute unless entity Tibaltt run scoreboard players set Tibaltt fresh 1
scoreboard players set Tibaltt fresh 1
execute if entity Tibaltt run vexbot path stop Tibaltt
execute if entity Tibaltt run vexbot attack stop Tibaltt
execute if entity Tibaltt run tp Tibaltt -484 68 51 0 0
execute unless entity Tibaltt run vexbot spawn Tibaltt -484 68 51
execute unless entity Kestrel99x run scoreboard players set Kestrel99x fresh 1
scoreboard players set Kestrel99x fresh 1
execute if entity Kestrel99x run vexbot path stop Kestrel99x
execute if entity Kestrel99x run vexbot attack stop Kestrel99x
execute if entity Kestrel99x run tp Kestrel99x -480 68 51 0 0
execute unless entity Kestrel99x run vexbot spawn Kestrel99x -480 68 51
execute unless entity EdricPvPs run scoreboard players set EdricPvPs fresh 1
scoreboard players set EdricPvPs fresh 1
execute if entity EdricPvPs run vexbot path stop EdricPvPs
execute if entity EdricPvPs run vexbot attack stop EdricPvPs
execute if entity EdricPvPs run tp EdricPvPs -476 68 51 0 0
execute unless entity EdricPvPs run vexbot spawn EdricPvPs -476 68 51
execute unless entity Rookseyy run scoreboard players set Rookseyy fresh 1
scoreboard players set Rookseyy fresh 1
execute if entity Rookseyy run vexbot path stop Rookseyy
execute if entity Rookseyy run vexbot attack stop Rookseyy
execute if entity Rookseyy run tp Rookseyy -472 68 51 0 0
execute unless entity Rookseyy run vexbot spawn Rookseyy -472 68 51
execute unless entity Oddly run scoreboard players set Oddly fresh 1
scoreboard players set Oddly fresh 1
execute if entity Oddly run vexbot path stop Oddly
execute if entity Oddly run vexbot attack stop Oddly
execute if entity Oddly run tp Oddly -474 68 60 120 0
execute unless entity Oddly run vexbot spawn Oddly -474 68 60
schedule function myth:s9/gear 35t replace
