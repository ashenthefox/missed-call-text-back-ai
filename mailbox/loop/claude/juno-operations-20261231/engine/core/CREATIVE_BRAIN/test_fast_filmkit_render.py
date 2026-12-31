import unittest,tempfile,json,sys,types
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import fast_filmkit_render as F

def plan():return {'native_frames':6,'output_frames':12,'native_fps':30,'output_fps':60,'shots':[{'start':1,'end':3,'frames':3,'native60':True},{'start':4,'end':6,'frames':3,'native60':False}]}
class NativeDispatcher(unittest.TestCase):
 def test_ranges(self):self.assertEqual(F.ranges([1,2,3,5,7,8]),['1-3','5','7-8'])
 def test_gap(self):
  p=plan();p['shots'][1]['start']=5;self.assertRaises(ValueError,F.plan_indices,p)
 def test_workers_disjoint(self):
  q=[x for x in F.make_specs({1,2,3},set(range(1,11)),9,10) if x[0]=='half'];self.assertEqual(set(q[0][1]).intersection(q[1][1]),set());self.assertEqual(set(q[0][1]+q[1][1]),set(range(1,11)))
 def test_low_memory(self):self.assertEqual(len(F.make_specs({1},{1},3,2)),2)
 def test_fixture_render(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'plan.json').write_text(json.dumps(plan()));s=p/'fixture_film.py';s.write_text("""import sys\nfrom pathlib import Path\nfrom PIL import Image\nm,out,w,h,s=sys.argv[1:6];p=Path(out);p.mkdir(exist_ok=True);w,h=int(w),int(h)\ni=range(1,7) if m=='anim' else [i for q in sys.argv[6:] for i in range(int(q.split('-')[0]),int(q.split('-')[-1])+1)]\nfor n in i:Image.new('RGB',(w,h),(n,3,4)).save(p/('%s_%04d.png'%('f' if m=='anim' else 'h',n)))\n""");a=types.SimpleNamespace(project=str(p),script=str(s),width=12,height=16,samples=1,max_threads=6,python=sys.executable,dry_plan=False)
   with patch.object(F,'cpu_budget',return_value=6),patch.object(F,'available_gib',return_value=6):r=F.run(a)
   self.assertTrue(r['complete']);self.assertEqual(r['actual_base'],6);self.assertEqual(r['actual_half'],3);self.assertFalse((p/'render_workers/render.lock').exists());r2=F.run(a);self.assertEqual(r2['base_missing'],0);self.assertEqual(r2['half_missing'],0)
 def test_corrupt_existing_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'plan.json').write_text(json.dumps(plan()));(p/'frames').mkdir();f=p/'frames/f_0001.png';f.write_bytes(b'bad');a=types.SimpleNamespace(project=str(p),script=str(p/'fixture.py'),width=12,height=16,samples=1,max_threads=6,python=sys.executable,dry_plan=False);self.assertRaises(RuntimeError,F.run,a);self.assertEqual(f.read_bytes(),b'bad')
if __name__=='__main__':unittest.main()
