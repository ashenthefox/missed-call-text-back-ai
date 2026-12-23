execute at notpip run playsound myth:v.notpip_048920 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity notpip at @a[tag=ashen,limit=1] run playsound myth:v.notpip_048920 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as notpip at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Pip: ",color:"gold"},{text:"I have a hut across the west bridge. Get me home, and the chest is yours.",color:"white"}]}
