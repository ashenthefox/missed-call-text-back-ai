"""Strict additive variant source verification, read-only."""
from pathlib import Path
import hashlib,json,zipfile,copy
p=Path(__file__).resolve().parent;root=p.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_text())
old_s=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V16.json';old_w=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V5.json'
new_s=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V17.json';new_w=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V6.json'
base_s=load(old_s);base_w=load(old_w)
def safe(base,rel,h):
 q=(base/rel).resolve();assert not Path(rel).is_absolute() and '..' not in Path(rel).parts and q.is_relative_to(base.resolve()) and q.is_file() and sha(q)==h;return q
def check(s,w):
 assert s['previous_slate_sha256']==sha(old_s) and w['previous_catalogue_sha256']==sha(old_w)
 assert w['base_catalogue']==base_w['base_catalogue'] and w['optional_variants'][:4]==base_w['optional_variants'] and w['release']=='HOLD'
 assert w['aggregate_archive_overlap_included'] is True and [v['owner_title_order'] for v in w['optional_variants']]==[3,9,6,7,11]
 assert w['totals_including_optional_variants']=={'archive_count':14,'world_count':18,'native_persisted_chunks':1316,'native_array_hashes':6580,'native_files':117}
 assert s['counts']==dict(base_s['counts'],actual_disposable_native_save_worlds_including_optional_variants=18)
 for v in w['optional_variants']:
  assert v['variant_of_owner_title']==v['owner_title_order'] and v['actual_client_capture_verified'] is False
  ar=safe(root,v['archive_path'],v['archive_sha256']);safe(root,v['source_receipt_path'],v['source_receipt_sha256'])
  with zipfile.ZipFile(ar) as z:
   assert z.testzip() is None
   assert len(v['exact_native_files'])==7
   for n,d in v['exact_native_files'].items():
    i=z.getinfo(n);assert i.file_size==d['bytes'] and f'{i.CRC:08x}'==d['crc32'] and hashlib.sha256(z.read(i)).hexdigest()==d['sha256']
 for old,new in zip(base_s['titles_and_current_evidence'],s['titles_and_current_evidence']):
  assert new['public_release']=='HOLD'
  if new['order']!=11:assert new==old;continue
  assert old=={k:v for k,v in new.items() if k!='optional_authored_native_save_variants'}
  v=new['optional_authored_native_save_variants'];assert len(v)==1 and v[0]['path']==w['optional_variants'][4]['archive_path'] and v[0]['sha256']==w['optional_variants'][4]['archive_sha256']
  safe(p,v[0]['capture_map'],v[0]['capture_map_sha256'])
 assert len(s['titles_and_current_evidence'])==13
s=load(new_s);w=load(new_w);check(s,w)
tests={
 'wrong_parent':lambda a,b:b.update(previous_catalogue_sha256='0'*64),
 'replace_old_variant':lambda a,b:b['optional_variants'].pop(0),
 'wrong_title':lambda a,b:b['optional_variants'][4].update(owner_title_order=8),
 'fake_client':lambda a,b:b['optional_variants'][4].update(actual_client_capture_verified=True),
 'fake_film':lambda a,b:a['counts'].update(actual_client_films_accepted=1),
 'wrong_archive_sha':lambda a,b:b['optional_variants'][4].update(archive_sha256='0'*64),
 'wrong_native_crc':lambda a,b:next(iter(b['optional_variants'][4]['exact_native_files'].values())).update(crc32='0'*8),
 'wrong_map_sha':lambda a,b:a['titles_and_current_evidence'][10]['optional_authored_native_save_variants'][0].update(capture_map_sha256='0'*64),
 'wrong_count':lambda a,b:b['totals_including_optional_variants'].update(world_count=17),
 'publish':lambda a,b:a['titles_and_current_evidence'][10].update(public_release='PUBLIC'),
 'wrong_order':lambda a,b:a['titles_and_current_evidence'].reverse(),
 'extra_base':lambda a,b:b['base_catalogue'].update(release='PUBLIC'),
}
for name,mut in tests.items():
 a=copy.deepcopy(s);b=copy.deepcopy(w);mut(a,b)
 try:check(a,b)
 except (AssertionError,KeyError,ValueError):pass
 else:raise AssertionError(name)
r={'slate_sha256':sha(new_s),'catalogue_sha256':sha(new_w),'owner_titles':13,'base_stock_worlds':13,'optional_working_copy_worlds':5,'actual_client_films':0,'release':'HOLD','negative_tests_rejected':list(tests),'scope':'Read-only archive byte/CRC/source and lineage integrity; overlapping variants not separate unique terrain or actual gameplay.'}
(p/'CAMPAIGN_VARIANT_SCOPE_PREFLIGHT_V6_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
