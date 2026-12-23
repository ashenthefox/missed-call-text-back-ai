import cv2, numpy as np, glob
from multiprocessing import Pool
F=sorted(glob.glob('frames/f_*.jpg'))
def load(i):
    im=cv2.imread(F[i],cv2.IMREAD_GRAYSCALE); H,W=im.shape
    c=im[int(.08*H):int(.62*H),0:int(.80*W)]; return cv2.resize(c,(c.shape[1]//2,c.shape[0]//2),interpolation=cv2.INTER_AREA)
def pair(i):
    orb=cv2.ORB_create(700,fastThreshold=8); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
    a=load(i-1); b=load(i); ka,da=orb.detectAndCompute(a,None); kb,db=orb.detectAndCompute(b,None)
    out=[len(ka or []),len(kb or []),0,0,np.nan,np.nan,np.nan,np.nan]
    if da is None or db is None or len(ka)<8 or len(kb)<8: return out
    m=bf.match(da,db); out[2]=len(m)
    if len(m)<6: return out
    pa=np.float32([ka[x.queryIdx].pt for x in m]); pb=np.float32([kb[x.trainIdx].pt for x in m])
    A,inl=cv2.estimateAffinePartial2D(pa,pb,method=cv2.RANSAC,ransacReprojThreshold=3.0,maxIters=500)
    if A is None: return out
    out[3]=int(inl.sum()); s=np.hypot(A[0,0],A[1,0]); rot=np.degrees(np.arctan2(A[1,0],A[0,0]))
    # translation of image centre
    h,w=a.shape; c=np.array([w/2,h/2,1.0]); cc=A@c
    out[4:]=[(cc[0]-w/2)/w*100,(cc[1]-h/2)/h*100,(s-1)*100,rot]
    return out
if __name__=='__main__':
    with Pool(2) as p: R=p.map(pair,range(1,len(F)),chunksize=30)
    R=np.array([[0]*4+[np.nan]*4]+R,float); np.save('m2.npy',R); print(R.shape)
