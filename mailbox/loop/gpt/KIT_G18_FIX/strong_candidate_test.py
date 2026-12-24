"""Pure local synthetic fixtures. Does not create actual approvals or publish."""
import importlib.util,sys,tempfile,subprocess,shutil,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'candidate'
def launch(k,*a):
 r=subprocess.run([sys.executable,str(k/'2 Tools/kit.py'),*a],capture_output=True,text=True,timeout=180);return r.returncode,r.stdout+r.stderr
with tempfile.TemporaryDirectory(prefix='g18_strong_test_') as name:
 k=Path(name)/'kit';shutil.copytree(ROOT,k,ignore=shutil.ignore_patterns('__pycache__','Backups','MANIFEST.json'))
 (k/'5 Jobs').mkdir(exist_ok=True)
 spec=importlib.util.spec_from_file_location('candidate',k/'2 Tools/kit.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 for n in m.ENGINE:
  p=k/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# synthetic structural control only, not actual executable engine\n'+'# fixture only\n'*12)
 rc,out=launch(k,'save','synthetic positive inventory');assert rc==0,out
 rc,out=launch(k,'check');print('POSITIVE_INVENTORY',rc,out.strip().replace('\n',' | '));assert rc==0
 launch(k,'new','shoebilly','raw test');j=next((k/'5 Jobs').glob('*raw test'));p=j/'final.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=black:s=540x960:r=60:d=20','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','20','-c:v','libx264','-preset','ultrafast','-threads','1','-pix_fmt','yuv420p','-c:a','aac',str(p)],check=True)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 (j/'judge.json').write_text(json.dumps({'video_sha256':h,'gates':{q:'PASS' for q in m.NEED},'seconds':20,'width':540,'height':960,'fps':60,'lufs':-16,'true_peak_db':-2,'first_change_s':1.5,'hook_words':7,'hook_end_s':1.8,'words_per_s':3.1,'max_pause_s':.2,'longest_still_s':0,'black_share':0,'tail_s':.2}))
 rc,out=launch(k,'job','raw test');print('FORGED_FULL_RECEIPT',rc,out)
 assert '[x] video' in out and '[ ] measured' in out and 'independent raw media failed' in out
 assert "'black': 1200" in out and "'frozen': 1" in out, out
 print('PASS correct format alone is insufficient; fake full metric payload rejected by independent decode.')
