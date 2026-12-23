"""edit engine: segments of raw clips + narration, captions, zooms, sounds, music"""
import json,os,math,subprocess,sys,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(2); RAW='/home/claude/film/raw/'; FPS=30; W,H=1920,1080; SR=48000
os.chdir('/home/claude/film/cut')
class Clip:
    def __init__(s,n):
        s.n=n; s.say=[]; s.marks={}; s.snd=[]; s.tick={}
        for l in open(RAW+n+'.jsonl'):
            o=json.loads(l)
            if 'say' in o: s.say.append((o['f'],o['say'][0],o['say'][1],o['id']))
            elif 'mark' in o: s.marks.setdefault(o['mark'],o['f'])
            else:
                s.tick[o['f']]=o
                for q in o.get('snd') or []: f,k,*xyz=q.split(' '); s.snd.append((int(f),k,[float(v) for v in xyz]))
        s.N=max(s.tick) if s.tick else 0
    def at(s,t,k=0):
        """frame where a line starts"""
        q=[f for f,_,x,_ in s.say if x.startswith(t)]
        if not q: raise KeyError(f'{s.n}: {t}  have {[x[2][:20] for x in s.say]}')
        return q[k]
    def end(s,t,k=0):
        q=[(f,i) for f,_,x,i in s.say if x.startswith(t)][k]; return q[0]+int(VD(q[1])*FPS)
_D=json.load(open('/home/claude/myth/vo/dur.json'))
def VD(i): return _D.get(i,40)/20
@lru_cache(None)
def clip(n): return Clip(n)
SEG=[]; MUS=[]; T=[0.0]
def S(c,a,b,z=None,sp=1.0,vol=1.0,vo=(),sfx=(),txt=(),fade=None,g=None,cap=True,name=None,shake=(),bw=0,hold=0,mute_at=None):
    """clip frames a..b. z: list of (sec,cx,cy,scale) or one (cx,cy,scale). vo: (id,sec[,gain]). sfx: (name,sec,gain). txt: (kind,sec,dur,...)"""
    a,b=int(a),int(b); d=(b-a)/FPS/sp+hold
    if z and not isinstance(z[0],(tuple,list)): z=[(0,*z)]
    q=dict(c=c,a=a,b=b,z=z,sp=sp,vol=vol,vo=list(vo),sfx=list(sfx),txt=list(txt),fade=fade,g=g,cap=cap,name=name,shake=list(shake),bw=bw,t0=T[0],dur=d,hold=hold,mute_at=mute_at); SEG.append(q); T[0]+=d; return q
def M(track,t0,t1,gain=.5,off=0,fi=.4,fo=1.0): MUS.append((track,t0,t1,gain,off,fi,fo))
now=lambda:T[0]
# ---------------- text
@lru_cache(64)
def ft(sz,w=900): f=ImageFont.truetype('fonts/Montserrat.ttf',sz); f.set_variation_by_axes([w]); return f
def bgra(im): return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
@lru_cache(4000)
def word(t,col,sz,glow=False):
    f=ft(sz); st=max(5,sz//9); pad=st+(16 if glow else 6); w=int(f.getlength(t))+2*pad; a,b=f.getmetrics(); h=a+b+2*pad
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    if glow: d=ImageDraw.Draw(im); d.text((pad,pad),t,font=f,fill=col,stroke_width=st+4,stroke_fill=col); im=im.filter(ImageFilter.GaussianBlur(9)); q=np.array(im); q[...,3]=(q[...,3]*.5).astype(np.uint8); im=Image.fromarray(q)
    d=ImageDraw.Draw(im); d.text((pad+1,pad+sz//16),t,font=f,fill='#000',stroke_width=st,stroke_fill='#000'); d.text((pad,pad),t,font=f,fill='#0b0b0f',stroke_width=st,stroke_fill='#0b0b0f'); d.text((pad,pad),t,font=f,fill=col)
    return bgra(im),int(f.getlength(t)),pad
def over(b,s,x,y,al=1.0):
    x,y=int(round(x)),int(round(y)); h,w=s.shape[:2]; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,b.shape[1]),min(y+h,b.shape[0])
    if x1<=x0 or y1<=y0: return
    q=s[y0-y:y1-y,x0-x:x1-x]; r=b[y0:y1,x0:x1]; a=q[...,3]
    if al<1: a=cv2.convertScaleAbs(a,alpha=al)
    m=cv2.merge([a,a,a]); r[:]=cv2.add(cv2.multiply(q[...,:3],m,scale=1/255),cv2.multiply(r,255-m,scale=1/255))
def center(b,s,cx,cy,sc=1.0,al=1.0):
    if sc<=.02 or al<=.01: return
    if abs(sc-1)>.004: s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR if sc>.7 else cv2.INTER_AREA)
    over(b,s,cx-s.shape[1]/2,cy-s.shape[0]/2,al)
COL={'A':'#5dff8a','Ashen':'#5dff8a','KingVarro':'#ffb52e','SableKnight':'#ff7a45','notpip':'#ffe14a','Pip':'#ffe14a','Oddly':'#ff5f5f','Nobody':'#c9d2dc','Garrick':'#c79a63'}
SHOW={'A':'ASHEN','KingVarro':'KING VARRO','SableKnight':'SABLE','notpip':'PIP','Oddly':'ODDLY','Nobody':'NOBODY','Garrick':'GARRICK'}
WT=json.load(open('words.json')) if os.path.exists('words.json') else {}
def wtimes(i,txt,dur):
    """[(word, start, end)] of a line"""
    ws=txt.split(); q=WT.get(i)
    if q and len(q)==len(ws): return [(w,a,b) for w,(a,b) in zip(ws,q)]
    n=[len(w)+2 for w in ws]; t=0; o=[]; s=sum(n)
    for w,k in zip(ws,n): o.append((w,t/s*dur,(t+k)/s*dur)); t+=k
    return o
def chunks(w,mx=5,chars=26):
    o=[];c=[]
    for q in w:
        c.append(q); n=sum(len(x[0])+1 for x in c)
        if len(c)>=mx or n>=chars or q[0][-1] in '.?!' or (q[0][-1]==',' and len(c)>2): o.append(c); c=[]
    if c:
        if o and len(c)==1 and len(o[-1])<=3 and o[-1][-1][0][-1] not in '.?!': o[-1]+=c
        else: o.append(c)
    return o
HOT={'myth':'#b46bff','myth.':'#b46bff','nobody':'#e8eef5','nobody.':'#e8eef5','one':None}
def caption(im,t,cap):
    """cap: dict(t0,ch=[chunk],who,kind). words pop in as they are said"""
    for ci,c in enumerate(cap['ch']):
        a=c[0][1]; b=cap['ch'][ci+1][0][1] if ci+1<len(cap['ch']) else cap['end']
        if not(a-.03<=t<b): continue
        big=cap['kind']=='n'; sz=66 if big else 54; y=cap.get('y',812 if big else 822); sp=int(sz*.27); hi='#ffd91a' if big else COL.get(cap['who'],'#7fd4ff')
        ws=[(w.lower() if big else w) for w,_,_ in c]; wd=[ft(sz).getlength(w) for w in ws]; tot=sum(wd)+sp*(len(ws)-1); x=W/2-tot/2
        if not big:
            n,l,p=word(SHOW.get(cap['who'],cap['who']),hi,26); over(im,n,W/2-n.shape[1]/2,y-74)
        for k,(w,s,e) in enumerate(c):
            on=s-.03<=t; act=on and (t<(c[k+1][1] if k+1<len(c) else b)); 
            if on:
                u=(t-s+.03)/.11; sc=1+.28*math.exp(-((u-.45)/.4)**2) if u<2 else 1; sc*=min(1,.55+u*1.2) if u<.4 else 1
                spc,_,_=word(ws[k],hi if act else '#ffffff',sz,act and big); center(im,spc,x+wd[k]/2,y+(-5 if act else 0),sc*(1.06 if act else 1))
            elif not big or True:
                pass
            x+=wd[k]+sp
        return
# minecraft style chat line, for the clue
ez=lambda u:u*u*(3-2*u)
def key(K,t):
    if t<=K[0][0]: return K[0][1:]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: u=ez((t-a[0])/max(b[0]-a[0],1e-6)); return tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
    return K[-1][1:]
class Dec:
    def __init__(s,c,a):
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,a/FPS-.0001):.4f}','-i',RAW+c+'.mkv','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=W*H*3*2); s.i=a-1; s.f=None
    def get(s,i):
        while s.i<i:
            b=s.p.stdout.read(W*H*3)
            if len(b)<W*H*3: break
            s.f=np.frombuffer(b,np.uint8).reshape(H,W,3); s.i+=1
        return s.f
    def close(s): s.p.kill(); s.p.stdout.close(); s.p.wait()
@lru_cache(32)
def lut(g,c=1.06):
    x=np.arange(256)/255; y=x**(1/g); y=np.clip((y-.5)*c+.5,0,1); return (y*255+.5).astype(np.uint8)
CARDS={}
def card(name):
    def d(f): CARDS[name]=f; return f
    return d
"""text effects"""
@lru_cache(64)
def bigtxt(t,sz,col='#ffffff',track=0):
    f=ft(sz); st=max(6,sz//14); w=int(sum(f.getlength(c)+track for c in t))+80; a,b=f.getmetrics(); im=Image.new('RGBA',(w,a+b+80),(0,0,0,0))
    for pas in(0,1,2):
        x=40
        for c in t:
            d=ImageDraw.Draw(im)
            if pas==0: d.text((x+2,40+sz//12),c,font=f,fill=(0,0,0,190),stroke_width=st,stroke_fill=(0,0,0,190))
            if pas==1: d.text((x,40),c,font=f,fill='#0a0a0e',stroke_width=st,stroke_fill='#0a0a0e')
            if pas==2: d.text((x,40),c,font=f,fill=col)
            x+=f.getlength(c)+track
    return bgra(im)
def drawtxt(im,q,t):
    k,s,d,*a=q; u=t-s
    if not(0<=u<d): return im
    if k=='big':     # text,size,color,x,y
        tx,sz,col,x,y=a; sc=1+.35*math.exp(-u*14)-.0; al=min(1,u/.05,(d-u)/.12); center(im,bigtxt(tx,sz,col),x,y,sc*(1+.02*u),al)
    elif k=='flash': v=max(0,1-u/d)*a[0]; im[:]=cv2.addWeighted(im,1-v,np.full_like(im,255),v,0)
    elif k=='black': im[:]=cv2.convertScaleAbs(im,alpha=max(0,1-u/d) if a and a[0]=='out' else min(1,u/d))
    elif k=='circle':  # red hand drawn style ring x,y,rx,ry
        x,y,rx,ry=a; n=int(min(1,u/.25)*360); cv2.ellipse(im,(x,y),(rx,ry),-4,-90,-90+n,(20,20,20),13,cv2.LINE_AA); cv2.ellipse(im,(x,y),(rx,ry),-4,-90,-90+n,(40,40,255),8,cv2.LINE_AA)
    elif k=='card': im=CARDS[a[0]](im,u,d,*a[1:])
    elif k=='inset':  # a picture region of another clip frame, framed: clip,frame,(x0,y0,x1,y1),cx,cy,width
        c,f,box,cx,cy,w=a; p=still(c,f,box,w); al=min(1,u/.12); center(im,p,cx,cy+(1-ez(al))*30,1,al*min(1,(d-u)/.12))
    return im
@lru_cache(32)
def still(c,f,box,w):
    d=Dec(c,f); x=d.get(f).copy(); d.close(); x0,y0,x1,y1=box; x=x[y0:y1,x0:x1]; h=int(w*(y1-y0)/(x1-x0)); x=cv2.resize(x,(w,h),interpolation=cv2.INTER_CUBIC if w>x1-x0 else cv2.INTER_AREA); x=cv2.copyMakeBorder(x,7,7,7,7,cv2.BORDER_CONSTANT,value=(255,255,255)); return np.dstack([x,np.full(x.shape[:2],255,np.uint8)])
ND=json.load(open('../vo/final/dur.json')) if os.path.exists('../vo/final/dur.json') else {}
def caps(s):
    """captions of one segment, in segment time"""
    from narr import N
    o=[]; C=clip(s['c'])
    for q in s['vo']:
        i,off=q[0],q[1]; d=ND.get(i,len(N[i].split())*.36); w=[(a,b+off,c+off) for a,b,c in wtimes(i,N[i],d)]; o.append(dict(kind='n',who='N',ch=chunks(w),end=off+d+.25,t0=off))
    if s['cap']:
        for f,who,tx,i in C.say:
            a=(f-s['a'])/FPS/s['sp']; d=VD(i)
            if a<-.4 or a>s['dur']-.15: continue
            w=[(x,p+a,q+a) for x,p,q in wtimes(i,tx,d)]; o.append(dict(kind='d',who=who,ch=chunks(w,6,30),end=min(a+d+.2,s['dur']),t0=a))
    o.sort(key=lambda c:c['t0'])
    for a,b in zip(o,o[1:]): a['end']=min(a['end'],max(a['ch'][-1][0][1]+.05,b['t0'])) if a['kind']==b['kind'] else a['end']
    # narration above, spoken line below when both are up
    for a in o:
        for b in o:
            if a is not b and a['kind']=='n' and b['kind']=='d' and a['t0']<b['end'] and b['t0']<a['end']: a['y']=640
    return o
def frame(s,k,dec,cp):
    t=k/FPS; i=min(s['b']-1,s['a']+int(t*FPS*s['sp']+1e-6)); im=dec.get(i)
    cx,cy,sc=key(s['z'],t) if s['z'] else (W/2,H/2,1.0)
    for ts,am in s['shake']:
        u=t-ts
        if 0<=u<.5: e=am*math.exp(-u*9); cx+=e*math.sin(u*91); cy+=e*math.cos(u*77); sc=max(sc,1.0+am*.0012*math.exp(-u*5)+.03*math.exp(-u*9))
    if sc>1.001 or s['shake']:
        w,h=W/sc,H/sc; x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h); M_=np.float32([[sc,0,-x*sc],[0,sc,-y*sc]]); im=cv2.warpAffine(im,M_,(W,H),flags=cv2.INTER_LINEAR if sc<1.6 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    else: im=im.copy()
    im=cv2.LUT(im,lut(s['g'] or 1.0))
    if s['bw']: g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); im=cv2.addWeighted(im,1-s['bw'],g,s['bw'],0)
    for q in s['txt']:
        if q[0] in('flash','black','card','inset','circle'): im=drawtxt(im,q,t)
    for c in cp: caption(im,t,c)
    for q in s['txt']:
        if q[0]=='big': im=drawtxt(im,q,t)
    if s['fade']:
        fi,fo=s['fade']; v=min(1,t/fi if fi else 1,(s['dur']-t)/fo if fo else 1)
        if v<1: im=cv2.convertScaleAbs(im,alpha=max(0,v))
    return im
def render(out,t0=0,t1=1e9,crf=19,preset='veryfast',scale=None):
    """segments are laid on an exact 30 fps grid"""
    e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf',f'{"scale="+scale+"," if scale else ""}format=yuv420p','-c:v','libx264','-preset',preset,'-crf',str(crf),'-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out],stdin=subprocess.PIPE)
    n=0; import time; tt=time.time()
    for s in SEG:
        a=round(s['t0']*FPS); b=round((s['t0']+s['dur'])*FPS)
        if b/FPS<=t0 or a/FPS>=t1: continue
        k0=max(0,round(t0*FPS)-a); dec=Dec(s['c'],s['a']+int(k0*s['sp'])); cp=caps(s)
        for k in range(k0,min(b,round(min(t1,1e6)*FPS))-a): e.stdin.write(frame(s,k,dec,cp).tobytes()); n+=1
        dec.close()
        print(f"{s['name'] or s['c']} t={s['t0']:.1f} {n} frames {n/(time.time()-tt):.1f} fps",flush=True)
    e.stdin.close(); e.wait(); return n
def stills(ts,out,cols=4,w=640):
    I=[]
    for t in ts:
        s=next(q for q in SEG if q['t0']<=t<q['t0']+q['dur']); k=int((t-s['t0'])*FPS); d=Dec(s['c'],s['a']+int(k*s['sp'])); I.append(cv2.resize(frame(s,k,d,caps(s)),(w,w*9//16),interpolation=cv2.INTER_AREA)); d.close(); cv2.putText(I[-1],f'{t:.1f} {s["c"]}',(6,18),0,.55,(0,255,255),2)
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(out,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,82])
