import numpy as np, json, librosa
from librosa.feature.rhythm import tempo as _tempo
from scipy.io import wavfile
sr,x=wavfile.read('gelo44.wav'); m=x.astype(np.float32).mean(1)/32768; y16=librosa.resample(m,orig_sr=sr,target_sr=16000); np.save('y16.npy',y16)
t=json.load(open('/home/claude/work/gelo/tr.json')); W=[(w[0]-14.3,w[1]-14.3,w[2]) for s in t for w in s['w']]; ws=np.array([w[0] for w in W]); we=np.array([w[1] for w in W])
S2=np.abs(librosa.stft(y16,n_fft=1024,hop_length=160)); fr=librosa.fft_frequencies(sr=16000,n_fft=1024); tf=np.arange(S2.shape[1])*0.01
oenv=librosa.onset.onset_strength(y=y16,sr=16000,hop_length=160)
tp=_tempo(onset_envelope=oenv,sr=16000,hop_length=160,aggregate=None); print('tempo (bpm) median %.1f p10-p90'%np.median(tp),np.percentile(tp,[10,90]).round(1))
cuts=np.array(json.load(open('pace.json'))['cuts_t']); hf_db=10*np.log10(S2[(fr>=3000)&(fr<7500)].sum(0)+1e-9)
def win(a,b): return hf_db[(tf>=a)&(tf<b)]
def burst(c): return win(c,c+0.20).max()-np.median(win(c-0.8,c-0.2))
bc=np.array([burst(c) for c in cuts if 1<c<650]); rng=np.random.default_rng(2); br=np.array([burst(c) for c in rng.uniform(2,650,600)])
print('HF burst dB after cut: cuts median %.1f p75 %.1f | random median %.1f p75 %.1f'%(np.median(bc),np.percentile(bc,75),np.median(br),np.percentile(br,75)))
print('cuts with >=6 dB HF burst %.0f%% vs random %.0f%%'%((bc>=6).mean()*100,(br>=6).mean()*100))
# broadband onset at cuts (any SFX / pop)
def on(c): return oenv[(tf>=c-0.02)&(tf<c+0.15)].max()
oc=np.array([on(c) for c in cuts if 1<c<650]); orr=np.array([on(c) for c in rng.uniform(2,650,600)]); print('onset strength at cuts median %.1f vs random %.1f ; ratio %.2f'%(np.median(oc),np.median(orr),np.median(oc)/np.median(orr)))
# f0 via pyin on 40 speech windows
starts=rng.choice(np.where((ws>5)&(ws<640))[0],40,replace=False); f0s=[];per_phrase_std=[]
for k in starts:
    a=ws[k]; seg=y16[int(a*16000):int((a+2.5)*16000)]
    f,vf,vp=librosa.pyin(seg,fmin=70,fmax=500,sr=16000,frame_length=1024,hop_length=320)
    v=f[vf&(vp>0.6)]; 
    if len(v)>20: f0s.append(v); per_phrase_std.append(np.std(12*np.log2(v/np.median(v))))
a=np.concatenate(f0s); print('f0 median %.0f Hz ; p5-p95 %.0f-%.0f Hz ; range %.1f semitones ; within-2.5s std %.2f semitones (median over windows) ; voiced frames %d'%(np.median(a),*np.percentile(a,[5,95]),12*np.log2(np.percentile(a,95)/np.percentile(a,5)),np.median(per_phrase_std),len(a)))
