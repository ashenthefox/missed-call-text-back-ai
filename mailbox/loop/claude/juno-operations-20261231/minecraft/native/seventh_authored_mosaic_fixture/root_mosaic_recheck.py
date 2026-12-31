from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;s=P/'NATIVE_AUTHORED_MOSAIC_FIXTURE_RECEIPT.json';d=json.loads(s.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keys=['seed','seq','type','event','token','source','destination','reason','consent','predicted_transfer','native_transfer_total','native_source_count','native_destination_count','native_untagged_control_count','native_blocks','authored_tags']
total=0;transfers=0
for seed in (42,1337):
 f=P/f'seed{seed}.log';assert sha(f)==d['native_log_sha256'][f.name]
 raw=[l.split(',')[1:]for l in f.read_text().splitlines()if l.startswith('MOSAIC_ROW,')];rs=[r for r in d['rows']if r['seed']==seed];assert len(raw)==len(rs)==35
 for i,(v,x) in enumerate(zip(raw,rs)):
  assert v[1]=='AUTHORED_FICTION_FIXTURE' and x['seq']==i
  wants=[]
  for k in keys:
   val=x[k]
   if isinstance(val,list):val=';'.join(val)
   elif isinstance(val,dict):val=';'.join(f'{key}:{value}'for key,value in val.items())
   elif isinstance(val,bool):val=str(val).lower()
   else:val=str(val)
   wants.append(val)
  assert v[:1]+v[2:]==wants
  assert x['native_source_count']+x['native_destination_count']==4 and x['native_untagged_control_count']==3
  assert x['native_blocks'][6:]==rs[0]['native_blocks'][6:]
  if i and x['native_transfer_total']!=rs[i-1]['native_transfer_total']:
   y=rs[i-1];assert x['consent'] and x['type']=='AUTHORED_EXPLICIT_NATIVE_BLOCK_TRANSFER' and x['native_transfer_total']==y['native_transfer_total']+1
   assert x['native_source_count']==y['native_source_count']-1 and x['native_destination_count']==y['native_destination_count']+1
   assert x['native_blocks'][x['source']]=='0:0' and x['native_blocks'][x['destination']]==y['native_blocks'][x['source']]
   transfers+=1
  elif i:assert x['native_blocks']==rs[i-1]['native_blocks']
 total+=len(rs)
assert total==70 and transfers==4 and not d['actual_gameplay_verified'] and not d['actual_person_harm_or_presence_verified']
out={'scope':'Root independently matched all70 recorded native data rows and state delta; explicit authored artwork/controller/consent boolean only, no person injury or client.','source_sha256':sha(s),'rows':total,'explicit_transfers':transfers,'native_untagged_control_unchanged':True,'sum_source_destination':4,'actual_client_verified':False}
(P/'ROOT_MOSAIC_LOG_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
