execute at cobblestonn run playsound myth:v.cobblesto_064e2b voice @a ~ ~1.5 ~ 1.4 1
execute unless entity cobblestonn at @a[tag=ashen,limit=1] run playsound myth:v.cobblesto_064e2b voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as cobblestonn at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"cobblestonn: ",color:"gold"},{text:"Pie! Get your pie!",color:"white"}]}
