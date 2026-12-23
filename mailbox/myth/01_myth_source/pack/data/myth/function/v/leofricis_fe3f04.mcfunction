execute at LeofricIsHere run playsound myth:v.leofricis_fe3f04 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity LeofricIsHere at @a[tag=ashen,limit=1] run playsound myth:v.leofricis_fe3f04 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as LeofricIsHere at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"LeofricIsHere: ",color:"gold"},{text:"He named it. It has a name!",color:"white"}]}
