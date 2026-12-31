import json, pathlib, hashlib, urllib.request, concurrent.futures, time
root=pathlib.Path(__file__).resolve().parent
base=root.parent/'audit/recovery_archives/ASHEN_MC_RECOVERY_MINIMAL_SOURCE_QA.zip/mc_recovery_selected/official_runtime'
rows=json.loads((base/'OFFICIAL_NONMUSIC_FETCH_RECEIPT.json').read_text())
def fetch(r):
 dest=root/r['dest'].split('official_runtime/',1)[1]; dest.parent.mkdir(parents=True,exist_ok=True)
 for i in range(3):
  try:
   if dest.exists() and hashlib.sha1(dest.read_bytes()).hexdigest()==r['sha1']: return True,r['key']
   with urllib.request.urlopen(urllib.request.Request(r['url'],headers={'User-Agent':'Ashen-runtime-recovery'}),timeout=45) as resp: b=resp.read()
   if hashlib.sha1(b).hexdigest()!=r['sha1']:raise ValueError('hash mismatch')
   dest.write_bytes(b);return True,r['key']
  except Exception as e: err=str(e);time.sleep(i)
 return False,(r['key'],err)
with concurrent.futures.ThreadPoolExecutor(16) as e:
 for i,(ok,k) in enumerate(e.map(fetch,rows),1):
  if not ok or i%10==0:print(i,ok,k,flush=True)
print('done',flush=True)
