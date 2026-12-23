import numpy as np, json, librosa
from scipy.io import wavfile
sr,x=wavfile.read('gelo44.wav'); x=x.astype(np.float32)/32768; L,R=x[:,0],x[:,1]
print('true-ish sample peak dBFS',round(20*np.log10(np.abs(x).max()),2),'| L/R corr',round(float(np.corrcoef(L[::10],R[::10])[0,1]),3),'| side/mid RMS dB',round(20*np.log10(np.sqrt(((L-R)/2)**2).mean()/np.sqrt(((L+R)/2)**2).mean()+1e-9),1))
m=((L+R)/2); y16=librosa.resample(m,orig_sr=sr,target_sr=16000)
t=json.load(open('/home/claude/work/gelo/tr.json')); W=[(w[0]-14.3,w[1]-14.3,w[2]) for s in t for w in s['w']]
ws=np.array([w[0] for w in W]); we=np.array([w[1] for w in W])
S=[('S1',0.3,116.4),('S2',118.3,252.8),('S3',257.8,377.2),('S4',377.3,486.4),('S5',487.0,600.0),('S6',607.3,648.0)]
print('--- speech rate / pauses')
for n,a,b in S:
    k=(ws>=a)&(ws<b); nw=k.sum(); act=(we[k]-ws[k]).sum(); print(n,'words',nw,'words/s over story %.2f'%(nw/(b-a)),'| voiced-word time share %.0f%%'%(act/(b-a)*100))
g=ws[1:]-we[:-1]; g=g[(g>=0)&(g<3)]
print('inter-word gaps: median %.2f s p90 %.2f ; gaps>0.25s: %d (%.1f per 10 s) ; >0.5s: %d'%(np.median(g),np.percentile(g,90),(g>0.25).sum(),(g>0.25).sum()/655.9*10,(g>0.5).sum()))
ph=[(s['e']-s['s'],len(s['w'])) for s in t if len(s['w'])>=3 and s['e']-s['s']>0.5]; r=np.array([n/d for d,n in ph]); print('phrase-level words/s (phrases>=3 words): mean %.2f p10 %.2f p90 %.2f ; n=%d'%(r.mean(),*np.percentile(r,[10,90]),len(r)))
# phrase gaps
pg=np.array([t[i+1]['s']-t[i]['e'] for i in range(len(t)-1)]); pg=pg[(pg>=0)&(pg<4)]; print('gap between phrases: median %.2f s mean %.2f p10 %.2f p90 %.2f'%(np.median(pg),pg.mean(),*np.percentile(pg,[10,90])))
# loudness of voice vs bed (50ms RMS on 16k mono)
hop=800; rms=np.sqrt(np.maximum(1e-12,np.convolve(y16**2,np.ones(hop)/hop,'same')))[::hop]; db=20*np.log10(rms+1e-9); tt=np.arange(len(db))*0.05
vm=np.zeros(len(db),bool)
for a,b in zip(ws,we): vm[(tt>=a+0.03)&(tt<=b-0.03)]=True
gm=np.zeros(len(db),bool)
for a,b in zip(we[:-1],ws[1:]):
    if b-a>0.32: gm[(tt>=a+0.1)&(tt<=b-0.05)]=True
print('RMS dBFS (mono) voice windows: median %.1f ; gap(bed-only) windows: median %.1f ; bed-only windows count %d -> voice minus bed = %.1f dB'%(np.median(db[vm]),np.median(db[gm]),gm.sum(),np.median(db[vm])-np.median(db[gm])))
# bed vs story (bed level stability)
for n,a,b in S[:5]:
    k=gm&(tt>=a)&(tt<b); print(n,'bed median dB %.1f  voice median %.1f'%(np.median(db[k]),np.median(db[vm&(tt>=a)&(tt<b)])))
# spectral centroid & tempo of bed
S2=np.abs(librosa.stft(y16,n_fft=1024,hop_length=160)); fr=librosa.fft_frequencies(sr=16000,n_fft=1024); tf=np.arange(S2.shape[1])*0.01
cen=(S2*fr[:,None]).sum(0)/(S2.sum(0)+1e-9); gmask=np.interp(tf,tt,gm.astype(float))>0.5; vmask=np.interp(tf,tt,vm.astype(float))>0.5
print('spectral centroid Hz: voice windows median %.0f ; bed-only median %.0f'%(np.median(cen[vmask]),np.median(cen[gmask])))
bands=[(0,100),(100,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]; P=(S2**2).mean(1); tot=P.sum()
print('long-term spectrum share by band:',{f'{a}-{b}':round(P[(fr>=a)&(fr<b)].sum()/tot*100,1) for a,b in bands})
oenv=librosa.onset.onset_strength(y=y16,sr=16000,hop_length=160); 
tempo=librosa.feature.rhythm.tempo(onset_envelope=oenv,sr=16000,hop_length=160,aggregate=None); print('tempo estimate median %.1f bpm; p10-p90'%np.median(tempo),np.percentile(tempo,[10,90]).round(1))
# SFX at cuts: HF burst
cuts=np.array(json.load(open('pace.json'))['cuts_t']); hf=S2[(fr>=3000)&(fr<7500)].sum(0); hf_db=10*np.log10(hf+1e-9)
def win(a,b): return hf_db[(tf>=a)&(tf<b)]
def burst(c): 
    after=win(c,c+0.20).max(); before=np.median(win(c-0.8,c-0.2)); return after-before
bc=np.array([burst(c) for c in cuts if 1<c<650]); rng=np.random.default_rng(2); br=np.array([burst(c) for c in rng.uniform(2,650,600)])
print('HF(3-7.5k) burst after cut (dB over preceding median): cuts median %.1f p75 %.1f ; random times median %.1f p75 %.1f'%(np.median(bc),np.percentile(bc,75),np.median(br),np.percentile(br,75)))
print('cuts with >=6 dB HF burst: %.0f%%  vs random %.0f%%'%((bc>=6).mean()*100,(br>=6).mean()*100))
np.save('y16.npy',y16)
