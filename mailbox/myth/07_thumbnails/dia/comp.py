import os,sys; sys.path.insert(0,'/home/claude/thumb/uns'); from u import *
os.chdir('/home/claude/thumb/dia'); out=sys.argv[1]
# ---- jaw drop: stretch the gap between the teeth, slide the lower face down ----
D0=float(os.environ.get('JAW','235')); hh=H+320; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(hh,dtype=np.float32)); u=np.clip(np.abs(X-838)/192,0,1); y1=525-36*u**2; y2=np.maximum(561-74*u**2,525-36*u**2+9); a_=np.abs(X-838); D=D0*np.where(a_<192,1-.42*(a_/192)**2,.58*np.clip(1-(a_-192)/420,0,1)**.8)
kk=np.clip((a_-192)/170,0,1); y1=np.where(a_>=192,489-119*kk,y1); y2=np.where(a_>=192,498+93*kk,y2); D=D0*np.where(a_<192,1-.40*(a_/192)**2,.60*(1-np.clip((a_-192)/330,0,1)**1.3)); D=cv2.GaussianBlur(D.astype(np.float32),(0,0),6)
src=np.where(Y<=y1,Y,np.where(Y<=y2+D,y1+(Y-y1)*(y2-y1)/(y2-y1+D),Y-D)).astype(np.float32)
al=MAN[...,3]; near=cv2.dilate((al<40).astype(np.uint8),np.ones((27,27),np.uint8))>0; dk=(MAN[...,:3].max(2)<92)&near&(np.mgrid[0:H,0:W][0]<420); MAN[...,3]=np.where(cv2.dilate(dk.astype(np.uint8),np.ones((5,5),np.uint8))>0,0,al); MAN[...,3]=cv2.GaussianBlur(cv2.morphologyEx(MAN[...,3],cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),(0,0),1.0)
J=cv2.remap(MAN,X,src,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
# throat: darken the stretched middle
cy=544+D0*.36; th=np.exp(-(((X-838)/150)**2+((Y-cy)/(D0*.36+18))**2)**1.6)[...,None]*.92; J[...,:3]=(J[...,:3]*(1-th)+np.array([10,4,26])*th).astype(np.uint8)
# ---- hell sky over the real map ----
b=raw(20)[:, ::-1].copy(); b=b[74:74+780,233:233+1387]; b=cv2.resize(b,(1280,720),interpolation=cv2.INTER_CUBIC); k_=np.zeros((720,1280),np.uint8); k_[0:14,0:90]=255;  b=cv2.inpaint(b,k_,5,cv2.INPAINT_TELEA)
b[668:720,560:]=b[600:652,560:]; hs=cv2.cvtColor(b,cv2.COLOR_BGR2HSV); sky=((hs[...,0]>100)&(hs[...,0]<130)&(hs[...,2]>150)).astype(np.float32); sky=cv2.GaussianBlur(cv2.morphologyEx(sky,cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),1.5)[...,None]; yy,xx=np.mgrid[0:720,0:1280].astype(np.float32); r=np.random.default_rng(5); nz=sum(cv2.resize(r.random((5*2**k,9*2**k)).astype(np.float32),(1280,720),interpolation=cv2.INTER_CUBIC)/1.7**k for k in range(6)); nz=(nz-nz.min())/(nz.max()-nz.min()); t=np.clip(yy/330,0,1); red=np.stack([10+20*t,8+70*t**2,60+190*t],2)*(.35+1.0*nz[...,None]); gr=b.astype(np.float32).mean(2,keepdims=True)*np.array([.16,.20,.72])+b*np.array([.04,.13,.05]); c=np.clip(red*sky+gr*(1-sky),0,255)
gl=np.exp(-(((xx-1000)/520)**2+((yy-330)/330)**2))[...,None]; c=np.clip(c+gl*np.array([18,46,150]),0,255).astype(np.uint8)
for i in range(60): xx_,yy_,s=int(r.integers(0,1280)),int(r.integers(0,560)),int(r.integers(2,5)); c[yy_:yy_+s,xx_:xx_+s]=(40,140+int(r.integers(0,90)),255)
f=.98; h=scl(J[262:min(706+int(D0),hh),425:1230],f); mx,my=(838-425)*f,(544+D0*.45-262)*f; x,y=int(985-mx),int(418-my); print('face',x,y,h.shape); 
R1=rim(np.pad(h,((40,40),(40,40),(0,0))),(20,40,255),7,14); put(c,R1,x-40,y-40,.8); L=h.astype(np.float32); hy,hx_=np.mgrid[0:h.shape[0],0:h.shape[1]]; L[...,:3]*=np.clip(1.08-.42*(hy/h.shape[0])**2,.4,1.1)[...,None]*np.array([.86,.92,1.06]); put(c,np.clip(L,0,255).astype(np.uint8),x,y)
F_=cv2.imread('fox.png',-1); F_=cv2.resize(F_,(1280,720),interpolation=cv2.INTER_AREA)
if os.environ.get('LIFT','1')=='1':
    X_=F_[...,:3].astype(np.float32); eye=((X_[...,1]-np.maximum(X_[...,0],X_[...,2])>70)|(X_.min(2)>200))[...,None]; fx=np.clip((760-xx)/330,0,1)[...,None]; up=np.clip(X_*1.28+12,0,255); F_[...,:3]=np.where(eye,X_,up*fx+X_*(1-fx)).astype(np.uint8)
    halo=cv2.GaussianBlur((F_[...,3]*(xx<600)).astype(np.float32)/255,(0,0),46)[...,None]; c=np.clip(c+halo*np.array([20,95,235])*.62,0,255).astype(np.uint8)
    eg=rim(np.dstack([F_[...,:3],(F_[...,3]*(xx<600)).astype(np.uint8)]),(70,170,255),3); put(c,eg,0,0,.85)
sd=np.zeros((720,1280,4),np.uint8); sd[...,3]=cv2.GaussianBlur(np.roll(np.roll(F_[...,3],12,0),6,1),(0,0),12); put(c,sd,0,0,.75); g=F_[...,1].astype(int)-np.maximum(F_[...,0],F_[...,2]).astype(int)
put(c,F_,0,0); e=((g>90)&(xx<520)&(yy<330)).astype(np.float32); G=cv2.GaussianBlur(e,(0,0),20)[...,None]*1.1; c=(255-(255-c)*(1-np.clip(G*np.array([.15,.85,.10]),0,1))).astype(np.uint8)
if os.environ.get('TAG','1')=='1': t=nametag('TuffYaraYara',5); put(c,t,965-t.shape[1]//2,max(6,y-t.shape[0]-6))
c=bar(c,os.environ.get('CAP','he was hungry'),'\U0001F62D\u270C\U0001F940',int(os.environ.get('BY','594')),126,int(os.environ.get('FS','98'))); cv2.imwrite(out,c,[1,95])
