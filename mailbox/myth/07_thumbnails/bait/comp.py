import os,sys; sys.path.insert(0,'/home/claude/thumb/uns'); from u import *
os.chdir('/home/claude/thumb/bait'); out=sys.argv[1]; V=lambda k,d:float(os.environ.get(k,d))
D0=V('JAW',190); f=V('F',1.5); CX,TY=V('CX',760),V('TY',212)   # jaw drop, face size, mouth centre x, upper teeth y
hh=H+320; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(hh,dtype=np.float32)); u=np.clip(np.abs(X-838)/192,0,1); a_=np.abs(X-838); y1=525-36*u**2; y2=np.maximum(561-74*u**2,525-36*u**2+9)
kk=np.clip((a_-192)/170,0,1); y1=np.where(a_>=192,489-119*kk,y1); y2=np.where(a_>=192,498+93*kk,y2); D=D0*np.where(a_<192,1-.40*(a_/192)**2,.60*(1-np.clip((a_-192)/330,0,1)**1.3)); D=cv2.GaussianBlur(D.astype(np.float32),(0,0),6)
src=np.where(Y<=y1,Y,np.where(Y<=y2+D,y1+(Y-y1)*(y2-y1)/(y2-y1+D),Y-D)).astype(np.float32)
al=MAN[...,3]; near=cv2.dilate((al<40).astype(np.uint8),np.ones((27,27),np.uint8))>0; dk=(MAN[...,:3].max(2)<92)&near&(np.mgrid[0:H,0:W][0]<420); MAN[...,3]=np.where(cv2.dilate(dk.astype(np.uint8),np.ones((5,5),np.uint8))>0,0,al); MAN[...,3]=cv2.GaussianBlur(cv2.morphologyEx(MAN[...,3],cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),(0,0),1.0)
J=cv2.remap(MAN,X,src,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
cy=544+D0*.36; th=np.exp(-(((X-838)/160)**2+((Y-cy)/(D0*.40+18))**2)**1.8)[...,None]*.95; J[...,:3]=(J[...,:3]*(1-th)+np.array([14,5,34])*th).astype(np.uint8)
# real map behind him
b=raw(20)[:, ::-1].copy(); b=b[74:74+780,233:233+1387]; b=cv2.resize(b,(1280,720),interpolation=cv2.INTER_CUBIC); b[0:34,60:440]=cv2.GaussianBlur(b[34:68,60:440][::-1],(0,0),3); b[668:720,560:]=b[600:652,560:]
hs=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(np.float32); hs[...,1]=np.clip(hs[...,1]*1.35,0,255); hs[...,2]=np.clip(hs[...,2]*1.12+6,0,255); c=cv2.cvtColor(hs.astype(np.uint8),cv2.COLOR_HSV2BGR)
def shadow(a,x,y,s=14,k=.6,dx=6,dy=12):
    X0,Y0,X1,Y1=max(x+dx,0),max(y+dy,0),min(x+dx+a.shape[1],1280),min(y+dy+a.shape[0],720); z=np.zeros((720,1280),np.uint8)
    if X1>X0 and Y1>Y0: z[Y0:Y1,X0:X1]=a[Y0-y-dy:Y1-y-dy,X0-x-dx:X1-x-dx]
    m=cv2.GaussianBlur(z,(0,0),s)[...,None]/255.*k; c[:]=(c*(1-m)).astype(np.uint8)
h=scl(J[230:min(706+int(D0),hh),405:1250],f); x,y=int(CX-(838-405)*f),int(TY-(489-230)*f); shadow(h[...,3],x,y,22,.55); put(c,rim(np.pad(h,((40,40),(40,40),(0,0))),(255,255,255),6,0),x-40,y-40); put(c,h,x,y); print('mouth',CX,'teeth',TY,'eyes y',int(y+(350-230)*f),'lower',int(TY+(D0+60)*f))
# the screaming ones
S=cv2.imread('bots.png',-1); G=[S[r*352:(r+1)*352,k*272:(k+1)*272] for r in(0,1) for k in range(6)]
def crop(a): yy,xx=np.where(a[...,3]>8); return a[yy.min():yy.max()+1,xx.min():xx.max()+1]
G=[crop(g) for g in G]
for k,px,py,hp,rot,dim in eval(open('place.txt').read()):
    g=G[k%12]; g=scl(g,hp/g.shape[0]); 
    if rot: q=np.pad(g,((60,60),(60,60),(0,0))); M_=cv2.getRotationMatrix2D((q.shape[1]/2,q.shape[0]/2),rot,1); g=crop(cv2.warpAffine(q,M_,(q.shape[1],q.shape[0]),flags=cv2.INTER_CUBIC))
    g=g.copy(); g[...,:3]=np.clip(g[...,:3]*np.array([dim*.92,dim*.92,dim]),0,255); gx,gy=int(px-g.shape[1]/2),int(py-g.shape[0]); shadow(g[...,3],gx,gy,7,.7,4,6); put(c,g,gx,gy)
# Ashen, selfie, no clue
A=cv2.imread('ashen.png',-1); ah=V('AH',1.0); A=scl(A,ah); ax,ay=int(V('AX',60)),int(V('AY',40)); Q=A[...,:3].astype(np.float32); ey_=((Q[...,1]-np.maximum(Q[...,0],Q[...,2])>60)|(Q.min(2)>200))[...,None]; A[...,:3]=np.clip(np.where(ey_,Q*1.06,(Q/255.)**1.28*255*1.02),0,255); shadow(A[...,3],ax,ay,16,.75); put(c,rim(np.pad(A,((40,40),(40,40),(0,0))),(255,255,255),7,0),ax-40,ay-40); put(c,A,ax,ay)
up_=np.where((Y<=y1-1)&(a_<300),1,0).astype(np.float32); JJ=J.copy(); JJ[...,3]=(JJ[...,3]*cv2.GaussianBlur(up_,(0,0),.8)).astype(np.uint8); h2=scl(JJ[230:min(706+int(D0),hh),405:1250],f)
sh_=np.zeros((720,1280),np.uint8); X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+h2.shape[1],1280),min(y+h2.shape[0],720); sh_[Y0:Y1,X0:X1]=h2[Y0-y:Y1-y,X0-x:X1-x,3]
full=np.zeros((720,1280),np.uint8); ax0,ay0=max(ax,0),max(ay,0); ax1,ay1=min(ax+A.shape[1],1280),min(ay+A.shape[0],720); full[ay0:ay1,ax0:ax1]=A[ay0-ay:ay1-ay,ax0-ax:ax1-ax,3]
cast=cv2.GaussianBlur(np.roll(sh_,26,0),(0,0),13).astype(np.float32)/255*(full/255.)*.8; c[:]=(c*(1-cast[...,None])).astype(np.uint8); put(c,h2,x,y)
if os.environ.get('TAG'): t=nametag('TuffYaraYara',int(V('TP',4))); put(c,t,int(V('TX',760))-t.shape[1]//2,int(V('TGY',6)))
if os.environ.get('CAP'): c=bar(c,os.environ['CAP'],os.environ.get('EMO','\U0001F62D\u270C\U0001F940'),int(V('BY',600)),120,int(V('FS',80)))
cv2.imwrite(out,c,[1,95])
