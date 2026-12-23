import json,time,urllib.request,urllib.parse,sys,os,concurrent.futures as cf
KW="king,emperor,tyrant,crown,prince,overlord,assassin,hooded,shadow,void,faceless,reaper,phantom,masked,mask,cloak,demon,ghost,knight,captain,warrior,samurai,valkyrie,cat,wolf,raven,crow,merchant,trader,wizard,plague,goblin,jester,witch,clown,adventurer,miner,explorer,frog,hoodie,duck,axolotl,raccoon,slime,guard,soldier,royal,bandit,rogue,viking,hunter,archer,pirate,mercenary,blacksmith,ranger,rebel,cowboy,ninja,astronaut,robot,bee,panda,bear,penguin,shark,dragon,mushroom,fish,pumpkin,skeleton,steampunk,monk,druid,barbarian,suit,glitch,moon,sun,fire,ice".split(',')
if os.path.exists('list.json'): L=json.load(open('list.json'))
else: L={}
def get(k,p):
    u=f"https://api.mineskin.org/get/list/{p}?size=64&filter={urllib.parse.quote(k)}"
    for a in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'AshenTheFox-video/1.0'}),timeout=20)).get('skins',[])
        except Exception as e:
            time.sleep(3 if '429' in str(e) else 1)
    return []
t=time.time()
for p in (1,2):
    for k in KW:
        if time.time()-t>78: break
        if f'{k}|{p}' in L.get('_done',[]): continue
        for s in get(k,p): L.setdefault(s['url'].split('/')[-1],dict(name=s['name'],uuid=s['uuid'],kw=[]))['kw'].append(k)
        L.setdefault('_done',[]).append(f'{k}|{p}'); time.sleep(.25)
json.dump(L,open('list.json','w')); print(len(L)-1,'skins,',len(L['_done']),'queries')
def dl(h):
    f=f'raw/{h}.png'
    if os.path.exists(f): return 1
    try: open(f,'wb').write(urllib.request.urlopen('https://textures.minecraft.net/texture/'+h,timeout=15).read()); return 1
    except Exception: return 0
with cf.ThreadPoolExecutor(12) as ex:
    n=0
    for r in ex.map(dl,[h for h in L if h!='_done']): 
        n+=r
        if time.time()-t>108: break
print('downloaded',len(os.listdir('raw')))
