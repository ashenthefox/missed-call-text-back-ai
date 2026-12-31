"""Strict additive new historical base world. No variant, modern actor or actual footage promotion."""
from pathlib import Path
import hashlib,json,zipfile,copy
p=Path(__file__).resolve().parent;root=p.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
load=lambda f:json.loads(f.read_text())
os=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V17.json';ow=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V6.json'
ns=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V18.json';nw=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V7.json'
bs=load(os);bw=load(ow);gate=load(p/'CAMPAIGN_VARIANT_SCOPE_PREFLIGHT_V6_RECEIPT.json')
assert gate['slate_sha256']==sha(os)and gate['catalogue_sha256']==sha(ow)and gate['actual_client_films']==0
def safe(base,rel,h):
 q=(base/rel).resolve();assert not Path(rel).is_absolute() and '..'not in Path(rel).parts and q.is_relative_to(base.resolve()) and q.is_file()and sha(q)==h;return q
def check(s,w):
 assert w['previous_catalogue_sha256']==sha(ow) and s['previous_slate_sha256']==sha(os)
 assert w['base_catalogue']==bw['base_catalogue'] and w['optional_variants']==bw['optional_variants'] and w['release']=='HOLD' and w['aggregate_archive_overlap_included'] is True
 assert w['current_base_totals']=={'archive_count':10,'world_count':14,'native_persisted_chunks':1030,'native_array_hashes':5150,'native_files':88,'owner_titles_with_base_worlds':9}
 assert w['totals_including_optional_variants']=={'archive_count':15,'world_count':19,'native_persisted_chunks':1400,'native_array_hashes':7000,'native_files':123}
 assert s['counts']==dict(bs['counts'],actual_disposable_native_save_worlds=14,actual_disposable_native_save_worlds_including_optional_variants=19,titles_with_actual_authored_native_save_fixtures=9)
 assert len(w['supplemental_base_native_worlds'])==1
 v=w['supplemental_base_native_worlds'][0];assert v['owner_title_order']==10 and 'variant_of_owner_title' not in v and v['actual_client_capture_verified']is False
 assert v['worlds']==[{'world_name':'ASHEN_AUTHORED_HISTORICAL_WOLF_SHELTER','persisted_native_chunks':84,'native_array_hash_count':420,'native_file_count':6,'no_player_tag':True}]
 ar=safe(root,v['archive_path'],v['archive_sha256']);q=safe(root,v['source_receipt_path'],v['source_receipt_sha256']);native=load(q)
 assert native['no_player_tag'] is True and native['no_modern_name_collar_uuid_fields'] is True and native['local_synthetic_owner_lookup_null'] is True and native['persisted_chunk_count']==84
 with zipfile.ZipFile(ar)as z:
  assert z.testzip()is None and len(v['exact_native_files'])==len(z.namelist())==6
  for n,d in v['exact_native_files'].items():
   i=z.getinfo(n);assert i.file_size==d['bytes'] and f'{i.CRC:08x}'==d['crc32'] and hashlib.sha256(z.read(i)).hexdigest()==d['sha256']
 assert len(s['titles_and_current_evidence'])==13
 for old,new in zip(bs['titles_and_current_evidence'],s['titles_and_current_evidence']):
  assert new['public_release']=='HOLD'and new['actual_client_footage_verified']is False and new['actual_final_voice_verified']is False
  if old['order']!=10:assert old==new;continue
  assert old['order']==new['order']==10
  assert new['actual_disposable_native_save_archives']==[{'path':v['archive_path'],'sha256':v['archive_sha256']}]
  safe(p,new['capture_map'],new['capture_map_sha256'])
  assert new['native_receipts'][:-1]==old['native_receipts'] and new['native_receipts'][-1]=={'path':str(q.relative_to(p)),'sha256':sha(q)}
  assert {k:x for k,x in old.items()if k not in ('native_receipts','actual_authored_native_save_fixture_status')}=={k:x for k,x in new.items()if k not in ('native_receipts','actual_authored_native_save_fixture_status','actual_disposable_native_save_archives','capture_map','capture_map_sha256')}
s=load(ns);w=load(nw);check(s,w)
def v(b):return b['supplemental_base_native_worlds'][0]
tests={'wrong_parent':lambda a,b:b.update(previous_catalogue_sha256='0'*64),'replace_original':lambda a,b:b['base_catalogue'].update(release='PUBLIC'),'remove_variant':lambda a,b:b['optional_variants'].pop(),'misclassified_as_variant':lambda a,b:v(b).update(variant_of_owner_title=10),'wrong_title':lambda a,b:v(b).update(owner_title_order=9),'fake_client':lambda a,b:v(b).update(actual_client_capture_verified=True),'fake_player':lambda a,b:v(b)['worlds'][0].update(no_player_tag=False),'fake_modern_scope':lambda a,b:v(b)['worlds'][0].update(world_name='MODERN_ACTOR_WORLD'),'wrong_map':lambda a,b:a['titles_and_current_evidence'][9].update(capture_map_sha256='0'*64),'wrong_archive':lambda a,b:v(b).update(archive_sha256='0'*64),'wrong_receipt':lambda a,b:v(b).update(source_receipt_sha256='0'*64),'count_overlap_as_base':lambda a,b:b['current_base_totals'].update(world_count=19),'fake_voice':lambda a,b:a['titles_and_current_evidence'][9].update(actual_final_voice_verified=True),'publish':lambda a,b:a['titles_and_current_evidence'][9].update(public_release='PUBLIC')}
for name,mut in tests.items():
 a=copy.deepcopy(s);b=copy.deepcopy(w);mut(a,b)
 try:check(a,b)
 except (AssertionError,KeyError,ValueError):pass
 else:raise AssertionError(name)
r={'slate_sha256':sha(ns),'catalogue_sha256':sha(nw),'original_base_worlds':13,'additional_historical_base_worlds':1,'current_base_worlds':14,'owner_titles_with_base_worlds':9,'optional_overlapping_worlds':5,'actual_client_films':0,'release':'HOLD','negative_tests_rejected':list(tests),'scope':'Read-only additive source identity, preserved previous catalogue and exact new historical saved files. No modern actor or actual film.'}
(p/'CAMPAIGN_SUPPLEMENTAL_BASE_SCOPE_PREFLIGHT_V7_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
