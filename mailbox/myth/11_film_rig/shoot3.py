from ep5 import *
import traceback
g=Ashen(33); g.pat=2; g.put(rec=''); 
def run(c):
    t=time.time(); print(f'=== chapter {c} st {g.sc("st")} {time.strftime("%H:%M:%S")}',flush=True)
    try: globals()['c'+str(c)](g)
    except Exception:
        traceback.print_exc(); g.name and g.cut(); print('STOPPED in',c,flush=True); sys.exit()
    print(f'=== done {c} st {g.sc("st")} hp {g.me["hp"]} dead {g.me["dead"]} {round(time.time()-t)} s',flush=True)
    if g.sc('st')!=min(13,c+1) and c<13:
        if not g.until(lambda: g.sc('st')==c+1,300): print('STORY DID NOT MOVE ON',flush=True); sys.exit()
for c in map(int,sys.argv[1:]): run(c)
print('ALL DONE',flush=True)
