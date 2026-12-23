import sys,time; sys.path.insert(0,'/home/claude/myth/src'); from rc import R
r=R(); r('forceload add -545 50 -530 70'); time.sleep(5)
print(r('fill -537 68 63 -535 68 63 minecraft:air')); r('forceload remove all'); r('save-all flush'); time.sleep(5)
