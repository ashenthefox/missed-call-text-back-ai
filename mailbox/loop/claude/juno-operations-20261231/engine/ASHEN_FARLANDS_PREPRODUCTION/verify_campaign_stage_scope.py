"""Read-only 13-title campaign integrity gate; no native launch, file extraction or release."""
from pathlib import Path
import hashlib,json,csv,re
p=Path(__file__).resolve().parent
root=p.parent
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
S=p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V12.json';W=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V1.json'
s=json.loads(S.read_text());w=json.loads(W.read_text())
owner_ids=[r['owner_title'] for r in csv.DictReader((p/'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv').open(),delimiter='\t')]
def safe(root,rel,digest):
 assert isinstance(rel,str)and not Path(rel).is_absolute()and '..'not in Path(rel).parts
 q=(root/rel).resolve();assert q.is_relative_to(root.resolve())and q.is_file()
 assert re.fullmatch(r'[0-9a-f]{64}',digest)and sha(q)==digest
 return q
def check(s,w):
 rows=s['titles_and_current_evidence'];assert len(rows)==13 and [x['order']for x in rows]==list(range(1,14)) and [x['exact_owner_title']for x in rows]==owner_ids
 assert s['counts']['actual_client_films_accepted']==s['counts']['final_voice_accepted']==s['counts']['public_release']==0
 assert w['schema']=='ASHEN_STOCK_NATIVE_WORLD_CATALOGUE_V1' and w['release']=='HOLD'
 archives_by={}
 for x in w['archives']:
  safe(root,x['archive_path'],x['archive_sha256']);safe(root,x['source_receipt_path'],x['source_receipt_sha256'])
  assert x['actual_client_capture_verified']is False
  archives_by.setdefault(x['owner_title_order'],[]).append(x)
 out=[];native_receipts=0
 for x in rows:
  assert x['actual_client_footage_verified']is False and x['actual_final_voice_verified']is False and x['public_release']=='HOLD'
  safe(p,x['script_or_director_plan'],x['script_sha256'])
  for v in x['native_receipts']:safe(p,v['path'],v['sha256']);native_receipts+=1
  actual=archives_by.get(x['order'],[])
  declared=x.get('actual_disposable_native_save_archives',[])
  assert sorted((a['archive_path'],a['archive_sha256'])for a in actual)==sorted((a['path'],a['sha256'])for a in declared)
  if x.get('capture_map'):safe(p,x['capture_map'],x['capture_map_sha256'])
  out.append({'order':x['order'],'title':x['exact_owner_title'],'authored_world_count':sum(len(a['worlds'])for a in actual),'native_source_receipts':len(x['native_receipts']),'actual_client_footage':False,'actual_final_voice':False,'release':'HOLD','preparation_scope':x['actual_authored_native_save_fixture_status']})
 assert sum(q['authored_world_count']for q in out)==w['totals']['world_count']==s['counts']['actual_disposable_native_save_worlds']==13
 assert sum(q['authored_world_count']>0 for q in out)==s['counts']['titles_with_actual_authored_native_save_fixtures']==8
 return {'title_count':len(out),'native_source_receipts_hash_checked':native_receipts,'actual_authored_stock_worlds':13,'titles_with_stock_stage_worlds':8,'actual_accepted_client_films':0,'actual_final_voice':0,'release':'HOLD','rows':out,'scope':'Exact local source, title order and stage archive hash checks. No physical client, actual shot, full modern world, actual player/voice or output publication certification.'}
res=check(s,w);negative=[]
for k in ('title_order','title_text','script_hash','source_path','fake_client','fake_voice','release','archive_hash','fake_archive','fake_stage_client','fake_film_count'):
 a=json.loads(json.dumps(s));b=json.loads(json.dumps(w));x=a['titles_and_current_evidence'][0];y=b['archives'][0]
 if k=='title_order':a['titles_and_current_evidence'].reverse()
 elif k=='title_text':x['exact_owner_title']='Different'
 elif k=='script_hash':x['script_sha256']='0'*64
 elif k=='source_path':x['native_receipts'][0]['path']='../private'
 elif k=='fake_client':x['actual_client_footage_verified']=True
 elif k=='fake_voice':x['actual_final_voice_verified']=True
 elif k=='release':x['public_release']='PUBLIC'
 elif k=='archive_hash':y['archive_sha256']='0'*64
 elif k=='fake_archive':x['actual_disposable_native_save_archives'].pop()
 elif k=='fake_stage_client':y['actual_client_capture_verified']=True
 elif k=='fake_film_count':a['counts']['actual_client_films_accepted']=1
 try:check(a,b)
 except (AssertionError,KeyError,ValueError):negative.append(k)
 else:raise AssertionError(k)
res.update(slate_sha256=sha(S),world_catalogue_sha256=sha(W),negative_tests_rejected=negative)
(p/'CAMPAIGN_STAGE_SCOPE_PREFLIGHT_V1_RECEIPT.json').write_text(json.dumps(res,indent=2)+'\n')
print({k:v for k,v in res.items()if k!='rows'})
