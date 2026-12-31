from pathlib import Path
from collections import Counter
import json,hashlib,struct
p=Path(__file__).resolve().parent;n=p.parent/'modern_expanded_column_sweep'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_COLUMN_CHUNK_BRIDGE_RECEIPT.json';d=json.loads(s.read_text())
par=n/'NATIVE_MODERN_EXPANDED_COLUMN_RECEIPT.json';orig=json.loads(par.read_text());assert sha(par)==d['parent_receipt_sha256'] and sha(p/'PLAN.json')==d['plan_sha256']
cat={int(k):v['category']for k,v in d['state_flags'].items()}
def read(cond,name):
 f=p/cond/name;x=d['sources'][cond][name];b=f.read_bytes();assert len(b)==x['bytes'] and sha(f)==x['sha256'];return b,struct.unpack('>'+str(len(b)//4)+'I',b)
def count(a):return Counter(cat[x]for x in a)
rows=[];num=0;raw=0
for r in d['rows']:
 cond=r['condition'];z=r['z'];key=f'0_{z}'
 pa=next(x for x in orig['native_rows']if x['condition']==cond and x['seed']==20261230 and x['dimension']=='overworld' and (x['x'],x['z'])==(0,z))
 base,b=read(cond,key+'_base_local0.states');b8,b_8=read(cond,key+'_base_local8.states')
 assert (n/pa['raw_file']).read_bytes()==base and sha(n/pa['raw_file'])==r['parent_anchor_sha256'];raw+=len(base)+len(b8);num+=2
 assert count(b)['solid']==r['columns']['0']['metrics']['base']['solid']
 values=[count(b)['solid']]
 for stage in ('fill','surface','carvers'):
  rawb,a=read(cond,key+'_'+stage+'.states');raw+=len(rawb);num+=1
  assert len(a)==16*16*384;full=count(a)
  for k in ('air','water','lava','solid','other'):assert full[k]==r['chunks'][stage][k]
  anchor=a[:384];inside=a[(8*16+8)*384:(8*16+9)*384]
  for k,seq in [('0',anchor),('8',inside)]:
   c=count(seq)
   for name in ('air','water','lava','solid','other'):assert c[name]==r['columns'][k]['metrics'][stage][name]
  values.append(count(anchor)['solid'])
  assert sum(not any(cat[y]=='solid'for y in a[i:i+384])for i in range(0,len(a),384))==r['chunks'][stage]['columns_without_solid']
 rows.append({'condition':cond,'z':z,'anchor_solid_base_fill_surface_carvers':values,'chunk_solid_fill_surface_carvers':[r['chunks'][k]['solid']for k in ('fill','surface','carvers')]})
assert len(rows)==4 and num==20
cases={(r['condition'],r['z']):r for r in rows}
assert cases['farlands_debug',-3000000]['anchor_solid_base_fill_surface_carvers']==[0,0,0,0]
assert cases['farlands_debug',-3200000]['anchor_solid_base_fill_surface_carvers']==[299,0,0,0]
assert cases['farlands_debug',-3200000]['chunk_solid_fill_surface_carvers']==[0,0,0]
assert cases['debug_control',-3000000]['anchor_solid_base_fill_surface_carvers']==[121]*4 and cases['debug_control',-3200000]['anchor_solid_base_fill_surface_carvers']==[217]*4
out={'source_sha256':sha(s),'parent_receipt_sha256':sha(par),'native_raw_arrays_checked':num,'native_raw_bytes_checked':raw,'paired_records':rows,'scope':'Root independently read exact native base and full isolated doFill/surface/carvers arrays. 299 base-column solids at X0, Z−3.2M do not appear in matching fill/surface/carvers. Not FULL, not final terrain/visual/player.'}
(p/'ROOT_COLUMN_STAGE_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
