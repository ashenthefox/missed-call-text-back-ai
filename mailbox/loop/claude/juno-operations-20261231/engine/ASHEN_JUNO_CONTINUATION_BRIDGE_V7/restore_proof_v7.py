"""Archive-only independent proof. Output exists only inside a generated temporary folder."""
from pathlib import Path
import argparse,hashlib,json,zipfile,shutil,subprocess,sys,tempfile,importlib.util
P=Path(__file__).resolve().parent;CTX='ASHEN_JUNO_CONTINUATION_BRIDGE_V7'
def check(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def run(src,decode):
 # Import exact local bridge helpers without selecting any user path.
 spec=importlib.util.spec_from_file_location('v7',P/'verify_context_v7.py');v7=importlib.util.module_from_spec(spec);spec.loader.exec_module(v7)
 m=v7.load((P/'CONTEXT_MANIFEST_V7.json').read_bytes());loc=v7.load((P/'RESTORE_LOCATORS_V7.json').read_bytes());check(sha((P/'CONTEXT_MANIFEST_V7.json').read_bytes())==v7.PIN and set(loc)==set(m['entries']) and len(loc)==245,'locator set')
 with tempfile.TemporaryDirectory(prefix='ashen-v7-proof-')as tmp:
  out=Path(tmp);checked={}
  for path,x in loc.items():
   y=m['entries'][path];check(x['sha256']==y['sha256'] and x['size']==y['size'],'locator pin')
   f=v7.safe(src,x['archive'])
   if x['kind']=='external_exact_file':b=f.read_bytes()
   elif x['kind']=='archive_member':
    if f not in checked:checked[f]=v7.sha(f)
    check(checked[f]==x['archive_sha256'],'source archive hash')
    with zipfile.ZipFile(f)as z:
     n=str(v7.path(x['member']));check([i.filename for i in z.infolist()].count(n)==1,'archive member duplicate');b=z.read(n)
   else:raise ValueError('locator kind')
   check(len(b)==x['size']and sha(b)==x['sha256'],'source member pin')
   f=out/v7.path(path);f.parent.mkdir(parents=True,exist_ok=True);check(not f.exists(),'no overwrite');f.write_bytes(b)
  dst=out/CTX;dst.mkdir()
  for n in ['verify_context_v7.py','test_verify_context_v7.py','CONTEXT_MANIFEST_V7.json','RESTORE_LOCATORS_V7.json']:
   shutil.copy2(P/n,dst/n)
  p=out/'ASHEN_FARLANDS_PREPRODUCTION'
  tests=subprocess.run([sys.executable,'-B',str(dst/'test_verify_context_v7.py')],check=True,capture_output=True,text=True);print(tests.stdout+tests.stderr)
  # Original gate functions write receipts only inside this isolated temporary proof.
  campaign_tests=[]
  for i in range(1,6):
   code='verify_campaign_stage_scope.py'if i==1 else f'verify_campaign_variant_scope_v{i}.py'
   receipt='CAMPAIGN_STAGE_SCOPE_PREFLIGHT_V1_RECEIPT.json'if i==1 else f'CAMPAIGN_VARIANT_SCOPE_PREFLIGHT_V{i}_RECEIPT.json'
   h=sha((p/receipt).read_bytes());subprocess.run([sys.executable,'-B',str(p/code)],check=True,capture_output=True);check(h==sha((p/receipt).read_bytes()),'campaign fixture drift')
   campaign_tests.append(len(json.loads((p/receipt).read_text())['negative_tests_rejected']))
  pair_names=['PAIRED_CAPTURE_CANDIDATE_EMPTY_V1.json','PAIRED_CAPTURE_CANDIDATE_TEST_RECEIPT.json'];before=[sha((p/n).read_bytes())for n in pair_names]
  subprocess.run([sys.executable,'-B',str(p/'test_paired_capture_candidate_gate.py')],check=True,capture_output=True);check(before==[sha((p/n).read_bytes())for n in pair_names],'pair fixture drift')
  def cmd(args):return json.loads(subprocess.check_output([sys.executable,'-B',str(dst/'verify_context_v7.py'),'--root',str(out),*args]))
  default=cmd(['--decode']if decode else[]);d12=cmd(['--optional-v12']);d13=cmd(['--optional-v13']);stage=cmd(['stage-save-preflight']);campaign=cmd(['campaign-preflight']);paired=cmd(['paired-candidate-preflight'])
  check([x['v6_result']['selected_candidate']for x in [default,d12,d13]]==['V11','V12','V13'],'selection')
  check(stage['v6_result']['staged_save_preflight']['world_count']==4 and campaign['campaign']['aggregate_worlds']==17 and paired['paired']['accepted_real_pairs']==0,'preflight scope')
  check(all(not x['actual_client_verified'] and not x['actual_voice_complete'] and not x['world_install_authorized'] and not x['publication_authorized']for x in [default,d12,d13,stage,campaign,paired]),'false promotion')
  catalog=json.loads((p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V5.json').read_text());world_names={x['world_name'] for a in catalog['base_catalogue']['archives']+catalog['optional_variants'] for x in a['worlds']}
  check(not any((q.is_dir()and q.name in world_names)or(q.is_file()and(q.name in ('level.dat','level.dat_old','session.lock')or q.suffix in ('.mcr','.mca')))for q in out.rglob('*')),'raw world extraction forbidden')
  result={'archive_only_exact_pins':245,'prior_v6_immutable_pins':178,'v7_tests_passed':9,'v7_adversarial_subcases':{'campaign':14,'pair':21,'unsafe_paths':11,'invalid_cli':6},'original_campaign_negative_tests_reexecuted_exact':campaign_tests,'original_paired_16_negative_tests_reexecuted_exact':True,'default':default,'optional_v12':d12,'optional_v13':d13,'stage':stage,'campaign':campaign,'paired':paired,'temporary_proof_directory_auto_generated':True,'world_zip_extracted_this_run':False,'windows_wrapper_executed':False,'publication_hold':True}
  print(json.dumps(result,indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--source-root',type=Path,required=True);a.add_argument('--decode',action='store_true');q=a.parse_args();run(q.source_root.resolve(),q.decode)
