"""Gelo-style mix: voice + quiet ambient pad (no beat) 12 dB under voice, NO sfx. usage: sit_audio.py <vo_dir> <total_s> <out_wav>"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
vo_dir, total, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; SR = 48000
vo, sr = sf.read(os.path.join(vo_dir, 'vo.wav'));  vo = vo.mean(1) if vo.ndim > 1 else vo; assert sr == SR
N = int(total * SR) + SR // 4; vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
t = np.arange(N) / SR; rng = np.random.default_rng(3)
# slow minor pad: Am-F-C-G chords, 8 s each, soft sines with slow tremolo
chords = [[110, 164.81, 220, 261.63], [87.31, 130.81, 174.61, 220], [130.81, 196, 261.63, 329.63], [98, 146.83, 196, 246.94]]
bed = np.zeros(N)
for k, f0s in enumerate(chords * int(total // 32 + 2)):
    a, b = int(k * 8 * SR), min(N, int((k + 1) * 8 * SR + 2 * SR))
    if a >= N: break
    seg = np.arange(b - a) / SR; env = np.clip(seg / 2, 0, 1) * np.clip((8 + 2 - seg) / 2, 0, 1)
    for i, f in enumerate(f0s): bed[a:b] += env * np.sin(2 * np.pi * f * seg + i) * (1 + .15 * np.sin(2 * np.pi * (.17 + .03 * i) * seg))
bed = np.convolve(bed, np.ones(4) / 4, 'same')
def lufs(x, ref=-16):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:print_format=json', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    s = p.stderr.decode(); return float(json.loads(s[s.rfind('{'):])['input_i'])
lv, lb = lufs(vo), lufs(bed); bed *= 10 ** ((lv - 12.0 - lb) / 20)
mix = (vo + bed).astype(np.float32); tmp = out + '.tmp.wav'; sf.write(tmp, np.stack([mix, mix], 1), SR)
p = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1:LRA=5:print_format=json', '-f', 'null', '-'], capture_output=True)
s = p.stderr.decode(); j = json.loads(s[s.rfind('{'):])
af = f"loudnorm=I=-14:TP=-1:LRA=5:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.95:level=false"
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), out], check=True); os.remove(tmp)
print('voice', round(lv, 1), 'LUFS; bed', round(lv - 12, 1), '->', out)
