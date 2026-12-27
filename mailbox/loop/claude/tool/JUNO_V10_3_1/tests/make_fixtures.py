"""All inputs are generated locally with FFmpeg test patterns and sine tone. No actual music/footage."""
from pathlib import Path
import subprocess,sys
d=Path(sys.argv[1]).resolve();d.mkdir(parents=True,exist_ok=True)
def ff(*args):
 subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
if not (d/'picture.mp4').exists():
 ff('-f','lavfi','-i','testsrc2=size=270x480:rate=60:duration=25','-vf','scale=540:960','-c:v','libx264','-preset','ultrafast','-crf','23','-threads','4','-an',d/'picture.mp4')
if not (d/'tone.m4a').exists():
 ff('-f','lavfi','-i','sine=frequency=480:sample_rate=48000:duration=25','-af','volume=1.95','-c:a','aac','-b:a','128k',d/'tone.m4a')
for name,vd,ad,delay in [('valid',21,21,0),('valid20',20,20,0),('valid25',25,25,0),('short_picture',3,21,0),('short_audio',21,3,0),('under20_picture',19.95,21,0),('late_audio',21,20.65,.328)]:
 ff('-t',vd,'-i',d/'picture.mp4','-itsoffset',delay,'-t',ad,'-i',d/'tone.m4a','-map','0:v:0','-map','1:a:0','-c','copy',d/(name+'.mp4'))
ff('-i',d/'picture.mp4','-i',d/'tone.m4a','-t','21','-vf',"select='not(eq(n,600))'",'-fps_mode','vfr','-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','ultrafast','-threads','4','-c:a','copy',d/'missing_frame.mp4')
