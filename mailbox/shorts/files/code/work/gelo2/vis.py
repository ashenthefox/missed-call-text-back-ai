import cv2,numpy as np,glob,json
fs=sorted(glob.glob('frames/f_*.jpg')); print(len(fs),flush=True)
rows=[];G=[]
for i,f in enumerate(fs):
    im=cv2.imread(f); H,W=im.shape[:2]
    v=im[int(.06*H):int(.74*H),:int(.82*W)]; v=cv2.resize(v,(83,170),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(v,cv2.COLOR_BGR2HSV); g=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY)
    b,gr,r=[v[...,k].astype(int) for k in range(3)]
    red=((r>130)&(gr<70)&(b<70)).mean()
    q=(v//32).astype(int); code=q[...,0]*64+q[...,1]*8+q[...,2]; cnt=np.bincount(code.ravel(),minlength=512); s=np.sort(cnt)[::-1]/code.size
    edge=(cv2.Canny(g,60,140)>0).mean()
    grid=cv2.resize(v,(3,3),interpolation=cv2.INTER_AREA).reshape(-1).astype(float)
    c=im[int(.74*H):int(.84*H),int(.03*W):int(.82*W)]; ch=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    sat=(ch[...,1]>140)&(ch[...,2]>170); wht=(ch[...,1]<40)&(ch[...,2]>225)
    hue=float(np.median(ch[...,0][sat])) if sat.sum()>25 else -1
    rows.append([hsv[...,2].mean(),hsv[...,1].mean(),g.std(),red,s[0],s[:3].sum(),edge,sat.mean(),wht.mean(),hue,float(hsv[:56,...,2].mean()),float(hsv[114:,...,2].mean())])
    G.append(grid)
np.savez('vis.npz',R=np.array(rows),G=np.array(G)); print('done')
