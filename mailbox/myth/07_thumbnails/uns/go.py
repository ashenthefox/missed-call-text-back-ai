from u import *
cv2.imwrite('man.png',MAN)
# U1: he is standing in your face, in game
b=raw(143.6); b=b[74:74+780,300:300+1387]; b=cv2.resize(b,(1280,720),interpolation=cv2.INTER_CUBIC); k_=np.zeros((720,1280),np.uint8); k_[238:285,312:356]=255; k_[195:250,868:912]=255; k_[0:12,1190:1280]=255; b=cv2.inpaint(b,k_,5,cv2.INPAINT_TELEA); c=b.copy()
f=1.34; h=scl(MAN[268:706,425:1230],f); x=int(640-h.shape[1]/2); y=720-h.shape[0]+34; put(c,h,x,y)
t=nametag('TuffYaraYara',8); put(c,t,640-t.shape[1]//2,30); c=bar(c,'why is he looking at me','\U0001F62D\u270C\U0001F940',578,104,72); cv2.imwrite('U1.jpg',c,[1,95])
# U2: the "SORRY... YOU'RE NOT A SIGMA" template
yy,xx=np.mgrid[0:720,0:1280]; r=np.random.default_rng(2); nz=sum(cv2.resize(r.random((9*2**k,16*2**k)).astype(np.float32),(1280,720),interpolation=cv2.INTER_CUBIC)/2**k for k in range(5))/2; g=np.clip(1.15-((xx-900)/900.)**2-((yy-420)/620.)**2,0,1)*np.clip(nz,.2,1.3); c=np.clip(np.stack([g*22,g*10,g*165],2)+4,0,255).astype(np.uint8)
su=S0[196:286,520:1150]; mk=fig[196:286,520:1150,3]; s4=np.dstack([su,mk]); s4=scl(s4,2.25); 
hb=cv2.resize(np.dstack([S0,fig[...,3]])[200:276,470:1200],None,fx=2.1,fy=2.1,interpolation=cv2.INTER_CUBIC); put(c,hb,350-int((832-470)*2.1),720-hb.shape[0]+2)
hd,(hx,hy)=head(500,-4); C=hd.shape[0]
mo=np.zeros((H,W),np.uint8); cv2.fillPoly(mo,[np.array([[618,432],[665,452],[740,470],[850,474],[930,466],[1000,446],[1050,425],[1062,470],[1030,550],[975,604],[905,640],[850,648],[780,640],[715,608],[655,548],[620,490]],np.int32)],255); mo=cv2.GaussianBlur(mo,(0,0),5); mth=np.dstack([S0,mo])[415:660,600:1080]; mth=scl(mth,455/480.); R=cv2.getRotationMatrix2D((mth.shape[1]/2,mth.shape[0]/2),-4,1); mth=cv2.warpAffine(mth,R,(mth.shape[1],mth.shape[0]+30)); 
px,py=350-hx,332-hy; put(c,rim(hd,(30,20,200),16,26),px,py,.9); put(c,hd,px,py); pass
e=cv2.GaussianBlur((hd[...,1].astype(int)-np.maximum(hd[...,0],hd[...,2]).astype(int)>90).astype(np.float32),(0,0),14); G_=np.zeros_like(hd); G_[...,1]=255; G_[...,0]=40; G_[...,2]=40; G_[...,3]=np.clip(e*150,0,255); put(c,G_,px,py); put(c,mth,350-mth.shape[1]//2-2,332+22)
c,_=ink(c,'SORRY...',728,44,152,(255,255,255)); c,_=ink(c,"YOU'RE",728,212,152,(255,221,30)); c,bb=ink(c,'NOT',728,380,152,(255,32,32),ul=True); c,_=ink(c,'TUFF',bb[2]+34,380,152,(255,255,255)); cv2.imwrite('U2.jpg',c,[1,95])
# U3: just standing there
b=raw(136.8); cv2.imwrite('f.png',b[180:560,760:1240]); b=b[196:196+342,664:664+608]; k=1280/608.; c=cv2.resize(b,(1280,720),interpolation=cv2.INTER_CUBIC); c=cv2.addWeighted(c,1.4,cv2.GaussianBlur(c,(0,0),3),-.4,0)
hx_,hy_=(978-664)*k,(343-196)*k; h=scl(MAN[268:706,425:1230],.40); put(c,h,hx_-h.shape[1]/2,hy_-h.shape[0]*.62); cv2.imwrite('U3.jpg',c,[1,95])
R_=lambda p,w:cv2.resize(cv2.imread(p),(w,w*9//16),interpolation=cv2.INTER_AREA); row=np.full((160,1920,3),24,np.uint8); x=6
for p in('U1.jpg','U2.jpg','U3.jpg','../snip/s2.jpg','../ref/iD-nkSkUwYk.jpg','../ref/xrkhMKiYXqg.jpg','../ref/Cjdg-uEmB0c.jpg'): row[8:152,x:x+256]=R_(p,256); x+=273
cv2.imwrite('cmp.jpg',np.vstack([np.hstack([R_('U1.jpg',960),R_('U2.jpg',960)]),np.hstack([R_('U3.jpg',960),R_('../snip/s2.jpg',960)]),row]))
