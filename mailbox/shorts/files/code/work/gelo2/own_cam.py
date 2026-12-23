import subprocess, numpy as np, cv2, time, sys
V=sys.argv[1]; TAG=sys.argv[2]; W,H=249,540
y0,y1,x0,x1=int(.04*H),int(.68*H),0,int(.80*W)   # clean video region (no UI, no captions)
p=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-fps_mode','passthrough','-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**8)
fsz=W*H
def rd():
    b=p.stdout.read(fsz)
    return None if len(b)<fsz else np.frombuffer(b,np.uint8).reshape(H,W)
rows=[]; grids=[]
prev_raw=None; group=[]; idx=0; kept_prev=None; t0=time.time()
gc,gr=8,8
def proc(frame,t):
    global kept_prev
    c=frame[y0:y1,x0:x1]
    rec=dict(t=t)
    rec['lum']=float(c.mean())
    # sharpness grid
    lap=np.abs(cv2.Laplacian(c,cv2.CV_32F,ksize=3))
    h,w=lap.shape
    g=lap[:h//gr*gr,:w//gc*gc].reshape(gr,h//gr,gc,w//gc).mean((1,3))
    grids.append(g.astype(np.float16).ravel())
    if kept_prev is not None:
        pc=kept_prev[y0:y1,x0:x1]
        d=float(np.abs(c.astype(np.int16)-pc.astype(np.int16)).mean())
        rec['d']=d
        hp=cv2.calcHist([pc],[0],None,[32],[0,256]); hc=cv2.calcHist([c],[0],None,[32],[0,256])
        rec['hc']=float(cv2.compareHist(hp,hc,cv2.HISTCMP_CORREL))
        pts=cv2.goodFeaturesToTrack(pc,150,0.01,6)
        if pts is not None and len(pts)>=12:
            nxt,st,_=cv2.calcOpticalFlowPyrLK(pc,c,pts,None,winSize=(21,21),maxLevel=3)
            ok=st.ravel()==1
            if ok.sum()>=10:
                A,inl=cv2.estimateAffinePartial2D(pts[ok],nxt[ok],method=cv2.RANSAC,ransacReprojThreshold=2.0)
                if A is not None:
                    s=float(np.hypot(A[0,0],A[1,0])); rot=float(np.arctan2(A[1,0],A[0,0]))
                    cx,cy=(x1-x0)/2,(y1-y0)/2
                    # translation of image centre
                    tx=float(A[0,0]*cx+A[0,1]*cy+A[0,2]-cx); ty=float(A[1,0]*cx+A[1,1]*cy+A[1,2]-cy)
                    rec.update(s=s,rot=rot,tx=tx,ty=ty,inl=float(inl.mean()),n=int(ok.sum()))
                    fl=(nxt[ok]-pts[ok]).reshape(-1,2)
                    pred=(pts[ok].reshape(-1,2)@A[:,:2].T)+A[:,2]
                    res=np.linalg.norm(nxt[ok].reshape(-1,2)-pred,axis=1)
                    rec['res']=float(np.median(res))
    kept_prev=frame.copy()
    rows.append(rec)
last=None; k=0
while True:
    f=rd()
    if f is None: break
    if last is not None:
        c=f[y0:y1,x0:x1]; pc=last[y0:y1,x0:x1]
        dd=float(np.abs(c[::3,::3].astype(np.int16)-pc[::3,::3].astype(np.int16)).mean())
    else: dd=0
    group.append((dd,idx,f.copy()))
    last=f; idx+=1
    if len(group)==1:
        dd,i,fr=max(group,key=lambda x:x[0]); group=[]
        proc(fr,i/30.0)
    if idx%8000==0: print(idx,len(rows),round(time.time()-t0),flush=True)
import pickle
pickle.dump(rows,open('/home/claude/work/gelo2/own_'+TAG+'_rows.pkl','wb'))
np.save('/home/claude/work/gelo2/own_'+TAG+'_grid.npy',np.array(grids))
print('done',idx,len(rows),round(time.time()-t0),flush=True)
