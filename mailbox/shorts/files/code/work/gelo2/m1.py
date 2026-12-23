import cv2, numpy as np, glob, sys
from multiprocessing import Pool
F=sorted(glob.glob('frames/f_*.jpg'))
def feat(i):
    im=cv2.imread(F[i]); H,W=im.shape[:2]
    c=im[int(.08*H):int(.62*H),0:int(.80*W)]
    s=cv2.resize(c,(160,216),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1],None,[16,8],[0,180,0,256]); h=cv2.normalize(h,h,norm_type=cv2.NORM_L1).flatten()
    g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY)
    lum=g.mean(); sat=hsv[...,1].mean(); val=hsv[...,2].std()
    bot=cv2.cvtColor(im[int(.955*H):,:],cv2.COLOR_BGR2GRAY).mean()   # comment bar (black = story UI present)
    top=cv2.cvtColor(im[int(.01*H):int(.045*H),:],cv2.COLOR_BGR2GRAY).mean()
    return g,h,np.array([lum,sat,val,bot,top,*s.reshape(-1,3).mean(0)])
if __name__=='__main__':
    with Pool(2) as p: R=p.map(feat,range(len(F)),chunksize=40)
    G=np.stack([r[0] for r in R]); Hh=np.stack([r[1] for r in R]); M=np.stack([r[2] for r in R])
    np.savez_compressed('m1.npz',G=G,H=Hh,M=M); print(G.shape,M.shape)
