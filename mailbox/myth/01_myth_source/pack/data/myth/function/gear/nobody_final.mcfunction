clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 18
attribute @s minecraft:armor_toughness base set 8
attribute @s minecraft:max_health base set 40
effect give @s minecraft:instant_health 1 10 true
attribute @s minecraft:knockback_resistance base set 0.3
item replace entity @s hotbar.0 with minecraft:mace[enchantments={"myth:soft":2},custom_name={text:"",italic:false,extra:[{text:"M",color:"#8A2BFA"},{text:"y",color:"#7F3CF5"},{text:"t",color:"#724DC2"},{text:"h",color:"#594F5D"}]},enchantment_glint_override=true,attribute_modifiers=[{type:"minecraft:attack_damage",amount:2,operation:"add_value",id:"myth:s",slot:"mainhand"},{type:"minecraft:attack_speed",amount:-3.4,operation:"add_value",id:"myth:v",slot:"mainhand"}]]
item replace entity @s hotbar.1 with minecraft:wind_charge 64
item replace entity @s hotbar.2 with minecraft:golden_apple 4
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.2 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
