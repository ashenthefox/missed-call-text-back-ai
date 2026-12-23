import subprocess, numpy as np, glob, json, sys
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8')
out = {}
for f in sorted(glob.glob('02/*.webm')):
    n = f.split('/')[-1][:2]
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); sr = 16000
    segs, _ = m.transcribe(y, word_timestamps=True, language='en')
    words = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    dur = len(y)/sr
    # speech coverage / gaps
    gaps = [words[i+1][1]-words[i][2] for i in range(len(words)-1)]
    # band energy over time (non-speech approx): low-band (<150Hz) transient density, high-band (>5k) transients
    fr = 512; nF = len(y)//fr
    X = np.abs(np.fft.rfft(y[:nF*fr].reshape(nF, fr)*np.hanning(fr), axis=1))
    fb = np.fft.rfftfreq(fr, 1/sr)
    low = X[:, fb<200].sum(1); mid = X[:,(fb>=200)&(fb<3000)].sum(1); hi = X[:, fb>=3000].sum(1)
    def peaks(e, k=3.0):
        d = np.diff(e, prepend=e[0]); th = d.mean()+k*d.std()
        idx = np.where(d>th)[0]; return len(idx[np.insert(np.diff(idx)>12, 0, True)]) if len(idx) else 0
    # music proxy: energy in the pauses between words (> .25s)
    pause = np.zeros(nF, bool)
    for i,g in enumerate(gaps):
        if g>.25:
            a=int(words[i][2]*sr/fr)+2; b=int(words[i+1][1]*sr/fr)-2
            if b>a: pause[a:b]=True
    rms = np.sqrt((y[:nF*fr].reshape(nF,fr)**2).mean(1))
    sp = np.zeros(nF,bool)
    for w in words: sp[int(w[1]*sr/fr):int(w[2]*sr/fr)+1]=True
    r_sp = 20*np.log10(rms[sp].mean()+1e-9); r_pa = 20*np.log10(rms[pause].mean()+1e-9) if pause.any() else None
    out[n] = dict(dur=round(dur,1), words=len(words), wps=round(len(words)/dur,2), first=words[0][1] if words else None,
        last_end=round(dur-words[-1][2],2) if words else None, hook=' '.join(w[0] for w in words[:12]),
        end=' '.join(w[0] for w in words[-8:]), maxgap=round(max(gaps),2) if gaps else 0, gaps_over_3=sum(g>.3 for g in gaps),
        lowhits=peaks(low), hihits=peaks(hi), speech_db=round(r_sp,1), pause_db=None if r_pa is None else round(r_pa,1),
        lowhit_times=[round(float(i*fr/sr),1) for i in np.where(np.diff(low,prepend=low[0])>np.diff(low).mean()+4*np.diff(low).std())[0]][:12])
    print(n, out[n]['dur'], out[n]['wps'], out[n]['first'], out[n]['pause_db'], out[n]['speech_db'], out[n]['lowhits'], '|', out[n]['hook'], flush=True)
json.dump(out, open('out/audio.json','w'), indent=1, default=float)
