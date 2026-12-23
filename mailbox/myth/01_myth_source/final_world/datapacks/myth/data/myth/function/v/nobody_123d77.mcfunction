execute at Nobody run playsound myth:v.nobody_123d77 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Nobody at @a[tag=ashen,limit=1] run playsound myth:v.nobody_123d77 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Nobody at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Nobody: ",color:"gold"},{text:"Garrick saw me type it. That's why.",color:"white"}]}
