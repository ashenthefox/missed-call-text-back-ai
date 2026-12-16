import os, time, sys
from PIL import Image
d = '/home/claude/work/creep_frames'; 
while True:
    now = time.time(); n = 0
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'):
            p = os.path.join(d, f)
            if now - os.path.getmtime(p) < 15: continue
            Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88, subsampling=0); os.remove(p); n += 1
    if os.path.exists('/home/claude/work/mc/STOPCONV'): break
    time.sleep(20)
