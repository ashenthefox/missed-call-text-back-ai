scoreboard players set #k myth 2
scoreboard players set #t myth 5000
vexbot attack stop Nobody
scoreboard players set #fight myth 0
scoreboard players set #boss myth 0
scoreboard players set Nobody leap 0
effect clear Nobody
clear Nobody
item replace entity Nobody weapon.mainhand with minecraft:mace[custom_name={text:"",italic:false,extra:[{text:"M",color:"#8A2BFA"},{text:"y",color:"#7F3CF5"},{text:"t",color:"#724DC2"},{text:"h",color:"#594F5D"}]},enchantment_glint_override=true]
effect give Nobody minecraft:instant_health 1 0 true
damage Nobody 1 minecraft:player_attack by @a[tag=ashen,limit=1]
attribute Nobody minecraft:fall_damage_multiplier base set 1
execute at Nobody run playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 3 0.7
execute at Nobody run particle minecraft:gust_emitter_large ~ ~ ~
tp Nobody -617.5 172 66.5 90 70
