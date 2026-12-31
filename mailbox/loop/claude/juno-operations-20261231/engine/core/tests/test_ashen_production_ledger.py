"""Original authored production source and graphic receipt, not gameplay."""
import json,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_production_ledger_context as P
class Production(unittest.TestCase):
    def test_exact_original_assets_and_ledger(self):
        p=P.status();self.assertEqual(p['verified_members'],14)
        self.assertEqual(p['shot_ledger']['planned_shots'],18)
        self.assertEqual(p['shot_ledger']['plan_seconds'],451)
        self.assertEqual(p['shot_ledger']['native_shots_missing'],12)
        self.assertEqual(p['shot_ledger']['source_graphic_uses'],5)
        self.assertEqual(p['shot_ledger']['verified_rendered_explanatory_video_uses'],1)
        self.assertEqual(len(p['diagram_hashes']),4)
        self.assertEqual(p['actual_client_shots_verified'],0)
        self.assertFalse(p['native_certification']);self.assertTrue(p['publication_hold'])
    def test_actual_controller_context(self):
        q=json.loads(subprocess.check_output([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-latest-script-check'],cwd=R))
        self.assertEqual(q['authored_production_ledger'],P.status())
    def test_tamper(self):
        for name in ['MANIFEST.json','10_NARRATION_READABILITY_PASS.md','11_SHOT_AND_MEDIA_LEDGER.json',
                     '05_EVIDENCE_VISUALS/MODERN_NEGATIVE_AXIS_REAPPEARANCE_1920x1080.png',
                     '05_EVIDENCE_VISUALS/BETA_WORLD_ACCESSOR_DATA_INSERT_1080p30.mp4']:
            with tempfile.TemporaryDirectory() as tmp:
                root=pathlib.Path(tmp)/'branch';shutil.copytree(P.R,root);p=root/name;p.write_bytes(p.read_bytes()+b'\n')
                with patch.object(P,'R',root):
                    with self.assertRaisesRegex(RuntimeError,'digest mismatch'):P.status()
if __name__=='__main__':unittest.main(verbosity=2)
