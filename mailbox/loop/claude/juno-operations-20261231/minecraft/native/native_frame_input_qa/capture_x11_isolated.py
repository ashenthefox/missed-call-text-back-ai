#!/usr/bin/env python3
"""Future explicit capture only, exact existing isolated Minecraft X11 window. Default is preflight, no capture."""
import argparse,json,os,pathlib,re,shutil,subprocess,sys,time
from audit import verify_clip,sha
P=pathlib.Path
def fail(m):raise SystemExit(m)
def call(cmd):
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
 if r.returncode:fail(r.stderr[-500:])
 return r.stdout
def main():
 a=argparse.ArgumentParser();a.add_argument('--isolated-game-dir',type=P,required=True);a.add_argument('--window-id',type=lambda x:int(x,0));a.add_argument('--out-dir',type=P);a.add_argument('--seconds',type=int,default=20);a.add_argument('--fps',type=int,default=60);a.add_argument('--capture',action='store_true',help='Explicitly use owner-authorized existing isolated native window');q=a.parse_args()
 if not 3<=q.seconds<=45 or not 24<=q.fps<=120:fail('bounded sample duration/rate only')
 game=q.isolated_game_dir.resolve()
 if not (game/'.isolated_juno_farlands_capture').is_file() or not (game/'juno_frame_input_qa'/'plan.json').is_file():fail('isolated marker and plan required; never capture normal owner desktop')
 display=os.environ.get('DISPLAY');tools={x:bool(shutil.which(x)) for x in ('ffmpeg','ffprobe','xwininfo')}
 receipt={'scope':'future authorized existing isolated window only; FFmpeg capture sampled independently of native presents; no clock sync or authenticity certificate','display_available':bool(display),'tools':tools,'capture_requested':q.capture,'captured':False}
 if not q.capture:print(json.dumps(receipt,indent=2));return
 if not display or not all(tools.values()):fail('X11 capture prerequisites unavailable')
 if not q.window_id or q.window_id<1 or q.window_id>0xffffffff:fail('exact nonroot Minecraft window ID required')
 if not q.out_dir:fail('new output directory required')
 root=call(['xwininfo','-root']);rid=int(re.search(r'Window id:\s+(0x[0-9a-f]+)',root,re.I).group(1),16)
 if q.window_id==rid:fail('whole-desktop capture forbidden')
 def geom():
  w=call(['xwininfo','-id',hex(q.window_id)]);title=re.search(r'Window id:\s+0x[0-9a-f]+\s+"([^"]+)"',w,re.I)
  if not title or 'Minecraft' not in title.group(1) or 'launcher' in title.group(1).lower():fail('window title is not a native Minecraft game')
  if 'Map State: IsViewable' not in w:fail('window not viewable')
  width=int(re.search(r'Width:\s+(\d+)',w).group(1));height=int(re.search(r'Height:\s+(\d+)',w).group(1))
  if not 128<=width<=3840 or not 128<=height<=2160:fail('window dimensions outside bounded capture')
  return width,height
 dims=geom();out=q.out_dir.resolve()
 if not out.parent.is_dir():fail('existing output parent required')
 out.mkdir();clip=out/'native_window_candidate.mkv';log=out/'ffmpeg_capture.log';anchors=[]
 def anchor(tag):
  m1=time.monotonic_ns();wall=time.time_ns();m2=time.monotonic_ns();anchors.append({'tag':tag,'wall_time_ns':wall,'monotonic_midpoint_ns':(m1+m2)//2,'read_uncertainty_ns':(m2-m1)//2})
 cmd=['ffmpeg','-hide_banner','-nostdin','-n','-loglevel','info','-f','x11grab','-window_id',str(q.window_id),'-framerate',str(q.fps),'-draw_mouse','0','-video_size',f'{dims[0]}x{dims[1]}','-i',display,'-t',str(q.seconds),'-an','-c:v','ffv1','-fps_mode','passthrough',str(clip)]
 anchor('before_process_start')
 with log.open('wb') as f:r=subprocess.run(cmd,stdout=f,stderr=f,timeout=q.seconds+30)
 anchor('after_process_exit')
 if r.returncode or not clip.is_file():fail('capture failed; no continuity claim')
 if geom()!=dims:fail('window size changed during capture; hold')
 receipt.update(captured=True,clip_sha256=sha(clip),clock_anchors=anchors,clock_pair_note='Process boundary wall/monotonic anchors are not frame-level synchronization and do not align Java nanoTime; no input-to-video latency inferred.',continuity=verify_clip(clip,sha(clip),False))
 (out/'capture_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
