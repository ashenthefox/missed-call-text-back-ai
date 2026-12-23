execute at Harrowgatee run playsound myth:v.harrowgat_643183 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Harrowgatee at @a[tag=ashen,limit=1] run playsound myth:v.harrowgat_643183 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Harrowgatee at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Harrowgatee: ",color:"gold"},{text:"Who put a boat on my roof?",color:"white"}]}
