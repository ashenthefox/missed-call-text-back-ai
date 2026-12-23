execute at KingVarro run playsound myth:v.kingvarro_29794c voice @a ~ ~1.5 ~ 1.4 1
execute unless entity KingVarro at @a[tag=ashen,limit=1] run playsound myth:v.kingvarro_29794c voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as KingVarro at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"King Varro: ",color:"gold"},{text:"My mace never left the vault. So one of you made another one.",color:"white"}]}
