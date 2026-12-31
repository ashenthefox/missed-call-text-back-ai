"""Actual locally-generated silent patterns and test tones, not release content."""
from pathlib import Path
import os,sys,subprocess,json,shutil
from test_hardening import load
j=load();d=Path(sys.argv[1]).resolve();j.JUNO=d;e=d/'staged';(e/'input').mkdir(parents=True,exist_ok=True);(e/'songs').mkdir(exist_ok=True)
def ff(*a):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,a)],check=True)
def rejected(label,fn,contains):
 try:fn()
 except Exception as exc:
  assert contains.casefold() in str(exc).casefold(),str(exc)
  print('PASS',label,str(exc),flush=True)
 else:raise AssertionError(label)
env=dict(os.environ)
for i,color in enumerate(['red','green','blue']):
 ff('-f','lavfi','-i',f'color={color}:size=160x90:rate=5:duration=101','-c:v','libx264','-threads','2',e/'input'/f'{i}.mp4')
 ff('-f','lavfi','-i',f'sine=frequency={440+i*63}:sample_rate=48000:duration=15','-c:a','aac',e/'songs'/f'{i}.m4a')
r=j.edit_preflight(e,[],env);assert r['footage_seconds']==303 and len(r['selected'])==3;print('PASS three fully decoded tones, 303 seconds distinct footage',r,flush=True)
r=j.edit_preflight(e,['--song','1','--chorus','8.75'],env);assert r['selected']==['1.m4a'];print('PASS selected source & fractional chorus',flush=True)
rejected('chorus out of bounds',lambda:j.edit_preflight(e,['--song','1','--chorus','15.01'],env),'outside')
rejected('missing song',lambda:j.edit_preflight(e,['--song','absent'],env),'missing')
for folder,ext in [('songs','m4a'),('input','mp4')]:
 p=e/folder/('duplicate.'+ext);shutil.copyfile(e/folder/('0.'+ext),p)
 try:rejected('duplicate '+folder,lambda:j.edit_preflight(e,[],env),'duplicate')
 finally:p.unlink()
def damage_audio(src,dest):
 shutil.copyfile(src,dest)
 packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries','packet=pos,size','-of','json',str(dest)]))['packets']
 pkt=packets[len(packets)//2]
 with dest.open('r+b') as f:f.seek(int(pkt['pos']));f.write(b'\xff'*int(pkt['size']))
p=e/'songs'/'damaged.m4a';damage_audio(e/'songs'/'0.m4a',p)
try:rejected('corrupt staged audio',lambda:j.edit_preflight(e,['--song','damaged'],env),'decode')
finally:p.unlink()
p=d/'corrupted_aac.mp4';damage_audio(d/'valid.mp4',p)
r=j.media_timeline(p,'shoebilly',env);assert r['video_frames']==1260
rejected('timeline intact but audio payload broken',lambda:j.decode_audio(p,env,r['duration_seconds']),'audio failed')
print('PASS All actual-media preflight and corruption cases',flush=True)
p=e/'input'/'2.mp4';backup=e/'2.original';shutil.copyfile(p,backup)
packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pos,size','-of','json',str(p)]))['packets']
pkt=packets[len(packets)//2]
with p.open('r+b') as f:f.seek(int(pkt['pos']));f.write(b'\xff'*int(pkt['size']))
try:rejected('corrupted staged footage payload',lambda:j.edit_preflight(e,[],env),'decode')
finally:os.replace(backup,p)
