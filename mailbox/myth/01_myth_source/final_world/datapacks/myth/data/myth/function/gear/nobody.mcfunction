clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 20
attribute @s minecraft:armor_toughness base set 12
attribute @s minecraft:max_health base set 40
effect give @s minecraft:instant_health 1 20 true
attribute @s minecraft:knockback_resistance base set 0.3
item replace entity @s hotbar.0 with minecraft:mace[custom_name={text:"",italic:false,extra:[{text:"M",color:"#8A2BFA"},{text:"y",color:"#7F3CF5"},{text:"t",color:"#724DC2"},{text:"h",color:"#594F5D"}]},enchantment_glint_override=true]
item replace entity @s hotbar.1 with minecraft:wind_charge 64
