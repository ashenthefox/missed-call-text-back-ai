clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 9
attribute @s minecraft:armor_toughness base set 4
attribute @s minecraft:max_health base set 20
effect give @s minecraft:instant_health 1 20 true
item replace entity @s armor.chest with minecraft:leather_chestplate[trim={material:"minecraft:netherite",pattern:"minecraft:ward"},dyed_color=15435844]
item replace entity @s armor.legs with minecraft:leather_leggings[trim={material:"minecraft:netherite",pattern:"minecraft:ward"},dyed_color=15435844]
item replace entity @s armor.feet with minecraft:leather_boots[trim={material:"minecraft:netherite",pattern:"minecraft:ward"},dyed_color=15435844]
item replace entity @s hotbar.0 with minecraft:iron_sword[enchantments={"minecraft:sharpness":4},item_model="minecraft:wooden_shovel"]
item replace entity @s hotbar.2 with minecraft:golden_apple 2
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s weapon.offhand with minecraft:shield[base_color="yellow",banner_patterns=[{pattern:"minecraft:rhombus",color:"orange"},{pattern:"minecraft:stripe_bottom",color:"light_blue"}]]
playsound minecraft:item.armor.equip_iron player @a ~ ~ ~ 1 1
