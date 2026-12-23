execute at MossyJoee run playsound myth:v.mossyjoee_43a07f voice @a ~ ~1.5 ~ 1.4 1
execute unless entity MossyJoee at @a[tag=ashen,limit=1] run playsound myth:v.mossyjoee_43a07f voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as MossyJoee at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"MossyJoee: ",color:"gold"},{text:"Don't go in the woods tonight.",color:"white"}]}
