import subprocess, numpy as np, cv2, json
V='/mnt/user-data/uploads/ScreenRecording_12-09-2026_20-39-27_1-compressed_2.mp4'; OFF=519.3
W,H=249,540
def grab(t0,dur):
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-read_intervals',f'{OFF+t0}%+{dur}','-show_entries','frame=pts_time','-of','csv=p=0',V],capture_output=True,text=True)
    pts=np.array([float(l.split(',')[0]) for l in p.stdout.split() if l.strip()])
    pts=pts[(pts>=OFF+t0-0.001)&(pts<OFF+t0+dur)]
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(OFF+t0),'-t',str(dur),'-i',V,'-fps_mode','passthrough','-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True)
    fr=np.frombuffer(r.stdout,np.uint8).reshape(-1,H,W); return pts,fr
wins=[12.0,48.0,95.0,150.0,205.0,300.0,420.0,520.0,560.0,630.0]
allu=[];alld=[];fps=[]
for t0 in wins:
    pts,fr=grab(t0,3.0); n=min(len(pts),len(fr)); fr=fr[:n].astype(np.float32); pts=pts[:n]
    c=fr[:,int(.08*H):int(.62*H),:int(.8*W)]; d=np.abs(np.diff(c,axis=0)).mean((1,2)); dt=np.diff(pts)
    uniq=(d>1.0).mean(); fps.append(n/3.0); allu.append(uniq); alld+=list(d)
    # pattern: run lengths of duplicates
    s=''.join('U' if v>1.0 else '.' for v in d[:40]); print(f't={t0:6.1f} frames/s={n/3:.1f} unique-frame share={uniq*100:.0f}% pts-step median={np.median(dt)*1000:.1f} ms  pattern {s}')
alld=np.array(alld); print('diff histogram (mean abs diff per frame step):',np.histogram(alld,[0,0.3,0.6,1,2,4,8,16,300])[0])
print('mean unique share %.0f%% -> effective animation updates/s ~ %.0f of ~%.0f recorded fps'%(np.mean(allu)*100,np.mean(allu)*np.mean(fps),np.mean(fps)))
