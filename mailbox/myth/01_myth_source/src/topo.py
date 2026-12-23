import sys; sys.path.insert(0,'src')
from region import *; import cv2
x0,z0,x1,z1=-768,-192,-257,319
A,P=load('srv/myth/region',x0,z0,x1,z1,30,200)
np.savez_compressed('src/terrain.npz',A=A,P=np.array(P))
names=[p.split('[')[0] for p in P]
veg=np.array([any(k in n for k in('air','leaves','log','grass','flower','fern','bush','poppy','dandelion','bluet','tulip','cornflower','daisy','peony','lilac','rose','allium','mushroom','snow','vine','petals','litter','sugar','leaf','bee_nest','kelp','lily','clover')) and n not in('grass_block','snow_block','powder_snow') for n in names])
wat=np.array(['water' in n for n in names])
S=~veg[A]&~wat[A]; H=S.shape[0]-1-np.argmax(S[::-1],0)+30
W=wat[A].any(0)&(H<62)
T=~np.array([n=='air' for n in names])[A]; 
tree=np.array(['leaves' in n for n in names])[A].any(0)
np.savez('src/height.npz',H=H,W=W)
img=np.zeros(H.shape+(3,),np.uint8)
n=((H-55)*2.6).clip(0,255); sh=(np.gradient(H.astype(float))[0]+np.gradient(H.astype(float))[1])*18
g=(n+60-sh).clip(20,255)
img[...,1]=g;img[...,0]=g*.55;img[...,2]=g*.7
img[tree]=(img[tree]*[.7,.75,.5]).astype(np.uint8); img[W]=[190,110,40]
img=cv2.resize(img,None,fx=2.5,fy=2.5,interpolation=cv2.INTER_NEAREST)
for i in range(0,512,64):
    q=int(i*2.5); cv2.line(img,(q,0),(q,1280),(255,255,255),1); cv2.line(img,(0,q),(1280,q),(255,255,255),1)
    for j in range(0,512,64): cv2.putText(img,f'{i+x0},{j+z0} h{H[j+32 if j+32<512 else j,i+32]}',(q+3,int(j*2.5)+12),0,.36,(255,255,255),1)
cv2.imwrite('src/topo.png',img); print(H.min(),H.max(),W.mean())
