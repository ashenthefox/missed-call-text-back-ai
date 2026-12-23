from drv import Game; import time,json
g=Game(); t=time.time()
while time.time()-t<170:
    s=g.s
    if s.get('scr') and not s['ov']:
        print(round(time.time()-t),s['scr']['c'],[b[0] for b in s['scr']['b']],flush=True)
        if any('know' in b[0] for b in s['scr']['b']): g.click('know what'); print('clicked')
        time.sleep(1)
    if 'me' in s and not s.get('scr'): break
    g.raw()
print(round(time.time()-t),json.dumps(g.s)[:1500])
