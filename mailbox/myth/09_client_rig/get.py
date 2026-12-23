import json,urllib.request,os,sys,hashlib,concurrent.futures as cf,time
G=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'map-test/1.0'}),timeout=60).read()
R='/home/claude/mc'; t=time.time()
vm=json.loads(G('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json')); v=json.loads(G(next(x['url'] for x in vm['versions'] if x['id']=='1.21.11'))); json.dump(v,open('v.json','w'))
jobs=[]; cp=[]
for l in v['libraries']:
    if any(r.get('action')=='allow' and r.get('os',{}).get('name') not in(None,'linux') for r in l.get('rules',[])): continue
    a=l.get('downloads',{}).get('artifact')
    if a:
        if 'natives' in a['path'] and ('arm' in a['path'] or 'macos' in a['path'] or 'windows' in a['path']): continue
        jobs.append((a['url'],f"{R}/lib/{a['path']}")); cp.append(f"{R}/lib/{a['path']}")
ld=[x['loader']['version'] for x in json.loads(G('https://meta.fabricmc.net/v2/versions/loader/1.21.11')) if x['loader']['stable']][0]; f=json.loads(G(f'https://meta.fabricmc.net/v2/versions/loader/1.21.11/{ld}/profile/json')); print('loader',ld)
fcp=[]
for l in f['libraries']: g,a,ver=l['name'].split(':')[:3]; p=f"{g.replace('.','/')}/{a}/{ver}/{a}-{ver}.jar"; jobs.append((l['url']+p,f'{R}/lib/{p}')); fcp.append(f'{R}/lib/{p}')
names={os.path.basename(x).rsplit('-',1)[0] for x in fcp}; cp=[c for c in cp if not (os.path.basename(c).startswith('asm-'))]
ai=json.loads(G(v['assetIndex']['url'])); os.makedirs('assets/indexes',exist_ok=True); json.dump(ai,open(f"assets/indexes/{v['assetIndex']['id']}.json",'w'))
for k,o in ai['objects'].items():
    if k.endswith('.ogg'): continue
    h=o['hash']; jobs.append((f'https://resources.download.minecraft.net/{h[:2]}/{h}',f'{R}/assets/objects/{h[:2]}/{h}'))
def dl(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p): return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for a in range(3):
        try: d=G(u); open(p,'wb').write(d); return 0
        except Exception as e: err=e; time.sleep(1)
    print('FAIL',u,err); return 1
with cf.ThreadPoolExecutor(12) as ex: bad=sum(ex.map(dl,jobs))
json.dump(dict(cp=fcp+cp+['/home/claude/myth/src/client.jar'],main=f['mainClass'],ai=v['assetIndex']['id']),open('run.json','w')); print(len(jobs),'files, failed',bad,round(time.time()-t),'s')
