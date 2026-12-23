clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 16
attribute @s minecraft:armor_toughness base set 6
attribute @s minecraft:max_health base set 20
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:attack_damage base set -0.7
attribute @s minecraft:attack_speed base set 3.4
item replace entity @s hotbar.2 with minecraft:golden_apple 1
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
attribute @s minecraft:max_health base set 32
effect give @s minecraft:instant_health 1 20 true
item replace entity @s hotbar.0 with minecraft:iron_sword
