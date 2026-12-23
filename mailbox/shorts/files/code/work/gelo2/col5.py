import cv2,numpy as np,glob,json
from multiprocessing import Pool
F=sorted(glob.glob('frames/f_*.jpg'))
def f(i):
    im=cv2.imread(F[i]); H,W=im.shape[:2]
    r=im[int(.06*H):int(.66*H),:int(.82*W)]; r=cv2.resize(r,(100,150),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(r,cv2.COLOR_BGR2HSV).astype(np.float32); g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype(np.float32)
    h,s,v=hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255
    col=s>0.25
    hb=[float((col&(h>=a)&(h<b)).mean()) for a,b in [(0,20),(20,45),(45,70),(70,160),(160,200),(200,260),(260,340),(340,360)]]
    # vignette: center vs edge luminance
    c=g[45:105,25:75].mean(); e=np.concatenate([g[:20].ravel(),g[-20:].ravel(),g[:,:12].ravel(),g[:,-12:].ravel()]).mean()
    return [float(g.mean()/255),float(s.mean()),float(g.std()/255),float(col.mean()),float(c-e)]+hb
if __name__=='__main__':
    with Pool(2) as p: R=p.map(f,range(len(F)),chunksize=60)
    np.save('col5.npy',np.array(R,dtype=np.float32)); print(len(R))
