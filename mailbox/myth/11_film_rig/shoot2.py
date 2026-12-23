from ep5 import *
import traceback,shutil,subprocess
def snap(g,n):
    g.step(1,keys=''); g.put(save=1); print('  saving',json.loads(g.r.readline())['out'],flush=True); d=f'/home/claude/film/snap/{n:02d}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree('/home/claude/film/game/saves/Kingsfall SMP',d,ignore=shutil.ignore_patterns('session.lock')); 
def main():
    a,b=int(sys.argv[1]),int(sys.argv[2]); g=Ashen(int(sys.argv[3]) if len(sys.argv)>3 else a)
    for c in range(a,b+1):
        t=time.time(); print(f'=== chapter {c}  st {g.sc("st")}  {time.strftime("%H:%M:%S")}',flush=True)
        try:
            if c==1: g.fast(); g.step(260); begin(g)
            else: g.until(lambda: g.sc('st')==c,400)
            if c>1: g.fast(); snap(g,c)
            globals()['c'+str(c)](g)
        except Exception:
            traceback.print_exc()
            if g.name: g.cut()
            print('STOPPED in',c,flush=True); return
        print(f'=== done {c}  st {g.sc("st")} hp {g.me["hp"]} dead {g.me["dead"]} {round(time.time()-t)} s',flush=True)
    g.fast(); snap(g,b+1); print('ALL DONE',flush=True)
main()
