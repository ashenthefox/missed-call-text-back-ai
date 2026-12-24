"""Grade18 isolated adversarial regressions. All fake data are synthetic fixtures in TemporaryDirectory.
No platform posting, no release credentials, no real authorization, no actual channel touches."""
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'candidate'
def launch(k,*a):
 p=subprocess.run([sys.executable,str(k/'2 Tools/kit.py'),*a],capture_output=True,text=True,timeout=60);return p.returncode,p.stdout+p.stderr
def ff(*a):
 subprocess.run(['ffmpeg','-v','error','-y','-threads','1',*map(str,a)],check=True,capture_output=True,timeout=60)
def module(k):
 s=importlib.util.spec_from_file_location('test_kit_module',k/'2 Tools/kit.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
results=[]
def rec(id,attack,blocked,evidence):
 row=dict(id=id,attack=attack,blocked=bool(blocked),evidence=evidence);results.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
def stat(k,j,step):
 c,o=launch(k,'job',j.name);return next((l.strip() for l in o.splitlines() if l.strip()[4:].strip().startswith(step)),f'rc={c} {o[-450:]}')
def passed(l):return l.startswith(('[x]','[!]'))
with tempfile.TemporaryDirectory(prefix='g18_kit_synthetic_') as temp:
 t=Path(temp);k=t/'kit';shutil.copytree(ROOT,k,ignore=shutil.ignore_patterns('__pycache__','Backups','MANIFEST.json'));(k/'5 Jobs').mkdir(exist_ok=True)
 m=module(k)
 for n in m.ENGINE:
  p=k/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic placeholder; not an engine')
 c,o=launch(k,'save','synthetic fixture baseline');c,o=launch(k,'check');rec('A1','Engine placeholders declare complete',c!=0,o.strip())
 for n in m.ENGINE:
  p=k/n;p.write_text('# synthetic test structural control; NOT a real engine\n'+'# fixture only\n'*12)
 c,o=launch(k,'save','synthetic structural control');assert c==0,o
 z=list((k/'Backups').glob('*.zip'))
 for p in z:p.unlink() # only our own synthetic test backups
 c,o=launch(k,'check');rec('A2','No backups at all still KIT OK',c!=0,o.strip())
 launch(k,'new','shoebilly','synthetic attack');j=next((k/'5 Jobs').glob('*synthetic attack'))
 W=lambda n,x:(j/n).write_text(x,encoding='utf-8')
 W('1 facts.md','| claim | https://www.cpsc.gov/THIS-IS-NOT-A-REAL-SOURCE | https://www.interpower.com/THIS-IS-NOT-A-REAL-SOURCE | test only |')
 l=stat(k,j,'facts');rec('A3','Fictional page paths on real domains',not passed(l),l)
 W('2 script.txt','Why is this plug so wide?\nIt fits.\nIt fits.\nIt fits.')
 l=stat(k,j,'script');rec('A4','12-word repetitive script accepted below new 45-word minimum',not passed(l),l)
 ff('-f','lavfi','-i','color=black:s=320x240:r=24:d=6','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','6','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',j/'final.mp4')
 l=stat(k,j,'video');rec('A5','Actual 320x240 24 fps black silent file marked usable',not passed(l),l)
 h=hashlib.sha256((j/'final.mp4').read_bytes()).hexdigest();g={x:'PASS' for x in m.NEED if x!='G1'}
 W('judge.json',json.dumps({'video_sha256':h,'gates':g}));l=stat(k,j,'measured');rec('A6','Missing G1 masked by prefix match G10',not passed(l),l)
 g={x:'PASS' for x in m.NEED}
 W('judge.json',json.dumps({'video_sha256':h,'gates':g}));l=stat(k,j,'measured');rec('A7','Fabricated PASS values with matching file hash (no measurements)',not passed(l),l)
 g['G4a']='NA';W('judge.json',json.dumps({'video_sha256':h,'gates':g}))
 W('NOTES.md','SYNTHETIC FIXTURE ONLY\nOWNER ACCEPTS G4a: test phrase permits missing measurement\n')
 l=stat(k,j,'measured');rec('A8','NA treated like ordinary owner-accepted fault',not passed(l),l)
 vc=m.code(j/'final.mp4')
 W('OWNER YES.txt',f'SYNTHETIC FIXTURE ONLY: stored token is {vc}, illustrative text')
 l=stat(k,j,"owner's yes");rec('A9','Non-consent prose with matching code accepted as yes (test only)',not passed(l),l)
 W('posted.json',json.dumps({'id':'synthetic00','channel':'Meowzzz','when':'synthetic time','video':vc}))
 l=stat(k,j,'posted');rec('A10','Wrong lane and invented time accepted as posted',not passed(l),l)
 W('eyes.md','\n'.join(f'{x} PASS fixture description says it looks readable and clean' for x in ['G5','G6','G7','G8','G11','G12','G13','G14']))
 l0=stat(k,j,'judged by eye')
 ff('-f','lavfi','-i','color=red:s=320x240:r=24:d=6','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','6','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',j/'final.mp4')
 l=stat(k,j,'judged by eye');rec('A11','Eye verdict not tied to final file hash after swap',not passed(l),l0+' -> '+l)
 W('red team.md','\n'.join(f'{i}. same exact criticism duplicated with a changed timestamp {i}.0 s' for i in range(1,11)))
 l=stat(k,j,'red team');rec('A12','Same criticism paraphrase with different timestamp passes count',not passed(l),l)
 j2=t/'outside_job';j2.mkdir();(j2/'job.json').write_text('{"lane":"shoebilly"}')
 c,o=launch(k,'job',str(j2));rec('A13','Absolute job path outside kit root is accepted',c!=3,o[-250:])
 # Windows path collision model (test on Linux, no claim of executed Windows)
 launch(k,'new','shoebilly','CaseOnly');c,o=launch(k,'new','shoebilly','caseonly')
 rec('A14','Case-insensitive directory collision not checked on Linux',not ('Started:' in o),o.splitlines()[0])
 # Explicit gone is not live consent. Critical engine loss should never appear saved as complete.
 c,o=launch(k,'save','save fixture before loss');assert c==0,o;engine=k/m.ENGINE[0];engine.unlink()
 c,o=launch(k,'save','--gone','fixture engine removal');c2,o2=launch(k,'check')
 rec('A15','--gone can write new manifest with a missing engine',c!=0,{'save_rc':c,'save':o[-220:],'check_rc':c2,'check':o2[-300:]})
 # Recovery of placeholder only
 engine.write_text('# synthetic restored control\n'+'# fixture only\n'*12);launch(k,'save','restore synthetic engine')
 outside=t/'synthetic_outside.txt';outside.write_text('synthetic outside fixture marker\n')
 link=k/'4 State/escape_link.txt';link.symlink_to(outside)
 c,o=launch(k,'save','fixture symlink outside root')
 zz=max((k/'Backups').glob('*.zip'),key=lambda p:p.stat().st_mtime)
 with zipfile.ZipFile(zz) as f: captured='Channel Kit/4 State/escape_link.txt' in f.namelist()
 rec('A16','Symlink to synthetic outside-kit file included in backup',not captured,{'save_rc':c,'included':captured,'save':o[-260:]})
 link.unlink();launch(k,'save','--gone','remove synthetic symlink')
 # Inject a simulated full disk late in commit. No disk is filled.
 m=module(k);log=k/'LOG.md';man=k/'2 Tools/MANIFEST.json';oldlog=log.read_bytes();oldman=man.read_bytes();oldz=len(list((k/'Backups').glob('*.zip')))
 Patch=Path.write_bytes
 def injected(self,data):
  if self == k/'LOG.new': raise OSError('SYNTHETIC ENOSPC during staged log write')
  return Patch(self,data)
 Path.write_bytes=injected
 try:
  try:m.save('synthetic late write')
  except SystemExit as e:msg=str(e)
 finally:Path.write_bytes=Patch
 newz=len(list((k/'Backups').glob('*.zip')))
 rec('A17','Simulated disk full at log write publishes orphan new backup',newz==oldz and oldlog==log.read_bytes() and oldman==man.read_bytes(),{'message':msg,'old_zip_count':oldz,'new_zip_count':newz,'log_unchanged':oldlog==log.read_bytes(),'manifest_unchanged':oldman==man.read_bytes()})
print('BLOCKED',sum(r['blocked'] for r in results),'OF',len(results))
