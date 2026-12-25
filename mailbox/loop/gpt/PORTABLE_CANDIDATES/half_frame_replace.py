"""Replace even frames with existing base images and eligible odd frames with real half images."""
import pathlib,subprocess,tempfile,os
from PIL import Image
def replace(clip,base,half,start,count,output):
 clip=pathlib.Path(clip);base=pathlib.Path(base);half=pathlib.Path(half);output=pathlib.Path(output)
 if output.exists():raise FileExistsError(output)
 def frame(p,w,h):
  with Image.open(p) as im:
   if im.size!=(w,h):raise ValueError(f'bad source dimensions: {p}')
   return im.convert('RGB').tobytes()
 with Image.open(base/f'f_{start+1:04d}.png') as im:w,h=im.size
 size=w*h*3
 dec=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',str(clip),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 enc=subprocess.Popen(['ffmpeg','-v','error','-n','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','-','-an','-c:v','libx264','-crf','0','-preset','ultrafast','-pix_fmt','yuv444p',str(output)],stdin=subprocess.PIPE)
 used=0
 try:
  for k in range(2*count):
   b=dec.stdout.read(size)
   if len(b)!=size:raise ValueError(f'expected {2*count} frames, ended at {k}')
   i=start+k//2+1
   if k%2==0:b=frame(base/f'f_{i:04d}.png',w,h)
   elif k!=2*count-1 and (p:=half/f'h_{i:04d}.png').is_file():b=frame(p,w,h);used+=1
   enc.stdin.write(b)
  if dec.stdout.read(1):raise ValueError('decoded excess frames')
  enc.stdin.close()
  if dec.wait()!=0 or enc.wait()!=0:raise RuntimeError('ffmpeg failed')
 except BaseException:
  dec.kill();enc.kill();dec.wait();enc.wait();raise
 print('actual base frames',count,'real within-shot half frames',used,'output frames',2*count)
 return used
