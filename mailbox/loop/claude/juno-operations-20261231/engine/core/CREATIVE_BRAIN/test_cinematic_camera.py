import unittest,math
from cinematic_camera import Key,Route
class CameraTests(unittest.TestCase):
 def test_motion(self):
  r=Route('low reveal then lift',(Key(0,(0,-4,1),(0,0,1),29),Key(.55,(1,-3,2),(0,0,2),34),Key(1,(2,-4,3),(.3,0,2),35)))
  self.assertEqual(r.sample(0).position,(0.,-4.,1.));self.assertEqual(r.sample(1).position,(2.,-4.,3.));self.assertEqual(r.sample(.55).position,(1.,-3.,2.))
  self.assertGreater(r.telemetry()['translation_path'],2.8)
  self.assertGreater(r.telemetry()['begin_end_view_angle_deg'],15)
 def test_invalid(self):
  with self.assertRaises(ValueError):Key(0,(0,0,0),(0,0,0))
  with self.assertRaises(ValueError):Key(0,(0,0,0),(0,0,1),99)
  with self.assertRaises(ValueError):Key(0,(0,float('inf'),0),(0,0,1))
  with self.assertRaises(ValueError):Route('blank',(Key(0,(0,-4,0),(0,0,1)),Key(1,(0,-4,0),(0,0,1))))
  with self.assertRaises(ValueError):Route('a',(Key(.1,(0,-4,0),(0,0,1)),Key(1,(1,-4,0),(0,0,1))))
 def test_native(self):
  try:import bpy
  except ImportError:self.skipTest('native bpy runtime unavailable')
  from cinematic_camera import apply_native
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
  r=Route('test',(Key(0,(0,-4,1),(0,0,1),28),Key(1,(2,-3,2),(.1,0,1),35)))
  c=apply_native(s,r,1,31)
  s.frame_set(1);self.assertAlmostEqual(c.location.x,0);s.frame_set(31);self.assertAlmostEqual(c.location.x,2);self.assertEqual(c.data.type,'PERSP');self.assertAlmostEqual(c.data.lens,35)
if __name__=='__main__':unittest.main()
