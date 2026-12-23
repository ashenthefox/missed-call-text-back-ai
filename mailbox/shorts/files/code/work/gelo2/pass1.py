import subprocess, numpy as np, sys, json
V='/mnt/user-data/uploads/ScreenRecording_12-09-2026_20-39-27_1-compressed_2.mp4'
W,H=166,360
# pts
p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=pts_time','-of','csv=p=0',V],capture_output=True,text=True)
pts=np.array([float(x.split(',')[0]) for x in p.stdout.split() if x.strip()]); print('frames',len(pts),pts[:3],pts[-1],flush=True)
cmd=['ffmpeg','-hide_banner','-loglevel','error','-i',V,'-fps_mode','passthrough','-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-']
pr=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=10**8)
fs=W*H*3; n=0; prev=None; rows=[]
y0,y1,x1=int(.12*H),int(.65*H),int(.84*W)
while True:
    b=pr.stdout.read(fs)
    if len(b)<fs: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3); w=a[y0:y1,:x1].astype(np.float32)
    g=w@np.array([.299,.587,.114],np.float32)
    d=0.0 if prev is None else float(np.abs(g-prev).mean()); prev=g
    full=a.astype(np.float32)@np.array([.299,.587,.114],np.float32)
    rows.append([*w.reshape(-1,3).mean(0),g.std(),d,full[:int(.12*H)].mean(),full[int(.8*H):].mean(),np.abs(full[int(.62*H):int(.80*H)]-(prevb if n else full[int(.62*H):int(.80*H)])).mean() if n else 0])
    prevb=full[int(.62*H):int(.80*H)]; n+=1
    if n%5000==0: print(n,flush=True)
np.save('pass1.npy',np.array(rows,np.float32)); np.save('pts.npy',pts[:n]); print('done',n,flush=True)
