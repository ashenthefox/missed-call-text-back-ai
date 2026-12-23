import sys,bisect,math,subprocess,json,numpy as np,cv2
from functools import lru_cache
from gfx import *; from edl import SEG,T,B,CH,KILL
cv2.setNumThreads(1); FPS=60
P=[float(x) for x in open('pts.txt')]
@lru_cache(24)
def fr(i): return cv2.imread(f'fr/{i+1:05d}.jpg')
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
SH=(480,253); FW,FHH=1920,1012; dis2=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
lx,ly=np.meshgrid(np.arange(480,dtype=np.float32),np.arange(253,dtype=np.float32))
gx,gy=np.meshgrid(np.arange(FW,dtype=np.float32),np.arange(FHH,dtype=np.float32))
HUD=np.zeros((1012,1920),np.uint8); HUD[868:,300:1270]=255; HUD[0:92,1520:]=255; HUD[488:526,940:980]=255; HUD[500:1012,0:1000]=255
@lru_cache(4)
def flow(i):
    a,b=(cv2.cvtColor(cv2.resize(fr(k),SH,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for k in(i,i+1))
    f=dis.calc(a,b,None); bk=dis2.calc(b,a,None); q=cv2.remap(bk,lx+f[...,0],ly+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); er=np.hypot(f[...,0]+q[...,0],f[...,1]+q[...,1]); mag=np.hypot(f[...,0],f[...,1])
    badf=cv2.dilate((er>1.1+.12*mag).astype(np.uint8)*255,np.ones((5,5),np.uint8)); badf=cv2.resize(cv2.GaussianBlur(badf,(0,0),1.3),(FW,FHH),interpolation=cv2.INTER_LINEAR); f=cv2.GaussianBlur(f,(0,0),1.2)
    cut=float(cv2.absdiff(a,b).mean()); f=cv2.resize(f,(FW,FHH),interpolation=cv2.INTER_LINEAR)*4.0
    d=cv2.absdiff(fr(i),fr(i+1)).max(2); st=(d<9).astype(np.uint8)*255; st&=HUD; return f,cut,st,badf
def src(t):
    t=min(max(t,P[0]),P[-1]-.001); i=max(bisect.bisect_right(P,t)-1,0); gap=P[i+1]-P[i]; al=(t-P[i])/gap if gap>0 else 0
    if al<.06: return fr(i)
    if al>.94: return fr(i+1)
    f,cut,st,bf=flow(i)
    if cut>38 or gap>.2: return fr(i if al<.5 else i+1)
    a=cv2.remap(fr(i),gx-al*f[...,0],gy-al*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    b=cv2.remap(fr(i+1),gx+(1-al)*f[...,0],gy+(1-al)*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o=cv2.addWeighted(a,1-al,b,al,0)
    bad=cv2.GaussianBlur(cv2.dilate((cv2.absdiff(a,b).max(2)>24).astype(np.uint8)*255,np.ones((7,7),np.uint8)),(0,0),1.6); n=a if al<.5 else b
    bad=cv2.max(bad,bf); m=cv2.merge([bad]*3); o=cv2.add(cv2.multiply(o,255-m,scale=1/255),cv2.multiply(n,m,scale=1/255))
    cv2.copyTo(fr(i),st,o); return o
ez=lambda u:u*u*(3-2*u)
def key(K,t):
    if t<=K[0][0]: return K[0][1:]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: u=(t-a[0])/max(b[0]-a[0],1e-6); u=ez(u); return tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
    return K[-1][1:]
def srct(m,t):
    if t<=m[0][0]: return m[0][1]
    for a,b in zip(m,m[1:]):
        if t<=b[0]: return a[1]+(b[1]-a[1])*(t-a[0])/max(b[0]-a[0],1e-6)
    return m[-1][1]
# kills: raw time each death line appeared (read off the feed)
NAMES='Stonefall Blizzard IronFarmCEO Nekmire Malhollow Iris_ flxwy NetherRackk WTapGod Skrall Real_Nova GrimaceShake stxne Kaozen ChunkError_ phxne anillenia justFrost Ravenheart Vylore Talon Dawnbreak Emberxo Nyxareth Vortexal2 Infinity_ Sharpness5 ClutchOrDie Impath iiWraith asd3 NewIPwhoDis AmVoid xX_Blade VPNwarrior TTV_Frost Ashen Garfield Nolvyk'.split()
assert len(KILL)==len(NAMES)==39
def crop(i,cx,cy,r): f=fr(i); return f[int(cy-r):int(cy+r),int(cx-r):int(cx+r)]
def icon(im,s):
    im=cv2.resize(im,(s,s),interpolation=cv2.INTER_CUBIC); a=np.array(Image.new('L',(s*2,s*2),0)); a=Image.fromarray(a); ImageDraw.Draw(a).rounded_rectangle((0,0,s*2-1,s*2-1),s//3,fill=255); return np.dstack([im,np.array(a.resize((s,s)))])
fi=lambda t:bisect.bisect_right(P,t)-1
ITROLL=icon(crop(fi(38.75),1304,628,72),66); IFOX=icon(crop(fi(4.95),960,520,44),66)
@lru_cache(64)
def score(k):
    p=panel(560,176); over(p,ITROLL,18,16); over(p,IFOX,18,94); over(p,text('TUFFYARAYARA',38,stroke=5,shadow=0),98,28); over(p,text('ME',38,stroke=5,shadow=0),98,106)
    n=text(str(k),62,'#ff4040',6,shadow=0); over(p,n,532-n.shape[1],14); n=text('0',62,'#bfc4cc',6,shadow=0); over(p,n,532-n.shape[1],92); return p
TOT=cv2.resize(cv2.imread('mc/assets/minecraft/textures/item/totem_of_undying.png',cv2.IMREAD_UNCHANGED),(96,96),interpolation=cv2.INTER_NEAREST)
@lru_cache(300)
def sp(kind,*a):
    if kind=='t': return text(*a)
    if kind=='mc': return mctext(*a)
    if kind=='chat': return chatbox(list(a[0]),a[1],a[2] if len(a)>2 else None)
    if kind=='w': return words(list(a[0]),a[1])
    if kind=='stamp':
        t=text(a[0],118,a[1],0,'Anton-Regular.ttf',shadow=0); h,w=t.shape[:2]; o=Image.new('RGBA',(w+70,h+50),(0,0,0,0)); d=ImageDraw.Draw(o); c=a[1]; d.rectangle((0,0,w+69,h+49),fill=(255,255,255,225),outline=c,width=12); o=rgba(o); over(o,t,35,25); return o
    if kind=='arrow':
        t=text(a[0],74,'#ffd91a',10); h,w=t.shape[:2]; o=np.zeros((h+120,max(w,120),4),np.uint8); over(o,t,(o.shape[1]-w)/2,0); im=Image.new('RGBA',(120,120),(0,0,0,0)); d=ImageDraw.Draw(im); pts=[(48,4),(72,4),(72,60),(100,60),(60,112),(20,60),(48,60)]; d.polygon(pts,fill='#ffd91a',outline='#0a0a0a',width=9); over(o,rgba(im),(o.shape[1]-120)/2,h-6); return o
from words import CW
AL=json.load(open('words.json')); MF={}
def wsp(t,col,size,glow=False):
    """one caption word: heavy letters, thick outline, hard shadow; the spoken word also glows"""
    k=(t,col,size,glow)
    if k not in MF:
        f=ImageFont.truetype('fonts/Montserrat.ttf',size); f.set_variation_by_axes([900]); st=max(8,size//8); pad=st+26; w=int(f.getlength(t))+2*pad; a,b=f.getmetrics(); h=a+b+2*pad-20; o=(pad,pad-14)
        im=Image.new('RGBA',(w,h),(0,0,0,0))
        if glow: d=ImageDraw.Draw(im); d.text(o,t,font=f,fill=col,stroke_width=st+7,stroke_fill=col); im=im.filter(ImageFilter.GaussianBlur(11)); q=np.array(im); q[...,3]=(q[...,3]*.62).astype(np.uint8); im=Image.fromarray(q)
        d=ImageDraw.Draw(im); d.text((o[0]+2,o[1]+size//14),t,font=f,fill='#000000',stroke_width=st,stroke_fill='#000000'); d.text(o,t,font=f,fill='#0b0b0f',stroke_width=st,stroke_fill='#0b0b0f'); d.text(o,t,font=f,fill=col); MF[k]=(rgba(im),int(f.getlength(t)))
    return MF[k]
TOTI=cv2.resize(cv2.imread('mc/assets/minecraft/textures/item/totem_of_undying.png',cv2.IMREAD_UNCHANGED),(112,112),interpolation=cv2.INTER_NEAREST)
CHK=[]
for s in SEG:
    for ln,off in s['vo']:
        al=AL[ln]; n=0; t0=s['t0']+off; g=[]
        for c in CW[ln]:
            ws=[]
            for t,m,col in c: ws.append(dict(t=t.upper(),a=t0+max(0,al[n][1]),b=t0+al[n+m-1][2],c=col)); n+=m
            g.append(ws)
        assert n==len(al),ln
        for i,ws in enumerate(g):
            end=ws[-1]['b']+.42
            if i+1<len(g): end=min(end,g[i+1][0]['a']-.05)
            big=ln=='w2'; S0=190 if big else 98; sp0=int(S0*.40); X=0; lines=[[]]
            for w in ws: w['z']=int(S0*(1.24 if w['c'] and not big else 1)); w['w']=int(wsp(w['t'],'#ffffff',w['z'])[1]*(1.12 if w['c'] else 1.05))+(118 if w['t']=='TOTEMS' else 0)
            tot=sum(w['w'] for w in ws)+sp0*(len(ws)-1)
            if tot>1700: # balance over two lines
                best=min(range(1,len(ws)),key=lambda q:abs(sum(w['w'] for w in ws[:q])-sum(w['w'] for w in ws[q:]))); lines=[ws[:best],ws[best:]]
            else: lines=[ws]
            y=(560 if ln=='g3' and i==0 else 905)-(len(lines)-1)*118
            for L in lines:
                x=960-(sum(w['w'] for w in L)+sp0*(len(L)-1))/2
                for w in L: w['x']=x+w['w']/2; w['y']=y; x+=w['w']+sp0
                y+=118
            CHK.append((ws[0]['a']-.04,end,ws,ln))
CHK.sort(key=lambda c:c[0])
def caption(img,t,_):
    for a,b,ws,ln in CHK:
        if not a<=t<b: continue
        out=min(1,(b-t)/.07)
        for i,w in enumerate(ws):
            u=t-(w['a']-.04)
            if u<0: break
            on=t<(ws[i+1]['a']-.04 if i+1<len(ws) else w['b']+.10); v=min(u/.15,1); pop=1+(2.70158*(v-1)**3+1.70158*(v-1)**2); sc=.45+.55*pop
            hot=w['c'] or '#ffe534'; em=bool(w['c']); col=hot if on or em else '#ffffff'
            sc*=1+(.07 if on else 0)*min(u/.08,1); x,y=w['x'],w['y']+(1-v)*30; rot=(1-v)*(9 if i%2 else -9)
            if em and u<.32: q=(1-u/.32)*(9 if ln!='e3' else 13); x+=q*math.sin(u*95); y+=q*math.cos(u*118)
            s=wsp(w['t'],col,w['z'],on)[0]
            if w['t']=='TOTEMS': center(img,s,x-59,y,sc*out,rot); center(img,TOTI,x+w['w']/2-46,y-4,sc*out*(1+.05*math.sin(t*16)),rot+8*math.sin(t*9)); continue
            center(img,s,x,y,sc*out,rot,out)
EMO=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def emoji(ch,sz):
    im=Image.new('RGBA',(150,150),(0,0,0,0)); ImageDraw.Draw(im).text((8,8),ch,font=EMO,embedded_color=True); bb=im.getbbox(); im=im.crop(bb); return rgba(im.resize((int(im.width*sz/im.height),sz),Image.LANCZOS))
ENDW=[[(.55,'subscribe'),(1.05,';3')],[(2.75,'or'),(2.98,'yara'),(3.22,'yara'),(3.5,'gon'),(3.72,'touch'),(3.95,'u'),(4.2,'\u270c\ufe0f'),(4.42,'\U0001F940')]]
EMI={c:emoji(c,104) for c in('\u270c\ufe0f','\U0001F940')}; SCARE=np.load('scare.npy')
def subcard(img,u):
    g=ENDW[0] if u<2.6 else ENDW[1]; z=112 if u<2.6 else 92; it=[]
    for a,t in g:
        if t in EMI: it.append((a,EMI[t],EMI[t].shape[1]))
        else: q,w=wsp(t,'#ffffff',z); it.append((a,q,w))
    x=960-(sum(i[2] for i in it)+30*(len(it)-1))/2
    for a,q,w in it:
        if u>=a and u<4.86: v=min((u-a)/.14,1); p=1+(2.70158*(v-1)**3+1.70158*(v-1)**2); center(img,q,x+w/2,(540 if u<2.6 else 905)+(1-v)*24,.5+.5*p)
        x+=w+30
yy,xx=np.mgrid[0:1080,0:1920].astype(np.float32); vg=1-.30*np.clip((((xx-960)/1150)**2+((yy-540)/680)**2)-.35,0,1); VG=cv2.merge([(vg*255).astype(np.uint8)]*3)
c=np.arange(256)/255.; LUT=(np.clip(c+(.055*np.sin((c-.5)*2*math.pi)),0,1)*255).astype(np.uint8)
s=1.17; lr,lg,lb=.299,.587,.114; SAT=np.array([[lb+(1-lb)*s-0*0,lg*(1-s),lr*(1-s)],[lb*(1-s),lg+(1-lg)*s,lr*(1-s)],[lb*(1-s),lg*(1-s),lr+(1-lr)*s]],np.float32); SAT[0,0]=lb*(1-s)+s; SAT[1,1]=lg*(1-s)+s; SAT[2,2]=lr*(1-s)+s
def back(u,k=1.9): u=min(max(u,0),1)-1; return u*u*((k+1)*u+k)+1
def frame(n):
    t=n/FPS; k=min(bisect.bisect_right([s['t0'] for s in SEG],t+1e-6)-1,len(SEG)-1); s=SEG[k]; u=t-s['t0']; d=s['dur']; fx=s['fx']
    if 'tail' in fx: return np.zeros((1080,1920,3),np.uint8)
    if 'scare' in fx: return SCARE[min(int(round(u*60)),len(SCARE)-1)].copy()
    if 'sub' in fx:
        img=np.zeros((1080,1920,3),np.uint8)
        if 2.6<u<4.86: # him, barely visible, while the second line is up
            cx,cy,z=key(s['cam'],u); M=cv2.getRotationMatrix2D((cx,cy),0,z*1080/1012); M[0,2]+=960-cx; M[1,2]+=540-cy; f=cv2.warpAffine(src(s['src'][0][1]),M,(1920,1080),flags=cv2.INTER_CUBIC); yy1,xx1=np.ogrid[0:1080,0:1920]; m=np.clip(1-(((xx1-960)/620)**2+((yy1-430)/500)**2),0,1)**.8*min((u-2.6)/2.0,1)*.36; img=(f*m[...,None]).astype(np.uint8)
        subcard(img,u); return img
    if 'black' in fx:
        img=np.zeros((1080,1920,3),np.uint8); 
        if u<.12: img[:]=int(255*(1-u/.12))
        if u>.45: a=sp('chat',('AshenTheFox was obliterated by a sonically-charged shriek',),5); center(img,a,960,500)
        if u>1.75: q=9*math.exp(-(u-1.75)*2.2); a=sp('chat',('AshenTheFox left the game',),5,((255,255,85),)); center(img,a,960+q*math.sin(u*90),590+q*math.cos(u*77))
        return img
    st=srct(s['src'],u); f=src(st); cx,cy,z=key(s['cam'],u)
    for p,a in s['punch']:
        if u>=p: z*=1+a*math.exp(-(u-p)*9)
    ox=oy=ro=0
    for p,a in s['shake']:
        if u>=p: e=a*math.exp(-(u-p)*6.5); ox+=e*math.sin((u-p)*71+1); oy+=e*math.cos((u-p)*83); ro+=e*.035*math.sin((u-p)*57)
    sc=1080/1012*z; hw,hh=960/sc,540/sc; m=abs(ox)+30 if s['shake'] else 0
    cx=min(max(cx,hw+min(m/sc,max(0,960-hw))),FW-hw-min(m/sc,max(0,960-hw))); cy=min(max(cy,hh),FHH-hh)
    M=cv2.getRotationMatrix2D((cx,cy),ro,sc); M[0,2]+=960-cx+ox; M[1,2]+=540-cy+oy
    img=cv2.warpAffine(f,M,(1920,1080),flags=cv2.INTER_CUBIC if z<2.6 else cv2.INTER_NEAREST if z>4 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if z<2.6: bl=cv2.GaussianBlur(img,(0,0),1.4); img=cv2.addWeighted(img,1.45,bl,-.45,0)
    img=cv2.LUT(cv2.transform(img,SAT),LUT)
    if 'gray' in fx: g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY); g=cv2.merge([g]*3); img=cv2.addWeighted(img,.12,g,.88,0)
    if 'red' in fx: r=img.copy(); r[...,0]//=3; r[...,1]//=3; img=cv2.addWeighted(img,1-.62*min(u/ d*1.3,1),r,.62*min(u/d*1.3,1),0)
    if 'dark' in fx: img=cv2.convertScaleAbs(cv2.GaussianBlur(img,(0,0),14),alpha=.38)
    img=cv2.multiply(img,VG,scale=1/255); cy0=905
    for o in s['ov']:
        K=o[0]
        if K=='tag' and u>o[2]: a=sp('t',o[1],o[6],'#ffd91a',14); center(img,a,o[4],o[5],back((u-o[2])/.16),-6)
        if K=='title':
            v=min(u/.09,1)
            for x,y,sz,c in(('I BECAME',250,120,'#ffffff'),("MINECRAFT'S",430,180,'#ffffff'),('TUFFEST PLAYER',690,236,'#ffd91a')): center(img,sp('t',x,sz,c,18,'LuckiestGuy.ttf'),960,y,1.25-.25*v+.03*u,0,1)
        if K=='arrow' and o[2]<u<o[3]: center(img,sp('arrow',o[1].upper()),960,250+10*math.sin(u*9),back((u-o[2])/.18))
        if K=='arrow2' and u>o[2]: a=sp('t',o[1].upper(),70,'#ffd91a',11); center(img,a,1290,185+6*math.sin(u*8),back((u-o[2])/.18),-4)
        if K=='plate' and o[3]<u<o[4]: center(img,sp('t',o[1],120,'#ffffff',14),960,205,back((u-o[3])/.15)); center(img,sp('t',o[2],66,'#ffd91a',9),960,305,back((u-o[3]-.25)/.15))
        if K=='plate2' and u>o[3]: v=u-o[3]; center(img,sp('t',o[1],168,'#ff3030',18,'LuckiestGuy.ttf'),960,150,2-back(v/.14) if v<.14 else 1); center(img,sp('t',o[2],84,'#ffffff',11),960,275,back((v-.3)/.14)) if v>.3 else None
        if K=='num': center(img,sp('t',o[1],420,'#ffd91a',26,'LuckiestGuy.ttf'),1500,420,back(u/.13)); 
        if K=='tot':
            p=panel(300,128); over(p,TOT,18,16); over(p,sp('t','x'+str(o[1]),76,'#ffffff',8),122,20); center(img,p,200 if s['name'][0]=='p' else 1720,110,1+.16*math.exp(-u*10))
        if K=='score':
            i=bisect.bisect_right(KILL,st); c=1+i; last=KILL[i-1] if i else 0; rate=(s['src'][-1][1]-s['src'][0][1])/d; age=(st-last)/max(rate,.1) if i else 9
            sl=0
            if len(o)>1: sl=-640*(1-(1-(1-min(max((u-o[1])/.3,0),1))**3))
            center(img,score(c),320+sl,128,1+.10*math.exp(-age*11))
            if age<.8 and i: a=sp('mc','- '+NAMES[i-1],(255,85,85),5); center(img,a,40+a.shape[1]/2,262-14*min(age*4,1),1,0,min(1,(.8-age)*5))
        if K=='big40' and u>=o[1]: v=back((u-o[1])/.18,1.2); center(img,ITROLLB,330,250,v*.9); center(img,sp('t','40',330,'#ff4040',22,'LuckiestGuy.ttf'),330,510,v)
        if K=='big0' and u>=o[1]: center(img,IFOXB,1590,250,.9); center(img,sp('t','0',330,'#d5d9e0',22,'LuckiestGuy.ttf'),1590,510,1)
        if K=='stamp' and o[2]<u<o[3]: v=u-o[2]; center(img,sp('stamp',o[1],o[4]),960,470,2.2-1.2*min(v/.1,1),-8)
        if K=='chat' and o[2]<u<o[3]: center(img,sp('chat',tuple(o[1]),6 if len(o[1])>1 or len(o[1][0])<40 else 5),960 if s['name']=='c3' else 1235,235 if s['name']=='c3' else 190,back((u-o[2])/.13,1.2))
    if s['name']=='w2' and u<.8: center(img,sp('chat',('Wemmbu was obliterated by a sonically-charged shriek',),5),960,235)
    caption(img,t,cy0)
    for q in fx:
        if q.startswith('flash'): p=float(q[5:] or 0); 
        else: continue
        if 0<=u-p<.16: img=cv2.addWeighted(img,1-(1-(u-p)/.16)*.85,np.full_like(img,255),(1-(u-p)/.16)*.85,0)
    return img
ITROLLB=icon(crop(fi(38.75),1304,628,72),230); IFOXB=icon(crop(fi(4.95),960,520,44),230)
if __name__=='__main__':
    if sys.argv[1]=='still':
        a=[cv2.resize(frame(int(float(x)*FPS)),(960,540),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        while len(a)%3: a.append(a[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(a[i:i+3]) for i in range(0,len(a),3)]),[1,88])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-c:v','libx264','-preset','fast','-crf','19','-maxrate','19M','-bufsize','30M','-g','120','-flags','+cgop','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','1',sys.argv[1]],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait()
