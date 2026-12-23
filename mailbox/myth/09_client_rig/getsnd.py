import json,urllib.request,os,concurrent.futures as cf
R='/home/claude/mc'; ai=json.load(open(R+'/assets/indexes/29.json'))['objects']
J=[(k,o) for k,o in ai.items() if k.endswith('.ogg') and not any(q in k for q in('/music/','/records/','/ambient/cave','/ambient/nether'))]
print(len(J),sum(o['size'] for _,o in J)/1e6)
def d(j):
    h=j[1]['hash']; p=f'{R}/assets/objects/{h[:2]}/{h}'
    if os.path.exists(p): return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for a in range(3):
        try: b=urllib.request.urlopen(f'https://resources.download.minecraft.net/{h[:2]}/{h}',timeout=60).read(); open(p,'wb').write(b); return 0
        except Exception: pass
    return 1
with cf.ThreadPoolExecutor(16) as e: print('failed',sum(e.map(d,J)))
