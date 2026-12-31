"""Actual controller calls and adversarial local synthetic source-only tests."""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile, unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_craft_context as C
from CREATIVE_BRAIN import ashen_pivot_context as P
def cli(*args, code=0):
    r=subprocess.run([sys.executable,str(R/'JUNO_V10_4.py'),*map(str,args)],cwd=R,capture_output=True,text=True)
    if r.returncode!=code:raise AssertionError((r.returncode,r.stdout,r.stderr))
    return json.loads(r.stdout)
class Craft(unittest.TestCase):
    def fixture(self,root):
        # Deliberately forged syntactically valid labels in TEST-ONLY bytes:
        # positive structural lint proves these fields never establish authenticity.
        req=C.status()['receipt_requirements'];rows=[]
        for i,(rid,kind) in enumerate(req.items()):
            p=root/(rid+'.txt');p.write_text('SYNTHETIC TEST ONLY — NOT REAL NATIVE DATA')
            rows.append({'receipt_id':rid,'claim_kind':kind,'source_kind':'actual_native_verified',
                'build_id':'synthetic_fixture_NOT_NATIVE','build_sha256':'0'*64,'seed':42,'dimension':'overworld',
                'axis':'x','coords':[0,70,0] if rid=='F04' else [i,70,0],'native_loaded':True,'native_frames':1,
                'fps':30,'actual_render_distance':16,'evidence_file':p.name,'evidence_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                'control_rule':'same_location_fixed_orientation','measurement_basis':'independent_native_block_readback','formation':'absent' if rid=='F06' else 'present'})
        return rows
    def test_real_cli(self):
        q=cli('--ashen-craft-check')
        self.assertEqual(q['verified_members'],13)
        self.assertEqual(q['beat_order'],['B%02d'%i for i in range(1,10)])
        self.assertEqual(q['lexical_metadata_rows'],539)
        self.assertEqual(q['prior_total_public_metadata_rows'],540)
        self.assertEqual(q['audience_adversarial_tests'],20)
        self.assertTrue(q['publication_hold']);self.assertFalse(q['native_certification'])
    def test_context_scoped(self):
        for lane in ['ashen','minecraft','operation','all','shoebilly','meowzzz','hook']:
            q=cli('--creative-context','--lane',lane)
            self.assertEqual('ashen_broader_craft_verified' in q,lane in P.CONTEXT_LANES)
    def test_contract_scoped(self):
        for lane in ['ashen','minecraft','shoebilly','edit']:
            q=cli('--creative-contract',lane)
            self.assertEqual('ashen_broader_craft' in q,lane in P.ASHEN_LANES)
    def test_exec_held_despite_synthetic_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);candidate=self.fixture(root)
            q=C.check_candidate(candidate,root)
            self.assertEqual(q['errors'],[])
            self.assertEqual(q['status'],'STRUCTURALLY_ELIGIBLE_FOR_INDEPENDENT_NATIVE_REVIEW')
            for k in ('native_certification','publication_authorized','release_promotion_allowed'):
                self.assertIs(q[k],False)
            p=root/'candidate.json';p.write_text(json.dumps(candidate))
            self.assertEqual(cli('--ashen-craft-candidate',p,root),q)
            for lane in P.ASHEN_LANES:
                data=P.prep_template(lane,P.load_pivot()['version'])
                self.assertEqual(data['craft_manifest_sha256'],C.PIN)
                self.assertEqual(data['craft_required_receipts'],C.status()['receipt_requirements'])
                self.assertTrue(any('execution held' in s for s in P.blocked_execution_errors(lane,data)))
                data['craft_manifest_sha256']='0'*64
                self.assertIn('Pinned broader craft requirements missing or changed',P.blocked_execution_errors(lane,data))
    def test_cli_no_candidate_held(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'empty.json';p.write_text('[]')
            q=cli('--ashen-craft-candidate',p,tmp,code=1)
            self.assertIn('incomplete receipt set',q['errors']);self.assertFalse(q['native_certification'])
    def test_invalid_inputs_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            for input_ in [None,{},[None],[{'receipt_id':[] }],[{'receipt_id':{}}],[{'receipt_id':4}]]:
                q=C.check_candidate(input_,tmp)
                self.assertTrue(q['errors']);self.assertFalse(q['release_promotion_allowed'])
    def test_native_claim_failed_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);r=self.fixture(root)
            r[3]['build_id']='other_build';r[6]['formation']='present';r[6]['coords']=r[5]['coords']
            r[4]['measurement_basis']='density_diagnostic_only'
            r[0]['native_loaded']=False;r[1]['source_kind']='SYNTHETIC'
            q=C.check_candidate(r,root)
            for error in ('mixed native scope build_id','no present/absent bracket','no spatial bracket','geometry not independently observed','F00: loading unverified','F01: non-native provenance'):
                self.assertIn(error,q['errors'])
    def test_nonfinite_and_alias_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);r=self.fixture(root)
            r[0]['coords']=[float('nan'),0,0];r[1]['fps']=float('inf')
            r[2]['coords']=[0,0,10**500];r[3]['evidence_file']='../sensitive.txt'
            q=C.check_candidate(r,root)
            self.assertIn('F00: nonfinite/malformed coordinates',q['errors'])
            self.assertIn('F01: nonfinite/malformed fps',q['errors'])
            self.assertIn('F02: nonfinite/malformed coordinates',q['errors'])
            self.assertIn('F03: unsafe evidence path',q['errors'])
    def test_unsafe_redirect_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);r=self.fixture(root)
            f=root/'link.txt'
            try:f.symlink_to(root/'F00.txt')
            except OSError:self.skipTest('symlink unavailable')
            r[0]['evidence_file']=f.name
            self.assertIn('F00: redirected evidence path',C.check_candidate(r,root)['errors'])
    def test_content_tamper_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)/'source';shutil.copytree(C.ROOT,root)
            with patch.object(C,'ROOT',root):
                for target in ['MANIFEST.json','farlands_craft_gate.py','08_FARLANDS_CRAFT_GATE.json','02_AUDIENCE_ADVERSARIAL_TESTS.tsv']:
                    p=root/target;original=p.read_bytes();p.write_bytes(original+b'\n')
                    with self.assertRaisesRegex(RuntimeError,'hash mismatch'):
                        C.status()
                    p.write_bytes(original)
    def test_data_member_hash_changes_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);r=self.fixture(root)
            (root/r[0]['evidence_file']).write_text('altered synthetic evidence')
            self.assertIn('F00: actual evidence hash mismatch',C.check_candidate(r,root)['errors'])
if __name__=='__main__':unittest.main(verbosity=2)
