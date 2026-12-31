"""Real CLI parity and exact native base-column diagnostic scene scope."""
import json,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_scene_context as S
class Scene(unittest.TestCase):
    def test_standalone_and_juno_byte_parity(self):
        s=subprocess.check_output([sys.executable,str(S.R/'scene_runner.py')],cwd=R)
        j=subprocess.check_output([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-scene-cold-read'],cwd=R)
        self.assertEqual(s,j)
        q=json.loads(j);self.assertEqual(q['native_diagnostic_rows_verified'],216)
        self.assertEqual(q['native_observation'][0]['non_air_nonfluid'],122)
        self.assertEqual(q['native_observation'][1]['non_air_nonfluid'],0)
        self.assertEqual(q['native_observation'][1]['water'],30)
        self.assertEqual(q['native_observation'][1]['lava'],10)
        self.assertFalse(q['actual_native_capture']);self.assertFalse(q['actual_movie_scene_rendered'])
        self.assertFalse(q['publication_authorized']);self.assertTrue(q['publication_hold'])
        self.assertEqual(q['missing_required_receipts'],['F03','F04'])
    def test_scene_timing_no_gaps(self):
        q=S.cold_read();rows=q['shot_slots']
        self.assertEqual(rows[0]['start_s'],0);self.assertEqual(rows[-1]['end_s'],82)
        self.assertTrue(all(a['end_s']==b['start_s'] for a,b in zip(rows,rows[1:])))
        self.assertTrue(all(r['estimated_vo_seconds_only']<r['end_s']-r['start_s'] for r in rows))
        self.assertTrue(all(r['status']=='HELD_NO_NATIVE_CAPTURE' for r in rows))
    def test_all_three_source_hashes_fail(self):
        for name in ('scene_runner.py','B05_SCENE_CARD.json','NATIVE_BASE_COLUMN_DIAGNOSTIC_RECEIPT.json'):
            with tempfile.TemporaryDirectory() as tmp:
                target=pathlib.Path(tmp)/'scene';shutil.copytree(S.R,target)
                p=target/name;p.write_bytes(p.read_bytes()+b'\n')
                with patch.object(S,'R',target):
                    with self.assertRaisesRegex(RuntimeError,'hash mismatch|checksum mismatch'):S.cold_read()
if __name__=='__main__':unittest.main(verbosity=2)
