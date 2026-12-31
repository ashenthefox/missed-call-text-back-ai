from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json';d=json.loads(s.read_text())
assert sha(p/'GRID_PLAN.json')==d['plan_sha256'] and sha(p/'grid.tsv')==d['grid_sha256']
solid={int(x) for x,v in d['native_id_material_flags'].items() if v.endswith(':false') and v.startswith('ln:true:true:true:')}
fluid={int(x) for x,v in d['native_id_material_flags'].items() if v.endswith(':true') and v.startswith('sg:false:true:false:')}
assert solid=={1,2,3,7,12,13,24,79} and fluid=={9,10}
keys=set();gr=defaultdict(list);rawbytes=0;by_phase=defaultdict(list)
for r in d['rows']:
 k=(r['seed'],r['cx'],r['cz']);assert k not in keys;keys.add(k)
 f=p/r['raw_file'];b=f.read_bytes();assert len(b)==32768 and sha(f)==r['raw_sha256'];rawbytes+=len(b)
 c=Counter(b);assert {str(x):y for x,y in c.items()}==r['block_id_counts']
 assert c[0]==r['native_material_air_count'] and sum(c[x]for x in solid)==r['native_material_solid_count'] and sum(c[x]for x in fluid)==r['native_material_fluid_count']
 assert sum(c.values())==r['native_material_air_count']+r['native_material_solid_count']+r['native_material_fluid_count']
 def high(allowed):
  h=[next((y for y in range(127,-1,-1) if b[i+y] in allowed),-1)for i in range(0,32768,128)]
  return {'min':min(h),'max':max(h),'sum':sum(h),'mean':sum(h)/256,'columns_ge120':sum(x>=120 for x in h),'columns_at127':sum(x==127 for x in h)}
 for name,allowed in [('solid_top',solid),('fluid_top',fluid),('nonair_top',solid|fluid)]:assert high(allowed)==r[name]
 gr[(r['seed'],r['axis'])].append(r);by_phase[r['phase']].append(r)
assert len(keys)==648 and rawbytes==21233664
first=[];declines=0;zeros=0;reappears=0
for (seed,axis),rows in gr.items():
 if axis=='ORIGIN':continue
 rr=sorted(rows,key=lambda x:x['radius'])
 onset=[r for r in rr if r['phase']=='ONSET_WINDOW' and r['solid_top']['columns_ge120']>0]
 first.append(min(r['radius']for r in onset))
 for i,(a,b) in enumerate(zip(rr,rr[1:])):
  x=a['solid_top']['columns_ge120'];y=b['solid_top']['columns_ge120']
  if y<x:declines+=1
  if x>0 and y==0:
   zeros+=1;reappears+=any(z['solid_top']['columns_ge120']>0 for z in rr[i+2:])
assert Counter(first)=={784426:16,784427:16} and (declines,zeros,reappears)==(162,7,5)
tally={}
for phase,rr in by_phase.items():
 x=d['phase_groups'][phase];counts=sum(r['solid_top']['columns_ge120']>0 for r in rr)
 assert (len(rr),counts)==(x['chunks'],x['chunks_with_any_solid_top_ge120'])
 tally[phase]={'chunks':len(rr),'with_any_tall_solid':counts,'without_any_tall_solid':len(rr)-counts,'mean_highest_solid_y':sum(r['solid_top']['sum']for r in rr)/(256*len(rr))}
out={'source_sha256':sha(s),'raw_chunks_checked':len(keys),'exact_raw_ids_checked':rawbytes,'unique_seeds':len({x[0]for x in keys}),'phase_tally':tally,'first_sampled_tall_radius_counts':dict(Counter(first)),'adjacent_sampled_tall_declines':declines,'positive_to_zero':zeros,'later_reappearance':reappears,'scope':'Independent Python raw byte verification, tall Y>=120 geometric proxy not feature definition; no exact onset/end, world access, client, or continuum.'}
(p/'ROOT_EXPANDED_GRID_RAW_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
