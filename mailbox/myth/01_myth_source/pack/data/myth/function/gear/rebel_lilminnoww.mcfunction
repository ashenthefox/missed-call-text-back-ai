clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 9
attribute @s minecraft:armor_toughness base set 4
attribute @s minecraft:max_health base set 20
effect give @s minecraft:instant_health 1 20 true
item replace entity @s armor.chest with minecraft:diamond_chestplate[trim={material:"minecraft:amethyst",pattern:"minecraft:spire"}]
item replace entity @s armor.legs with minecraft:diamond_leggings[trim={material:"minecraft:amethyst",pattern:"minecraft:spire"}]
item replace entity @s armor.feet with minecraft:diamond_boots[trim={material:"minecraft:amethyst",pattern:"minecraft:spire"}]
item replace entity @s hotbar.0 with minecraft:iron_sword[enchantments={"minecraft:sharpness":4},item_model="minecraft:copper_sword"]
item replace entity @s hotbar.2 with minecraft:golden_apple 2
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s weapon.offhand with minecraft:shield[base_color="yellow",banner_patterns=[{pattern:"minecraft:rhombus",color:"orange"},{pattern:"minecraft:stripe_bottom",color:"light_blue"}]]
playsound minecraft:item.armor.equip_iron player @a ~ ~ ~ 1 1
