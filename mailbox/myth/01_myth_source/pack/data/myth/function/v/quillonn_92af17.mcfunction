execute at Quillonn run playsound myth:v.quillonn_92af17 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Quillonn at @a[tag=ashen,limit=1] run playsound myth:v.quillonn_92af17 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Quillonn at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Quillonn: ",color:"gold"},{text:"Is Ashen actually getting banned?",color:"white"}]}
