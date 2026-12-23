import numpy as np,soundfile as sf,librosa,json,re
y,sr=sf.read('g16.wav',dtype='float32'); y=y.mean(1) if y.ndim>1 else y
t=json.load(open('/home/claude/work/gelo/tr.json'))
for s in t: s['s']-=14.3; s['e']-=14.3
hop=160; rms=librosa.feature.rms(y=y,frame_length=640,hop_length=hop)[0]; db=20*np.log10(rms+1e-6)
f0=librosa.yin(y,fmin=70,fmax=500,sr=sr,frame_length=1024,hop_length=hop)
sp=np.zeros(len(db),bool)
for s in t: sp[int(s['s']*100):int(s['e']*100)+1]=True
print('speech frames %.0f%%'%(100*sp.mean()))
spl=np.percentile(db[sp],50); gl=np.percentile(db[~sp],[10,50,90]); print('speech median %.1f dB; non-speech p10/50/90 %s -> bed is %.0f dB under voice'%(spl,gl.round(1),spl-gl[1]))
rows=[]
for s in t:
    a,b=int(s['s']*100),int(s['e']*100)+1; seg=db[a:b]
    if len(seg)<6: rows.append(None); continue
    v=seg>np.percentile(seg,35)
    ff=f0[a:b][v]; ff=ff[(ff>75)&(ff<480)]
    if len(ff)<5: rows.append(None); continue
    st=12*np.log2(ff/100); w=len(re.findall(r"[A-Za-z0-9']+",s['t']))
    rows.append(dict(t=s['s'],txt=s['t'],loud=float(np.percentile(seg,90)),f0=float(np.median(ff)),rng=float(np.percentile(st,90)-np.percentile(st,10)),rate=w/(s['e']-s['s']),dur=s['e']-s['s']))
json.dump(rows,open('aud_rows.json','w'))
ok=[r for r in rows if r]; print(len(ok))
L=np.array([r['loud'] for r in ok]);F=np.array([r['f0'] for r in ok]);Rg=np.array([r['rng'] for r in ok]);Rt=np.array([r['rate'] for r in ok])
print('sentence loudness p90 dB: mean %.1f sd %.1f range(p5-p95) %.1f'%(L.mean(),L.std(),np.percentile(L,95)-np.percentile(L,5)))
print('f0 median Hz: mean %.0f sd %.0f (p5 %.0f p95 %.0f) ; in semitones sd %.1f'%(F.mean(),F.std(),*np.percentile(F,[5,95]),(12*np.log2(F/np.median(F))).std()))
print('within-sentence pitch range st: median %.1f p90 %.1f'%(np.median(Rg),np.percentile(Rg,90)))
print('rate sd %.2f p5 %.1f p95 %.1f'%(Rt.std(),*np.percentile(Rt,[5,95])))
