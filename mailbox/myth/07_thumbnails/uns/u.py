import cv2,numpy as np,sys,os
sys.path.insert(0,'/home/claude/thumb/snip'); from snip import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir('/home/claude/tuff'); sys.path.insert(0,'/home/claude/tuff'); from gfx import mctext
os.chdir('/home/claude/thumb/uns')
S0=cv2.imread('/mnt/user-data/uploads/c2986312-image.png')[:,:,:3]
# his head, cut out of the black suit
q=cv2.cvtColor(S0,cv2.COLOR_BGR2HSV); m=np.full((H,W),cv2.GC_BGD,np.uint8)
hp=np.array([[560,330],[640,295],[740,278],[840,272],[940,282],[1020,320],[1062,372],[1110,390],[1146,440],[1190,490],[1222,560],[1222,610],[1180,665],[1090,702],[960,716],[840,718],[700,716],[600,706],[500,676],[440,630],[430,560],[455,500],[478,470],[486,425],[520,385],[552,378]],np.int32)
cv2.fillPoly(m,[hp],cv2.GC_PR_FGD); inner=(((hp-hp.mean(0))*.86)+hp.mean(0)).astype(np.int32); cv2.fillPoly(m,[inner],cv2.GC_FGD); m[704:]=cv2.GC_BGD
band=cv2.dilate((m>0).astype(np.uint8),np.ones((21,21),np.uint8))>0; m[(m==0)&band]=cv2.GC_PR_BGD; m[704:]=0
cv2.grabCut(S0,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); M=((m==1)|(m==3)).astype(np.uint8)*255; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); n_,l_,st,_=cv2.connectedComponentsWithStats(M); M=((l_==1+np.argmax(st[1:,4]))*255).astype(np.uint8)
MAN=np.dstack([S0,cv2.GaussianBlur(cv2.erode(M,np.ones((3,3),np.uint8)),(0,0),1.1)])
v=cv2.VideoCapture('/home/claude/tuff/raw.mp4')
def raw(t): v.set(0,t*1000); return v.read()[1]
def scl(o,f): return cv2.resize(o,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC if f>1 else cv2.INTER_AREA)
def nametag(t,px):
    a=mctext(t,(255,255,255),px,shadow=False); a=np.array(a) if not isinstance(a,np.ndarray) else a; p=px*2; o=np.zeros((a.shape[0]+2*p,a.shape[1]+2*p,4),np.uint8); o[...,3]=96; h_,w_=a.shape[:2]; A=a[...,3:]/255.; r=o[p:p+h_,p:p+w_]; r[...,:3]=(a[...,:3]*A).astype(np.uint8); r[...,3]=np.maximum(r[...,3],a[...,3]); return o
SANS='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
def bar(c,t,emo,y,hh=74,fs=46):
    im=Image.fromarray(c[...,::-1]).convert('RGBA'); L=Image.new('RGBA',im.size); d=ImageDraw.Draw(L); d.rectangle([0,y,im.size[0],y+hh],fill=(0,0,0,150)); f=ImageFont.truetype(SANS,fs); w=d.textlength(t+' ',font=f); E=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109); es=int(fs*1.12); x=(im.size[0]-w-es*len(emo))/2; d.text((x,y+hh/2),t,font=f,fill='white',anchor='lm'); x+=w
    for e in emo: g=Image.new('RGBA',(136,128)); ImageDraw.Draw(g).text((0,0),e,font=E,embedded_color=True); L.alpha_composite(g.resize((es,int(es*128/136)),Image.LANCZOS),(int(x),int(y+hh/2-es*.47))); x+=es
    return np.array(Image.alpha_composite(im,L).convert('RGB'))[...,::-1].copy()
def ink(c,t,x,y,fs,col,fn='/home/claude/tuff/fonts/Anton-Regular.ttf',st=9,ul=False):
    im=Image.fromarray(c[...,::-1]); d=ImageDraw.Draw(im); f=ImageFont.truetype(fn,fs); d.text((x,y),t,font=f,fill=col,stroke_width=st,stroke_fill=(0,0,0)); b=d.textbbox((x,y),t,font=f)
    if ul: d.rectangle([b[0]-4,b[3]+8,b[2]+4,b[3]+22],fill=col,outline=(0,0,0),width=3)
    return np.array(im)[...,::-1].copy(),b
