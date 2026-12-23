execute unless score #mute once matches 1 at @a[tag=ashen,limit=1] run playsound myth:v.a_5950c8 voice @a ~ ~1 ~ 1 1
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Ashen: ",color:"gold"},{text:"Did anyone else come through here?",color:"white"}]}
