import numpy as np, cv2
d=np.load("/home/claude/fox_kit/dl/cartoon-old-man-character.npz"); tex=d["tex"]; m=np.load("gen4/man_maps.npz"); P,N=m["P"],m["N"]; im=tex.astype(np.float32)/255
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
x,y,z=[np.nan_to_num(P[...,i],nan=9.) for i in range(3)]; mx,mn=im.max(2),im.min(2); lum=im@np.array([.3,.59,.11],np.float32); sat=(mx-mn)/np.maximum(mx,1e-3)
foot=((z<.066)&(lum<.40)&(sat<.44))|(z<.030); foot=cv2.morphologyEx(foot.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); foot=cv2.dilate(foot,np.ones((5,5),np.uint8)).astype(bool)&(z<.070); out=im.copy()
red=np.array([.86,.05,.07],np.float32); w=np.array([.95,.94,.90],np.float32); yel=np.array([1.,.74,.12],np.float32); L=foot&(x<0); out[L]=red; out[L&(z<.012)]=w
R=foot&(x>=0); st=((y*1.0+z*.35)*26%1)<.5; out[R&st]=yel; out[R&~st]=w
def put(o,mask,col): o[mask]=np.array(col,np.float32)
F=(N[...,1]<-.05)&(y<-.02); sh=out.copy()
for sx in (-1,1):
    e=np.sqrt(((x-sx*.055)/.027)**2+((z-.772)/.029)**2); put(sh,F&(e<1.30)&(z<.803),(.93,.66,.58)); put(sh,F&(e<1.0),(.98,.98,.99)); q=np.sqrt(((x-sx*.053)/.0115)**2+((z-.772)/.0125)**2); put(sh,F&(q<1),(.10,.05,.04)); h=np.sqrt(((x-sx*.053+.004)/.0036)**2+((z-.7765)/.0038)**2); put(sh,F&(h<1),(1,1,1))
e=np.sqrt((x/.044)**2+((z-.668)/.040)**2); put(sh,F&(e<1.12),(.72,.30,.30)); put(sh,F&(e<1),(.25,.03,.05)); put(sh,F&(e<1)&(((x/.030)**2+((z-.642)/.018)**2)<1),(.92,.35,.38))
for k,a in dict(norm=out,shock=sh).items(): cv2.imwrite(f"gen4/man_{k}.png",(np.clip(a,0,1)*255).astype(np.uint8)[::-1,:,::-1])
