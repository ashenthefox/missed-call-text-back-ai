from pathlib import Path
import importlib.util,tempfile,shutil
ROOT=Path(__file__).resolve().parent/'candidate'
with tempfile.TemporaryDirectory(prefix='kit_commit_sim_') as name:
 k=Path(name)/'kit';shutil.copytree(ROOT,k,ignore=shutil.ignore_patterns('Backups','MANIFEST.json','__pycache__'))
 s=importlib.util.spec_from_file_location('candidate',k/'2 Tools/kit.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 for e in m.ENGINE:
  p=k/e;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# test only\n'*20)
 m.save('synthetic structural baseline')
 for mode in ['locked_manifest','late_zip_failure']:
  log=k/'LOG.md';man=k/'2 Tools/MANIFEST.json';z=k/'Backups';pre=(log.read_bytes(),man.read_bytes(),sorted(p.name for p in z.glob('*.zip')))
  (k/'4 State'/(mode+'.md')).write_text('synthetic fixture marker only')
  original=Path.replace;called=[]
  def patch(self,target):
   if not called and ((mode=='locked_manifest' and self.name=='MANIFEST.new') or (mode=='late_zip_failure' and self.suffix=='.part')):
    called.append(True);raise PermissionError('SYNTHETIC WINDOWS SHARING VIOLATION' if mode=='locked_manifest' else 'SYNTHETIC LATE ZIP RENAME ERROR')
   return original(self,target)
  Path.replace=patch
  try:
   try:m.save('synthetic blocked rename')
   except SystemExit as e:print('failure',mode,e)
  finally:Path.replace=original
  post=(log.read_bytes(),man.read_bytes(),sorted(p.name for p in z.glob('*.zip')))
  print('ROLLBACK',mode,'same log',pre[0]==post[0],'same manifest',pre[1]==post[1],'same ZIP listing',pre[2]==post[2], 'injected',bool(called),'remaining parts',list(z.glob('*.part')))
  assert called and pre==post and not list(z.glob('*.part'))
  (k/'4 State'/(mode+'.md')).unlink()
print('2/2 SIMULATED RENAME-FAILURE ROLLBACKS PASS; not native Windows test.')
