from snip import *
def stage(bg,dy,hs,style):
    c=bg.copy(); hd,(hx,hy)=head(hs,-6); px,py=831-hx,dy+214-hs*.5-hy+8
    F=np.zeros((H,W,4),np.uint8); F[dy:]=fig[:H-dy]
    if style=='sticker':
        for col,w,b in(((20,10,0),26,18),((255,255,255),9,0)):
            put(c,rim(F,col,w,b),0,0,.75 if b else 1); put(c,rim(hd,col,w,b),px,py,.75 if b else 1)
    put(c,F,0,0)
    if style!='sticker': put(c,rim(hd,(255,130,20),14,20),px,py,1.); put(c,rim(hd,(255,235,190),3),px,py)
    sh=np.zeros_like(F); sh[dy+205:dy+262,700:965,3]=150; sh[...,3]=cv2.GaussianBlur(sh[...,3],(0,0),12); put(c,sh,0,0)   # shadow under his chin
    put(c,hd,px,py); return c
# 1: black, like his picture
dy=88; bg=np.zeros((H,W,3),np.uint8); bg[dy:]=P[:H-dy]; keep=np.zeros((H,W),np.uint8); keep[:dy+240,560:1062]=255; bg[keep>0]=0; bg[:dy]=0
xx=np.mgrid[0:H,0:W][1]; e=np.exp(-np.minimum(xx,W-1-xx)/26.); bg[:dy+4]=np.clip(np.stack([95*e,28*e,6*e],2)[:dy+4],0,255)
r=np.random.default_rng(3)
for i in range(16): x,y=int(r.integers(30,1640)),int(r.integers(6,dy+120)); (560<x<1062 or y<dy) and cv2.circle(bg,(x,y),2,[(255,110,60),(190,60,255),(80,80,255)][i%3],-1,cv2.LINE_AA)
o=stage(bg,dy,292,'glow'); L=np.zeros((H,W,4),np.uint8); L[dy:]=red[:H-dy]; cv2.imwrite('s1.jpg',cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,95])
# 2: on the real fight
v=cv2.VideoCapture('/home/claude/out/I Became Minecrafts Tuffest Player FINAL 4.mp4'); v.set(0,57000); ok,b=v.read(); b=b[215:215+720,610:610+1280]; b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC); b=cv2.addWeighted(b,1.6,cv2.GaussianBlur(b,(0,0),2.5),-.6,0)
q=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(np.float32); q[...,1]=np.clip(q[...,1]*1.3,0,255); q[...,2]=np.clip(q[...,2]*1.12+6,0,255); b=cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR); cv2.imwrite('b2.jpg',b)
o=stage(b,dy,292,'sticker'); T=np.zeros((H,W,4),np.uint8); g=cv2.resize(red[20:320,1050:1660],None,fx=1.08,fy=1.08,interpolation=cv2.INTER_CUBIC); T[6:6+g.shape[0],W-g.shape[1]-6:W-6]=g; T[...,3]=np.clip((T[...,3].astype(int)-90)*3,0,255)
put(o,rim(T,(0,0,0),13),0,0); put(o,rim(T,(255,255,255),6),0,0); T[...,:3]=(24,24,255); put(o,T,0,0); cv2.imwrite('s2.jpg',cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,95])
R=lambda p,w:cv2.resize(cv2.imread(p),(w,w*9//16),interpolation=cv2.INTER_AREA); row=np.full((180,1920,3),24,np.uint8); x=8
for p in('s1.jpg','s2.jpg','../ref/iD-nkSkUwYk.jpg','../ref/Cjdg-uEmB0c.jpg','../ref/xrkhMKiYXqg.jpg','../ref/YOo_RtXmP7M.jpg','../ref/Q4R8Oynxyao.jpg'): row[18:162,x:x+256]=R(p,256)[:144]; x+=272
cv2.imwrite('cmp.jpg',np.vstack([np.hstack([R('s1.jpg',960),R('s2.jpg',960)]),row]))
