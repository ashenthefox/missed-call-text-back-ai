import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,var=sys.argv[1],sys.argv[2],sys.argv[3]
a=cv2.imread(src); a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=1920 else a
a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),2),-.35,0)
f=a.astype(np.float32)/255; f=np.clip((f-.03)*1.13,0,1); f=f+(f*f*(3-2*f)-f)*.45
l=f.mean(2,keepdims=True); f=np.clip(l+(f-l)*1.32,0,1)
# bloom from the lit eyes and the grillz
mx=f.max(2,keepdims=True); sat=(mx-f.min(2,keepdims=True))/(mx+1e-3); b=f*np.clip((mx-.75)/.25,0,1)*np.clip((sat-.55)/.3,0,1); s=sum(cv2.resize(cv2.GaussianBlur(cv2.resize(b,(480,270),interpolation=cv2.INTER_AREA),(0,0),q),(1920,1080)) for q in(3,9,24)); f=1-(1-f)*(1-np.clip(s*.55,0,1))
yy,xx=np.mgrid[0:1080,0:1920]; v=np.clip(1.12-.62*(((xx-820)/1200.)**2+((yy-520)/820.)**2),.3,1.08)[...,None]; f=np.clip(f*v,0,1)
# darker top right corner so the lettering is the only thing there
m=np.exp(-(((xx-1560)/520.)**4+((yy-170)/230.)**4))[...,None]; f*=1-.62*m*(var!='C')
im=Image.fromarray((f[...,::-1]*255).astype(np.uint8)).convert('RGBA')
def brush(t,size,ang,fill,xy,font='f/ProtestRevolution-Regular.ttf',stroke=14):
    ft=ImageFont.truetype(font,size); bb=ft.getbbox(t,stroke_width=stroke+30); L=Image.new('RGBA',(bb[2]-bb[0]+80,bb[3]-bb[1]+80)); d=ImageDraw.Draw(L); p=(40-bb[0],40-bb[1])
    g=Image.new('RGBA',L.size); ImageDraw.Draw(g).text(p,t,font=ft,fill=fill+(255,),stroke_width=8,stroke_fill=fill+(255,)); g=g.filter(ImageFilter.GaussianBlur(26))
    d.text(p,t,font=ft,fill=(0,0,0,255),stroke_width=stroke,stroke_fill=(0,0,0,255)); K=L.copy(); d=ImageDraw.Draw(K); d.text(p,t,font=ft,fill=fill+(255,),stroke_width=3,stroke_fill=fill+(255,))
    for q in(g,K): q=q.rotate(ang,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,(int(xy[0]),int(xy[1])))
def arrow(P,fill,w=30):
    P=np.array(P,float); t=np.linspace(0,1,60)[:,None]; q=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]; L=np.zeros((1080,1920),np.uint8); K=L.copy(); rng=np.random.default_rng(2)
    for i in range(59):
        for M,e in((K,26),(L,0)): cv2.line(M,tuple(int(z) for z in q[i]),tuple(int(z) for z in q[i+1]),255,int(w*(.55+.45*i/59)+e),cv2.LINE_AA)
    d=q[-1]-q[-8]; d/=np.hypot(*d); n=np.array([-d[1],d[0]]); e=q[-1]
    for M,g in((K,1.32),(L,1)): cv2.fillPoly(M,[np.array([e+d*62*g,e-d*30*g+n*62*g,e-d*8,e-d*30*g-n*62*g]).astype(np.int32)],255,cv2.LINE_AA)
    glow=cv2.GaussianBlur(L,(0,0),22)
    for M,c,o in((glow,fill,.8),(K,(0,0,0),1),(L,fill,1)): im.paste(Image.new('RGBA',im.size,c+(255,)),(0,0),Image.fromarray((M*o).astype(np.uint8)))
def star(x,y,r):
    L=np.zeros((1080,1920),np.float32); X,Y=xx-x,yy-y; L=np.exp(-np.abs(X)/(r*.33)-(Y/(r*.035))**2)+np.exp(-np.abs(Y)/(r*.33)-(X/(r*.035))**2)+.9*np.exp(-(X*X+Y*Y)/(r*.12)**2); L=np.clip(L,0,1)
    c=np.array(im.convert('RGB')).astype(np.float32); c=255-(255-c)*(1-L[...,None]*np.array([.92,.98,1])); im.paste(Image.fromarray(c.astype(np.uint8)).convert('RGBA'))
R=(255,34,34)
def icy(t,size,xy):
    ft=ImageFont.truetype('/home/claude/tuff/fonts/'+FN,size); bb=ft.getbbox(t,stroke_width=30); L=Image.new('L',(bb[2]-bb[0]+160,bb[3]-bb[1]+200)); d=ImageDraw.Draw(L); p=(80-bb[0],80-bb[1]); d.text(p,t,font=ft,fill=255)
    r=np.random.default_rng(3); A=np.array(L); ys=np.where(A.max(1)>0)[0][-1]
    for x in np.arange(90,L.size[0]-90,26):   # icicles hang only where there is a letter above
        x=int(x+r.integers(-9,9)); 
        if A[ys-14,x]>128: h=int(r.integers(16,62)); w=int(r.integers(6,11)); d.polygon([(x-w,ys-16),(x+w,ys-16),(x,ys+h)],fill=255)
    M=np.array(L); k=cv2.getStructuringElement(2,(35,35)); O=cv2.dilate(M,k); g=cv2.GaussianBlur(O,(0,0),26)
    X,Y=xy; H_,W_=M.shape; lay=lambda c,m:im.paste(Image.new('RGBA',(W_,H_),c+(255,)),(X,Y),Image.fromarray(m))
    lay((0,150,255),(g*.95).astype(np.uint8)); lay((3,16,46),O); lay((20,190,255),cv2.dilate(M,cv2.getStructuringElement(2,(11,11))))
    y=np.linspace(0,1,H_)[:,None]; q=np.clip((y-.25)/.5,0,1); col=np.stack([np.repeat(255-150*q,W_,1),np.repeat(255-20*q,W_,1),np.full((H_,W_),255.)],2); n=cv2.resize(r.normal(0,1,(H_//22+1,W_//22+1)).astype(np.float32),(W_,H_),interpolation=cv2.INTER_NEAREST)[...,None]*9
    im.paste(Image.fromarray(np.clip(col+n,0,255).astype(np.uint8)).convert('RGBA'),(X,Y),Image.fromarray(M))
import glob
FN='Montserrat-Black.ttf' if glob.glob('/home/claude/tuff/fonts/Montserrat-Black.ttf') else sorted(__import__('os').listdir('/home/claude/tuff/fonts'))[0]
def tuff(): brush('TOO',196,6,R,(1075,-44)); brush('TUFF?',222,6,R,(1165,76)); arrow(((1235,330),(1130,330),(1010,212)),R)
if var=='A': tuff(); icy('CAPICHE?',196,(985,655))
if var=='B': icy('CAPICHE?',196,(960,30))
if var=='C': tuff()
import os
for x,y,r in eval(os.environ.get('ST','()')): star(x,y,r)
im=im.convert('RGB'); im.save(out,quality=93,subsampling=0)
