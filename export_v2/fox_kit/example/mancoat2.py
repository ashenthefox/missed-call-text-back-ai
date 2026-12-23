import numpy as np, cv2
d=np.load("/home/claude/fox_kit/dl/cartoon-old-man-character.npz"); tex=d["tex"]; m=np.load("gen4/man_maps.npz"); P,N=m["P"],m["N"]; im=tex.astype(np.float32)/255
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
x,y,z=[np.nan_to_num(P[...,i],nan=9.) for i in range(3)]; mx,mn=im.max(2),im.min(2); lum=im@np.array([.3,.59,.11],np.float32); sat=(mx-mn)/np.maximum(mx,1e-3)
foot=((z<.066)&(lum<.40)&(sat<.44))|(z<.030); foot=cv2.morphologyEx(foot.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); foot=cv2.dilate(foot,np.ones((5,5),np.uint8)).astype(bool)&(z<.070); out=im.copy()
ax=np.abs(x); smut=(ax>.150)&(ax<.31)&(z>.385)&(z<.60)&(sat<.45)&(lum<.66)&~((im[...,1]>im[...,0]+.05)&(sat>.25)&(lum>.25))   # dark contact shadow baked where sleeve and cuff touched the vest
smut=cv2.dilate(smut.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)&(ax>.150)&(z>.385)&(z<.60)&~((im[...,0]>im[...,2]+.10)&(lum>.5)); out[smut]=(.84,.87,.88); print("smut",smut.sum())
red=np.array([.86,.05,.07],np.float32); w=np.array([.95,.94,.90],np.float32); yel=np.array([1.,.74,.12],np.float32); L=foot&(x<0); out[L]=red; out[L&(z<.012)]=w
R=foot&(x>=0); st=((y*1.0+z*.35)*26%1)<.5; out[R&st]=yel; out[R&~st]=w
def put(o,mask,col): o[mask]=np.array(col,np.float32)
G=(y<-.02)&(np.abs(x)<.14); sh=out.copy(); hue=(im[...,0]-im[...,2]); skin=np.median(im[G&(hue>.12)&(lum>.55)&(z>.74)&(z<.80)],0); print("skin",skin)
def mix(o,a,col): o[...]=o*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
for sx in (-1,1):
    e=np.sqrt(((x-sx*.055)/.027)**2+((z-.768)/.029)**2); mix(sh,(1-ss(e,1.45,1.95))*G*(z<.812)*(np.abs(x)<.105),skin); mix(sh,(1-ss(e,.97,1.03))*G,(.98,.98,.99)); q=np.sqrt(((x-sx*.053)/.0125)**2+((z-.768)/.0135)**2); mix(sh,(1-ss(q,.94,1.06))*G,(.10,.05,.04)); h=np.sqrt(((x-sx*.053+.004)/.0040)**2+((z-.773)/.0042)**2); mix(sh,(1-ss(h,.85,1.15))*G,(1,1,1))
e=np.sqrt((x/.036)**2+((z-.655)/.033)**2); M=G&(N[...,1]<.3); mix(sh,(1-ss(e,1.05,1.12))*M,(.62,.27,.25)); mix(sh,(1-ss(e,.97,1.02))*M,(.20,.03,.05)); t=np.sqrt((x/.024)**2+((z-.636)/.013)**2); mix(sh,(1-ss(t,.94,1.05))*(e<.97)*M,(.90,.38,.40))
for k,a in dict(norm=out,shock=sh).items(): cv2.imwrite(f"gen4/man_{k}.png",(np.clip(a,0,1)*255).astype(np.uint8)[::-1,:,::-1])
