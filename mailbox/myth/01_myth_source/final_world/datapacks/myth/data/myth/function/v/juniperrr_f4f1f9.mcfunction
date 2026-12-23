execute at Juniperrrr run playsound myth:v.juniperrr_f4f1f9 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Juniperrrr at @a[tag=ashen,limit=1] run playsound myth:v.juniperrr_f4f1f9 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Juniperrrr at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Juniperrrr: ",color:"gold"},{text:"The library is open, by the way.",color:"white"}]}
