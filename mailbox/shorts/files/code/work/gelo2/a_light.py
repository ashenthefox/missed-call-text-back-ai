import numpy as np, json, cv2, glob
from sklearn.cluster import MiniBatchKMeans
M=np.load('m1.npz')['M']; cut=np.load('cut.npy'); F=sorted(glob.glob('frames/f_*.jpg'))
S=[('S1',0.3,116.4),('S2',118.3,252.8),('S3',257.8,377.2),('S4',377.3,486.4),('S5',487.0,600.0),('S6',607.3,648.0)]
lum=M[:,0]; sat=M[:,1]; con=M[:,2]
def sl(a,b): return slice(int(a/0.2)+1,int(b/0.2)+1)
print('story  meanL  p5-p95 L  %dark(<70) %mid %bright(>120)  sat  contrast(std)  night-ish frames(L<60&blue-dom)')
allL=[]
for n,a,b in S:
    s=sl(a,b); L=lum[s]; allL.append(L)
    bgr=M[s,5:8]; blue=(bgr[:,0]>bgr[:,2])
    print(n,round(L.mean(),1),np.percentile(L,[5,95]).round(0),round((L<70).mean()*100),round(((L>=70)&(L<=120)).mean()*100),round((L>120).mean()*100),round(sat[s].mean(),1),round(con[s].mean(),1),round(((L<60)&blue).mean()*100))
A=np.concatenate(allL); print('ALL meanL %.1f median %.1f std %.1f ; p5 %.0f p95 %.0f'%(A.mean(),np.median(A),A.std(),*np.percentile(A,[5,95])))
# exposure continuity at cuts vs elsewhere (0.2s steps)
d=np.abs(np.diff(lum)); idx=np.arange(1,len(lum)); cm=cut[1:]
print('|dL| at cuts median %.1f mean %.1f ; |dL| non-cut median %.2f mean %.2f'%(np.median(d[cm]),d[cm].mean(),np.median(d[~cm]),d[~cm].mean()))
# fraction of cuts where lum changes <10 (same lighting continuity)
print('cuts with |dL|<10:',round((d[cm]<10).mean()*100),'%  ; |dL|>40:',round((d[cm]>40).mean()*100),'%')
# palette kmeans on subsampled pixels (1 fps) in Lab, content region
rng=np.random.default_rng(0); px=[]
for i in range(1,len(F),5):
    im=cv2.imread(F[i]); H,W=im.shape[:2]; c=im[int(.08*H):int(.62*H),0:int(.80*W)]; c=cv2.resize(c,(80,108),interpolation=cv2.INTER_AREA).reshape(-1,3)
    px.append(c[rng.choice(len(c),300,replace=False)])
px=np.vstack(px); lab=cv2.cvtColor(px.reshape(-1,1,3),cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32)
km=MiniBatchKMeans(10,random_state=0,n_init=3).fit(lab); cnt=np.bincount(km.labels_,minlength=10)/len(lab)
cen=cv2.cvtColor(km.cluster_centers_.astype(np.uint8).reshape(-1,1,3),cv2.COLOR_LAB2BGR).reshape(-1,3)
for k in np.argsort(-cnt): print('#%02x%02x%02x'%(cen[k][2],cen[k][1],cen[k][0]),round(cnt[k]*100,1),'%')
# hue histogram (red-suit presence): share of pixels strongly red & saturated
r_share=[]
for i in range(1,len(F),5):
    im=cv2.imread(F[i]); H,W=im.shape[:2]; c=cv2.resize(im[int(.08*H):int(.62*H),0:int(.80*W)],(80,108)); hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    h=hsv[...,0]; r_share.append((((h<8)|(h>172))&(hsv[...,1]>150)&(hsv[...,2]>90)).mean())
r_share=np.array(r_share); print('frames (1/s) where saturated red >5% of picture:',round((r_share>0.05).mean()*100),'% ; mean red share',round(r_share.mean()*100,1),'%')
