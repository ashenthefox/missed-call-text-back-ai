execute at KingVarro run playsound myth:v.kingvarro_f54521 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity KingVarro at @a[tag=ashen,limit=1] run playsound myth:v.kingvarro_f54521 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as KingVarro at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"King Varro: ",color:"gold"},{text:"Everyone in the square. Sunrise.",color:"white"}]}
