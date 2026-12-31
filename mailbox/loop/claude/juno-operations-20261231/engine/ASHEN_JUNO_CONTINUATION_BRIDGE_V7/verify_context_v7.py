"""Read-only optional campaign and paired-candidate context. No import, capture, release."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,stat,zipfile,csv,subprocess,sys,runpy,math,re
PIN='1f2f32ff7384abb2b8d4e58219f90ac4f5f63eea952956ffe351597239d20617'
P='ASHEN_FARLANDS_PREPRODUCTION/';R='RECOVERED_30DEC/';V6='ASHEN_JUNO_CONTINUATION_BRIDGE_V6/'
BASE_PIN='e4a144372d3afc43f49cc908e7aaf48d1873bf72642b129c5b2cc39f3fc35d93'
R19=R+'ASHEN_ROLLING_RECOVERY_INDEX_30DEC_R19.zip';PAIR=R+'ASHEN_PAIRED_CAPTURE_PROVENANCE_SOURCE_30DEC.zip'
PAIR_NAMES=['74_CAPTURE_PROVENANCE_AND_TWO_POV_CONTRADICTION_PROTOCOL.md','paired_capture_candidate_gate.py','test_paired_capture_candidate_gate.py','PAIRED_CAPTURE_CANDIDATE_EMPTY_V1.json','PAIRED_CAPTURE_CANDIDATE_TEST_RECEIPT.json']
VAR=[3,9,6,7];TOTALS=[(9,13,946,4730,82),(10,14,1010,5050,89),(11,15,1091,5455,96),(12,16,1162,5810,103),(13,17,1242,6210,110)]
def req(x,msg):
 if not x:raise ValueError(msg)
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pairs(xs):
 d={}
 for k,v in xs:req(k not in d,'duplicate JSON key');d[k]=v
 return d
def load(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def path(n):
 req(type(n)is str and n and not n.startswith('/') and ':' not in n and chr(92)not in n and all(ord(c)>=32 for c in n),'unsafe path')
 p=PurePosixPath(n);req(p.as_posix()==n and all(x not in ('.','..')and x.strip()==x and not x.endswith('.') and x.split('.')[0].upper() not in {'CON','PRN','AUX','NUL',*[f'COM{i}'for i in range(1,10)],*[f'LPT{i}'for i in range(1,10)]}for x in p.parts),'noncanonical path');return p
def safe(root,n,directory=False):
 root=root.resolve();q=root/path(n)
 for a in [q,*q.parents]:
  if a==root:break
  req(not a.is_symlink(),'symlink path')
 req(q.resolve().is_relative_to(root) and (q.is_dir()if directory else q.is_file()),'missing or escaped path');return q
def manifest(root,mf):
 req(mf.is_file()and not mf.is_symlink()and sha(mf)==PIN,'V7 manifest pin')
 m=load(mf.read_bytes());req(m['schema']=='ASHEN_JUNO_PRIVATE_CONTINUITY_V7' and m['release']=='HOLD' and m['default_candidate']=='V11'and m['optional_candidates']==['V12','V13']and m['actual_native_client_certified']is False and m['publication_allowed']is False and len(m['entries'])==245,'V7 manifest policy')
 req(len({k.casefold()for k in m['entries']})==len(m['entries']),'manifest case alias')
 files={}
 for n,a in m['entries'].items():
  f=safe(root,n);req(f.stat().st_size==a['size']and sha(f)==a['sha256'],'member integrity '+n);files[n]=f
 req(sha(files[V6+'CONTEXT_MANIFEST_V6.json'])==BASE_PIN==m['prior_v6_manifest_sha256'],'immutable V6 manifest')
 prior=load(files[V6+'CONTEXT_MANIFEST_V6.json'].read_bytes())
 req(len(prior['entries'])==178 and all(m['entries'].get(k)==v for k,v in prior['entries'].items()),'V6 pin drift')
 return files
def zip_members(f,expected):
 seen=set();files={};dirs=set()
 with zipfile.ZipFile(f)as z:
  for i in z.infolist():
   n=i.filename[:-1]if i.is_dir()else i.filename;path(n);key=n.casefold();req(key not in seen,'duplicate or case-aliased archive path');seen.add(key)
   req(stat.S_IFMT(i.external_attr>>16)not in(stat.S_IFLNK,stat.S_IFCHR,stat.S_IFBLK,stat.S_IFIFO,stat.S_IFSOCK),'nonregular archive member')
   if i.is_dir():dirs.add(n);continue
   req(n in expected,'unmanifested archive member');b=z.read(i);x=expected[n];req(len(b)==x['bytes']and sha_bytes(b)==x['sha256'],'archive member digest')
   if 'crc32'in x:req(f'{i.CRC:08x}'==x['crc32'],'member CRC drift')
   files[n]=x
  req(set(files)==set(expected) and z.testzip()is None,'archive member set/CRC')
  req(all(str(parent)not in files for n in list(files)+list(dirs)for parent in PurePosixPath(n).parents if str(parent)!='.'),'archive file/directory conflict')
 return files
def chain_policy(w,s,ds,dw,owners):
 req(len(w)==len(s)==len(ds)==len(dw)==5 and len(owners)==13 and len(set(owners))==13,'campaign versions/titles')
 base=w[0];req(base['schema']=='ASHEN_STOCK_NATIVE_WORLD_CATALOGUE_V1' and base['release']=='HOLD','base catalogue policy')
 keys=['archive_count','world_count','native_persisted_chunks','native_array_hashes','native_files']
 for i,(a,b)in enumerate(zip(w,s)):
  rows=b['titles_and_current_evidence'];req([x['order']for x in rows]==list(range(1,14))and [x['exact_owner_title']for x in rows]==owners,'title order/text')
  req(b['counts']['actual_disposable_native_save_worlds']==13 and b['counts']['titles_with_actual_authored_native_save_fixtures']==8 and all(b['counts'][k]==0 for k in ['actual_client_films_accepted','final_voice_accepted','public_release']),'campaign false promotion')
  req(all(x['actual_client_footage_verified']is False and x['actual_final_voice_verified']is False and x['public_release']=='HOLD'for x in rows),'row false promotion')
  req(a['release']=='HOLD','catalogue release')
  if i:
   req(b['previous_slate_sha256']==ds[i-1]and a['previous_catalogue_sha256']==dw[i-1] and a['base_catalogue']==base and a['aggregate_archive_overlap_included']is True,'cross-version lineage')
   oldv=[]if i==1 else w[i-1]['optional_variants'];new=a['optional_variants'];req(new[:-1]==oldv and [x['owner_title_order']for x in new]==VAR[:i] and all(x['variant_of_owner_title']==x['owner_title_order'] and x['actual_client_capture_verified']is False for x in new),'variant lineage/scope')
   req(b['counts']['actual_disposable_native_save_worlds_including_optional_variants']==13+i,'variant count')
   for oldrow,newrow in zip(s[i-1]['titles_and_current_evidence'],rows):
    if newrow['order']==VAR[i-1]:req(oldrow=={k:v for k,v in newrow.items()if k!='optional_authored_native_save_variants'},'nonadditive variant')
    else:req(oldrow==newrow,'prior title changed')
  totals=a['totals']if i==0 else a['totals_including_optional_variants'];req(tuple(totals[k]for k in keys)==TOTALS[i],'campaign totals')
  records=base['archives']+([]if i==0 else a['optional_variants'])
  req(len({x['archive_path']for x in records})==TOTALS[i][0] and all(x['actual_client_capture_verified']is False for x in records),'archive duplicate/promotion')
  by={}
  for x in records:by.setdefault(x['owner_title_order'],[]).append(x)
  for row in rows:
   actual=by.get(row['order'],[]);decl=row.get('actual_disposable_native_save_archives',[])+row.get('optional_authored_native_save_variants',[])
   req(sorted((x['archive_path'],x['archive_sha256'])for x in actual)==sorted((x['path'],x['sha256'])for x in decl),'archive/title mismatch')
 return base['archives']+w[-1]['optional_variants']
def campaign(files,j,get):
 w=[j(P+f'ACTUAL_NATIVE_WORLD_CATALOGUE_V{i}.json')for i in range(1,6)];s=[j(P+f'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V{i+11}.json')for i in range(1,6)]
 dw=[sha(get(P+f'ACTUAL_NATIVE_WORLD_CATALOGUE_V{i}.json'))for i in range(1,6)];ds=[sha(get(P+f'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V{i+11}.json'))for i in range(1,6)]
 with get(P+'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv').open()as f:owners=[x['owner_title']for x in csv.DictReader(f,delimiter='\t')]
 records=chain_policy(w,s,ds,dw,owners);ri=None
 with zipfile.ZipFile(get(R19))as z:
  req(z.testzip()is None,'R19 CRC');ri=load(z.read('RECOVERY_INDEX.json'));vr=load(z.read('INDEX_VERIFICATION_RECEIPT.json'))
 req(ri['archive_count']==vr['archives_verified']==220 and vr['members_verified']==12485 and vr['actual_client_verified']is False and ri['publication_hold']is True,'R19 scope')
 idx={a['path']:a for a in ri['archives']};req(len(idx)==220,'R19 duplicate archive')
 total=0
 for a in records:
  f=get(a['archive_path']);ar=idx[a['archive_path']];req(sha(f)==a['archive_sha256']==ar['sha256']and f.stat().st_size==ar['bytes'] and sha(get(a['source_receipt_path']))==a['source_receipt_sha256'],'archive/source mismatch')
  all_members=zip_members(f,ar['member_sha256'])
  for k,x in a['exact_native_files'].items():
   req(k in all_members and x['sha256']==all_members[k]['sha256']and x['bytes']==all_members[k]['bytes'],'catalogue member mismatch');total+=1
  with zipfile.ZipFile(f)as z:
   for k,x in a['exact_native_files'].items():
    if 'crc32'in x:req(f'{z.getinfo(k).CRC:08x}'==x['crc32'],'catalogue CRC mismatch')
 req(total==110,'native file count')
 for row in s[-1]['titles_and_current_evidence']:
  req(sha(get(P+row['script_or_director_plan']))==row['script_sha256'],'script pin')
  for x in row['native_receipts']:req(sha(get(P+x['path']))==x['sha256'],'native receipt pin')
  if row.get('capture_map'):req(sha(get(P+row['capture_map']))==row['capture_map_sha256'],'capture map pin')
  for x in row.get('optional_authored_native_save_variants',[]):req(sha(get(P+x['capture_map']))==x['capture_map_sha256'],'variant map pin')
 counts=[]
 for i in range(1,6):
  receipt=j(P+('CAMPAIGN_STAGE_SCOPE_PREFLIGHT_V1_RECEIPT.json' if i==1 else f'CAMPAIGN_VARIANT_SCOPE_PREFLIGHT_V{i}_RECEIPT.json'))
  req(receipt['slate_sha256']==ds[i-1] and receipt.get('world_catalogue_sha256',receipt.get('catalogue_sha256'))==dw[i-1] and receipt['release']=='HOLD','gate receipts lineage')
  n=receipt['negative_tests_rejected'];req(len(n)==len(set(n))==[11,10,12,12,12][i-1],'gate negatives');counts.append(len(n))
 return {'catalogues_verified':5,'slates_verified':['V12','V13','V14','V15','V16'],'native_archives_read_only':13,'base_worlds':13,'optional_overlapping_worlds':4,'aggregate_worlds':17,'aggregate_chunks':1242,'aggregate_array_digests':6210,'native_files_hash_checked':110,'scope_test_receipt_counts':counts,'actual_client_films':0,'worlds_extracted':0,'release':'HOLD'}
def paired_policy(d,root,source_validate):
 req(type(d)is dict and set(d)=={'format','release','accepted_pairs','pairs'}and d['format']=='ASHEN_PAIRED_CAPTURE_CANDIDATE_V1' and d['release']=='HOLD'and type(d['accepted_pairs'])is int and d['accepted_pairs']==0 and type(d['pairs'])is list,'paired false promotion/schema')
 seen_id=set();seen_hash=set();seen_session=set();seen_path=set()
 for x in d['pairs']:
  req(type(x)is dict and type(x.get('id'))is str and x['id'].casefold()not in seen_id,'duplicate pair ID');seen_id.add(x['id'].casefold())
  req(type(x.get('build'))is str and x['build'].strip() and type(x.get('dimension'))is str and x['dimension'].strip() and type(x.get('observers'))is list,'pair build/dimension')
  for o in x['observers']:
   label=o['session_label'];h=o['artifact_sha256'];n=o['artifact_path']
   req(type(label)is str and label.strip()and label.casefold()not in seen_session,'duplicate global session')
   req(type(h)is str and re.fullmatch('[0-9a-f]{64}',h) and h not in seen_hash,'duplicate global artifact hash')
   f=safe(root,n);key=n.casefold();req(key not in seen_path and sha(f)==h,'duplicate or changed artifact')
   seen_session.add(label.casefold());seen_hash.add(h);seen_path.add(key)
 result=source_validate(d,root)
 req(result['candidate_pairs']==len(seen_id)and result['accepted_real_pairs']==0 and result['release']=='HOLD','source gate false acceptance')
 return {'candidate_pairs_declared_unverified':len(seen_id),'accepted_real_pairs':0,'artifact_files_hash_checked':len(seen_hash),'actual_capture_authenticity_verified':False,'actual_synchronization_verified':False,'release':'HOLD'}
def paired(files,j,get,root,candidate=None,artifact_root=None):
 ar=get(PAIR);expected={}
 with zipfile.ZipFile(ar)as z:
  m=load(z.read('MANIFEST.json'))['files'];req(set(m)==set(PAIR_NAMES),'paired source manifest set')
  for n in PAIR_NAMES:
   f=get(P+n);req(sha(f)==m[n]['sha256'] and f.stat().st_size==m[n]['size'],'paired archived source mismatch');expected[n]={'sha256':m[n]['sha256'],'bytes':m[n]['size']}
  b=z.read('MANIFEST.json');expected['MANIFEST.json']={'sha256':sha_bytes(b),'bytes':len(b)}
 zip_members(ar,expected)
 rec=j(P+'PAIRED_CAPTURE_CANDIDATE_TEST_RECEIPT.json');req(rec['actual_pair_records']==rec['accepted_pairs']==0 and rec['synthetic_pass_is_not_capture']is True and len(set(rec['rejected_negative_tests']))==16,'paired source scope')
 validate=runpy.run_path(str(get(P+'paired_capture_candidate_gate.py')))['validate']
 empty=j(P+'PAIRED_CAPTURE_CANDIDATE_EMPTY_V1.json');req(empty=={'format':'ASHEN_PAIRED_CAPTURE_CANDIDATE_V1','release':'HOLD','accepted_pairs':0,'pairs':[]},'frozen empty pair record')
 d=empty if candidate is None else load(safe(root,candidate).read_bytes())
 ar_root=root if artifact_root is None else safe(root,artifact_root,directory=True)
 result=paired_policy(d,ar_root,validate);result['frozen_actual_pair_records']=0;result['source_synthetic_negatives']=16
 return result
def verify(root,mf,mode,selected='V11',decode=False,candidate=None,artifact_root=None):
 req(not sys.flags.optimize,'optimized mode disables source checks');root=root.resolve();files=manifest(root,mf)
 def get(k):req(k in files,'unpinned source '+k);return files[k]
 def j(k):return load(get(k).read_bytes())
 args=['stage-save-preflight']if mode!='verify'else([]if selected=='V11'else['--optional-'+selected.lower()])
 if decode:args.append('--decode')
 base=load(subprocess.check_output([sys.executable,'-I',str(get(V6+'verify_context_v6.py')),'--root',str(root),*args]))
 req(base['pinned_members']==178 and base['actual_client_verified']is False and base['actual_voice_complete']is False and base['publication_authorized']is False,'V6 false acceptance')
 req(base['staged_save_preflight']['world_count']==4 and base['staged_save_preflight']['extracted_files_this_run']==0 and base['capture_events']==0 and base['queue_native_missing']==12,'V6 four-stage scope')
 out={'status':'PRIVATE_HOLD','mode':mode,'pinned_members':len(files),'immutable_v6_pins':178,'default_candidate':'V11','optional_candidates':['V12','V13'],'v6_result':base,'actual_client_verified':False,'actual_voice_complete':False,'actual_final_film_complete':False,'client_launch_authorized':False,'world_install_authorized':False,'publication_authorized':False}
 if mode=='campaign-preflight':out['campaign']=campaign(files,j,get)
 elif mode=='paired-candidate-preflight':out['paired']=paired(files,j,get,root,candidate,artifact_root)
 return out
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('mode',nargs='?',choices=['verify','stage-save-preflight','campaign-preflight','paired-candidate-preflight'],default='verify');a.add_argument('--root',type=Path,default=Path(__file__).resolve().parent.parent);g=a.add_mutually_exclusive_group();g.add_argument('--optional-v12',action='store_true');g.add_argument('--optional-v13',action='store_true');a.add_argument('--decode',action='store_true');a.add_argument('--candidate');a.add_argument('--artifact-root');q=a.parse_args()
 if q.mode!='verify'and(q.optional_v12 or q.optional_v13 or q.decode):a.error('opt-in preflight does not select/decode timeline')
 if q.mode!='paired-candidate-preflight'and(q.candidate or q.artifact_root):a.error('candidate path only with paired mode')
 if q.artifact_root and not q.candidate:a.error('artifact root requires explicit candidate')
 try:print(json.dumps(verify(q.root,Path(__file__).resolve().parent/'CONTEXT_MANIFEST_V7.json',q.mode,'V13'if q.optional_v13 else'V12'if q.optional_v12 else'V11',q.decode,q.candidate,q.artifact_root),indent=2));return 0
 except (ValueError,TypeError,KeyError,OSError,AssertionError,subprocess.CalledProcessError,zipfile.BadZipFile)as e:print(json.dumps({'status':'HOLD_CONTEXT_CHECK_FAILED','publication_authorized':False,'problem':str(e)}),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
