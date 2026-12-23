execute at bricklayerr run playsound myth:v.bricklaye_bcfe5d voice @a ~ ~1.5 ~ 1.4 1
execute unless entity bricklayerr at @a[tag=ashen,limit=1] run playsound myth:v.bricklaye_bcfe5d voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as bricklayerr at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"bricklayerr: ",color:"gold"},{text:"Pip fixed my roof for free.",color:"white"}]}
