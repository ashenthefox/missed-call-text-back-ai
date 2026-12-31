import copy,tempfile,unittest,zipfile
from pathlib import Path
from restore_rolling import safe,sha,verify_archive,restore,index
class TestIndex(unittest.TestCase):
 def test_path_shapes(self):
  for p in ('../outside','/absolute','a/../../b','C:/drive','a\\b','a//b'):
   with self.subTest(p=p):
    with self.assertRaises(ValueError):safe(p)
 def test_archive_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'a.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('key.txt','exact')
   rec={'path':'a.zip','bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'members':1,'member_sha256':{'key.txt':{'sha256':sha(b'exact'),'bytes':5}}}
   self.assertEqual(verify_archive(root,rec),p)
   for mutate in [lambda a:a.update(sha256='0'*64),lambda a:a.update(members=2),lambda a:a['member_sha256']['key.txt'].update(sha256='0'*64),lambda a:a['member_sha256'].update(extra={'bytes':0,'sha256':sha(b'')})]:
    a=copy.deepcopy(rec);mutate(a)
    with self.assertRaises(ValueError):verify_archive(root,a)
   with zipfile.ZipFile(p,'w') as z:z.writestr('../escape','bad')
   rec.update(bytes=p.stat().st_size,sha256=sha(p.read_bytes()),member_sha256={'../escape':{'sha256':sha(b'bad'),'bytes':3}})
   with self.assertRaises(ValueError):verify_archive(root,rec)
 def test_existing_destination_never_overwritten(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):restore(Path(d),index(),Path(d))
if __name__=='__main__':unittest.main(verbosity=2)
