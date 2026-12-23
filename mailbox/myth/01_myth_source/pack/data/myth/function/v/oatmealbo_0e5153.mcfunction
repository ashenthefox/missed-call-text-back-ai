execute at oatmealboyy run playsound myth:v.oatmealbo_0e5153 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity oatmealboyy at @a[tag=ashen,limit=1] run playsound myth:v.oatmealbo_0e5153 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as oatmealboyy at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"oatmealboyy: ",color:"gold"},{text:"He was crouching on it!",color:"white"}]}
