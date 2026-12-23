import cv2,numpy as np
P=cv2.imread('/mnt/user-data/uploads/c2986312-image.png')[:,:,:3]; H,W=P.shape[:2]; print(W,H)
# ---- Ashen's head, straight from the footage ----
f=cv2.imread('/home/claude/tuff/fr/03652.jpg'); a=f[455:535,915:1005][11:67,17:73].copy()
K=12; n=56*K; A8=a.astype(np.float32); h=np.zeros((n,n,3),np.float32)
for r in range(8):
    for q in range(8): h[r*7*K:(r+1)*7*K,q*7*K:(q+1)*7*K]=np.median(A8[r*7+1:r*7+6,q*7+1:q*7+6].reshape(-1,3),0)
h=h/255; h=np.clip((h-.10)*2.1+.10,.045,1); h[...,0]*=1.10; h[...,2]*=1.02
def cell(x0,y0,x1,y1,c): h[int(round(y0*K)):int(round(y1*K)),int(round(x0*K)):int(round(x1*K))]=c
base=np.median(h[4*7*K+5:5*7*K-5,3*7*K+5:5*7*K-5].reshape(-1,3),0)
hood=h[3*7*K+9,1*7*K+9].copy()
for q in(1,2,5,6): h[4*7*K:6*7*K,q*7*K:(q+1)*7*K]=hood
for q in(3,4): h[5*7*K:6*7*K,q*7*K:(q+1)*7*K]=hood*.75
G=np.array([.10,.95,.16]); bk=np.array([.02,.015,.015]); wt=np.array([1,1,1])
E0=lambda v:(v-153)/9; Y0=lambda v:(v-99)/9          # measured on the 9x crop of the footage
for f in(lambda x:x,lambda x:810-x):
    X=lambda u,v:tuple(sorted((E0(f(u)),E0(f(v)))))
    a0,a1=X(207,243); cell(a0,Y0(351),a1,Y0(495),G); a0,a1=X(207,360); cell(a0,Y0(459),a1,Y0(495),G); a0,a1=X(243,360); cell(a0,Y0(351),a1,Y0(459),bk); a0,a1=X(297,343); cell(a0,Y0(351),a1,Y0(405),wt)
h=(np.clip(h,0,1)*255).astype(np.uint8)
side=cv2.resize(h[:,-70:-10][:, ::-1],(n,n),interpolation=cv2.INTER_NEAREST); side=(side*.5).astype(np.uint8); top=(cv2.resize(h[:140],(n,n),interpolation=cv2.INTER_NEAREST)*1.15).clip(0,255).astype(np.uint8)
def head(size,tilt=-5):
    s=size; C=int(s*1.7); o=np.zeros((C,C,4),np.uint8); x0,y0=int(s*.22),int(s*.38); q=np.float32([[0,0],[n,0],[n,n],[0,n]])
    F=np.float32([[x0,y0],[x0+s,y0-.02*s],[x0+s*.985,y0+s*.99],[x0+.01*s,y0+s]]); S=np.float32([F[1],[x0+s*1.17,y0-.10*s],[x0+s*1.14,y0+s*.86],F[2]]); T=np.float32([[x0+.16*s,y0-.12*s],[x0+s*1.17,y0-.10*s],F[1],F[0]])
    for tex,d in((top,T),(side,S),(h,F)):
        M=cv2.getPerspectiveTransform(q,d); L=cv2.warpPerspective(tex,M,(C,C),flags=cv2.INTER_LINEAR); A=cv2.warpPerspective(np.full((n,n),255,np.uint8),M,(C,C),flags=cv2.INTER_LINEAR)[...,None]/255.; o[...,:3]=(L*A+o[...,:3]*(1-A)); o[...,3]=np.maximum(o[...,3],(A[...,0]*255).astype(np.uint8))
    R=cv2.getRotationMatrix2D((x0+s/2,y0+s/2),tilt,1); return cv2.warpAffine(o,R,(C,C),flags=cv2.INTER_CUBIC),(x0+s/2,y0+s/2)
def put(dst,src,x,y,al=1.):
    H_,W_=dst.shape[:2]; h_,w_=src.shape[:2]; x,y=int(x),int(y); X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+w_,W_),min(y+h_,H_); s=src[Y0-y:Y1-y,X0-x:X1-x]; A=s[...,3:]/255.*al; dst[Y0:Y1,X0:X1]=(s[...,:3]*A+dst[Y0:Y1,X0:X1]*(1-A)).astype(np.uint8)
def rim(o,col,w,blur=0):
    A=cv2.dilate(o[...,3],cv2.getStructuringElement(2,(2*w+1,)*2)); A=cv2.GaussianBlur(A,(0,0),blur) if blur else cv2.GaussianBlur(A,(0,0),1); r=np.zeros_like(o); r[...,:3]=col; r[...,3]=A; return r
E_=np.zeros((H,W),np.uint8); E_[822:934,480:1194]=255; D_=cv2.imread('/mnt/user-data/uploads/c2986312-image.png')[:,:,:3]; t_=np.linspace(0,1,112)[:,None,None]; lft=D_[822:934,470:478].mean(1)[:,None]; rgt=D_[822:934,1196:1204].mean(1)[:,None]; u_=np.linspace(0,1,714)[None,:,None]; F_=cv2.GaussianBlur((lft*(1-u_)+rgt*u_).astype(np.float32),(0,0),6)+np.random.default_rng(1).normal(0,1.6,(112,714,1)); P=D_.copy(); P[822:934,480:1194]=np.clip(F_,0,255); m_=cv2.GaussianBlur(E_,(0,0),2)[...,None]/255.; P=(P*m_+D_*(1-m_)).astype(np.uint8); P[826:934,484:1190]=np.clip(F_[4:112,4:710],0,255)
# ---- the red lettering + arrow, keyed off his picture ----
red=np.zeros((H,W,4),np.uint8); R=P[...,2].astype(int); A=np.clip((R-np.maximum(P[...,0],P[...,1]).astype(int)-25)*1.6,0,255); z=np.zeros((H,W)); z[20:320,1050:1660]=1; z[:200,:1100]=0; red[...,:3]=(24,24,255); red[...,3]=(A*z).astype(np.uint8)
# ---- figure without the cat: polygon around both suits and the grin ----
poly=np.array([[120,H],[190,850],[250,757],[330,700],[372,668],[330,600],[316,555],[330,490],[395,405],[455,330],[510,280],[560,253],[640,238],[700,222],[748,205],[790,232],[826,238],[868,232],[914,203],[960,222],[1010,238],[1105,253],[1150,285],[1200,335],[1255,405],[1318,490],[1332,560],[1315,610],[1290,672],[1350,715],[1412,762],[1470,850],[1530,H]],np.int32)
fig=np.zeros((H,W,4),np.uint8); fig[...,:3]=P; M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[poly],255,cv2.LINE_AA); fig[...,3]=cv2.GaussianBlur(M,(0,0),1.2)
