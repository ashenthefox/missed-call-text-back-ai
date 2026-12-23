execute unless score #mute once matches 1 at @a[tag=ashen,limit=1] run playsound myth:v.a_70db1b voice @a ~ ~1 ~ 1 1
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Ashen: ",color:"gold"},{text:"Pip said the hut. Come on, Myth.",color:"white"}]}
