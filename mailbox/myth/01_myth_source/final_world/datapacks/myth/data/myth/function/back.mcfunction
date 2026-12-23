scoreboard players set #back myth 0
vexbot settings silent on
vexbot settings stats off
vexbot settings tags off
vexbot settings voicelines off
vexbot settings botleaveondeath on
vexbot settings botdontleave off
vexbot settings autotarget on
vexbot settings targetplayers off
vexbot settings targetbots off
vexbot settings targetmobs on
vexbot settings revengemode off
vexbot settings waterbucketclutch off
vexbot settings pickuploot off
vexbot settings gotomining off
vexbot settings buildup off
vexbot settings usecobwebs off
vexbot settings carting off
vexbot settings botadvancements off
vexbot settings botspawnmobs off
vexbot settings crowdnametags off
vexbot settings wander off
function myth:teams
function myth:town/on
execute if score #st myth matches 1..13 run schedule function myth:back2 50t replace
execute if score #st myth matches 9..13 run kill @e[tag=crownmace]
