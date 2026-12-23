from drv import Game; import time,json
g=Game(); t=time.time(); done=0
while time.time()-t<250:
    s=g.s
    if s.get('scr') and not s['ov'] and any('know' in b[0] for b in s['scr']['b']) and time.time()-done>2: g.click('know what'); done=time.time(); continue
    if 'me' in s and not s.get('scr'): break
    g.raw()
print('in world after',round(time.time()-t)); g.put(virt=True,fps=30); t=time.time(); g.step(60); print('60 ticks',round(time.time()-t,1),'s',g.s['f'])
