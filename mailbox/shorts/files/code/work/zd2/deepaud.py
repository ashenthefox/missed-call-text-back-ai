import subprocess, sys, glob, json, numpy as np, librosa
from faster_whisper import WhisperModel
n = sys.argv[1]; f = glob.glob(f'in/{n}-*.webm')[0]; sr = 22050
raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
y = np.frombuffer(raw, np.float32).copy(); dur = len(y)/sr
m = WhisperModel('small.en', device='cpu', compute_type='int8')
y16 = librosa.resample(y, orig_sr=sr, target_sr=16000)
segs, _ = m.transcribe(y16, word_timestamps=True, language='en', beam_size=3)
S = []; W = []
for s in segs:
    S.append((round(s.start,2), round(s.end,2), s.text.strip()))
    for w in s.words: W.append((w.word.strip(), round(w.start,2), round(w.end,2)))
hop = 512; yh, yp = librosa.effects.hpss(y)
rms = librosa.feature.rms(y=y, hop_length=hop)[0]; t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
sp = np.zeros(len(rms), bool)
for w in W: sp[(t >= w[1]) & (t <= w[2])] = True
db = lambda x: float(20*np.log10(x+1e-9))
# per-second loudness curve
secs = int(dur); loud = [round(db(np.sqrt((y[int(i*sr):int((i+1)*sr)]**2).mean())),1) for i in range(secs)]
# percussive onsets (impacts) vs harmonic energy
po = librosa.onset.onset_strength(y=yp, sr=sr, hop_length=hop); onf = librosa.onset.onset_detect(onset_envelope=po, sr=sr, hop_length=hop, backtrack=False, delta=0.6)
ot = librosa.frames_to_time(onf, sr=sr, hop_length=hop)
starts = np.array([w[1] for w in W]) if W else np.array([0.0])
hits = [dict(t=round(float(x),2), level=round(db(rms[min(len(rms)-1,int(x*sr/hop))]),1), near_word=bool(np.min(np.abs(starts-x)) < .1), in_gap=bool(not sp[min(len(sp)-1,int(x*sr/hop))])) for x in ot]
# gaps: noise/bed level vs speech
gaps = [(W[i][2], W[i+1][1]) for i in range(len(W)-1) if W[i+1][1]-W[i][2] > .3]
glev = [db(np.sqrt((y[int(a*sr):int(b*sr)]**2).mean())) for a, b in gaps if b-a > .3]
# tonal bed in gaps: chroma flatness (music = stable chroma)
bed = []
for a, b in gaps:
    seg = y[int(a*sr):int(b*sr)]
    if len(seg) > sr*.35:
        c = librosa.feature.chroma_stft(y=seg, sr=sr, n_fft=2048); bed.append(float(np.abs(c.max(0)-c.mean(0)).mean()))
# spectral centroid of speech vs overall -> brightness of the mix; head/tail silence
head = db(np.sqrt((y[:int(.15*sr)]**2).mean())); tail = db(np.sqrt((y[-int(.15*sr):]**2).mean()))
tempo = float(librosa.beat.beat_track(y=yh, sr=sr)[0]) if dur > 5 else 0
cent = float(librosa.feature.spectral_centroid(y=y, sr=sr).mean())
pitch = librosa.yin(y16[:16000*40], fmin=70, fmax=300, sr=16000); vf = pitch[(pitch > 75) & (pitch < 290)]
json.dump(dict(dur=round(dur,1), segments=S, words=W, loud_per_sec=loud, hits=hits, gap_db=[round(g,1) for g in glev], speech_db=round(db(np.sqrt((y[np.repeat(sp, hop)[:len(y)] if len(np.repeat(sp,hop))>=len(y) else np.pad(np.repeat(sp,hop),(0,len(y)-len(np.repeat(sp,hop))))]**2).mean())),1),
    chroma_stability=round(float(np.mean(bed)),3) if bed else None, head_db=round(head,1), tail_db=round(tail,1), tempo=round(tempo,0), centroid=round(cent), voice_f0_med=round(float(np.median(vf))) if len(vf) else None, voice_f0_sd=round(float(np.std(vf))) if len(vf) else None), open(f'out/{n}_aud.json','w'))
print(n, 'aud', len(W), 'words', len(hits), 'hits', flush=True)
