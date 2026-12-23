clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 20
attribute @s minecraft:armor_toughness base set 10
attribute @s minecraft:max_health base set 100
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:knockback_resistance base set 0.5
attribute @s minecraft:fall_damage_multiplier base set 0
item replace entity @s hotbar.0 with minecraft:mace[enchantments={"myth:soft":2,"myth:leap":1},custom_name={text:"",italic:false,extra:[{text:"M",color:"#8A2BFA"},{text:"y",color:"#7F3CF5"},{text:"t",color:"#724DC2"},{text:"h",color:"#594F5D"}]},enchantment_glint_override=true,attribute_modifiers=[{type:"minecraft:attack_damage",amount:2,operation:"add_value",id:"myth:s",slot:"mainhand"},{type:"minecraft:attack_speed",amount:-3.4,operation:"add_value",id:"myth:v",slot:"mainhand"}]]
item replace entity @s hotbar.2 with minecraft:golden_apple 2
item replace entity @s inventory.0 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
item replace entity @s inventory.1 with minecraft:splash_potion[potion_contents={potion:"minecraft:strong_healing"}]
