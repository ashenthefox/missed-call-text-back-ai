clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 18
attribute @s minecraft:armor_toughness base set 8
attribute @s minecraft:max_health base set 40
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:knockback_resistance base set 0.4
item replace entity @s hotbar.0 with minecraft:netherite_sword[enchantments={"minecraft:sharpness":3}]
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.2 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.3 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s weapon.offhand with minecraft:totem_of_undying
