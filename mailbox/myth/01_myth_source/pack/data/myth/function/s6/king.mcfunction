execute unless items entity @a[tag=ashen,limit=1] container.* minecraft:mace[minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] run kill @e[type=item,nbt={Item:{id:"minecraft:mace"}}]
execute unless items entity @a[tag=ashen,limit=1] container.* minecraft:mace[minecraft:enchantments~[{enchantments:"minecraft:sharpness",levels:10}]] run loot give @a[tag=ashen,limit=1] loot myth:myth
scoreboard players set #k myth 3
scoreboard players set #t myth 5999
