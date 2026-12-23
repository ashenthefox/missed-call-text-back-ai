import cv2,numpy as np,sys
sys.path.insert(0,'/home/claude/thumb/uns'); from u import raw
W,H=1280,720; S=24; T=lambda n:cv2.imread(f'/home/claude/thumb/myth/tx/{n}.png',-1)
def up(a,s=S): return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
def put(d,s,x,y,al=1.):
    h,w=s.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    p=s[y0-y:y1-y,x0-x:x1-x].astype(np.float32); a=p[...,3:]/255*al; d[y0:y1,x0:x1]=d[y0:y1,x0:x1]*(1-a)+p[...,:3]*a
gt=T('grass_block_top'); gt=(gt if gt.ndim==2 else gt[...,0]).astype(np.float32); gt=np.clip((gt-gt.mean())*1.25+gt.mean()+14,0,255)[...,None]/255*np.array([62,225,128]); t=np.tile(gt,(3,4,1)); big=cv2.resize(t.astype(np.float32),None,fx=34,fy=34,interpolation=cv2.INTER_NEAREST)
P=cv2.getPerspectiveTransform(np.float32([[300,0],[1876,0],[2176,1632],[0,1632]]),np.float32([[-60,-40],[1340,-40],[1700,800],[-420,800]])); c=cv2.GaussianBlur(cv2.warpPerspective(big,P,(W,H)),(0,0),4)
hb=T('hotbar'); sel=T('hotbar_selection'); sel=np.vstack([sel,sel[:1]]); cx=640-91*S; hy=int(H/2-22*S/2)+34
xb=T('experience_bar_progress'); put(c,up(xb),cx,hy-7*S)
hb=hb.copy(); hb[...,3]=np.where(hb[...,3]<200,hb[...,3]*.55,hb[...,3]).astype(np.uint8); put(c,up(hb),cx,hy); xi=640-8*S; c[hy+3*S:hy+19*S,xi:xi+16*S]*=.16
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); my=hy+11*S; r=np.hypot(xx-640,yy-my)
# red light leaking out of the slot onto everything
gl=np.exp(-(r/250)**2)[...,None]; c=np.clip(c+gl*np.array([14,10,95]),0,255)
put(c,up(sel),640-12*S,hy-S)
# the mace: normal shape, wrong colours, glitched
m=T('mace'); l=cv2.cvtColor(m[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); o=m[...,3]>0; q=(l-l[o].min())/(l[o].max()-l[o].min()); stops=np.array([0,.25,.5,.75,1.]); col=np.array([[24,6,40],[52,16,112],[60,24,176],[70,60,250],[205,215,255]],np.float32); n=np.dstack([np.interp(q,stops,col[:,k]) for k in range(3)]+[m[...,3].astype(np.float32)]).astype(np.uint8)
M=up(n,S+4); gx,gy=640-8*(S+4),int(my-8*(S+4)); u=S+4
pad=np.zeros((M.shape[0]+240,M.shape[1]+240,4),np.uint8); pad[120:-120,120:-120]=M; a=pad[...,3]; halo=np.zeros_like(pad); halo[...,:3]=(40,40,255); halo[...,3]=np.clip(cv2.GaussianBlur(a,(0,0),26).astype(np.float32)*1.5,0,255); put(c,halo,gx-120,gy-120,.95)
k=cv2.dilate(a,np.ones((15,15),np.uint8)); ol=np.zeros_like(pad); ol[...,:3]=(235,240,255); ol[...,3]=k; put(c,ol,gx-120,gy-120)
def ghost(dx,rows,colr,al):
    s=np.zeros_like(M)
    for r0,r1 in rows: s[r0*u:r1*u]=M[r0*u:r1*u]
    s[...,:3]=colr; put(c,s,gx+dx,gy,al)
G=((3,4),(6,8),(11,12))
ghost(-2*u,G,(255,235,40),.95); ghost(2*u,G,(40,40,255),.95)
R=M.copy()
for (r0,r1),d in zip(G,(1,-1,1)): R[r0*u:r1*u]=0; s=np.zeros_like(M); s[r0*u:r1*u]=M[r0*u:r1*u]; put(c,s,gx+d*u,gy)
put(c,R,gx,gy)
# stack count: 0
f=T('ascii')[24:32,0:8]; z=np.zeros((8,8,4),np.uint8); z[f[...,3]>0]=(255,255,255,255); zs=S+4
def dig(colr): d=z.copy(); d[...,:3]=colr; return up(d,zs)
zx,zy=640+int(4.1*S),hy+int(12.2*S)
kk=np.zeros((8*zs+60,8*zs+60),np.uint8); kk[30:-30,30:-30]=dig((0,0,0))[...,3]; sh=np.zeros((*kk.shape,4),np.uint8); sh[...,3]=cv2.dilate(cv2.morphologyEx(kk,cv2.MORPH_CLOSE,np.ones((29,29),np.uint8)),np.ones((21,21),np.uint8)); put(c,sh,zx-30,zy-30)
put(c,dig((42,42,42)),zx+zs//2,zy+zs//2); put(c,dig((255,255,255)),zx,zy)
v=np.clip(1.10-.22*(np.hypot((xx-640)/760,(yy-H/2)/520))**2.4,.55,1.1)[...,None]; c=np.clip(c*v,0,255).astype(np.uint8); cv2.imwrite('/home/claude/thumb/myth/'+sys.argv[1],c,[1,95])
