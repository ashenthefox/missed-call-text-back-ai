#!/usr/bin/env python3
import json,tempfile,unittest
from pathlib import Path
from test_audit import fixture
from distance_matrix import design,evaluate,Hold
class Matrix(unittest.TestCase):
 def test_order_and_hole(self):
  with tempfile.TemporaryDirectory() as t:
   sched=design([2,4,8]);logs=[]
   for i,q in enumerate(sched):
    p=Path(t)/f'SYNTHETIC_{i}.jsonl';r=fixture();r[0]['distance']=q['distance']
    for f in r:
     if f['event']=='native_present_return':f['configured_distance']=f['effective_distance']=q['distance']
    if q['distance']==4 and q['replicate']==2:r[-1]['status']='HOLD_NATIVE_LOADING'
    p.write_text('\n'.join(json.dumps(x) for x in r)+'\n');logs.append(str(p))
   a=evaluate(sched,logs,True);self.assertEqual(a['candidates_passing_all_three'],[2,8]);self.assertEqual(a['highest_contiguous_passing_tested_candidate'],2)
   with self.assertRaises(Hold):evaluate(sched,logs[:-1],True)
   with self.assertRaises(Hold):evaluate(list(reversed(sched)),logs,True)
if __name__=='__main__':unittest.main(verbosity=2)
