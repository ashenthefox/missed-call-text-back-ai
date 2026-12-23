import cv2, numpy as np, glob, json
from multiprocessing import Pool
F=sorted(glob.glob('frames/f_*.jpg'))
K=np.ones((3,3),np.uint8)
def cap(i):
    im=cv2.imread(F[i]); H,W=im.shape[:2]; y0,y1,x1=int(.58*H),int(.82*H),int(.86*W)
    r=im[y0:y1,:x1]; mn=r.min(2); mx=r.max(2)
    white=(mn>225); black=(mx<50)
    dil=cv2.dilate(black.astype(np.uint8),K,iterations=2)>0
    hsv=cv2.cvtColor(r,cv2.COLOR_BGR2HSV)
    col=(hsv[...,1]>120)&(hsv[...,2]>150)&dil
    txt=(white&dil)|col
    rows=txt.sum(1); xs=np.where(txt.sum(0)>0)[0]
    ok=np.where(rows>=4)[0]
    if len(ok)==0: return None
    # largest contiguous band
    sp=np.split(ok,np.where(np.diff(ok)>3)[0]+1); band=max(sp,key=lambda b:rows[b].sum())
    ys,ye=band[0],band[-1]; sub=txt[ys:ye+1]; cx=np.where(sub.sum(0)>0)[0]
    if len(cx)==0 or sub.sum()<250: return None
    hc=hsv[ys:ye+1][...,0][col[ys:ye+1]]; 
    hue=float(np.median(hc)) if len(hc)>20 else -1
    return dict(y0=int(y0+ys),y1=int(y0+ye),x0=int(cx[0]),x1=int(cx[-1]),n=int(sub.sum()),nc=int(len(hc)),hue=hue,mask=cv2.resize(txt.astype(np.uint8),(120,int(txt.shape[0]*120/txt.shape[1]))))
if __name__=='__main__':
    with Pool(2) as p: R=p.map(cap,range(len(F)),chunksize=40)
    present=np.array([r is not None for r in R]); print('caption present',present.mean().round(3))
    b=np.array([[r['y0'],r['y1'],r['x0'],r['x1'],r['n'],r['nc'],r['hue']] for r in R if r])
    H,W=1080,498
    print('y0 med',np.median(b[:,0]),'y1 med',np.median(b[:,1]),'height med',np.median(b[:,1]-b[:,0]),'p5-p95 h',np.percentile(b[:,1]-b[:,0],[5,95]))
    print('center y frac',np.median((b[:,0]+b[:,1])/2/H).round(4),'x center frac',np.median((b[:,2]+b[:,3])/2/W).round(4),'width frac med',np.median((b[:,3]-b[:,2])/W).round(3), 'p5-p95',np.percentile((b[:,3]-b[:,2])/W,[5,95]).round(3))
    # chunk changes
    ch=[0]; 
    for i in range(1,len(R)):
        a,c=R[i-1],R[i]
        if (a is None)!=(c is None): ch.append(i); continue
        if a is None: continue
        ma,mc=a['mask'],c['mask']; h=min(len(ma),len(mc)); ma,mc=ma[:h],mc[:h]
        iou=(ma&mc).sum()/max(1,(ma|mc).sum())
        if iou<0.55: ch.append(i)
    ch.append(len(R)); print('chunks(incl absent)',len(ch)-1)
    np.save('cap_present.npy',present); json.dump(dict(chunk_starts=ch),open('cap_chunks.json','w'))
    json.dump([None if r is None else {k:v for k,v in r.items() if k!='mask'} for r in R],open('cap_frames.json','w'))
