import numpy as np, librosa, soundfile as sf, json
def prof(path, segs, label):
    y, sr = sf.read(path); y = y.mean(1) if y.ndim > 1 else y
    if sr != 16000: y = librosa.resample(y, orig_sr=sr, target_sr=16000); sr = 16000
    out = []
    for a, b in segs:
        s = y[int(a*sr):int(b*sr)]
        f0, vf, vp = librosa.pyin(s, fmin=75, fmax=420, sr=sr, frame_length=1024, hop_length=160, fill_na=None)
        m = (vp > 0.85) & ~np.isnan(f0); out.append(f0[m])
    f = np.concatenate(out); 
    # octave-fold check via histogram in semitones
    st = 12*np.log2(f/100)
    h, e = np.histogram(st, bins=np.arange(-6, 38, 1))
    print(label, 'n', len(f), 'median %.0f Hz p10 %.0f p90 %.0f' % (np.median(f), np.percentile(f,10), np.percentile(f,90)), 'semitone spread (p90-p10) %.1f' % (np.percentile(st,90)-np.percentile(st,10)))
    top = np.argsort(h)[::-1][:4]; print('  histogram peaks (Hz):', [int(100*2**((e[i]+.5)/12)) for i in top])
    # spectral: tilt, centroid, band energy of voiced speech
    S = np.abs(librosa.stft(np.concatenate([y[int(a*sr):int(b*sr)] for a,b in segs]), n_fft=1024))**2; fr = librosa.fft_frequencies(sr=sr, n_fft=1024)
    P = S.mean(1); tot = P.sum()
    bands = [(80,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]
    print('  band energy %:', {f'{a}-{b}': round(100*P[(fr>=a)&(fr<b)].sum()/tot,1) for a,b in bands}, 'centroid %.0f' % (np.sum(fr*P)/tot))
    return f
# Gelo: S1 segment with strong voice, S2, S4 (cut time s)
segs=[(10,40),(130,160),(400,430),(500,530)]
prof('g16.wav', segs, 'GELO')
prof('/home/claude/work/vo_sit/vo.wav', [(0,60)], 'MINE (chatterbox)')
