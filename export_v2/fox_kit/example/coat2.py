import numpy as np, cv2
exec(open("/home/claude/fox_kit/coat.py").read().split("# front view of the original")[0].split("# 3D position of every texel")[0]); m=np.load("gen4/maps.npz"); P,N=m["P"],m["N"]; im=tex.astype(np.float32)/255
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
CX=.1155; x=np.nan_to_num(P[...,0]-CX,nan=9.); y=np.nan_to_num(P[...,1],nan=9.); z=np.nan_to_num(P[...,2],nan=9.); r,g,b=im[...,0],im[...,1],im[...,2]; mx,mn=im.max(2),im.min(2); lum=im@np.array([.3,.59,.11],np.float32); sat=(mx-mn)/np.maximum(mx,1e-3)
warm=ss(r-b,.02,.08); EZ,ER=.636,.0605
def eye(sx,k=1.): return ((x-sx*.1275)/(ER*k))**2+((z-EZ)/(ER*k))**2
E0=np.minimum(eye(-1,1.10),eye(1,1.10))<1; E0&=(y<-.02)
nose=((x/.040)**2+((z-.572)/.030)**2<1)&(y<-.1)
ear=(z>.735)&(np.abs(x)>.085)&(y>-.17)&(N[...,1]<.15)&(lum>.56)&(sat<.36)                                                          # the pink inside
tail=(x<-.235)&(z<.63)&(y>.03); coat=ss(sat,.09,.27)*warm; coat=np.maximum(coat,ss(.34-lum,0,.10)); head_back=(z>.47)&(y>.02)&(~ear)&(lum<.97); coat=np.maximum(coat,ss(y,-.02,.10)*(z>.45)*(z<1.1)*(~ear)*(~tail))
coat=np.where(tail,ss(sat,.12,.34)*warm,coat); coat=np.where(ear,ss(sat,.30,.36)*.0,coat); org=ss(sat,.30,.45)*ss(r-b,.13,.22); coat=np.where(E0|nose,org,coat); coat=cv2.GaussianBlur(coat.astype(np.float32),(0,0),1.2)
sh=np.clip(.72+.75*(lum-.45),.55,1.25); K=np.stack([.128*sh,.138*sh,.190*sh],-1); base=im.copy(); earc=im*np.array([.80,.56,.60],np.float32); base=np.where(ear[...,None],earc,base); wh=lum[...,None]*np.array([1.,.985,.97],np.float32); base=np.where(((coat<.5)&~ear&~E0&~nose)[...,None],np.clip(wh*1.02,0,1),base); C=base*(1-coat[...,None])+K*coat[...,None]
# front picture of the original eyes, sampled per texel
S=2600; img=np.zeros((S,S,3),np.float32); wt=np.zeros((S,S),np.float32); s=E0&(N[...,1]<-.1); px=((x[s]+.5)*S).astype(int); py=((1-z[s])*S).astype(int); np.add.at(img,(py,px),im[s]); np.add.at(wt,(py,px),1); hole=(wt==0).astype(np.uint8); img8=(np.where(wt[...,None]>0,img/np.maximum(wt[...,None],1),0)*255).astype(np.uint8); y0,y1,x0,x1=int((1-.72)*S),int((1-.55)*S),int(.28*S),int(.72*S); sub=cv2.inpaint(img8[y0:y1,x0:x1],hole[y0:y1,x0:x1]*255,3,cv2.INPAINT_TELEA)
gx_,gz_=np.meshgrid((np.arange(x0,x1)+.5)/S-.5,1-(np.arange(y0,y1)+.5)/S)
bad=np.minimum(((gx_+.1275)/ER)**2+((gz_-EZ)/ER)**2,((gx_-.1275)/ER)**2+((gz_-EZ)/ER)**2)>.86; bs=sub.astype(np.float32); org_=(bs[...,0]-bs[...,2])>18; sub[bad|org_]=(246,246,249)
def samp(X,Z): return cv2.remap(sub,(((X+.5)*S)-x0).astype(np.float32),(((1-Z)*S)-y0).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
IR={}
for sx in (-1,1):
    gx,gz=np.meshgrid(np.linspace(sx*.1275-ER,sx*.1275+ER,300),np.linspace(EZ-ER,EZ+ER,300)); q=samp(gx,gz); L=q.mean(2); inn=((gx-sx*.1275)**2+(gz-EZ)**2)<(ER*.93)**2; dk=(L<.62)&inn; IR[sx]=(gx[dk].mean(),gz[dk].mean(),np.sqrt(dk.sum()/90000*(2*ER)**2/np.pi)); print("iris",sx,np.round(IR[sx],4),"ellipse c",sx*.1275,"r",ER)
def eyes(gaze=(0,0),scale=1.,lid=None,closed=False,tilt=0.):
    out=C.copy()
    for sx in (-1,1):
        e=eye(sx); cx,cz,ri=IR[sx]; M=(e<1.0)&(y<-.02)
        if gaze!=(0,0) or scale!=1.:
            ux=(x-cx-gaze[0])/scale; uz=(z-cz-gaze[1])/scale; d=np.sqrt(ux**2+uz**2); q=samp((cx+ux).astype(np.float32),(cz+uz).astype(np.float32)); a=ss(ri*1.03-d,-.0015,.0025); white=np.array([.965,.965,.975],np.float32)*(1-.10*ss(np.sqrt(e),.86,1.0))[...,None]; new=q*a[...,None]+white*(1-a[...,None]); w=ss(1.0-np.sqrt(e),.0,.05)*M; out=out*(1-w[...,None])+new*w[...,None]
        if lid is not None or closed:
            line=(EZ+lid+tilt*sx*(x-sx*.1275)) if not closed else -9; Mo=(np.sqrt(e)<1.03)&(y<-.02); up=ss(z-line,-.0012,.0012)*Mo; lidc=np.array([.118,.127,.176],np.float32); out=out*(1-up[...,None])+lidc*up[...,None]
            if not closed: ln=np.exp(-((z-line)/.0030)**2)*(np.sqrt(e)<1.0)*(y<-.02); out=out*(1-ln[...,None])+np.array([.03,.03,.05],np.float32)*ln[...,None]
            else: arc=EZ-.012+.022*((x-sx*.1275)/ER)**2*1.; ln=np.exp(-((z-arc)/.0042)**2)*(np.abs(x-sx*.1275)<ER*.92)*(y<-.02); out=out*(1-ln[...,None])+np.array([.62,.64,.72],np.float32)*ln[...,None]
    return out
sets=dict(open=eyes(),left=eyes((-.021,0)),right=eyes((.021,0)),down=eyes((0,-.018)),shock=eyes(scale=.66),smug=eyes((.010,-.008),1.,.010,tilt=.10),blink=eyes(closed=True))
hole2=np.isnan(P[...,0])
for k,a in sets.items(): a8=(np.clip(a,0,1)*255).astype(np.uint8); cv2.imwrite(f"gen4/ashen_{k}.png",a8[::-1,:,::-1])                # Blender rows start at the bottom
