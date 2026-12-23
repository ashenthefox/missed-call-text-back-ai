import numpy as np,pickle,cv2,glob,sys
from collections import Counter
from scipy.io import wavfile
def load(tag):
    R=pickle.load(open('own_%s_rows.pkl'%tag,'rb')); g=lambda k:np.array([r.get(k,np.nan) for r in R],dtype=float)
    return {k:g(k) for k in ('t','lum','d','hc','s','tx','ty','inl','res')}
def cuts_of(r):
    t,d,hc,inl=r['t'],r['d'],r['hc'],r['inl']; H=[]
    for i in np.where((d>25)|(hc<0.85))[0]:
        if (hc[i]<0.7 or (np.isfinite(inl[i]) and inl[i]<0.45 and d[i]>25)) and not (H and i-H[-1]<=4): H.append(i)
    return t[H]
def shots(r,cuts):
    t,s,tx,ty,res=r['t'],r['s'],r['tx'],r['ty'],r['res']; CW,CH=199.0,345.0; out=[]
    b=np.concatenate([[0],cuts,[t[-1]]])
    for a,c in zip(b[:-1],b[1:]):
        ix=np.where((t>=a+0.07)&(t<c-0.01))[0]
        if len(ix)<4: continue
        z=np.cumsum(np.log(np.where(np.isfinite(s[ix]),s[ix],1.0))); px=np.cumsum(np.nan_to_num(tx[ix]))/CW; py=np.cumsum(np.nan_to_num(ty[ix]))/CH
        zoom=float(np.expm1(z[-1])*100); pan=np.hypot(px[-1]*100,py[-1]*100)
        if abs(zoom)<2.5 and pan<4: cl='static'
        elif abs(zoom)>=pan*0.6 and zoom>=2.5: cl='push-in'
        elif abs(zoom)>=pan*0.6 and zoom<=-2.5: cl='pull-out'
        else: cl='pan/tilt'
        out.append(dict(dur=c-a,zoom=zoom,cls=cl,en=float(np.nanmedian(res[ix]))))
    return out
for tag in sys.argv[1:]:
    r=load(tag); cu=cuts_of(r); sh=shots(r,cu); N=len(sh); c=Counter(x['cls'] for x in sh); T=r['t'][-1]
    push=[x for x in sh if x['cls']=='push-in']; dur=np.array([x['dur'] for x in sh])
    F=sorted(glob.glob('/tmp/own5_%s/f_*.jpg'%tag)); L=[]
    for f in F:
        im=cv2.imread(f);h,w=im.shape[:2];g=cv2.cvtColor(cv2.resize(im[int(.06*h):int(.66*h),:int(.82*w)],(100,150)),cv2.COLOR_BGR2GRAY);L.append(g.mean()/255)
    L=np.array(L)
    sr,y=wavfile.read('/tmp/own_%s.wav'%tag); y=y.astype(np.float32)/32768; hop=160; n=(len(y)-640)//hop
    db=np.array([20*np.log10(np.sqrt(np.mean(y[i*hop:i*hop+640]**2))+1e-6) for i in range(n)]); p10,p50,p90=np.percentile(db,[10,50,90])
    # silence: frames under p90-24 dB for >=0.25 s
    q=db<p90-24; runs=[];k=0
    for v in q:
        if v: k+=1
        else:
            if k>=25: runs.append(k)
            k=0
    print('%s | %.1f s | cuts %d (%.2f/s) | shots %d median %.2f s | <0.8 s %.0f%% | >2.2 s %.0f%% | push %.0f%% static %.0f%% pull %.0f%% pan %.0f%% | push zoom med %.1f%% | luma %.2f dark %.0f%% | deciles %s | loud p10 %.1f p50 %.1f p90 %.1f spread %.1f | silences>=.25s: %d (%.1f%% of runtime)'%(tag,T,len(cu),len(cu)/T,N,np.median(dur),100*(dur<.8).mean(),100*(dur>2.2).mean(),100*c['push-in']/N,100*c['static']/N,100*c['pull-out']/N,100*c['pan/tilt']/N,np.median([x['zoom'] for x in push]) if push else 0,L.mean(),100*(L<.3).mean(),np.round([L[int(len(L)*k/10):int(len(L)*(k+1)/10)].mean() for k in range(10)],2).tolist(),p10,p50,p90,p90-p10,len(runs),100*sum(runs)/100/T))
