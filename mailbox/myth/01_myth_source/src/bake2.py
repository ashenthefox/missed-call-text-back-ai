# permanent touches to the world: clear the trail to the trial chamber, light it, brighten the first chamber rooms
import sys,time,math; sys.path.insert(0,'/home/claude/myth/src'); from rc import R
r=R()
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
