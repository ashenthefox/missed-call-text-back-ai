import numpy as np, subprocess, soundfile as sf
from scipy.signal import butter,sosfilt,lfilter
from edl import SEG,T
SR=48000; N=int((T+.3)*SR); rng=np.random.default_rng(3)
def load(f,sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def flt(x,fc,k='low',o=2): return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x,axis=0)
def rs(x,r): n=int(len(x)/r); i=np.arange(n)*r; return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
t_=lambda d:np.arange(int(d*SR))/SR
st=lambda m,w=0:np.stack([m,np.roll(m,int(w*SR))],1)
def nrm(x,p=.9): return x/ (np.abs(x).max()+1e-9)*p
def boom(d=.9,f0=120,f1=38,dr=2.2):
    t=t_(d); f=f1+(f0-f1)*np.exp(-t*16); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.2); x=np.tanh(x*dr); x+=flt(rng.normal(0,1,len(t)),1800)*np.exp(-t*30)*.5; return st(nrm(x))
def whoosh(d=.32):
    t=t_(d); e=np.sin(np.pi*t/d)**2; n=rng.normal(0,1,len(t)); a=flt(n,[500,5200],'band'); return st(nrm(a*e,.7),.0006)
def scratch():
    t=t_(.42); f=900+1500*np.sin(2*np.pi*4.6*t)*np.exp(-t*3); x=np.sign(np.sin(2*np.pi*np.cumsum(np.abs(f))/SR))*.3+flt(rng.normal(0,1,len(t)),[700,5000],'band')*.8; return st(nrm(x*np.exp(-t*5.5)*(np.abs(np.sin(2*np.pi*4.6*t))+.15)))
def riser(d=1.4): t=t_(d); n=rng.normal(0,1,len(t)); x=flt(n,[900,9000],'band')*(t/d)**2.4+.35*np.sin(2*np.pi*np.cumsum(160+900*(t/d)**2)/SR)*(t/d)**2; return st(nrm(x,.7),.0009)
def sad():
    o=[]
    for f,d in((233.1,.3),(220,.3),(207.7,.3),(196,.95)):
        t=t_(d); vib=1+.012*np.sin(2*np.pi*5.5*t)*(d>.5); ph=np.cumsum(f*vib*(1-.05*(d>.5)*t/d))/SR; x=sum(np.sin(2*np.pi*ph*k)/k**1.1 for k in range(1,9)); x=flt(x,1500)*np.minimum(t/.03,1)*np.minimum((d-t)/.05,1); o.append(x)
    return st(nrm(np.concatenate(o),.6))
def pop(): t=t_(.09); return st(nrm(np.sin(2*np.pi*np.cumsum(420+1200*t/.09)/SR)*np.exp(-t*38),.8))
def typ(): 
    o=np.zeros(int(.8*SR)); 
    for k in range(9): c=flt(rng.normal(0,1,900),[1500,7000],'band')*np.exp(-np.arange(900)/140); i=int((k*.085+rng.uniform(0,.02))*SR); o[i:i+900]+=c
    return st(nrm(o,.6))
S='sfx/'; one=lambda f:load(S+f+'.ogg')
SF=dict(smash=one('item_mace_smash_ground_heavy'),smash2=one('item_mace_smash_ground1'),burst=one('entity_wind_charge_wind_burst1'),totem=one('item_totem_use_totem'),launch=one('mob_breeze_jump1'),inhale=one('mob_breeze_inhale1'),charge=one('mob_warden_sonic_charge1'),level=one('random_levelup'),no=one('mob_villager_no1'),eat=one('random_eat1'),burp=one('random_burp'),firework=one('fireworks_launch1'),growl=one('mob_enderdragon_growl1'),coin=one('random_orb'),complete=one('ui_toast_challenge_complete'),ding=rs(one('note_bell'),1.3),boom=boom(),bigboom=boom(1.5,150,31,3.2),whoosh=whoosh(),scratch=scratch(),riser=riser(),sad=sad(),pop=pop(),type=typ())
SF['hit']=one('damage_hit1'); x=one('item_totem_use_totem')[:int(1.7*SR)]; SF['totemend']=x*np.minimum(1,(len(x)-np.arange(len(x)))/(.6*SR))[:,None]; x=one('mob_wither_spawn')[:int(3.2*SR)]; SF['wither']=0*x*np.minimum(1,(len(x)-np.arange(len(x)))/(.5*SR))[:,None]; SF['toast']=one('ui_toast_in'); SF['click']=one('random_click'); SF['pickup']=one('random_pop')
for i in range(4): SF[f'sonic{i}']=one(f'mob_warden_sonic_boom{i+1}')
for i in range(6): SF[f'totem{i}']=rs(SF['totem'],2**(i/12))[:int(1.0*SR)]
e=one('item_elytra_elytra_loop')[int(1*SR):int(4*SR)]; e*=np.hanning(len(e))[:,None]; SF['elytra']=e
e2=one('item_elytra_elytra_loop'); e2=np.concatenate([e2]*3)[:int(5*SR)]; e2=flt(e2,2600); e2*=np.minimum(np.minimum(np.arange(len(e2))/(.5*SR),1),(len(e2)-np.arange(len(e2)))/(1.2*SR))[:,None]; SF['wind']=e2
P=one('random_pop'); q=np.zeros((int(2.2*SR),2),np.float32)
for k in range(16): x=rs(P,.8+.05*k); i=int(k*.125*SR); q[i:i+len(x)]+=x[:len(q)-i]
SF['pops']=q
MK=lambda n,e='wav':load(f'../v3/dl/mk_{n}.{e}')
def trim(x,th=.02): j=np.where(np.abs(x).max(1)>th*np.abs(x).max())[0]; return x[max(0,j[0]-60):]
SF['bigboom']=trim(MK('788-preview','mp3'))[:int(3.2*SR)]; SF['boom']=trim(MK(498))[:int(2.4*SR)]; SF['zero']=trim(MK(773)); SF['bomb']=trim(MK(2804))[:int(3*SR)]
q=trim(MK(1387)); SF['type']=q[:int(.85*SR)]*np.minimum(1,(int(.85*SR)-np.arange(int(.85*SR)))/(.05*SR))[:,None]; q=trim(MK(2538)); SF['type2']=q[:int(1.7*SR)]
q=MK(632); e=np.sqrt(np.convolve((q**2).mean(1),np.ones(4800)/4800,'same')); pk=int(e.argmax()); SF['riser']=q[max(0,pk-int(1.35*SR)):pk]*np.linspace(.15,1,min(pk,int(1.35*SR)))[:,None]
q=trim(MK(1963)); e=np.sqrt(np.convolve((q**2).mean(1),np.ones(2400)/2400,'same')); pk=max(0,int(e.argmax())-int(.03*SR)); q2=trim(MK(351)); SC_=q[pk:pk+int(.18*SR)]; q2=q2[int(.6*SR):int(.78*SR)]; n=min(len(SC_),len(q2)); SF['scream']=np.tanh(3.2*(nrm(SC_[:n],1)+.55*nrm(q2[:n],1)))
SF['whoosh']=trim(MK(1490)); SF['clang']=trim(MK(833)); SF['heart']=trim(MK(490)); SF['cricket']=trim(MK(1781))
for k in SF: SF[k]=nrm(SF[k],.85)
sfx=np.zeros((N,2)); vo=np.zeros((N,2)); raw=np.zeros((N,2)); mus=np.zeros((N,2))
def add(b,x,t,g=1):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*g
R=load('raw.mp4')
for s in SEG:
    soft=.0 if s['name']=='c3' else .62 if s['name'][0] in 'mk' and s['name']!='k3' else .55 if s['name'] in('x1','x2','h2a') else 1
    for q in s['sfx']:
        if s['name'] in('s1','t1') and q[0]=='type': continue
        add(sfx,SF[q[0]],s['t0']+q[1],q[2]*.55*(soft if q[0] not in('bigboom','click','eat','burp') else 1))
    if s['name']=='s1': add(sfx,SF['type2'],s['t0']+.95,.5)
    if s['name']=='t1': add(sfx,SF['type2'],s['t0']+s['dur']-1.75,.5)
    if s['name']=='g2': add(sfx,SF['whoosh'],s['t0']+.38,.22)
    if s['name']=='g3a': add(sfx,SF['whoosh'],s['t0']+.18,.22)
    if s['name']=='x1': add(sfx,SF['bomb'],s['t0']+.45,.45)
    if s['name']=='e1': add(sfx,SF['zero'],s['t0']+[o[1] for o in s['ov'] if o[0]=='big0'][0],.6); add(sfx,SF['cricket'],s['t0']+s['dur']-1.0,.35)
    if s['name']=='e3':
        for h in(.05,.95,1.75,2.4,2.9,3.3): add(sfx,SF['heart'],s['t0']+h,.55)
    for ln,off in s['vo']:
        a,sr=sf.read(f'../me/k/final/{ln}.wav'); assert sr==SR; add(vo,st(a),s['t0']+off)
    if s['raw']:
        (u0,a0),(u1,a1)=s['src'][0],s['src'][-1]; seg=rs(R[int((a0+.2)*SR):int((a1+.2)*SR)],(a1-a0)/s['dur']); f=np.minimum(1,np.minimum(np.arange(len(seg)),np.arange(len(seg))[::-1])/600.)[:,None]; add(raw,seg*f,s['t0'],s['raw'])
# ---------------- music, all synthesised here
def pluck(f,d=.5,b=.5):
    n=int(SR/f); x=np.zeros(int(d*SR)); x[:n]=rng.uniform(-1,1,n); y=lfilter([1],np.r_[1,np.zeros(n-1),-.496*(1+b*.012),-.496*(1+b*.012)],x); return flt(y,3800)*np.exp(-t_(d)*5)
m2f=lambda m:440*2**((m-69)/12)
def cow(m,d=.26):
    t=t_(d); f=m2f(m); x=np.sign(np.sin(2*np.pi*f*t))+.75*np.sign(np.sin(2*np.pi*f*1.504*t)); x=flt(x,[f*.8,min(f*6,15000)],'band'); return np.tanh(x*2.2)*np.exp(-t*13)
def k808(m,d): t=t_(d); f=m2f(m)*(1+1.9*np.exp(-t*42)); x=np.sin(2*np.pi*np.cumsum(f)/SR); return np.tanh(x*3.4)*np.exp(-t*2.4)*np.minimum((d-t)/.02,1)
def kick(): t=t_(.3); return np.tanh(3*np.sin(2*np.pi*np.cumsum(48+190*np.exp(-t*38))/SR)*np.exp(-t*11))
def clap(): 
    t=t_(.24); n=flt(rng.normal(0,1,len(t)),[900,7500],'band'); return n*(np.exp(-t*24)+.8*np.exp(-((t-.012)/.004)**2)+.7*np.exp(-((t-.024)/.004)**2))
def hat(d=.05): t=t_(d); return flt(rng.normal(0,1,len(t)),7500,'high')*np.exp(-t*70)
KK,CL,HH=nrm(kick()),nrm(clap(),.6),nrm(hat(),.32)
def phonk(bars): return _p(bars)*.60
def _p(bars):
    b=60/130; L=np.zeros((int((bars*4*b+1)*SR),2)); K=np.ones(len(L)); s=b/4
    M=[[66,0,66,69,0,66,64,0,61,0,64,66,0,0,71,69],[66,0,66,73,0,71,69,0,66,0,64,61,0,64,0,59]]; Rt=[30,26,28,25]
    for q in range(bars):
        o=q*16*s; r=Rt[q%4]
        for st_,ln in((0,6),(6,4),(10,6)): add(L,st(k808(r+(12 if st_==10 and q%2 else 0),ln*s)),o+st_*s,.42)
        for h in(0,6,10,13 if q%2 else 10): 
            add(L,st(KK),o+h*s,.55); i=int((o+h*s)*SR); w=int(.16*SR); K[i:i+w]=np.minimum(K[i:i+w],np.linspace(.35,1,w)[:len(K[i:i+w])])
        for h in(4,12): add(L,st(CL,.0007),o+h*s,.62)
        for h in range(0,16,2): add(L,st(HH,.0004),o+h*s,.5 if h%4 else .75)
        if q%4==3: [add(L,st(HH),o+(14+x/3)*s,.55) for x in range(6)]
        for h,m in enumerate(M[q%2]):
            if m: x=cow(m); add(L,np.stack([x,.72*x],1) if h%2 else np.stack([.72*x,x],1),o+h*s,.21)
    return L
def goofy(sec): return _g(sec)*3.1
def _g(sec):
    b=60/116; n=int(sec/b)+2; L=np.zeros((int((n*b+1)*SR),2)); s=b/2
    bass=[36,43,36,43,41,36,38,43]; ch=[(64,67,72),(64,67,72),(65,69,72),(65,67,71)]
    mel=[76,0,75,76,0,72,0,67, 69,0,68,69,0,65,0,0, 74,0,73,74,0,71,0,67, 72,71,70,69,67,0,60,0]
    for i in range(n):
        t=t_(.3); f=m2f(bass[i%8]); x=sum(np.sin(2*np.pi*f*k*t)/k for k in(1,2,3,4)); x=np.tanh(x)*np.exp(-t*9)*np.minimum(t/.008,1); add(L,st(x),i*b,.34)
        for m in ch[(i//4)%4]: p=pluck(m2f(m),.25); add(L,st(p,.0008),i*b+s,.10)
        w=t_(.07); add(L,st(np.sin(2*np.pi*(980 if i%2 else 760)*w)*np.exp(-w*70)),i*b+s,.12)
    for i in range(n*2):
        m=mel[i%32]
        if m: p=pluck(m2f(m),.42); add(L,np.stack([p,.75*p],1),i*s,.30)
    return L
Z={s['name']:s for s in SEG}; at=lambda n:Z[n]['t0']; end=lambda n:Z[n]['t0']+Z[n]['dur']
def lay(x,a,b,g,fo=.05,fi=.004):
    n=int((b-a)*SR); x=x[:n].copy(); f=int(fo*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; k=int(fi*SR); x[:k]*=np.linspace(0,1,k)[:,None]; add(mus,x,a,g)
# his music: straight from the footage. the stacked boom rumble is filtered, loudness evened out because it fades with distance
def bed(t,a,b,g=1,fi=.02,fo=.03,level=True):
    n=int((b-a)*SR); x=R[int(t*SR):int(t*SR)+n].astype(np.float64).copy(); x=flt(x,82,'high',4)
    if level:
        w=int(1.1*SR); p=np.convolve((x**2).mean(1),np.hanning(w)/np.hanning(w).sum(),'same'); x*=np.clip(10**(-19/20)/np.sqrt(p+1e-7),.35,5.5)[:,None]
    f=int(fi*SR); x[:f]*=np.linspace(0,1,f)[:,None]; f=int(fo*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; add(mus,x,a,g)
EL=load('../v3/dl/elevator.mp3'); q=np.where(np.abs(EL).max(1)>.03)[0][0]; EL=nrm(EL[q:q+40*SR],.8)
bed(61.80-(at('h2a')+.42),0,end('h2'),1.0,.25,.08)
lay(EL,at('g1')+.1,at('w1')+.35,1.02,.03,.05)
bed(39.75,at('c3'),end('s1'),1.25)
bed(61.80-.45-(at('x1')-at('s2a')),at('s2a'),end('x5'),1.15,.03,.15)
bed(81.15,at('t1'),end('t1'),1.0,.03,.05,False)
bed(90.79-(at('m0')-at('t2')),at('t2'),end('k3')+.35,1.3,.05,.03)
z0=[o[1] for o in Z['e1']['ov'] if o[0]=='big0'][0]
bed(134.65+.35,at('e1')+.35,at('e1')+z0,1.0,.03,.02); bed(138.75,at('e2')+.05,at('e3')-.02,1.0,.2,.02)
ev=np.abs(vo).max(1); w=int(.02*SR); ev=np.maximum.reduceat(ev,np.arange(0,N,w)); act=np.repeat((ev>.03).astype(float),w)[:N]
a=np.exp(-1/(.05*SR)); r=np.exp(-1/(.22*SR)); hold=np.convolve(act,np.ones(int(.12*SR)),'same')>0; g=lfilter([1-r],[1,-r],hold.astype(float)); duck=1-.72*g.clip(0,1)
sr_=lambda n:round(20*np.log10(np.sqrt((mus[int(at(n)*SR):int(end(n)*SR)]**2).mean())+1e-9),1)
print({n:float(sr_(n)) for n in Z})
MG=.9
air=flt(rng.normal(0,1,(N,2)),[120,900],'band')*(1+.5*np.sin(2*np.pi*.11*np.arange(N)/SR))[:,None]; air=air/np.sqrt((air**2).mean())*10**(-46/20) # air bed so silences never go digital-dead
print('raw bus',{n:round(float(20*np.log10(np.sqrt((raw[int(at(n)*SR):int(end(n)*SR)]**2).mean())*1.5+1e-9)),1) for n in('g1','g2','g3a','f1','f2','p1','p3','p7','r1','r2')})
mix=air+vo*1.45+mus*MG*duck[:,None]+sfx*(1-.32*g)[:,None]+np.tanh(raw*1.9)*.8*(1-.45*g)[:,None]
gate=np.ones(N); a0,a1=int((at('sub')+.05)*SR),int(at('scare')*SR); n=int(.12*SR); gate[a0:a0+n]=np.linspace(1,0,n); gate[a0+n:a1]=0; gate[a1:]=0; mix*=gate[:,None]
x=SF['scream']; i=int(at('scare')*SR); n=int(10/60*SR); y=x[:n].copy(); y[-48:]*=np.linspace(1,0,48)[:,None]; mix=np.tanh(mix*1.15)/1.05; mix[i:i+len(y)]=y*.8; 
# wither: levelled so it stays loud all the way through, everything under it drops, placed after the mix so nothing squashes it
w=one('mob_wither_spawn')[:int(3.25*SR)].copy(); w=w+.55*flt(w.mean(1),260)[:,None]; e=np.sqrt(np.convolve((w**2).mean(1),np.hanning(4800)/np.hanning(4800).sum(),'same')+1e-9); e/=e.max(); w*=(np.maximum(e,.035)**-.62)[:,None]
tt=np.arange(len(w))/SR; w*=np.interp(tt,[0,.004,1.5,2.5,3.24],[0,1,1,.72,0])[:,None]; w=np.tanh(2.6*w/np.sqrt((w[:int(1.2*SR)]**2).mean())*.42); i=int((at('end')+1.75)*SR); n=len(w)
dk=np.interp(np.arange(-int(.03*SR),n)/SR,[-.03,0,3.2],[1,.22,.22])[:,None]; a_=i-int(.03*SR); mix[a_:i+n]*=dk; mix[i:i+n]+=w*.8

sf.write('mix3.wav',mix,SR); 
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); print('vo',rm(vo[hold]),'mus ducked under vo',rm((mus*MG*duck[:,None])[hold]),'sfx',rm(sfx),'dur',len(mix)/SR)
assert np.isfinite(mix).all()
o=subprocess.run("ffmpeg -hide_banner -i mix3.wav -af loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json -f null - 2>&1",shell=True,capture_output=True,text=True).stdout
import json; j=json.loads(o[o.rindex('{'):o.rindex('}')+1]); print(j['input_i'],j['input_tp'],j['input_lra'])
g=-14-float(j['input_i'])
subprocess.run(f"ffmpeg -v error -y -i mix3.wav -af volume={g}dB,alimiter=limit=0.84:attack=3:release=60:level=false -ar 48000 final3.wav",shell=True); print(subprocess.run("ffmpeg -hide_banner -i final3.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E 'I:|LRA:|Peak:'",shell=True,capture_output=True,text=True).stdout)
for s in SEG:
    for ln,off in s['vo']:
        i=int((s['t0']+off)*SR); print(ln,round(rm(vo[i:i+int(.5*SR)]),1),end=' ')
