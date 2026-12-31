#!/usr/bin/env python3
import pathlib,hashlib,json,csv,zipfile,statistics
from collections import Counter,defaultdict
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((P/'MODERN_GRID_PLAN.json').read_text())
assert sha(P/'MODERN_GRID_PLAN.json')=='f1459132ef946360fc3eaa71bcc3a0568055182395d968d37eaccb91ae319736'
assert sha(P/'grid.tsv')=='5dba43d166847d5ece5a2faf5b86d03b50b2746a884d47623b789c4c25eb6eb2'
seedList=plan['seeds'];coords={(r['dimension'],r['x'],r['z']):r for r in plan['coordinates']}
assert len(seedList)==8 and not set(seedList)&{42,1337} and len(coords)==195
assert [(d,int(x),int(z)) for d,x,z in (l.split('\t') for l in (P/'grid.tsv').read_text().splitlines())]==list(coords)
conditions=plan['conditions'];modeMaps={};allrows=[];material={}
def boolx(x):assert x in ('true','false');return x=='true'
def parse_metrics(raw):
 vals=list(map(int,raw[:5]));low=None if raw[5]=='none' else int(raw[5]);top=None if raw[6]=='none' else int(raw[6]);return dict(zip(('air','water','lava','solid','other','solid_min_y','solid_max_y'),vals+[low,top]))
def metrics(a,mn,classes):
 masks={k:np.zeros(a.shape,dtype=bool) for k in ('air','water','lava','solid','other')}
 for id in np.unique(a):
  k=classes[int(id)]['category'];masks[k]|=a==id
 result={k:int(v.sum()) for k,v in masks.items()}
 assert sum(result.values())==len(a)
 ys=np.where(masks['solid'])[0];result['solid_min_y']=int(ys[0])+mn if len(ys) else None;result['solid_max_y']=int(ys[-1])+mn if len(ys) else None
 return result
for mode in conditions:
 log=list(csv.reader((P/(mode+'.log')).read_text().splitlines()))
 # debug flags native output exact.
 assert ['MODERN_GRID_META',mode,'true',str(mode=='farlands_debug').lower(),'5018','32','8','195'] in log
 assert ['MODERN_GRID_PASS',mode,'1560'] in log
 assert {int(r[2]) for r in log if r and r[0]=='MODERN_GRID_SEED_PASS' and r[1]==mode and r[3]=='195'}==set(seedList)
 classes={}
 for r in log:
  if not r or r[0]!='MODERN_GRID_STATE':continue
  _,md,id,text=r;id=int(id);assert md==mode
  name,isAir,isWater,isLava,isSolid,fluidEmpty=text.rsplit(':',5)
  flags=list(map(boolx,[isAir,isWater,isLava,isSolid,fluidEmpty]))
  a,w,l,s,f=flags
  category='air' if a else 'water' if w else 'lava' if l else 'solid' if s else 'other'
  if w or l:assert not f
  elif a:assert f
  if category=='solid':assert f
  value={'block':name,'native_is_air':a,'native_is_water':w,'native_is_lava':l,'native_is_solid':s,'native_fluid_empty':f,'category':category}
  if id in material:assert material[id]==value
  classes[id]=material[id]=value
 modeRows={};rr=[r for r in log if r and r[0]=='MODERN_GRID_ROW'];assert len(rr)==1560
 for r in rr:
  _,md,ss,dim,x,z,mn,h,noiseMin,noiseH,actMin,actH,*tail=r
  seed,x,z,mn,h,noiseMin,noiseH,actMin,actH=map(int,(ss,x,z,mn,h,noiseMin,noiseH,actMin,actH))
  assert md==mode and seed in seedList and (dim,x,z) in coords and (seed,dim,x,z) not in modeRows
  expectedDim={'overworld':(-64,384),'the_nether':(0,256),'the_end':(0,256)}[dim]
  assert (mn,h)==expectedDim and actMin==noiseMin and actH==noiseH and actMin>=mn and actMin+actH<=mn+h
  full,active=parse_metrics(tail[:7]),parse_metrics(tail[7:14]);digest,ids=tail[14:]
  p=P/mode/f'{seed}_{dim}_{x}_{z}.states';raw=p.read_bytes();assert sha(p)==digest and len(raw)==h*4
  a=np.frombuffer(raw,dtype='>u4');stateCounts={int(id):int(n) for id,n in zip(*np.unique(a,return_counts=True))}
  assert stateCounts=={int(id):int(n) for id,n in (v.split(':') for v in ids.split(';'))}
  assert metrics(a,mn,classes)==full and metrics(a[actMin-mn:actMin-mn+actH],actMin,classes)==active
  padding=np.concatenate((a[:actMin-mn],a[actMin-mn+actH:]));assert all(classes[int(x)]['native_is_air'] for x in np.unique(padding)) and len(padding)==h-actH
  q={'condition':mode,'seed':seed,**coords[dim,x,z],'dimension_min_y':mn,'dimension_height':h,'noise_settings_min_y':noiseMin,'noise_settings_height':noiseH,'native_returned_min_y':actMin,'native_returned_height':actH,'native_accessor_padding_air_count':h-actH,'full_dimension_metrics':full,'active_noise_metrics':active,'raw_id_counts':stateCounts,'raw_file':str(p.relative_to(P)),'raw_sha256':digest}
  modeRows[seed,dim,x,z]=(q,a);allrows.append(q)
 assert set(modeRows)=={(seed,dim,x,z) for seed in seedList for dim,x,z in coords} and len(list((P/mode).glob('*.states')))==1560
 modeMaps[mode]=modeRows
pairs=[];groups=defaultdict(list);axisGroups=defaultdict(list)
for k,(a,rawA) in modeMaps['debug_control'].items():
 b,rawB=modeMaps['farlands_debug'][k]
 assert a['dimension_height']==b['dimension_height'] and a['native_returned_height']==b['native_returned_height'] and a['native_returned_min_y']==b['native_returned_min_y']
 diff=rawA!=rawB;activeA=a['active_noise_metrics'];activeB=b['active_noise_metrics']
 q={'seed':a['seed'],'dimension':a['dimension'],'axis':a['axis'],'radius':a['radius'],'phase':a['phase'],'x':a['x'],'z':a['z'],'raw_state_change_count':int(diff.sum()),'raw_exact_equal':not bool(diff.any()),'native_control_active':activeA,'native_farlands_active':activeB,'control_raw_sha256':a['raw_sha256'],'farlands_raw_sha256':b['raw_sha256']}
 pairs.append(q);groups[a['dimension'],a['phase']].append(q)
 if a['axis']!='ORIGIN':axisGroups[a['seed'],a['dimension'],a['axis']].append(q)
stats=[]
for (dim,phase),rs in sorted(groups.items()):
 stats.append({'dimension':dim,'phase':phase,'pairs':len(rs),'changed_pairs':sum(not r['raw_exact_equal'] for r in rs),'changed_state_positions_total':sum(r['raw_state_change_count'] for r in rs),'control_no_solid':sum(r['native_control_active']['solid']==0 for r in rs),'farlands_no_solid':sum(r['native_farlands_active']['solid']==0 for r in rs),'control_solid_to_farlands_no_solid':sum(r['native_control_active']['solid']>0 and r['native_farlands_active']['solid']==0 for r in rs),'control_no_solid_to_farlands_solid':sum(r['native_control_active']['solid']==0 and r['native_farlands_active']['solid']>0 for r in rs),'farlands_all_air':sum(r['native_farlands_active']['water']==r['native_farlands_active']['lava']==r['native_farlands_active']['solid']==r['native_farlands_active']['other']==0 for r in rs),'farlands_no_solid_but_fluid':sum(r['native_farlands_active']['solid']==0 and r['native_farlands_active']['water']+r['native_farlands_active']['lava']>0 for r in rs),'control_active_solid_mean':statistics.mean(r['native_control_active']['solid'] for r in rs),'farlands_active_solid_mean':statistics.mean(r['native_farlands_active']['solid'] for r in rs)})
axisSummary=[];reappear=[];decline=[];changedToSame=[];allPairsByRadius=defaultdict(list)
for (seed,dim,axis),rs in sorted(axisGroups.items()):
 rs.sort(key=lambda r:r['radius']);assert len(rs)==16
 first=next((r for r in rs if not r['raw_exact_equal']),None)
 axisSummary.append({'seed':seed,'dimension':dim,'axis':axis,'first_sampled_change_radius':first['radius'] if first else None,'first_sampled_change_coord':[first['x'],first['z']] if first else None,'changed_pairs':sum(not r['raw_exact_equal'] for r in rs),'farlands_solid_positive_columns':sum(r['native_farlands_active']['solid']>0 for r in rs),'not_exact_continuous_threshold_claim':True})
 for r in rs:allPairsByRadius[dim,axis,r['radius']].append(r)
 for a,b in zip(rs,rs[1:]):
  sa,sb=a['native_farlands_active']['solid'],b['native_farlands_active']['solid']
  if sb<sa:decline.append({'seed':seed,'dimension':dim,'axis':axis,'from_radius':a['radius'],'to_radius':b['radius'],'from_solid':sa,'to_solid':sb})
  if sa==0 and sb>0 and any(not q['raw_exact_equal'] for q in rs if q['radius']<=a['radius']):
   reappear.append({'seed':seed,'dimension':dim,'axis':axis,'no_solid_at':a['radius'],'solid_reappears_at':b['radius'],'farlands_solid_count':sb,'control_solid_at_no_solid':a['native_control_active']['solid'],'control_solid_at_reappear':b['native_control_active']['solid']})
  if not a['raw_exact_equal'] and b['raw_exact_equal']:changedToSame.append({'seed':seed,'dimension':dim,'axis':axis,'changed_radius':a['radius'],'equal_radius':b['radius'],'both_empty_at_equal':a['native_farlands_active']['solid']==0 and b['native_farlands_active']['solid']==0 and b['native_control_active']['solid']==0})
radiusSummary=[]
for (dim,axis,radius),rs in sorted(allPairsByRadius.items()):
 radiusSummary.append({'dimension':dim,'axis':axis,'radius':radius,'seeds':len(rs),'changed_seeds':sum(not r['raw_exact_equal'] for r in rs),'farlands_no_solid_seeds':sum(r['native_farlands_active']['solid']==0 for r in rs),'farlands_solid_min':min(r['native_farlands_active']['solid'] for r in rs),'farlands_solid_max':max(r['native_farlands_active']['solid'] for r in rs)})
server=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';prior=P.parent/'NATIVE_BASE_COLUMN_DIAGNOSTIC_RECEIPT.json';cp=P.parent/'OFFICIAL_SERVER_CP_RECEIPT.json'
with zipfile.ZipFile(server) as z:
 classNames=['net/minecraft/SharedConstants.class','net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator.class','net/minecraft/world/level/NoiseColumn.class','net/minecraft/world/level/levelgen/RandomState.class','net/minecraft/world/level/levelgen/synth/GradientNoise.class','net/minecraft/world/level/levelgen/synth/PerlinNoise.class','net/minecraft/world/level/levelgen/synth/BlendedNoise.class','net/minecraft/world/level/levelgen/synth/SimplexNoise.class']
 classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in classNames}
summary={'new_seeds':8,'dimensions':3,'paired_coordinates':len(pairs),'native_query_rows':len(allrows),'raw_bytes':sum(r['dimension_height']*4 for r in allrows),'exact_changed_pairs':sum(not r['raw_exact_equal'] for r in pairs),'exact_equal_pairs':sum(r['raw_exact_equal'] for r in pairs),'changed_state_positions_total':sum(r['raw_state_change_count'] for r in pairs),'native_debug_solid_adjacent_declines':len(decline),'sampled_solid_reappearance_after_zero_with_prior_change':len(reappear),'sampled_changed_to_equal_pairs':len(changedToSame),'matched_debug_master_true':True}
q={'scope':'Exact official modern26.3-pre2 native normal-preset getBaseColumn, matched debug master true with only Farlands toggle different; finite eight-new-seed signed-axis grid. Native full dimension accessor and active returned noise interval distinguished; exact raw uint32 big-endian state IDs; native state category predicates. No client/pixel/final surface/carver/feature/structure/full chunk save/collision/traversal/visual endpoint. No unsampled coordinate or exact transition claim.','summary':summary,'plan_sha256':sha(P/'MODERN_GRID_PLAN.json'),'grid_sha256':sha(P/'grid.tsv'),'prior_flag_off_off_column_receipt_sha256':sha(prior),'official_server_bundle_sha256':json.loads(cp.read_text())['source_bundle_sha256'],'official_server_inner_sha256':sha(server),'source_class_hashes':classes,'source_sha256':sha(P/'ModernExpandedColumnProbe.java'),'verifier_sha256':sha(P/'verify_modern_grid.py'),'native_log_sha256':{m:sha(P/(m+'.log')) for m in conditions},'native_encountered_state_registry':material,'phase_dimension_summary':stats,'per_seed_dimension_axis_summary':axisSummary,'per_radius_dimension_axis_summary':radiusSummary,'sampled_solid_declines':decline,'sampled_zero_to_solid_reappearances_after_change':reappear,'sampled_change_to_equal':changedToSame,'paired_rows':pairs,'native_rows':allrows,'actual_gameplay_verified':False}
(P/'NATIVE_MODERN_EXPANDED_COLUMN_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({'summary':summary,'phase_dimension_summary':stats},indent=2))
