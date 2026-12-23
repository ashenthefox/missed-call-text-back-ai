execute at ZevOnCaffeine run playsound myth:v.zevoncaff_0fd526 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity ZevOnCaffeine at @a[tag=ashen,limit=1] run playsound myth:v.zevoncaff_0fd526 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as ZevOnCaffeine at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"ZevOnCaffeine: ",color:"gold"},{text:"I haven't slept in six days.",color:"white"}]}
