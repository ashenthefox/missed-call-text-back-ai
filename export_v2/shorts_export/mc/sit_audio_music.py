"""voice + background MUSIC (real track) under the voice, light ducking, -14 LUFS. usage: sit_audio_music.py <vo_dir> <total_s> <out_wav> [music.mp3] [db_under=13] [duck_db=3]"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
vo_dir, total, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; SR = 48000
mus = sys.argv[4] if len(sys.argv) > 4 else '/home/claude/work/music/temporex_numbers.mp3'
UNDER = float(sys.argv[5]) if len(sys.argv) > 5 else 13.0; DUCK = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0
vo, sr = sf.read(os.path.join(vo_dir, 'vo.wav')); vo = vo.mean(1) if vo.ndim > 1 else vo; assert sr == SR
N = int(total * SR) + SR // 4; vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mus, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout
m = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
if len(m) < N:  # loop with a 1 s crossfade
    cf = SR; rep = [m]
    while sum(len(x) for x in rep) - cf * (len(rep) - 1) < N: rep.append(m)
    o = rep[0]
    for x in rep[1:]:
        w = np.linspace(0, 1, cf); o = np.concatenate([o[:-cf], o[-cf:] * (1 - w) + x[:cf] * w, x[cf:]])
    m = o
m = m[:N].copy(); fi, fo = int(.3 * SR), int(1.5 * SR); m[:fi] *= np.linspace(0, 1, fi); m[-fo:] *= np.linspace(1, 0, fo)
# duck the music while the voice speaks (attack 40 ms, release 350 ms)
env = np.abs(vo); a_ = np.exp(-1 / (.04 * SR)); r_ = np.exp(-1 / (.35 * SR)); e = np.zeros(N); c = 0.0
step = 48; ev = env[:N // step * step].reshape(-1, step).max(1); es = np.zeros_like(ev)
for i, x in enumerate(ev):
    c = a_ ** step * c + (1 - a_ ** step) * x if x > c else r_ ** step * c + (1 - r_ ** step) * x; es[i] = c
gate = np.clip(es / (np.percentile(es, 90) + 1e-9), 0, 1); g = np.repeat(gate, step)[:N]; g = np.pad(g, (0, N - len(g)), mode='edge')
m *= 10 ** (-DUCK * g / 20)
def lufs(x):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:print_format=json', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    s = p.stderr.decode(); return float(json.loads(s[s.rfind('{'):])['input_i'])
lv, lm = lufs(vo), lufs(m); m *= 10 ** ((lv - UNDER - lm) / 20)
mix = (vo + m).astype(np.float32); tmp = out + '.tmp.wav'; sf.write(tmp, np.stack([mix, mix], 1), SR)
p = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1:LRA=5:print_format=json', '-f', 'null', '-'], capture_output=True)
s = p.stderr.decode(); j = json.loads(s[s.rfind('{'):])
af = f"loudnorm=I=-14:TP=-1:LRA=5:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.95:level=false"
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), out], check=True); os.remove(tmp)
print('voice', round(lv, 1), 'LUFS; music', round(lv - UNDER, 1), 'duck', DUCK, '->', out)
