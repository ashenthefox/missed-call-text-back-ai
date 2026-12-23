execute at Oddly run playsound myth:v.oddly_8ce954 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Oddly at @a[tag=ashen,limit=1] run playsound myth:v.oddly_8ce954 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Oddly at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Oddly: ",color:"gold"},{text:"Okay, listen. You need a heavy core to make a mace. And those only drop in the trial chamber.",color:"white"}]}
