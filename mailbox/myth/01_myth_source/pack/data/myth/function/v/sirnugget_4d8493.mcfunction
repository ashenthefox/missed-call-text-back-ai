execute at Sir_Nugget run playsound myth:v.sirnugget_4d8493 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Sir_Nugget at @a[tag=ashen,limit=1] run playsound myth:v.sirnugget_4d8493 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Sir_Nugget at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Sir_Nugget: ",color:"gold"},{text:"That's not a normal mace!",color:"white"}]}
