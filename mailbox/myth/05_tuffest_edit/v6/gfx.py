import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F={}
def font(n,s):
    if (n,s) not in F: F[n,s]=ImageFont.truetype(f'fonts/{n}',s)
    return F[n,s]
def rgba(im): a=np.array(im); return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)
def text(t,size=96,fill='#ffffff',stroke=12,fn='LilitaOne-Regular.ttf',sc='#0a0a0a',shadow=8,track=0):
    f=font(fn,size); x0,y0,x1,y1=f.getbbox(t,stroke_width=stroke); w,h=x1-x0+2*shadow+8,y1-y0+2*shadow+8
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    if shadow: d.text((4-x0+shadow*.4,4-y0+shadow),t,font=f,fill=(0,0,0,150),stroke_width=stroke,stroke_fill=(0,0,0,150))
    d.text((4-x0,4-y0),t,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc); return rgba(im)
def words(ws,act,size=92,hi='#ffd91a'):
    """caption line: list of words, index of the active one"""
    f=font('LilitaOne-Regular.ttf',size); st=11; sp=int(size*.24); W=[f.getlength(w) for w in ws]; tot=int(sum(W)+sp*(len(ws)-1))+2*st+24; asc,desc=f.getmetrics(); h=asc+desc+2*st+22
    im=Image.new('RGBA',(tot,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for pas in range(3):
        x=st+8
        for i,w in enumerate(ws):
            if pas==0: d.text((x+3,st+14),w,font=f,fill=(0,0,0,140),stroke_width=st,stroke_fill=(0,0,0,140))
            if pas==1: d.text((x,st+6),w,font=f,fill='#0b0b0d',stroke_width=st,stroke_fill='#0b0b0d')
            if pas==2: d.text((x,st+6),w,font=f,fill=hi if i==act else '#ffffff')
            x+=W[i]+sp
    return rgba(im)
# real minecraft font
_a=np.array(Image.open('mc/assets/minecraft/textures/font/ascii.png').convert('RGBA'))[...,3]
def mctext(t,col=(255,255,255),px=5,bg=None,shadow=True):
    g=[]
    for c in t:
        o=ord(c); q=_a[(o//16)*8:(o//16)*8+8,(o%16)*8:(o%16)*8+8]>0
        w=4 if c==' ' else (np.where(q.any(0))[0].max()+2 if q.any() else 4); g.append((q,w))
    W=sum(w for _,w in g)+1; m=np.zeros((9,W),bool); x=0
    for q,w in g: m[:8,x:x+w-1]|=q[:,:w-1] if w<=8 else q[:, :8]; x+=w
    pad=2; o=np.zeros((9+2*pad,W+2*pad,4),np.uint8)
    if bg is not None: o[...,3]=bg
    if shadow:
        s=np.zeros((10,W+1),bool); s[1:,1:]=m; s=s[:9,:W]; k=o[pad:pad+9,pad:pad+W]; k[s]=(*[int(c*.25) for c in col[::-1]],255)
    k=o[pad:pad+9,pad:pad+W]; k[m]=(*col[::-1],255)
    return cv2.resize(o,None,fx=px,fy=px,interpolation=cv2.INTER_NEAREST)
def chatbox(lines,px=5,cols=None):
    s=[mctext(l,(cols[i] if cols else (255,255,255)),px,bg=0) for i,l in enumerate(lines)]; W=max(a.shape[1] for a in s)+px*6; H=sum(a.shape[0]-px*2 for a in s)+px*6
    o=np.zeros((H,W,4),np.uint8); o[...,3]=165; o[:,:px]=(255,255,255,255); y=px*2
    for a in s: h,w=a.shape[:2]; r=o[y:y+h,px*3:px*3+w]; m=a[...,3]>0; r[m]=a[m]; y+=h-px*2
    return o
def panel(w,h,r=22,col=(12,12,16,205),bd=(255,255,255,40)):
    im=Image.new('RGBA',(w*2,h*2),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((2,2,w*2-3,h*2-3),r*2,fill=col,outline=bd,width=4); return rgba(im.resize((w,h),Image.LANCZOS))
def over(base,s,x,y):
    """alpha-blend sprite s onto base (BGR or BGRA) with its top-left at x,y"""
    x,y=int(round(x)),int(round(y)); H,W=base.shape[:2]; h,w=s.shape[:2]; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    q=s[y0-y:y1-y,x0-x:x1-x]; a=q[...,3:].astype(np.uint16); r=base[y0:y1,x0:x1]
    if base.shape[2]==4:
        al=a/255.; ba=r[...,3:]/255.; oa=al+ba*(1-al); r[...,:3]=np.where(oa>0,(q[...,:3]*al+r[...,:3]*ba*(1-al))/np.maximum(oa,1e-6),0); r[...,3:]=oa*255; return
    r[:]=((q[...,:3].astype(np.uint16)*a+r.astype(np.uint16)*(255-a)+127)//255).astype(np.uint8)
def center(base,s,cx,cy,sc=1.0,rot=0,alpha=1.0):
    if sc<=.02 or alpha<=.01: return
    if rot or abs(sc-1)>.004:
        h,w=s.shape[:2]; c,n=abs(np.cos(np.radians(rot))),abs(np.sin(np.radians(rot))); W,H=int((w*c+h*n)*sc)+4,int((h*c+w*n)*sc)+4
        M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); M[0,2]+=W/2-w/2; M[1,2]+=H/2-h/2; s=cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    if alpha<1: s=s.copy(); s[...,3]=(s[...,3]*alpha).astype(np.uint8)
    over(base,s,cx-s.shape[1]/2,cy-s.shape[0]/2)
