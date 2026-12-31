import json,pathlib,hashlib,urllib.request,concurrent.futures,zipfile,shutil
root=pathlib.Path(__file__).resolve().parent
base=root.parent/'audit/recovery_archives/ASHEN_MC_RECOVERY_MINIMAL_SOURCE_QA.zip/mc_recovery_selected/official_runtime'
def get(url): 
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Ashen-runtime-recovery'}),timeout=90) as x:return x.read()
def store(path,data,h,algo='sha256'):
 assert hashlib.new(algo,data).hexdigest()==h,(path,h)
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
def mod(r):
 url=f'https://api.modrinth.com/v2/project/{r["mod"]}/version?game_versions=%5B%221.21.11%22%5D&loaders=%5B%22fabric%22%5D'
 versions=json.loads(get(url))
 candidates=[f for v in versions for f in v['files'] if f['filename']==r['name'] and f['hashes']['sha1']==r['sha1']]
 assert len(candidates)>=1, (r['name'], 'not found')
 store(root/'rig/game/mods'/r['name'],get(candidates[0]['url']),r['sha256']);print('mod verified',r['name'],flush=True)
def assets():
 m=json.loads((root/'version_manifest.json').read_text());r=next(x for x in m['versions'] if x['id']=='1.21.11')
 v=get(r['url']);store(root/'version.json',v,r['sha1'],'sha1');a=json.loads(v)['assetIndex'];store(root/'mc/assets/indexes'/f"{a['id']}.json",get(a['url']),a['sha1'],'sha1');print('asset index verified',flush=True)
def repo(name,dest):
 url='https://raw.githubusercontent.com/pbisjoint/missed-call-text-back-ai/cc8107f8355e5e45ba01ae7359c76839e52caaf6/'+name
 d=get(url);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(d);print('owner repo',name,len(d),flush=True)
def map_setup():
 with zipfile.ZipFile(root/'map.zip') as z:
  z.extractall(root/'map_extract')
 p=root/'map_extract'
 world=next(x for x in p.rglob('Kingsfall SMP') if x.is_dir())
 game=root/'rig/game';(game/'saves').mkdir(parents=True,exist_ok=True);shutil.copytree(world,game/'saves/Kingsfall SMP',dirs_exist_ok=True)
 for suffix in ['vexbot_skins','vexbot_teamskins']:
  folder=next((x for x in p.rglob('*'+suffix) if x.is_dir()),None)
  if folder:shutil.copytree(folder,game/suffix,dirs_exist_ok=True)
 game.mkdir(exist_ok=True);shutil.copy(base/'rig/game/options.txt',game/'options.txt')
 shutil.copy(base/'rig/game/vexbot_settings.json',game/'vexbot_settings.json')
 (game/'mods').mkdir(exist_ok=True)
 shutil.copy(base/'rig/game/mods/ashen_trainer_local_skin.jar',game/'mods')
 film=next((root.parent/'audit/windows_overlays').rglob('film.jar'));shutil.copy(film,game/'mods')
 print('World and camera copied',flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as e:
 tasks=[e.submit(mod,r) for r in json.loads((base/'OFFICIAL_MODS_RECEIPT.json').read_text())]
 tasks += [e.submit(assets), e.submit(map_setup),e.submit(repo,'mailbox/tools/noscreen/libglfw_noscreen.so',root/'noscreen/libglfw_noscreen.so'),e.submit(repo,'mailbox/myth/11_film_rig/ashen_skin_pack.zip',root/'rig/game/resourcepacks/ashen_skin_pack.zip')]
 for t in concurrent.futures.as_completed(tasks):
  try:t.result()
  except Exception as x:print('FAILED',repr(x),flush=True)
