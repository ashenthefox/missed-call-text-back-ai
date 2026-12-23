# permanent touches to the world: clear the trail to the trial chamber, light it, brighten the first chamber rooms
import sys,time,math; sys.path.insert(0,'/home/claude/myth/src'); from rc import R
r=R()
pts=[(-538,58),(-543,30),(-538,4),(-545,-26),(-549,-54)]
r('forceload add -570 -80 -520 64'); r('forceload add -640 -110 -560 -20'); time.sleep(8)
n=0; d=0
for (a,b),(c,e) in zip(pts,pts[1:]):
    L=math.hypot(c-a,e-b)
    for k in range(0,int(L),2):
        x=round(a+(c-a)*k/L); z=round(b+(e-b)*k/L)
        r(f'execute positioned {x} 0 {z} positioned over motion_blocking_no_leaves run fill ~-2 ~ ~-2 ~2 ~4 ~2 air replace #minecraft:leaves')
        d+=2
        if d%14==0:
            s=1 if n%2 else -1; X=x+s*3
            r(f'execute positioned {X} 0 {z} positioned over ocean_floor if block ~ ~ ~ #minecraft:replaceable run function myth:post'); n+=1
print('posts',n)
for x in range(-556,-630,-7):
    for y in (0,-1): r(f'execute if block {x} {y} -64 minecraft:air run setblock {x} {y} -64 minecraft:light[level=11]')
r('execute if block -566 0 -64 minecraft:air run setblock -566 0 -64 minecraft:light[level=13]')
r('forceload remove all'); r('save-all flush'); time.sleep(4)
import numpy as np
runs=np.load('/tmp/runs.npy'); logs=np.load('/tmp/logs.npy')
boxes={}
for x0,y,z,x1 in runs.tolist(): boxes.setdefault(((x0-768)//16,(z-192)//16),[]).append(f'fill {x0-768} {y+30} {z-192} {x1-768} {y+30} {z-192} minecraft:air replace #minecraft:leaves')
for y,z,x in logs.tolist(): boxes.setdefault(((x-768)//16,(z-192)//16),[]).append(f'fill {x-768} {y+30} {z-192} {x-768} {y+30} {z-192} minecraft:air replace #minecraft:logs')
r('forceload add -640 -110 -560 -20')
for (cx,cz),c in boxes.items(): r(f'forceload add {cx*16} {cz*16} {cx*16+31} {cz*16}')
time.sleep(10)
k=sum('filled' in r(q).lower() or 1 for c in boxes.values() for q in c); print('cleaned',k)
r('forceload remove all'); r('save-all flush'); time.sleep(5)
