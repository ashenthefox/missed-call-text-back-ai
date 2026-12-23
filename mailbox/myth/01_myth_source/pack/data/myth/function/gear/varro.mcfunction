clear @s
effect clear @s
tag @s add npc
attribute @s minecraft:armor base set 20
attribute @s minecraft:armor_toughness base set 8
attribute @s minecraft:max_health base set 40
effect give @s minecraft:instant_health 1 20 true
item replace entity @s hotbar.0 with minecraft:mace[custom_name={text:"The Crown",italic:false,color:"gold"},enchantments={"minecraft:density":5}]
