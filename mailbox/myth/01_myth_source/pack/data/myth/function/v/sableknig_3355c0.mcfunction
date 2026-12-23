execute at SableKnight run playsound myth:v.sableknig_3355c0 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity SableKnight at @a[tag=ashen,limit=1] run playsound myth:v.sableknig_3355c0 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as SableKnight at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Sable: ",color:"gold"},{text:"He was the king. He was Nobody. The whole time.",color:"white"}]}
