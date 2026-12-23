import json,soundfile as sf,numpy as np,librosa,re,os
exec(open('/home/claude/myth/src/vo_ref.py').read().split('T="Listen')[0])
V='/home/claude/myth/vo/'; L=json.load(open(V+'lines.json')); main={'A','Garrick','KingVarro','SableKnight','notpip','Oddly','Nobody'}; out={}
for i,(n,t) in L.items():
    w=n.rstrip('!')
    if w in main: continue
    v,s,p,l=C[w]; txt=t; a,sr=k.create(txt,voice=v,speed=s*1.04,lang=l); a=a.astype(np.float32); a=librosa.effects.pitch_shift(a,sr=sr,n_steps=p) if p else a
    f=240; e=np.sqrt((a[:len(a)//f*f].reshape(-1,f)**2).mean(1)); on=np.where(e>e.max()*.03)[0]; a=a[max(0,on[0]*f-480):on[-1]*f+1800]
    sf.write(V+f'raw/{i}.wav',a/abs(a).max()*.85,sr); out[i]=dict(n=n,t=t,heard='kokoro',err=0,dur=round(len(a)/sr,2),take=0)
J=json.load(open(V+'log.json')); J.update(out); json.dump(J,open(V+'log.json','w'),indent=0); print(len(out))
