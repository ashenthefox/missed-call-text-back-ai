from drv import Game; import time,subprocess,os
g=Game(); g.put(virt=True,fps=30,noswap=True); g.step(30,look=[180,2])
pid=subprocess.check_output(['pgrep','-f','gameDir /home/claude/film/game']).split()[0].decode()
def cpu():
    o={}
    for t in os.listdir(f'/proc/{pid}/task'):
        try: s=open(f'/proc/{pid}/task/{t}/stat').read(); n=s[s.index('(')+1:s.rindex(')')]; f=s[s.rindex(')')+2:].split(); o[n+t]=int(f[11])+int(f[12])
        except Exception: pass
    return o
for l,o in(('town',dict(look=[180,2])),('sky',dict(look=[180,-85]))):
    g.step(30,**o); a=cpu(); t=time.time(); g.step(40); d=time.time()-t; b=cpu(); print(l,'%.0f ms/tick'%(d/40*1000),sorted([(round((b[k]-a.get(k,0))*10/40),k) for k in b],reverse=True)[:9])
