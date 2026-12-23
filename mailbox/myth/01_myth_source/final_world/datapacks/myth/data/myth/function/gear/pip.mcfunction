clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 16
attribute @s minecraft:armor_toughness base set 4
attribute @s minecraft:max_health base set 30
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:knockback_resistance base set 0.3
item replace entity @s hotbar.0 with minecraft:iron_sword[enchantments={"minecraft:sharpness":2}]
item replace entity @s hotbar.1 with minecraft:bread 8
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.2 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s weapon.offhand with minecraft:shield[base_color="yellow",banner_patterns=[{pattern:"minecraft:rhombus",color:"orange"},{pattern:"minecraft:stripe_bottom",color:"light_blue"}]]
