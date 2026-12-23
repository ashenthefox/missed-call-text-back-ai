clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 4
attribute @s minecraft:armor_toughness base set 0
attribute @s minecraft:max_health base set 20
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:attack_damage base set -1
attribute @s minecraft:attack_speed base set 3.1
item replace entity @s hotbar.2 with minecraft:golden_apple 1
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s armor.chest with minecraft:diamond_chestplate[enchantments={"minecraft:protection":2,"minecraft:unbreaking":3},trim={material:"minecraft:gold",pattern:"minecraft:silence"}]
item replace entity @s armor.legs with minecraft:diamond_leggings[enchantments={"minecraft:protection":2,"minecraft:unbreaking":3},trim={material:"minecraft:gold",pattern:"minecraft:silence"}]
item replace entity @s hotbar.0 with minecraft:iron_sword
item replace entity @s weapon.offhand with minecraft:totem_of_undying
