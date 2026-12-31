import unittest,copy,tempfile,zipfile,stat,subprocess,sys,runpy,csv,json
from pathlib import Path
from verify_context_v7 import *
ROOT=Path(__file__).resolve().parent.parent
class TestV7(unittest.TestCase):
 def test_manifest_pin(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'m.json';p.write_text('{}')
   with self.assertRaises(ValueError):manifest(ROOT,p)
 def test_json_duplicate_and_nonfinite(self):
  for b in [b'{"a":1,"a":2}',b'{"a":NaN}']:
   with self.assertRaises(ValueError):load(b)
 def test_unsafe_paths(self):
  for s in ['../x','/a','C:/a','a\\b','a//b','a/./b','a/../b','a/CON.txt','a/space ','a.','a\x01']:
   with self.subTest(s=s),self.assertRaises(ValueError):path(s)
 def test_symlink_ancestor(self):
  with tempfile.TemporaryDirectory()as d:
   r=Path(d);(r/'real').mkdir();(r/'real/f').write_text('x');(r/'link').symlink_to(r/'real',target_is_directory=True)
   with self.assertRaises(ValueError):safe(r,'link/f')
 def test_archive_tamper(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'a.zip';exp={'x.txt':{'bytes':1,'sha256':sha_bytes(b'x')}}
   with zipfile.ZipFile(p,'w')as z:z.writestr('x.txt','x')
   self.assertEqual(zip_members(p,exp),exp)
   for x in [{'x.txt':{'bytes':1,'sha256':'0'*64}}, {'x.txt':{'bytes':1,'sha256':sha_bytes(b'x'),'crc32':'0'*8}},{}]:
    with self.assertRaises(ValueError):zip_members(p,x)
 def test_archive_path_cases(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'a.zip'
   for names in [('x','X'),('../x',),('a//x',),('a/b','a')]:
    with zipfile.ZipFile(p,'w')as z:
     for n in names:z.writestr(n,'x')
    ex={n:{'bytes':1,'sha256':sha_bytes(b'x')}for n in names}
    with self.assertRaises(ValueError):zip_members(p,ex)
   with zipfile.ZipFile(p,'w')as z:
    i=zipfile.ZipInfo('link');i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16;z.writestr(i,'x')
   with self.assertRaises(ValueError):zip_members(p,{'link':{'bytes':1,'sha256':sha_bytes(b'x')}})
 def test_campaign_cross_version_and_false_promotion(self):
  p=ROOT/P;wf=[p/f'ACTUAL_NATIVE_WORLD_CATALOGUE_V{i}.json'for i in range(1,6)];sf=[p/f'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V{i+11}.json'for i in range(1,6)]
  w=[load(x.read_bytes())for x in wf];s=[load(x.read_bytes())for x in sf];ds=list(map(sha,sf));dw=list(map(sha,wf))
  with (p/'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv').open()as f:owners=[x['owner_title']for x in csv.DictReader(f,delimiter='\t')]
  self.assertEqual(len(chain_policy(w,s,ds,dw,owners)),13)
  muts=[
   lambda a,b:a[4].update(previous_catalogue_sha256=dw[1]),
   lambda a,b:b[4].update(previous_slate_sha256=ds[0]),
   lambda a,b:a[4]['optional_variants'].pop(0),
   lambda a,b:a[3]['optional_variants'][2].update(owner_title_order=7),
   lambda a,b:a[4]['optional_variants'][3].update(actual_client_capture_verified=True),
   lambda a,b:a[4]['base_catalogue'].update(release='PUBLIC'),
   lambda a,b:b[4]['counts'].update(actual_client_films_accepted=1),
   lambda a,b:b[4]['counts'].update(final_voice_accepted=1),
   lambda a,b:b[4]['titles_and_current_evidence'][6].update(public_release='PUBLIC'),
   lambda a,b:b[4]['titles_and_current_evidence'][6].update(exact_owner_title='Wrong'),
   lambda a,b:b[4]['titles_and_current_evidence'].reverse(),
   lambda a,b:b[3]['titles_and_current_evidence'][5].update(actual_client_footage_verified=True),
   lambda a,b:b[4]['titles_and_current_evidence'][6]['optional_authored_native_save_variants'].pop(),
   lambda a,b:a[4]['totals_including_optional_variants'].update(world_count=18)]
  for m in muts:
   a,b=copy.deepcopy(w),copy.deepcopy(s);m(a,b)
   with self.subTest(mut=m),self.assertRaises(ValueError):chain_policy(a,b,ds,dw,owners)
 def test_paired_synthetic_and_negatives(self):
  source=runpy.run_path(str(ROOT/P/'paired_capture_candidate_gate.py'))['validate']
  with tempfile.TemporaryDirectory()as d:
   r=Path(d);a=r/'a.txt';b=r/'b.txt';a.write_text('SYNTHETIC NOT VIDEO A');b.write_text('SYNTHETIC NOT VIDEO B')
   base={'build':'Beta 1.7.3','seed':42,'dimension':'overworld','target':[1,75,3]}
   def obs(label,f,off):return {**base,'session_label':label,'artifact_path':f.name,'artifact_sha256':sha(f),'declared_scope':'genuine_client_capture_candidate','state':'recorded_unverified','local_span_seconds':[off,off+10],'anchors':[{'label':'A','local_seconds':off+1},{'label':'B','local_seconds':off+7}]}
   x={'format':'ASHEN_PAIRED_CAPTURE_CANDIDATE_V1','release':'HOLD','accepted_pairs':0,'pairs':[{**base,'id':'TEST_ONLY','anchors':['A','B'],'tolerance_seconds':.1,'prediction':'synthetic only','observers':[obs('A',a,0),obs('B',b,100)]}]}
   rr=paired_policy(x,r,source);self.assertEqual(rr['accepted_real_pairs'],0);self.assertFalse(rr['actual_capture_authenticity_verified'])
   def o(y):return y['pairs'][0]['observers'][1]
   mutations=[
    lambda y:y.update(accepted_pairs=1),lambda y:y.update(accepted_pairs=False),lambda y:y.update(release='PUBLIC'),
    lambda y:o(y).update(seed=43),lambda y:o(y).update(build='modded'),lambda y:o(y).update(dimension='nether'),
    lambda y:o(y).update(target=[1,2,3]),lambda y:o(y).update(state='verified'),lambda y:o(y).update(declared_scope='reenactment'),
    lambda y:o(y).update(artifact_sha256=sha(a),artifact_path='a.txt'),lambda y:o(y).update(session_label='a'),
    lambda y:o(y).update(artifact_path='../b.txt'),lambda y:o(y).update(artifact_path='link.txt'),
    lambda y:o(y).update(artifact_sha256='0'*64),lambda y:o(y)['anchors'][1].update(local_seconds=109),
    lambda y:o(y)['anchors'].reverse(),lambda y:o(y)['anchors'][1].update(local_seconds=120),
    lambda y:y['pairs'][0]['observers'].pop(),lambda y:y['pairs'].append(copy.deepcopy(y['pairs'][0])),
    lambda y:y['pairs'].append(dict(copy.deepcopy(y['pairs'][0]),id='OTHER')),
    lambda y:y['pairs'][0].update(tolerance_seconds=float('nan'))]
   (r/'link.txt').symlink_to(b)
   for m in mutations:
    y=copy.deepcopy(x);m(y)
    with self.subTest(mut=m),self.assertRaises((ValueError,AssertionError,KeyError,TypeError)):paired_policy(y,r,source)
 def test_invalid_cli_modes(self):
  p=Path(__file__).with_name('verify_context_v7.py')
  for args in [['campaign-preflight','--decode'],['paired-candidate-preflight','--optional-v12'],['stage-save-preflight','--candidate','x'],['--optional-v12','--optional-v13'],['paired-candidate-preflight','--artifact-root','x'],['--install-worlds']]:
   c=subprocess.run([sys.executable,'-B',str(p),*args],capture_output=True)
   self.assertNotEqual(c.returncode,0)
if __name__=='__main__':unittest.main(verbosity=2)
