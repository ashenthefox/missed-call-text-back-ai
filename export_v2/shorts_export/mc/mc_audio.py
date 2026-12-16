"""Mix: voice (-16 LUFS) + soft piano bed ~6 dB under + door SFX synced to shots.json -> mix.wav (48k stereo, loudnorm to -14 LUFS / -1.5 dBTP).
usage: mc_audio.py <vo_dir> <out_wav>"""
import sys, json, os, subprocess, numpy as np, soundfile as sf
vo_dir, out = sys.argv[1], sys.argv[2]; SR = 48000; rng = np.random.default_rng(5)
FPS = 30
shots = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.json'))); by = {s['line']: s for s in shots}
total = shots[-1]['t1']
vo, sr = sf.read(os.path.join(vo_dir, 'vo.wav'), always_2d=False)
if vo.ndim > 1: vo = vo.mean(1)
assert sr == SR, sr
N = int(total * SR) + SR // 4
def pad(a, n): return np.pad(a, (0, max(0, n - len(a))))[:n]
vo = pad(vo, N)

def env(n, a=.004, d=1.0):
    t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def note(f, dur=1.6, vol=.3):
    t = np.arange(int(dur * SR)) / SR; y = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .12 * np.sin(2 * np.pi * 3 * f * t)
    return vol * y * env(len(t), .006, .55)
# bed: pentatonic arpeggio in C + slow bass, ~84 bpm
bed = np.zeros(N); beat = 60 / 84.0; scale = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25]
prog = [[0, 2, 3, 5], [0, 2, 4, 5], [1, 3, 4, 6], [0, 2, 3, 7]]; k = 0; t = 0.2
while t < total:
    bar = prog[(k // 8) % 4]; idx = bar[[0, 1, 2, 1, 3, 2, 1, 0][k % 8]]
    s = int(t * SR); n = note(scale[idx] * (1 if k % 16 < 8 else 1.0), 1.8, .25); bed[s:s + len(n)] += n[:max(0, min(len(n), N - s))] if s < N else 0
    if k % 8 == 0:
        b = note(65.41 if (k // 8) % 2 == 0 else 98.0, 3.2, .35); e = min(len(b), N - s); bed[s:s + e] += b[:e]
    k += 1; t += beat / 2
# lowpass-ish smoothing + stereo
def lp(x, c=.12):
    y = np.zeros_like(x); a = 0.0
    for i in range(len(x)): a += c * (x[i] - a); y[i] = a
    return y
bed = np.convolve(bed, np.ones(6) / 6, mode='same')
def measure(x):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:print_format=json', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    txt = p.stderr.decode(); j = json.loads(txt[txt.rfind('{'):]); return float(j['input_i'])
li_vo, li_bed = measure(vo), measure(bed)
bed *= 10 ** ((li_vo - 6.0 - li_bed) / 20)
# sfx
def thump(f0=95, dur=.18, vol=.9):
    t = np.arange(int(dur * SR)) / SR; y = np.sin(2 * np.pi * (f0 + 60 * np.exp(-t * 30)) * t) * np.exp(-t / .05)
    z = rng.standard_normal(len(t)) * np.exp(-t / .012) * .5; z = np.convolve(z, np.ones(8) / 8, 'same'); return vol * (y + z)
def creak(dur=.9, vol=.18):
    t = np.arange(int(dur * SR)) / SR; f = 170 + 120 * np.sin(np.pi * t / dur) + 14 * np.sin(2 * np.pi * 9 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1; saw = np.convolve(saw, np.ones(5) / 5, 'same'); return vol * saw * np.sin(np.pi * t / dur) ** 2
def place(x, t0, g=1.0):
    s = int(t0 * SR); e = min(N, s + len(x))
    if s < N and e > s: sfx[s:e] += g * x[:e - s]
sfx = np.zeros(N)
sn = by['night']; mid = (sn['t0'] + sn['t1']) / 2
for i, tk in enumerate(np.arange(mid + .1, sn['t1'] - .2, .42)): place(thump(120 - 6 * (i % 2), .16, .7), tk)
place(thump(70, .5, 1.1), by['lock']['t0'] + .02); place(thump(150, .2, .6), by['lock']['t0'] + .6)
sm = by['mid']
for i, tk in enumerate(np.arange(sm['t0'] + .3, sm['t1'] - .3, .31)): place(thump(135, .1, .35), tk)
place(creak(1.0), by['open']['t0'] + .05); place(creak(.8, .14), by['they']['t0'] + .2); place(creak(.9, .12), by['broke']['t0'] + .05)
for key in ('hook', 'g1', 'g4'): place(creak(.5, .08), by[key]['t0'] + .25)
mix = vo + bed + sfx * 0.55
mix = np.stack([mix, mix], 1).astype(np.float32); tmp = out + '.tmp.wav'; sf.write(tmp, mix, SR)
# two-pass loudnorm to -14 LUFS / -1.5 dBTP
p = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-2:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True)
txt = p.stderr.decode(); j = json.loads(txt[txt.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-2:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
      "alimiter=limit=0.84:level=false")
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), out], check=True); os.remove(tmp)
print('voice LUFS', round(li_vo, 1), 'bed target', round(li_vo - 6, 1), 'out', out, round(total, 1), 's')
