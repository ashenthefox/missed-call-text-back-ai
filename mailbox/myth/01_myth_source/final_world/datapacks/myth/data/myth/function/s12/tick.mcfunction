execute if score #ph myth matches -1 as @a[tag=ashen,limit=1] at @s positioned -640 140 66 if entity @s[distance=..125] run function myth:s12/cast
execute if score #ph myth matches 0 as @a[tag=ashen,limit=1] at @s positioned -642 157 66 if entity @s[distance=..24] run function myth:s12/go
execute if score #k myth matches 1 as @a[tag=ashen,limit=1] at @s if entity @s[y=0,dy=138] run scoreboard players add #dn myth 1
execute if score #dn myth matches 700.. run function myth:s12/call
execute if score #k myth matches 1 store result score #tn myth run clear Nobody minecraft:totem_of_undying 0
execute if score #k myth matches 1 if score #tn myth < #tw myth run function myth:s12/pop
execute if score #k myth matches 1 as Nobody at @s if entity @s[y=0,dy=140] run tp @s -634 157 66
execute if score #k myth matches 2 unless entity Nobody run function myth:s13/prep
execute if score #k myth matches 2 as Nobody at @s if entity @s[y=0,dy=80] if score #t myth matches 5160.. run damage @s 1000 minecraft:fall
execute if score #ph myth matches 1 if score #t myth matches 30 run function myth:s12/t30
execute if score #ph myth matches 1 if score #t myth matches 76 run function myth:s12/t76
execute if score #ph myth matches 1 if score #t myth matches 123 run function myth:s12/t123
execute if score #ph myth matches 1 if score #t myth matches 194 run function myth:s12/t194
execute if score #ph myth matches 1 if score #t myth matches 230 run function myth:s12/t230
execute if score #ph myth matches 1 if score #t myth matches 301 run function myth:s12/t301
execute if score #ph myth matches 1 if score #t myth matches 5046 run function myth:s12/t5046
execute if score #k myth matches 1 if score #t myth matches 4000..4990 run scoreboard players set #t myth 3000
execute if score #k myth matches 1 unless entity Nobody run function myth:s13/prep
