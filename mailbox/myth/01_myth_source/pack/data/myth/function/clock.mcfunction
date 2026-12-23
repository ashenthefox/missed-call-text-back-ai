execute store result score #now myth run time query daytime
scoreboard players operation #dd myth = #day myth
scoreboard players operation #dd myth -= #now myth
scoreboard players operation #dd myth %= #24 myth
execute if score #dd myth matches 40..23000 run time add 16
execute if score #dd myth matches 9000..23000 run time add 14
