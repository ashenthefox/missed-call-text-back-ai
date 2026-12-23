execute at Garrick run playsound myth:v.garrick_68e574 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Garrick at @a[tag=ashen,limit=1] run playsound myth:v.garrick_68e574 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Garrick at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Garrick: ",color:"gold"},{text:"Ashen. Why are you awake?",color:"white"}]}
