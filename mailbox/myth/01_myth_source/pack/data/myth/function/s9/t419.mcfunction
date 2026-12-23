execute at notpip run playsound minecraft:item.mace.smash_ground_heavy player @a ~ ~ ~ 4 0.8
execute at notpip run particle minecraft:gust_emitter_large ~ ~0.2 ~
execute at notpip run particle minecraft:dust_pillar{block_state:"minecraft:deepslate_bricks"} ~ ~0.1 ~ 1.4 0.1 1.4 0.2 120
team join foes notpip
damage notpip 1000 minecraft:mace_smash by KingVarro
