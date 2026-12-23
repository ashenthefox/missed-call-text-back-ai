execute at WulfWasHere run playsound myth:v.wulfwashe_af5ff9 voice @a ~ ~1.5 ~ 1.4 1
execute unless entity WulfWasHere at @a[tag=ashen,limit=1] run playsound myth:v.wulfwashe_af5ff9 voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as WulfWasHere at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"WulfWasHere: ",color:"gold"},{text:"Sable said let you in. Do not lick anything this time.",color:"white"}]}
