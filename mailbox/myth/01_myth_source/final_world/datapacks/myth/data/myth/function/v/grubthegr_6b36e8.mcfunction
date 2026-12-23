execute at GrubTheGrub run playsound myth:v.grubthegr_6b36e8 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity GrubTheGrub at @a[tag=ashen,limit=1] run playsound myth:v.grubthegr_6b36e8 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as GrubTheGrub at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"GrubTheGrub: ",color:"gold"},{text:"I caught forty cod today.",color:"white"}]}
