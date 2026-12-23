import numpy as np, librosa, soundfile as sf
def load(p):
    y, sr = sf.read(p); y = y.mean(1) if y.ndim > 1 else y
    return (librosa.resample(y, orig_sr=sr, target_sr=16000) if sr != 16000 else y)
def run(path, segs, label):
    y = np.concatenate([load(path)[int(a*16000):int(b*16000)] for a, b in segs]); sr = 16000
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=160))**2; fr = librosa.fft_frequencies(sr=sr, n_fft=1024)
    e = S.sum(0); hi = e >= np.percentile(e, 60); lo = e <= np.percentile(e, 8)
    Pv = S[:, hi].mean(1) - S[:, lo].mean(1); Pv = np.maximum(Pv, 1e-12); tot = Pv.sum()
    bands = [(80,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]
    print(label, 'voice-minus-bed band energy %:', {f'{a}-{b}': round(100*Pv[(fr>=a)&(fr<b)].sum()/tot,1) for a,b in bands}, 'centroid %.0f' % (np.sum(fr*Pv)/tot))
    snr = 10*np.log10(S[:, hi].mean()/max(S[:, lo].mean(),1e-12)); print('  loud-frame vs bed-frame ratio %.1f dB' % snr)
    f0, vf, vp = librosa.pyin(y, fmin=80, fmax=450, sr=sr, frame_length=1024, hop_length=160, fill_na=np.nan)
    m = hi[:len(f0)] & (vp[:len(hi)] > 0.5) & ~np.isnan(f0); f = f0[m]
    st = 12*np.log2(f/100); print('  pitch n', len(f), 'median %.0f p10 %.0f p90 %.0f Hz' % (np.median(f), np.percentile(f,10), np.percentile(f,90)))
    h, ed = np.histogram(f, bins=np.arange(80, 460, 20)); print('  hist', {int(ed[i]): int(h[i]) for i in range(len(h)) if h[i] > 0.04*h.sum()})
    # loudness dynamics of voiced frames
    r = 10*np.log10(e[hi]+1e-12); print('  loud-frame level std %.1f dB, p10-p90 %.1f dB' % (r.std(), np.percentile(r,90)-np.percentile(r,10)))
run('g16.wav', [(10,70),(130,190),(400,460),(500,560)], 'GELO')
run('/home/claude/work/vo_sit/vo.wav', [(0,60)], 'MINE')
