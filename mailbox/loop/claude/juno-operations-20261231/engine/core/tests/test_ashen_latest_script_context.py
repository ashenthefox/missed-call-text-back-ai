"""Current author-private script and matched diagnostic receipt checks only."""
import json,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_latest_script_context as L
class Latest(unittest.TestCase):
    def test_actual_scope(self):
        q=L.status()
        self.assertEqual(q['verified_members'],10)
        self.assertEqual(q['matched_noise_fill_rows'],524);self.assertEqual(q['raw_states_local_receipt'],28966912)
        self.assertEqual(q['native_source_reexecuted_in_portable_bundle'],False)
        self.assertEqual(q['negative_axis_reappearance']['farther_solid'],16209)
        self.assertEqual(q['ordinary_end_control_already_empty']['ordinary_solids'],0)
        self.assertFalse(q['actual_max_stable_render_distance_verified']);self.assertTrue(q['publication_hold']);self.assertFalse(q['publication_authorized'])
    def test_tamper_held(self):
        for n in ('MANIFEST.json','07_EVIDENCE_FIRST_SCRIPT_REVISION.md','08_MATCHED_NATIVE_REGION_INSERT.md','09_RELEASE_PACKET_PRIVATE.md','03_WORK/NATIVE_TECHNICAL/NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json'):
            with tempfile.TemporaryDirectory() as tmp:
                r=pathlib.Path(tmp)/'latest';shutil.copytree(L.R,r);p=r/n;p.write_bytes(p.read_bytes()+b'\n')
                with patch.object(L,'R',r):
                    with self.assertRaisesRegex(RuntimeError,'digest mismatch'):L.status()
    def test_actual_cli(self):
        q=json.loads(subprocess.check_output([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-latest-script-check'],cwd=R))
        self.assertEqual(q,L.status())
if __name__=='__main__':unittest.main(verbosity=2)
