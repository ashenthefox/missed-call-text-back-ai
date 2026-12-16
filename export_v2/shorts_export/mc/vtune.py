import sys, subprocess, numpy as np, soundfile as sf
src, dst, semi, lowcut, boost, lp = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
r = 2 ** (semi / 12)
sr = sf.info(src).samplerate
# pitch up keeping duration: asetrate then atempo compensation
af = f"asetrate={int(sr*r)},aresample=44100,atempo={1/r:.5f},highpass=f={lowcut}:p=2,equalizer=f=380:t=q:w=1.0:g={boost},equalizer=f=140:t=q:w=1.0:g=-4,lowpass=f={lp},lowpass=f={lp},equalizer=f=1400:t=q:w=1.0:g=3,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-16:TP=-1.5:LRA=7"
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af, "-ar", "44100", "-ac", "1", dst], check=True)
y, s = sf.read(dst); y = y if y.ndim == 1 else y.mean(1)
n = 4096; w = np.hanning(n); P = np.zeros(n // 2 + 1); fr = np.fft.rfftfreq(n, 1 / s)
for i in range(0, len(y) - n, n // 2):
    seg = y[i:i + n]
    if np.sqrt(np.mean(seg ** 2)) > 0.02: P += np.abs(np.fft.rfft(seg * w)) ** 2
bands = [(80, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 12000)]
tot = sum(P[(fr >= a) & (fr < b)].sum() for a, b in bands)
print('bands %:', [round(100 * P[(fr >= a) & (fr < b)].sum() / tot, 1) for a, b in bands], ' target [20,40,24,9.5,5,0.9]')
# median pitch via autocorr on voiced frames
est = []
for i in range(0, len(y) - 2048, 1024):
    seg = y[i:i + 2048]
    if np.sqrt(np.mean(seg ** 2)) < 0.03: continue
    ac = np.correlate(seg, seg, 'full')[2047:]; lo, hi = int(s / 400), int(s / 80); k = lo + np.argmax(ac[lo:hi])
    if ac[k] > 0.4 * ac[0]: est.append(s / k)
print('median f0', round(float(np.median(est)), 1), 'n', len(est))
