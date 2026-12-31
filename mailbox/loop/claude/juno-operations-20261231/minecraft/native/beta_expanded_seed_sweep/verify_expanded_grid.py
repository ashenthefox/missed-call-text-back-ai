#!/usr/bin/env python3
import pathlib,hashlib,json,csv,zipfile,statistics
from collections import Counter,defaultdict
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((P/'GRID_PLAN.json').read_text());assert sha(P/'GRID_PLAN.json')=='a4630692fae88220e94d6655cfe39cd9e6a174c73f665ef4bf8c64db6ea6ec22'
assert sha(P/'grid.tsv')=='ba0b881470503e658007eb5e31038c7428002b84892ba1b5f5ac80e35cc2a79a'
prior=P.parent/'NATIVE_BETA_JAVA8_REPLAY_RECEIPT.json';old=json.loads(prior.read_text())
priorChunkCount=sum(r['count'] for r in old['rows']);assert priorChunkCount==216 and all(r['exact_byte_identical']==r['count'] for r in old['rows'])
seedList=plan['seeds'];assert len(seedList)==len(set(seedList))==8 and not set(seedList)&{42,1337}
coords={(c['cx'],c['cz']):c for c in plan['coordinates']};assert len(coords)==81
assert [(int(x),int(z)) for x,z in (l.split('\t') for l in (P/'grid.tsv').read_text().splitlines())]==list(coords)
assert plan['chunk_count']==len(coords)*len(seedList)==648
allrows=[];material={};byPhase=defaultdict(list)
Y=np.arange(128,dtype=np.int16)[None,:]
def tops(mask):
 t=np.where(mask,Y,-1).max(axis=1);return (int(t.min()),int(t.max()),int(t.sum()),int((t>=120).sum()),int((t==127).sum()))
def topdict(t):return {'min':t[0],'max':t[1],'sum':t[2],'mean':t[2]/256,'columns_ge120':t[3],'columns_at127':t[4]}
for seed in seedList:
 log=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['EXPANDED_META',str(seed),'yf','81'] in log and ['EXPANDED_NATIVE_PASS',str(seed),'81'] in log
 classes={int(r[2]):r[3] for r in log if r and r[0]=='EXPANDED_MATERIAL'}
 for i,v in classes.items():
  name,solid,blocks,opaque,fluid=v.split(':')
  assert i>0 and solid in ('true','false') and fluid in ('true','false')
  # independent expected native historical material class and categorical meaning.
  if i in (8,9,10,11):assert name=='sg' and solid=='false' and fluid=='true'
  else:assert name=='ln' and solid=='true' and fluid=='false'
  if i in material:assert material[i]==v
  material[i]=v
 rows=[r for r in log if r and r[0]=='EXPANDED_ROW'];assert len(rows)==81
 seen=set()
 for r in rows:
  _,ss,cx,cz,air,solid,fluid,other,*tail=r
  cx,cz,air,solid,fluid,other=map(int,(cx,cz,air,solid,fluid,other));assert ss==str(seed) and (cx,cz) in coords and (cx,cz) not in seen;seen.add((cx,cz))
  st,ft,nt=[tuple(map(int,tail[i:i+5])) for i in (0,5,10)]
  h,ids=tail[15:]
  p=P/f'seed{seed}'/f'{seed}_{cx}_{cz}.bin';raw=p.read_bytes();assert len(raw)==32768 and sha(p)==h
  a=np.frombuffer(raw,dtype=np.uint8).reshape(256,128);counts={int(i):int(n) for i,n in zip(*np.unique(a,return_counts=True))}
  expectCounts={int(i):int(n) for i,n in (q.split(':') for q in ids.split(';'))};assert counts==expectCounts
  solidIDs=[i for i in counts if i and classes[i].split(':')[1]=='true'];fluidIDs=[i for i in counts if i and classes[i].split(':')[-1]=='true']
  s=np.isin(a,solidIDs);f=np.isin(a,fluidIDs);n=a!=0
  actual=(int((~n).sum()),int(s.sum()),int(f.sum()),int((n&~s&~f).sum()))
  assert actual==(air,solid,fluid,other) and sum(actual)==32768
  assert (tops(s),tops(f),tops(n))==(st,ft,nt)
  c=coords[cx,cz];q={'seed':seed,**c,'block_origin':[cx*16,cz*16],'raw_file':str(p.relative_to(P)),'raw_sha256':h,'block_id_counts':counts,'native_material_air_count':air,'native_material_solid_count':solid,'native_material_fluid_count':fluid,'native_other_nonair_count':other,'solid_top':topdict(st),'fluid_top':topdict(ft),'nonair_top':topdict(nt)}
  allrows.append(q);byPhase[c['phase']].append(q)
 assert seen==set(coords) and len(list((P/f'seed{seed}').glob('*.bin')))==81
assert len(allrows)==648
group={}
for phase,rows in byPhase.items():
 group[phase]={'chunks':len(rows),'native_block_bytes':sum(32768 for _ in rows),'chunks_with_any_solid_top_ge120':sum(r['solid_top']['columns_ge120']>0 for r in rows),'chunks_with_any_solid_at_y127':sum(r['solid_top']['columns_at127']>0 for r in rows),'total_solid_top_ge120_columns':sum(r['solid_top']['columns_ge120'] for r in rows),'total_solid_top_y127_columns':sum(r['solid_top']['columns_at127'] for r in rows),'solid_top_min':min(r['solid_top']['min'] for r in rows),'solid_top_max':max(r['solid_top']['max'] for r in rows),'mean_solid_top':statistics.mean(r['solid_top']['mean'] for r in rows),'mean_nonair_top':statistics.mean(r['nonair_top']['mean'] for r in rows),'native_air':sum(r['native_material_air_count'] for r in rows),'native_solid':sum(r['native_material_solid_count'] for r in rows),'native_fluid':sum(r['native_material_fluid_count'] for r in rows),'native_other':sum(r['native_other_nonair_count'] for r in rows)}
byAxis=[];declines=[];zeroReappear=[];farWithout=[];axisByRadius=defaultdict(list)
for seed in seedList:
 for axis in ('POS_X','NEG_X','POS_Z','NEG_Z'):
  rows=sorted([r for r in allrows if r['seed']==seed and r['axis']==axis],key=lambda r:r['radius'])
  assert len(rows)==20
  normal=[r for r in rows if r['phase']=='NORMAL_CONTROL'];near=[r for r in rows if r['phase']=='ONSET_WINDOW'];far=[r for r in rows if r['phase']=='DISTANT_SAMPLING']
  def tall(r):return r['solid_top']['columns_ge120']
  first=next((r for r in near if tall(r)>0),None)
  byAxis.append({'seed':seed,'axis':axis,'normal_max_top':max(r['solid_top']['max'] for r in normal),'normal_any_tall':any(tall(r)>0 for r in normal),'first_sampled_onset_tall_radius':first['radius'] if first else None,'first_sampled_onset_tall_chunk':[first['cx'],first['cz']] if first else None,'not_exact_continuous_onset_claim':True,'onset_chunks_tall':sum(tall(r)>0 for r in near),'distant_chunks_tall':sum(tall(r)>0 for r in far),'distant_mean_top':statistics.mean(r['solid_top']['mean'] for r in far)})
  for r in rows:axisByRadius[(axis,r['radius'])].append(r)
  for prev,next_ in zip(near+far,(near+far)[1:]):
   if tall(next_)<tall(prev):declines.append({'seed':seed,'axis':axis,'from_radius':prev['radius'],'to_radius':next_['radius'],'from_tall':tall(prev),'to_tall':tall(next_),'from_solid_top_mean':prev['solid_top']['mean'],'to_solid_top_mean':next_['solid_top']['mean']})
   if tall(prev)>0 and tall(next_)==0:zeroReappear.append({'seed':seed,'axis':axis,'tall_at':prev['radius'],'zero_at':next_['radius'],'later_tall_radius':next((r['radius'] for r in near+far if r['radius']>next_['radius'] and tall(r)>0),None)})
  farWithout.extend({'seed':seed,'axis':axis,'radius':r['radius'],'max_top':r['solid_top']['max'],'mean_top':r['solid_top']['mean']} for r in far if not tall(r))
axisRadius=[]
for (axis,radius),rows in sorted(axisByRadius.items()):
 axisRadius.append({'axis':axis,'radius':radius,'sampled_seeds':len(rows),'seeds_with_any_tall':sum(r['solid_top']['columns_ge120']>0 for r in rows),'mean_solid_top':statistics.mean(r['solid_top']['mean'] for r in rows),'minimum_tall_columns':min(r['solid_top']['columns_ge120'] for r in rows),'maximum_tall_columns':max(r['solid_top']['columns_ge120'] for r in rows)})
jar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('yf.class','lm.class','fd.class','ln.class','sg.class','lu.class','uu.class')}
summary={'extra_seed_count':8,'seed_axis_pairs':32,'chunks':648,'raw_bytes':648*32768,'origin_and_axis_normal_controls':72,'onset_window_chunks':352,'distant_chunks':224,'prior_separate_native_replay_chunks':priorChunkCount,'disjoint_total_with_prior':648+priorChunkCount,'adjacent_sampled_tall_column_count_declines':len(declines),'positive_to_zero_sampled_transitions':len(zeroReappear),'later_reappearance_after_zero':sum(r['later_tall_radius'] is not None for r in zeroReappear),'distant_chunks_without_tall_columns':len(farWithout)}
q={'scope':'Direct official Beta1.7.3 native yf.b pre-population raw chunks from fixed finite signed-axis grid, 8 extra seeds. Actual native raw arrays, native chunk accessor equality, native material a() and d() observed mapping; independent raw array analysis. No population/decorative completion, world accessor/provider cache behavior, actual renderer/client pixels, traversal, collision or exact visual endpoint. Tall y>=120 and top y127 are measured geometric proxy, not Farlands definition.','summary':summary,'plan_sha256':sha(P/'GRID_PLAN.json'),'grid_sha256':sha(P/'grid.tsv'),'prior_native_replay_receipt_sha256':sha(prior),'official_beta_jar_sha256':sha(jar),'source_class_hashes':classes,'source_sha256':sha(P/'ExpandedBetaGeneratorProbe.java'),'verifier_sha256':sha(P/'verify_expanded_grid.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in seedList},'native_id_material_flags':material,'phase_groups':group,'per_seed_axis':byAxis,'per_axis_radius':axisRadius,'sampled_tall declines':declines,'positive_to_zero_then_optional_reappearance':zeroReappear,'distant_no_tall_counterexamples':farWithout,'rows':allrows,'actual_gameplay_verified':False}
(P/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({'summary':summary,'groups':group,'first_onset':byAxis},indent=2))
