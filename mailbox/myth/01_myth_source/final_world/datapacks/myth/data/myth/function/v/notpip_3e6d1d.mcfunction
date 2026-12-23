execute at notpip run playsound myth:v.notpip_3e6d1d voice @a ~ ~1.5 ~ 1.4 1
execute unless entity notpip at @a[tag=ashen,limit=1] run playsound myth:v.notpip_3e6d1d voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as notpip at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Pip: ",color:"gold"},{text:"Try it. Density book, breach book. They're in the barrel, and the anvil is right there.",color:"white"}]}
