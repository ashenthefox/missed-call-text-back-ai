"""sound: game audio as recorded + narration + effects + music, ducked under every voice"""
import numpy as np,subprocess,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,resample_poly,lfilter
from eng import *
from eng import _D
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def flt(x,fc,k='low',o=2): return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x,axis=0).astype(np.float32)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
A='/home/claude/tuff/v6/sfx/'; X='../sfx/'; K='/home/claude/tuff/v3/dl/'
FX=dict(boom=X+'vine-boom.mp3',pipe=X+'jixaw-metal-pipe-falling-sound.mp3',bruh=X+'bruh-sound-effect-2.mp3',scratch=X+'record-scratch-sound-effect.mp3',dun=X+'dun-dun-dun-sound-effect-brass_8nFBccR.mp3',wow=X+'anime-wow-sound-effect.mp3',crick=X+'crickets-sound-effect.mp3',whoosh=X+'whoosh-sound-effect.mp3',romance=X+'romanceeeeeeeeeeeeee.mp3',among=X+'among-us-role-reveal-sound.mp3',susp=X+'suspense-sound-effect.mp3',cam=X+'camera-shutter-sound-effect.mp3',bong=X+'taco-bell-bong-sfx.mp3',heart=X+'heartbeat.mp3',
 big=K+'mk_788-preview.mp3',hit=K+'mk_498.wav',riser=K+'mk_632.wav',whoosh2=K+'mk_1490.wav',type=K+'mk_1387.wav',
 smash=A+'item_mace_smash_ground_heavy.ogg',burst=A+'entity_wind_charge_wind_burst1.ogg',bell=A+'block_bell_bell_use01.ogg',totem=A+'item_totem_use_totem.ogg')
_c={}
def fx(n):
    if n not in _c:
        x=load(FX[n]); j=np.where(np.abs(x).max(1)>.02*np.abs(x).max())[0]; x=x[max(0,j[0]-48):j[-1]+1]; r=x[:int(SR*.6)]; g=10**(-17/20)/np.sqrt((r**2).mean()+1e-9); x*=min(g,.95/np.abs(x).max()*1.6)
        if n=='riser': e=np.sqrt(np.convolve((x**2).mean(1),np.ones(4800)/4800,'same')); pk=int(e.argmax()); x=x[max(0,pk-int(1.6*SR)):pk]*np.linspace(.1,1,min(pk,int(1.6*SR)),dtype=np.float32)[:,None]
        _c[n]=np.tanh(x)
    return _c[n]
def add(b,x,t,g=1.0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*np.float32(g)
def mix(out='mix.wav',t0=0,t1=None,stems=None):
    D=T[0]; N_=int((D+.5)*SR); Z=lambda n:np.memmap(f'/home/claude/film/cut/_{n}.f32',np.float32,'w+',shape=(N_,2)); game,vo,sx,mu=(Z(n) for n in('game','vo','sfx','mus')); act=np.zeros(N_,np.float32); nact=np.zeros(N_,np.float32)
    raw={}
    for s in SEG:
        c=s['c']
        if c not in raw: raw.clear(); raw[c]=np.fromfile(RAW+c+'.s16','<i2').reshape(-1,2).astype(np.float32)/32768
        a,b=int(s['a']/FPS*44100),int(s['b']/FPS*44100); x=raw[c][a:b]
        if len(x)>64 and s['vol']>0:
            if s['sp']!=1: k=int(len(x)/s['sp']); i=np.arange(k)*s['sp']; x=np.stack([np.interp(i,np.arange(len(x)),x[:,q]) for q in(0,1)],1).astype(np.float32)
            y=resample_poly(x,160,147,axis=0).astype(np.float32); f=min(480,len(y)//3); y[:f]*=np.linspace(0,1,f,dtype=np.float32)[:,None]; y[-f:]*=np.linspace(1,0,f,dtype=np.float32)[:,None]
            if s['mute_at'] is not None: k=int(s['mute_at']*SR); y[k:]*=np.maximum(0,1-np.arange(len(y)-k)/(.06*SR)).astype(np.float32)[:,None]
            add(game,y,s['t0'],s['vol'])
        for fr,who,tx,i in clip(c).say:
            u=(fr-s['a'])/FPS/s['sp']
            if -.3<u<s['dur'] and s['vol']>0: q=int((s['t0']+max(0,u))*SR); act[q:q+int(min(VD(i),s['dur']-u)*SR)]=1
        for q in s['vo']:
            y,sr=sf.read(f'../vo/final/{q[0]}.wav',dtype='float32'); assert sr==SR; y=np.stack([y,y],1) if y.ndim==1 else y; add(vo,y,s['t0']+q[1],q[2] if len(q)>2 else 1); k=int((s['t0']+q[1])*SR); act[k:k+len(y)]=1; nact[k:k+len(y)]=1
        for n,u,g in s['sfx']: add(sx,fx(n),s['t0']+u,g)
    for tr,a,b,g,off,fi,fo in MUS:
        y=load(f'../music/{tr}.mp3')[int(off*SR):]; n=int((b-a)*SR)
        while len(y)<n: y=np.concatenate([y,y])
        y=y[:n]; y*=10**(-20/20)/np.sqrt((y**2).mean()+1e-9); k=int(fi*SR); y[:k]*=np.linspace(0,1,k,dtype=np.float32)[:,None]; k=int(fo*SR); y[-k:]*=np.linspace(1,0,k,dtype=np.float32)[:,None]; add(mu,y,a,g)
    def env(a,hold=.18,rel=.35):
        h=np.convolve(a[::48],np.ones(int(hold*1000)),'same')>0; h=h.astype(np.float32); r=np.exp(-1/(rel*1000)); q=np.exp(-1/(.04*1000)); g=np.zeros_like(h); v=0
        for i,x in enumerate(h): v=q*v+(1-q)*x if x>v else r*v+(1-r)*x; g[i]=v
        return np.repeat(g,48)[:len(a)] if len(g)*48>=len(a) else np.pad(np.repeat(g,48),(0,len(a)-len(g)*48))
    ev=env(act); en=env(nact)
    dg=(1-.62*en)[:,None]; dm=(1-.70*ev)[:,None]                      # game drops under narration, music under everyone
    B=SR*20; w=sf.SoundFile(out,'w',SR,2,'FLOAT')
    for i in range(0,N_,B):
        j=min(N_,i+B); g=np.tanh(np.asarray(game[i:j])*1.25)*.98; w.write(vo[i:j]*1.25+g*dg[i:j]+sx[i:j]*(1-.25*ev[i:j])[:,None]+mu[i:j]*dm[i:j])
    w.close()
    if stems:
        for n,bus,k in(('voice',vo,None),('game',game,dg),('sfx',sx,None),('music',mu,dm)):
            q=sf.SoundFile(f'{stems}_{n}.wav','w',SR,2,'PCM_16')
            for i in range(0,N_,B): x=np.asarray(bus[i:min(N_,i+B)]); q.write(np.clip(x*(k[i:i+len(x)] if k is not None else 1),-1,1))
            q.close()
    return D
def master(a='mix.wav',b='final.wav'):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',a,'-af','loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(o[o.rindex('{'):o.rindex('}')+1]); g=-14-float(j['input_i']); print('loudness in',j['input_i'],'peak',j['input_tp'],'range',j['input_lra'],'gain',round(g,1))
    subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-af',f'volume={g}dB,alimiter=limit=0.86:attack=4:release=80:level=false','-ar','48000','-c:a','pcm_s16le',b]); print(subprocess.run(f"ffmpeg -hide_banner -i {b} -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E 'I:|LRA:|Peak:'",shell=True,capture_output=True,text=True).stdout)
