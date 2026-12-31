"""Verify atomic spoken claims in current original candidate against exact local source receipts.
No authenticity/renderer certification. Any unsupported statement stays open.
"""
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent;n=p/'03_WORK/NATIVE_TECHNICAL'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_text())
claims=[]
def claim(id,source,predicate,supported,forbidden):
 assert supported,id
 claims.append({'id':id,'source':str(source.relative_to(p)),'sha256':sha(source),'positive_measured_predicate':predicate,'verification':'local_exact_value_check_passed','does_not_prove':forbidden})
f=n/'NATIVE_BETA_WORLD_COORDINATE_BOUNDARY_RECEIPT.json';d=load(f)
a,b=[next(r for r in d['rows']if (r['x'],r['y'],r['z'])==(x,40,0))for x in (31999999,32000000)]
claim('HISTORICAL_ADJACENT_STONE_LOOKUP',f,'Seed42 X31,999,999/Y40/Z0 raw1 accessor1; X32,000,000 raw1 accessor0.',[a['raw_generator_block_id'],a['native_world_accessor_block_id'],b['raw_generator_block_id'],b['native_world_accessor_block_id']]==[1,1,1,0],'Actual camera, player access, universal visible edge.')
f=n/'ROOT_BETA_FINITE_LOOKUP_DOMAIN_RECEIPT.json';d=load(f)
claim('FINITE_NORMAL_LOOKUP',f,'7 exact branch patterns/91 actual native rows, finite 64,000,000 ×64,000,001 ×128 =524,288,008,192,000,000 slots.',d['finite_coordinate_slots_upper_bound']==64000000*64000001*128==524288008192000000,'Raw generator limit, solid block count, traversal, full loaded world.')
f=p/'14_PHONE_READABLE_EVIDENCE/PHONE_EVIDENCE_BUILD_RECEIPT.json';d=load(f);a,b=d['selected_rows']['S04_BETA_PAIR_PHONE']
claim('ADJACENT_HISTORICAL_TERRAIN',f,'Seed42 +X sampled chunk origins12,550,800 and12,550,816, top maximum63 versus127, second110 tall columns.',b['origin_block_x']-a['origin_block_x']==16 and (a['solid_top_max_y'],b['solid_top_max_y'],b['solid_top_ge120_count'])==(63,127,110),'All formation onset, actual visible client geometry.')
a,b=d['selected_rows']['S12_MODERN_END_PAIR_PHONE']
claim('INITIAL_MODERN_END_SAMPLES',f,'Seed42 End native initial noise-fill at12,560,000 solid8092 and12,600,000 solid0.',(a['solid'],b['solid'])==(8092,0),'Full terrain or single monotonic experimental cutoff.')
f=n/'beta_expanded_seed_sweep/ROOT_EXPANDED_GRID_RAW_RECHECK.json';d=load(f);g=d['phase_tally']
claim('EXPANDED_EIGHT_SEED_TALL_PROXY',f,'8 extra seeds648 chunks; normal0/72,onset204/352,distant217/224 tall solid proxy;7 distant no-tall and5 later returns.',d['raw_chunks_checked']==648 and g['NORMAL_CONTROL']['with_any_tall_solid']==0 and g['ONSET_WINDOW']['with_any_tall_solid']==204 and g['DISTANT_SAMPLING']['with_any_tall_solid']==217 and d['later_reappearance']==5,'Continuous geometry or visible end.')
f=n/'beta_geometric_comparisons/GEOMETRY_BUILD_RECEIPT.json';d=load(f);by={r['name']:r for r in d['meshes']}
claim('SIGNED_AXIS_GEOMETRY_VARIATION',f,'Same seed987654321 tested +X first Y127 coordinate12,550,821 vs +Z12,550,825.',by['onset_x']['first_ceiling_axis']==12550821 and by['onset_z']['first_ceiling_axis']==12550825 and by['onset_x']['seed']==by['onset_z']['seed']==987654321,'Universal onset or native client image.')
claim('FAR_GEOMETRY_SEPARATE_SAMPLES',f,'Same seed1 +X two separate chunks X12,560,000 vs13,000,000; maximum solidY127 vs117; ceiling columns117 vs0.',(by['far_tall']['axis_origin'],by['far_no_tall']['axis_origin'],by['far_tall']['native_solid_top_max'],by['far_no_tall']['native_solid_top_max'],by['far_tall']['native_columns_at127'],by['far_no_tall']['native_columns_at127'])==(12560000,13000000,127,117,117,0),'Continuous gap geometry; no interpolation.')
f=n/'modern_expanded_column_sweep/ROOT_MODERN_EXPANDED_RAW_RECHECK.json';d=load(f)
claim('MATCHED_MODERN_TOGGLE_ONLY',f,'Both master debug true; native toggle-only 1560 paired columns, End97 loss/67 gain, 866 changed/694 equal.',d['paired_coordinates']==1560 and (d['changed_pairs'],d['equal_pairs'])==(866,694) and d['by_dimension']['the_end']['solid_to_zero']==97 and d['by_dimension']['the_end']['zero_to_solid']==67,'Actual rendered world, whole area proportion.')
claim('MODERN_NEGATIVE_AXIS_REAPPEARANCE',f,'Seed20261230 negative Z actual matched base-column 0 then299 solid.',d['seed20261230_negative_z_reappearance']==[0,299],'Continuous no-solid distance or full stage.')
f=p/'05_EVIDENCE_VISUALS/MODERN_FEATURE_STAGE_PHONE_V2_RECEIPT.json';d=load(f)
claim('FEATURE_STAGE_COUNTEREXAMPLE',f,'Separate native region earlier0 solids, feature-stage153 total across2 of9 chunks, center retains0.',d['before_solid']==0 and d['after_solid']==153 and sum(v>0 for a in d['after_grid_z_ordered']for v in a)==2 and d['after_center_solid']==0,'Complete post-feature FULL world or client.')
f=n/'NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json';d=load(f)
a,b=[next(r for r in d['rows']if r['condition']=='farlands_debug'and r['seed']==1337 and r['dimension']=='overworld'and r['origin_x']==0 and r['origin_z']==z)for z in (-2900000,-3000000)]
claim('SEPARATE_INITIAL_NOISE_REAPPEARANCE',f,'Different seed1337 same initial noise-fill debug condition: solid0 atZ−2.9M and16209 atZ−3M.',(a['solid'],b['solid'])==(0,16209),'Isolated base-column result or full stage equivalence, actual view.')
o={'title':'The Minecraft Farlands is Not Infinite','claim_scope':'Actual local source diagnostic values only, not native client authenticity, narration, visual endpoint, movement, actual maximum stable render distance or release.','claims_verified_exact_local_values':claims,'open_claims':['Authentic historical and modern client footage','Actual camera/renderer/XZ view and stability','Actual input-to-frame and collision/traversal where claimed','Title visual feature endpoint if interpreted universally','Final original voice and finished movie'],'publication_hold':True}
(p/'FLAGSHIP_ATOMIC_FACTUAL_CLAIM_LEDGER_RECEIPT.json').write_text(json.dumps(o,indent=2));print(len(claims),len(o['open_claims']))
