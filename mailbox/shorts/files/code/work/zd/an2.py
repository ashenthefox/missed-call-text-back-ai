import subprocess, numpy as np, glob, json
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8'); out = {}
for f in sorted(glob.glob('*.webm')):
    n = f[:2]
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); sr = 16000
    segs, _ = m.transcribe(y, word_timestamps=True, language='en')
    W = [(w.word.strip(), round(w.start,2), round(w.end,2)) for s in segs for w in s.words]
    fr = 320; nF = len(y)//fr
    X = np.abs(np.fft.rfft(y[:nF*fr].reshape(nF, fr)*np.hanning(fr), axis=1)); fb = np.fft.rfftfreq(fr, 1/sr)
    bands = {'low': X[:, fb<250].sum(1), 'hi': X[:, fb>=4000].sum(1)}
    sp = np.zeros(nF, bool)
    for w in W: sp[int(w[1]*sr/fr):int(w[2]*sr/fr)+1] = True
    hits = {}
    for k, e in bands.items():
        e = np.convolve(e, np.ones(3)/3, 'same'); d = np.diff(e, prepend=e[0]); th = d.mean()+3.5*d.std()
        idx = np.where(d > th)[0]; keep = idx[np.insert(np.diff(idx) > 8, 0, True)] if len(idx) else idx
        hits[k] = [round(float(i*fr/sr),2) for i in keep]
    # for each hit: is it inside speech (voice-driven) or in a gap (pure sfx)? offset to nearest word start
    starts = np.array([w[1] for w in W]) if W else np.array([0])
    summ = {}
    for k, hs in hits.items():
        gap = [h for h in hs if not sp[min(int(h*sr/fr), nF-1)]]
        near = [float(np.min(np.abs(starts-h))) for h in hs]
        summ[k] = dict(n=len(hs), in_gap=len(gap), near_word=sum(x < .12 for x in near))
    # music: spectral flatness-free proxy = steady low-mid energy in gaps vs in speech
    rms = np.sqrt((y[:nF*fr].reshape(nF, fr)**2).mean(1))
    gapm = ~sp; 
    out[n] = dict(words=W, hits=hits, summ=summ, gap_rms_db=round(float(20*np.log10(rms[gapm].mean()+1e-9)),1), speech_rms_db=round(float(20*np.log10(rms[sp].mean()+1e-9)),1),
                  dyn_p95_p50=round(float(20*np.log10(np.percentile(rms,95)/(np.percentile(rms,50)+1e-9))),1))
    print(n, summ, out[n]['gap_rms_db'], out[n]['speech_rms_db'], flush=True)
json.dump(out, open('out/audio2.json','w'), default=float)
