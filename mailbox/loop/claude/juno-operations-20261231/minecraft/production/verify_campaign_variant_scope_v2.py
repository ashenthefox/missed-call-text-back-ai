"""Read-only additive working-copy variant verification; never treats variant as new story/play."""
from pathlib import Path
import json,hashlib,re
p=Path(__file__).resolve().parent;root=p.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old_s=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V12.json';old_w=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V1.json'
new_s=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V13.json';new_w=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V2.json'
base=json.loads(old_s.read_text());base_w=json.loads(old_w.read_text())
old_gate=json.loads((p/'CAMPAIGN_STAGE_SCOPE_PREFLIGHT_V1_RECEIPT.json').read_text())
assert old_gate['slate_sha256']==sha(old_s)and old_gate['world_catalogue_sha256']==sha(old_w)and old_gate['actual_accepted_client_films']==0
def safe(root,rel,h):
 assert isinstance(rel,str)and not Path(rel).is_absolute()and '..'not in Path(rel).parts
 q=(root/rel).resolve();assert q.is_relative_to(root.resolve())and q.is_file()and sha(q)==h
def check(s,w):
 assert s['previous_slate_sha256']==sha(old_s)and w['previous_catalogue_sha256']==sha(old_w)
 assert w['base_catalogue']==base_w and w['release']=='HOLD'and w['aggregate_archive_overlap_included'] is True
 assert s['counts']['actual_disposable_native_save_worlds']==13 and s['counts']['actual_disposable_native_save_worlds_including_optional_variants']==14
 assert s['counts']['actual_client_films_accepted']==s['counts']['final_voice_accepted']==s['counts']['public_release']==0
 by={}
 for v in w['optional_variants']:
  assert v['actual_client_capture_verified']is False and v['owner_title_order']==v['variant_of_owner_title']==3
  safe(root,v['archive_path'],v['archive_sha256']);safe(root,v['source_receipt_path'],v['source_receipt_sha256']);by.setdefault(v['owner_title_order'],[]).append((v['archive_path'],v['archive_sha256']))
 assert len(w['optional_variants'])==1 and w['totals_including_optional_variants']=={'archive_count':10,'world_count':14,'native_persisted_chunks':1010,'native_array_hashes':5050,'native_files':89}
 for a,b in zip(base['titles_and_current_evidence'],s['titles_and_current_evidence']):
  v=b.get('optional_authored_native_save_variants',[])
  assert a=={k:x for k,x in b.items()if k!='optional_authored_native_save_variants'} and b['public_release']=='HOLD'
  assert [(q['path'],q['sha256'])for q in v]==by.get(b['order'],[])
  for x in v:safe(root,x['path'],x['sha256']);safe(p,x['capture_map'],x['capture_map_sha256'])
 return {'owner_titles':13,'base_actual_stock_worlds':13,'optional_working_copy_worlds':1,'actual_client_films':0,'release':'HOLD','scope':'Read-only variant integrity and scope. Counts include overlapping variant, not extra distinct story. No runtime, extraction or automatic selection.'}
s=json.loads(new_s.read_text());w=json.loads(new_w.read_text());o=check(s,w);neg=[]
for k in ('wrong_base_hash','fake_base','wrong_variant_title','fake_variant_client','fake_film','wrong_variant_archive','wrong_map','wrong_total','wrong_order','publish'):
 a=json.loads(json.dumps(s));b=json.loads(json.dumps(w));v=b['optional_variants'][0]
 if k=='wrong_base_hash':b['previous_catalogue_sha256']='0'*64
 elif k=='fake_base':b['base_catalogue']['release']='PUBLIC'
 elif k=='wrong_variant_title':v['owner_title_order']=4
 elif k=='fake_variant_client':v['actual_client_capture_verified']=True
 elif k=='fake_film':a['counts']['actual_client_films_accepted']=1
 elif k=='wrong_variant_archive':v['archive_sha256']='0'*64
 elif k=='wrong_map':a['titles_and_current_evidence'][2]['optional_authored_native_save_variants'][0]['capture_map']='../private'
 elif k=='wrong_total':b['totals_including_optional_variants']['world_count']=13
 elif k=='wrong_order':a['titles_and_current_evidence'].reverse()
 else:a['titles_and_current_evidence'][2]['public_release']='PUBLIC'
 try:check(a,b)
 except (AssertionError,KeyError,ValueError):neg.append(k)
 else:raise AssertionError(k)
o.update(slate_sha256=sha(new_s),catalogue_sha256=sha(new_w),negative_tests_rejected=neg)
(p/'CAMPAIGN_VARIANT_SCOPE_PREFLIGHT_V2_RECEIPT.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
