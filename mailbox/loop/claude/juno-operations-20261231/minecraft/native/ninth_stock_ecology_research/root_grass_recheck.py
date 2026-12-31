from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent;s=P/'NATIVE_GRASS_STOCK_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keys=['native_source_before','native_target_before','native_source_cover','native_target_cover','native_source_light','native_target_light','native_source_opacity','native_target_opacity','forced_selected_dx','native_selected_id','manual_stock_callback','native_selected_light','expected_source_after','expected_target_after']
n=0
for seed in (42,1337):
 f=P/f'seed{seed}.log';assert sha(f)==d['native_logs'][f.name]
 before={l.split(',')[2]:l.split(',')[3:]for l in f.read_text().splitlines()if l.startswith('GRASS_BEFORE,')}
 after={l.split(',')[2]:l.split(',')[3:]for l in f.read_text().splitlines()if l.startswith('GRASS_AFTER,')}
 rr=[r for r in d['rows']if r['seed']==seed];assert len(rr)==len(before)==len(after)==7
 for r in rr:
  name=r['scenario'];want=[str(r[k]).lower()if isinstance(r[k],bool)else str(r[k])for k in keys]
  assert before[name]==want
  a=after[name];assert [int(a[0]),int(a[1])]==[r['native_source_after'],r['native_target_after']]
  calls=[]if not r['controlled_rng_calls']else [list(map(int,x.split(':')))for x in a[2].split(';')]
  assert calls==r['controlled_rng_calls']
  assert r['native_source_after']==r['expected_source_after']and r['native_target_after']==r['expected_target_after']
  if not r['manual_stock_callback']:assert (r['native_source_before'],r['native_target_before'])==(r['native_source_after'],r['native_target_after'])
  n+=1
assert n==14 and not d['actual_gameplay_verified']and not d['world_consciousness_verified']
o={'source_sha256':sha(s),'native_records_checked':14,'seeds':2,'manual_callbacks':12,'no_callback':2,'scope':'Root exact stock diagnostic readback/log cases, scripted RNG and manual callback. No natural timing, player or consciousness.'}
(P/'ROOT_STOCK_GRASS_RECHECK.json').write_text(json.dumps(o,indent=2));print(o)
