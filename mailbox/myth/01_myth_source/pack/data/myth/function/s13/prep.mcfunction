function myth:peace
scoreboard players set #st myth 13
scoreboard players set #ph myth -2
scoreboard players set #t myth 0
scoreboard players set #k myth 0
spawnpoint @a[tag=ashen,limit=1] -624 70 64
scoreboard players set #day myth 23400
playsound minecraft:item.mace.smash_ground_heavy master @a -618 69 66 9 0.6
loot spawn -617.5 71 66.5 loot myth:crown
function myth:s13/cast
