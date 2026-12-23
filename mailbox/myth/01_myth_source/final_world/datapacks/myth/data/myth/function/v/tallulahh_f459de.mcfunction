execute at tallulahh run playsound myth:v.tallulahh_f459de voice @a ~ ~1.5 ~ 1.4 1
execute unless entity tallulahh at @a[tag=ashen,limit=1] run playsound myth:v.tallulahh_f459de voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as tallulahh at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"tallulahh: ",color:"gold"},{text:"Why does the king keep logging off?",color:"white"}]}
