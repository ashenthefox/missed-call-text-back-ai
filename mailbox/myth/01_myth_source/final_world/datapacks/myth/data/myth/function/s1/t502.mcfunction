execute at Garrick run playsound minecraft:item.mace.smash_ground_heavy player @a ~ ~ ~ 4 0.8
execute at Garrick run particle minecraft:gust_emitter_large ~ ~0.2 ~
execute at Garrick run particle minecraft:dust_pillar{block_state:"minecraft:deepslate_bricks"} ~ ~0.1 ~ 1.4 0.1 1.4 0.2 120
gamerule show_death_messages false
team join foes Garrick
damage Garrick 1000 minecraft:mace_smash by Nobody
gamerule show_death_messages true
tellraw @a {translate:"death.attack.mace_smash",with:["Garrick","Nobody"]}
summon item -481.5 69 106 {Tags:["gar"],PickupDelay:32767,Motion:[0.12,0.3,0.1],Item:{id:"minecraft:netherite_helmet",components:{"minecraft:trim":{material:"minecraft:gold",pattern:"minecraft:silence"}}}}
summon item -481.5 69 106 {Tags:["gar"],PickupDelay:32767,Motion:[-0.13,0.3,0.08],Item:{id:"minecraft:netherite_chestplate",components:{"minecraft:trim":{material:"minecraft:gold",pattern:"minecraft:silence"}}}}
summon item -481.5 69 106 {Tags:["gar"],PickupDelay:32767,Motion:[0.05,0.3,-0.15],Item:{id:"minecraft:netherite_leggings",components:{"minecraft:trim":{material:"minecraft:gold",pattern:"minecraft:silence"}}}}
summon item -481.5 69 106 {Tags:["gar"],PickupDelay:32767,Motion:[-0.08,0.3,-0.12],Item:{id:"minecraft:netherite_boots",components:{"minecraft:trim":{material:"minecraft:gold",pattern:"minecraft:silence"}}}}
summon item -481.5 69 106 {Tags:["gar"],PickupDelay:32767,Motion:[0.16,0.3,-0.03],Item:{id:"minecraft:netherite_sword"}}
