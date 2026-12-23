import cv2,numpy as np
a=cv2.imread('fox.png'); F=[]
rng=np.random.default_rng(2)
for k in range(10):
    z=1.0+.42*(k/9)**.6+(.04 if k%2 else 0); M=cv2.getRotationMatrix2D((960,560),(-3 if k%2 else 3)*(1-k/20),z); M[0,2]+=rng.integers(-34,34); M[1,2]+=rng.integers(-26,26)
    f=cv2.warpAffine(a,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b=f.astype(np.float32)
    for q in(1.03,1.06,1.09): N=cv2.getRotationMatrix2D((960,560),0,q); b+=cv2.warpAffine(f,N,(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    f=np.clip(b/4*.5+f*.48,0,255); d=9+4*(k%3); f[...,2]=np.roll(f[...,2],d,1); f[...,0]=np.roll(f[...,0],-d,1)
    f=np.clip((f-110)*1.35+122,0,255)+rng.normal(0,9,f.shape); F.append(np.clip(f,0,255).astype(np.uint8))
np.save('scare.npy',np.array(F)); cv2.imwrite('sc.jpg',np.vstack([np.hstack([cv2.resize(F[i],(640,360)) for i in(0,5)]),np.hstack([cv2.resize(F[i],(640,360)) for i in(7,9)])]))
