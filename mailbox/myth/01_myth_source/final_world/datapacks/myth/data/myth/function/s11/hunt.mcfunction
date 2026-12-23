execute at bricklayerr as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s bricklayerr
execute at MossyJoee as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s MossyJoee
execute at Fenwickk as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s Fenwickk
execute at oatmealboyy as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s oatmealboyy
execute at Juniperrrr as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s Juniperrrr
execute at tallulahh as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s tallulahh
execute at GrubTheGrub as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s GrubTheGrub
execute at LilMinnoww as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s LilMinnoww
execute at Harrowgatee as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s Harrowgatee
execute at ZevOnCaffeine as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s ZevOnCaffeine
execute at Quillonn as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s Quillonn
execute at cobblestonn as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s cobblestonn
execute at SableKnight as @a[tag=guard,sort=nearest,limit=1] run vexbot attack @s SableKnight
execute at Halricc as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s Halricc
execute at xBrannoc as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s xBrannoc
execute at Osmund77 as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Osmund77
execute at WulfWasHere as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s WulfWasHere
execute at Dorrinn as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Dorrinn
execute at TheGrimsby as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s TheGrimsby
execute at Cadocc as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s Cadocc
execute at Tibaltt as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Tibaltt
execute at Kestrel99x as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Kestrel99x
execute at Morwickk as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s Morwickk
execute at EdricPvPs as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s EdricPvPs
execute at Rookseyy as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Rookseyy
execute at Oswinn as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s Oswinn
execute at Beorhtt as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Beorhtt
execute at TallGarth as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s TallGarth
execute at WickedWill as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s WickedWill
execute at Harkness_ as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Harkness_
execute at Dunstann as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Dunstann
execute at Emerricc as @a[tag=friend,sort=random,limit=1,distance=..14,gamemode=!spectator] run vexbot attack @s Emerricc
execute at Percivull as @a[tag=rebel,sort=nearest,limit=1,distance=..40,gamemode=!spectator] run vexbot attack @s Percivull
execute as @a[tag=guard] at @s run scoreboard players add @s stuck 1
execute as @a[tag=guard] at @s if entity @a[tag=friend,distance=..14] run scoreboard players set @s stuck 0
execute as @a[tag=guard,scores={stuck=5..}] run function myth:s11/unstick
schedule function myth:s11/again 40t replace
