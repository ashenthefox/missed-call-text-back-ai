execute at Fenwickk run playsound myth:v.fenwickk_34f78d voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Fenwickk at @a[tag=ashen,limit=1] run playsound myth:v.fenwickk_34f78d voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Fenwickk at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Fenwickk: ",color:"gold"},{text:"My pickaxe broke. Again.",color:"white"}]}
