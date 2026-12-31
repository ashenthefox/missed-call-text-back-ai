"""Exact native receipt and authored chart integrity; intentionally not a game run."""
import json,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_evidence_context as E
class Evidence(unittest.TestCase):
    def test_actual_source_receipts(self):
        q=E.status();self.assertEqual(q['verified_members'],24)
        self.assertEqual(q['historical_beta_raw_chunks'],216)
        self.assertEqual(q['historical_accessor_reads'],91)
        self.assertEqual(q['modern_base_column_rows'],216)
        self.assertEqual(q['modern_initial_protochunk_rows'],7)
        self.assertEqual(q['historical_outside_raw_nonair_accessor_air'],26)
        self.assertTrue(q['publication_hold']);self.assertFalse(q['native_certification'])
        self.assertFalse(q['native_raw_source_reexecution_available_in_bundle'])
        self.assertEqual(q['resolution_branch'],'unresolved')
        self.assertEqual(len(q['charts']),3)
        self.assertEqual(q['proof_scene_plan_only']['duration_s'],32)
        self.assertFalse(q['proof_scene_plan_only']['actual_render'])
        self.assertEqual([(s['start'],s['end']) for s in q['proof_scene_plan_only']['slots']],[(0,6),(6,15),(15,24),(24,32)])
    def test_chart_receipt_script_and_manifest_tampering(self):
        for name in ['MANIFEST.json','04_PROOF_SCENE_32S.md','03_WORK/NATIVE_TECHNICAL/NATIVE_MODERN_PROTOCHUNK_INITIAL_RECEIPT.json',
                     '03_WORK/NATIVE_TECHNICAL/derived_geometry/beta_native_onset_two_z_slices.png',
                     '05_EVIDENCE_VISUALS/MODERN_END_BASE_COLUMN_1920x1080.png',
                     '03_WORK/NATIVE_TECHNICAL/BetaWorldCoordinateBoundaryProbe.java']:
            with tempfile.TemporaryDirectory() as tmp:
                target=pathlib.Path(tmp)/'branch';shutil.copytree(E.R,target)
                p=target/name;p.write_bytes(p.read_bytes()+b'\n')
                with patch.object(E,'R',target):
                    with self.assertRaisesRegex(RuntimeError,'hash mismatch'):E.status()
    def test_standalone_controller_parity(self):
        one=subprocess.check_output([sys.executable,str(E.R.parent/'ashen_evidence_context.py')],cwd=R)
        two=subprocess.check_output([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-evidence-check'],cwd=R)
        self.assertEqual(json.loads(one),json.loads(two))
if __name__=='__main__':unittest.main(verbosity=2)
