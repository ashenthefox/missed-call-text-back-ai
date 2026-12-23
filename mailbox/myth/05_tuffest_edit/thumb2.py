import cv2,numpy as np
from gfx import *
a=cv2.imread('fr/03652.jpg'); X,Y,W=852,408,512; H=288
# grass patch over the chat corner (same frame, right side, same rows)
y0,y1,x0,x1=664,Y+H+4,X-4,1024; src=a[y0:y1,1040:1040+(x1-x0)].copy(); m=np.zeros((y1-y0,x1-x0),np.float32); m[8:,:-14]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]; a[y0:y1,x0:x1]=(src*m+a[y0:y1,x0:x1]*(1-m)).astype(np.uint8)
c=a[Y:Y+H,X:X+W]; c=cv2.bilateralFilter(c,5,22,3); S=1280/W; c=cv2.resize(c,(1280,720),interpolation=cv2.INTER_CUBIC)
b=cv2.GaussianBlur(c,(0,0),2.4); c=cv2.addWeighted(c,1.75,b,-.75,0)
def cut(im,r):
    m=np.zeros(im.shape[:2],np.uint8); cv2.setRNGSeed(1); cv2.grabCut(im,m,r,np.zeros((1,65)),np.zeros((1,65)),7,cv2.GC_INIT_WITH_RECT); m=((m==1)|(m==3)).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(s[1:,4]); return (l==k).astype(np.uint8)*255
A=cut(c,(168,128,232,466)); G=cut(c,(520,146,165,300))
h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV).astype(np.float32); h[...,1]=np.clip(h[...,1]*1.28,0,255); bg=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR)
yy,xx=np.mgrid[0:720,0:1280]; v=np.clip(1.2-.55*((xx-520)/900.)**2-.35*((yy-330)/420.)**2,.45,1)[...,None]; bg=(bg*v*.95).astype(np.uint8)
def pop(o,m,col,w,gain):
    d=cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(2,(2*w+1,2*w+1))),(0,0),1.2); g=cv2.GaussianBlur(d,(0,0),16)
    o=o*(1-g[...,None]/255*.75)+np.array(col)*(g[...,None]/255*.75); o=o*(1-d[...,None]/255.)+np.array(col)*(d[...,None]/255.)
    f=cv2.GaussianBlur(m,(0,0),1)[...,None]/255.; k=np.clip(c*gain+10,0,255); return o*(1-f)+k*f
o=pop(bg.astype(np.float32),G,(70,70,255),5,1.15); o=pop(o,A,(255,255,255),7,1.3); o=np.clip(o,0,255).astype(np.uint8)
over(o,text('40-0',204,'#ffd91a',21,shadow=13),742,50)
over(o,text("DON'T ASK HIM",78,'#ffffff',15,shadow=8),690,528)
p=np.array([[900,528],[800,485],[708,385]],np.float32); t=np.linspace(0,1,40)[:,None]; q=(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]; q=q.astype(np.int32)
for col,w in(((10,10,10),30),((50,50,255),16)): 
    cv2.polylines(o,[q],False,col,w,cv2.LINE_AA)
    d=(q[-1]-q[-6]).astype(float); d/=np.hypot(*d); n=np.array([-d[1],d[0]]); e=q[-1]; L=46 if w==16 else 60; B=34 if w==16 else 48; tri=np.array([e+d*L*.75,e-d*8+n*B,e-d*8-n*B]).astype(np.int32); cv2.fillPoly(o,[tri],col,cv2.LINE_AA)
    if w==30: pass
cv2.imwrite('v6/thumb2.png',o); cv2.imwrite('v6/thumb2_s.jpg',np.hstack([cv2.resize(o,(960,540)),np.pad(cv2.resize(o,(168,94),interpolation=cv2.INTER_AREA),((20,426),(10,10),(0,0)))]))
