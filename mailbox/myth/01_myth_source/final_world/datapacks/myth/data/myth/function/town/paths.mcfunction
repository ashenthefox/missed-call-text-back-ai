vexbot path delete k_plaza
execute positioned -482 68 84 run vexbot path create k_plaza
execute positioned -470 68 78 run vexbot path add k_plaza
execute positioned -466 68 66 run vexbot path add k_plaza
execute positioned -474 68 58 run vexbot path add k_plaza
execute positioned -490 68 58 run vexbot path add k_plaza
execute positioned -498 68 66 run vexbot path add k_plaza
execute positioned -494 68 78 run vexbot path add k_plaza
vexbot path mode k_plaza loop
vexbot path walk k_plaza walk
vexbot path delete k_south
execute positioned -480 68 84 run vexbot path create k_south
execute positioned -480 68 109 run vexbot path add k_south
execute positioned -484 68 109 run vexbot path add k_south
execute positioned -484 68 84 run vexbot path add k_south
vexbot path mode k_south loop
vexbot path walk k_south walk
vexbot path delete k_east
execute positioned -462 68 64 run vexbot path create k_east
execute positioned -437 68 64 run vexbot path add k_east
execute positioned -437 68 68 run vexbot path add k_east
execute positioned -462 68 68 run vexbot path add k_east
vexbot path mode k_east loop
vexbot path walk k_east walk
vexbot path delete k_west
execute positioned -502 68 64 run vexbot path create k_west
execute positioned -527 68 64 run vexbot path add k_west
execute positioned -527 68 68 run vexbot path add k_west
execute positioned -502 68 68 run vexbot path add k_west
vexbot path mode k_west loop
vexbot path walk k_west walk
