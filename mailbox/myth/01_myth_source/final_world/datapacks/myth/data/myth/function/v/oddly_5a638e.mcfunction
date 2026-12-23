execute at Oddly run playsound myth:v.oddly_5a638e voice @a ~ ~1.5 ~ 1.4 1
execute unless entity Oddly at @a[tag=ashen,limit=1] run playsound myth:v.oddly_5a638e voice @a ~ ~1.5 ~ 1 1
execute if score #fight myth matches 0 as Oddly at @s facing entity @a[tag=ashen,limit=1] eyes run tp @s ~ ~ ~ ~ ~
execute if score #pr once matches 1 run title @a actionbar {text:"",extra:[{text:"Oddly: ",color:"gold"},{text:"Take these. Don't die. And don't drink them all at once.",color:"white"}]}
