execute at Thaddeuss run playsound myth:v.thaddeuss_4f980a voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Thaddeuss at @a[tag=ashen,limit=1] run playsound myth:v.thaddeuss_4f980a voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Thaddeuss at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Thaddeuss: ",color:"gold"},{text:"Why is he talking to the mace?",color:"white"}]}
