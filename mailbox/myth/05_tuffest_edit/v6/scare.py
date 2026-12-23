# the supplied artwork as a 10-frame jumpscare: face slam, then the whole picture with the artist's signature in view
import cv2,numpy as np
a=cv2.imread('/mnt/user-data/uploads/a45ebb94-image.jpg'); h,w=a.shape[:2]; rng=np.random.default_rng(5); F=[]
S=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4); S=cv2.addWeighted(S,1.5,cv2.GaussianBlur(S,(0,0),3),-.5,0)
def crop(cx,cy,z,rot=0,ox=0,oy=0):
    M=cv2.getRotationMatrix2D((cx*4,cy*4),rot,z/4); M[0,2]+=960-cx*4+ox; M[1,2]+=540-cy*4+oy; return cv2.warpAffine(S,M,(1920,1080),flags=cv2.INTER_AREA if z<4 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
for k in range(10):
    if k<4: f=crop(322,158,5.2+.55*k,(-2,2)[k%2],int(rng.integers(-26,26)),int(rng.integers(-18,18))); d=12
    else:
        bg=cv2.GaussianBlur(crop(270,240,4.4),(0,0),26); bg=cv2.convertScaleAbs(bg,alpha=.42); z=1080/h*(1+.012*(k%2)); f=crop(w/2,h/2,z,0,(-7,7)[k%2],0); m=np.zeros((1080,1920),np.uint8); hw=int(w*1080/h/2)-3; m[:,960-hw:960+hw]=255; m=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.; f=(f*m+bg*(1-m)).astype(np.uint8); d=5
    hs=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); hs[...,1]=cv2.convertScaleAbs(hs[...,1],alpha=1.25); f=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR).astype(np.float32); f[...,2]=np.roll(f[...,2],d,1); f[...,0]=np.roll(f[...,0],-d,1); f[:,:d,2]=f[:,d:d+1,2]; f[:,-d:,0]=f[:,-d-1:-d,0]; f=(f-118)*1.28+124+rng.normal(0,6,f.shape); F.append(np.clip(f,0,255).astype(np.uint8))
np.save('scare.npy',np.array(F)); cv2.imwrite('sc.jpg',np.hstack([cv2.resize(F[i],(800,450),interpolation=cv2.INTER_AREA) for i in(1,6)]))
