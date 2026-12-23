function myth:peace
execute at Nobody run particle minecraft:large_smoke ~ ~1 ~ 0.4 0.8 0.4 0.02 80
vexbot kill Nobody
tellraw @a {translate:"multiplayer.player.left",with:["Nobody"],color:"yellow"}
scoreboard players set #day myth 4500
