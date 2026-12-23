execute at Nobody run playsound minecraft:item.mace.smash_ground_heavy player @a ~ ~ ~ 4 0.8
execute at Nobody run particle minecraft:gust_emitter_large ~ ~0.2 ~
execute at Nobody run particle minecraft:dust_pillar{block_state:"minecraft:deepslate_bricks"} ~ ~0.1 ~ 1.4 0.1 1.4 0.2 120
execute if score #dmg myth matches 9 run damage @a[tag=ashen,limit=1] 9 minecraft:mace_smash by Nobody
execute if score #dmg myth matches 15 run damage @a[tag=ashen,limit=1] 15 minecraft:mace_smash by Nobody
execute if score #dmg myth matches 17 run damage @a[tag=ashen,limit=1] 17 minecraft:mace_smash by Nobody
execute store result score #r myth run random value 1..10
execute if score #r myth matches 1..4 run return run scoreboard players set #b myth 31
scoreboard players set #b myth -25
