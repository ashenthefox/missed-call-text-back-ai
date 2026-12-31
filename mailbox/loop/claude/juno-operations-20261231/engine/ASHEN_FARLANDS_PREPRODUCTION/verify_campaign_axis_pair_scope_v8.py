"""Optional two-world same-seed comparator, exact source scope, no automatic selection."""
from pathlib import Path
import hashlib,json,zipfile,copy
p=Path(__file__).resolve().parent;root=p.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();load=lambda f:json.loads(f.read_text())
os=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V18.json';ow=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V7.json';ns=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V19.json';nw=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V8.json'
bs=load(os);bw=load(ow);gate=load(p/'CAMPAIGN_SUPPLEMENTAL_BASE_SCOPE_PREFLIGHT_V7_RECEIPT.json')
assert gate['slate_sha256']==sha(os)and gate['catalogue_sha256']==sha(ow)and gate['actual_client_films']==0
def safe(base,rel,h):
 q=(base/rel).resolve();assert not Path(rel).is_absolute() and '..'not in Path(rel).parts and q.is_relative_to(base.resolve())and q.is_file()and sha(q)==h;return q
def check(s,w):
 assert s['previous_slate_sha256']==sha(os) and w['previous_catalogue_sha256']==sha(ow) and w['release']=='HOLD'
 assert w['base_catalogue']==bw['base_catalogue'] and w['supplemental_base_native_worlds']==bw['supplemental_base_native_worlds'] and w['current_base_totals']==bw['current_base_totals']
 assert w['optional_variants'][:-1]==bw['optional_variants'] and len(w['optional_variants'])==6 and w['aggregate_archive_overlap_included']is True
 assert s['counts']==dict(bs['counts'],actual_disposable_native_save_worlds_including_optional_variants=21)
 assert w['totals_including_optional_variants']=={'archive_count':16,'world_count':21,'native_persisted_chunks':1630,'native_array_hashes':8150,'native_files':138}
 v=w['optional_variants'][-1];assert v['owner_title_order']==v['variant_of_owner_title']==1 and v['actual_client_capture_verified']is False and len(v['worlds'])==2
 ar=safe(root,v['archive_path'],v['archive_sha256']);src=load(safe(root,v['source_receipt_path'],v['source_receipt_sha256']))
 assert src['seed']==20261230 and src['selected_pair_rank']==0 and src['actual_matched_outward_transverse']==[12550808,13] and src['matched_feet_y']==64 and src['all_22_exact_native_raw_chunks_verified']is True
 assert [(x['world_name'],x['persisted_native_chunks'],x['native_array_hash_count'],x['native_file_count'],x['native_biome_name'],x['no_player_tag'],x['inert_authored_player_metadata_only'])for x in v['worlds']]==[('ASHEN_BETA20261230_ONSET_POS_X',97,485,7,'Swampland',False,True),('ASHEN_BETA20261230_ONSET_POS_Z',133,665,8,'Forest',False,True)]
 assert all(z['actual_player_login_or_entity_false'] is True for z in src['worlds'])
 with zipfile.ZipFile(ar)as z:
  assert z.testzip()is None and len(v['exact_native_files'])==len(z.namelist())==15
  for n,d in v['exact_native_files'].items():
   i=z.getinfo(n);assert i.file_size==d['bytes'] and f'{i.CRC:08x}'==d['crc32'] and hashlib.sha256(z.read(i)).hexdigest()==d['sha256']
 assert len(s['titles_and_current_evidence'])==13
 for old,new in zip(bs['titles_and_current_evidence'],s['titles_and_current_evidence']):
  assert new['public_release']=='HOLD'and new['actual_client_footage_verified']is False and new['actual_final_voice_verified']is False
  if old['order']!=1:assert new==old;continue
  assert old=={k:x for k,x in new.items()if k!='optional_authored_native_save_variants'}
  a=new['optional_authored_native_save_variants'];assert len(a)==1 and (a[0]['path'],a[0]['sha256'])==(v['archive_path'],v['archive_sha256']);safe(p,a[0]['capture_map'],a[0]['capture_map_sha256'])
s=load(ns);w=load(nw);check(s,w)
def v(b):return b['optional_variants'][-1]
tests={'wrong_parent':lambda a,b:b.update(previous_catalogue_sha256='0'*64),'change_base':lambda a,b:b['current_base_totals'].update(world_count=21),'remove_prior_variant':lambda a,b:b['optional_variants'].pop(0),'missing_axis':lambda a,b:v(b)['worlds'].pop(),'wrong_title':lambda a,b:v(b).update(owner_title_order=2),'fake_client':lambda a,b:v(b).update(actual_client_capture_verified=True),'hide_inert_metadata':lambda a,b:v(b)['worlds'][0].update(no_player_tag=True),'fake_actual_player':lambda a,b:v(b)['worlds'][1].update(inert_authored_player_metadata_only=False),'hide_biome_confound':lambda a,b:v(b)['worlds'][1].update(native_biome_name='Swampland'),'wrong_archive':lambda a,b:v(b).update(archive_sha256='0'*64),'wrong_map':lambda a,b:a['titles_and_current_evidence'][0]['optional_authored_native_save_variants'][0].update(capture_map_sha256='0'*64),'wrong_files':lambda a,b:v(b)['exact_native_files'].pop(next(iter(v(b)['exact_native_files']))),'count_as_one_world':lambda a,b:b['totals_including_optional_variants'].update(world_count=20),'fake_film':lambda a,b:a['counts'].update(actual_client_films_accepted=1),'replace_original_first_world':lambda a,b:a['titles_and_current_evidence'][0]['actual_disposable_native_save_archives'].clear(),'publish':lambda a,b:a['titles_and_current_evidence'][0].update(public_release='PUBLIC')}
for k,mut in tests.items():
 a=copy.deepcopy(s);b=copy.deepcopy(w);mut(a,b)
 try:check(a,b)
 except (AssertionError,KeyError,ValueError):pass
 else:raise AssertionError(k)
r={'slate_sha256':sha(ns),'catalogue_sha256':sha(nw),'base_worlds':14,'optional_archive_count':6,'optional_overlapping_worlds':7,'additional_optional_pair_worlds':2,'same_native_seed':20261230,'native_biome_confound_disclosed':True,'actual_client_films':0,'release':'HOLD','negative_tests_rejected':list(tests),'scope':'Read-only exact optional axis pair source checks; no default replacement, actual player/client, view, FPS or publication.'}
(p/'CAMPAIGN_AXIS_PAIR_SCOPE_PREFLIGHT_V8_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
