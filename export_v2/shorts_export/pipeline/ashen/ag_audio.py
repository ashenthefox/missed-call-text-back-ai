"""Original synthesized audio for ashen_gravity (10.4 s loop, 24 beats). No samples, no commercial music. usage: ag_audio.py out.wav"""
import sys, wave, numpy as np
SR = 48000; D = 10.4; N = int(SR * D); rng = np.random.default_rng(7)
out = np.zeros(N, dtype=np.float64)
def add(t, x, g=1.0):
    i = int(t * SR)
    if i >= N: return
    x = x[: N - i]; out[i:i + len(x)] += x * g
def env(n, a=0.002, d=0.2): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def sine(f, dur, d=0.2, sweep=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f * np.exp(-sweep * t) if sweep else f * np.ones(n); ph = 2 * np.pi * np.cumsum(fr) / SR; return np.sin(ph) * env(n, 0.002, d)
def noise(dur, lo=0, hi=SR / 2):
    n = int(dur * SR); x = rng.standard_normal(n); X = np.fft.rfft(x); fq = np.fft.rfftfreq(n, 1 / SR); X[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X, n)
def kick():
    a = sine(52, 0.35, 0.12, sweep=9); b = sine(160, 0.05, 0.02, sweep=30) * 0.4; a[: len(b)] += b; return a
hat = lambda: noise(0.06, 6000, 16000) * env(int(0.06 * SR), 0.001, 0.02) * 0.30
def snare():
    a = noise(0.18, 1500, 9000) * env(int(0.18 * SR), 0.001, 0.07) * 0.5; b = sine(190, 0.12, 0.05) * 0.3; a[: len(b)] += b; return a
def bass(f, dur=0.22): n = int(dur * SR); t = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * env(n, 0.004, 0.12) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5 * env(n, 0.004, 0.2)
bpm = 24 * 60 / D; B = 60 / bpm
notes = [55.0, 55.0, 65.4, 55.0, 82.4, 73.4, 65.4, 55.0]
for k in range(24):
    t = k * B
    if t < 7.3 or t >= 9.3:
        if k % 2 == 0: add(t, kick(), 0.9)
        if k % 4 == 2: add(t, snare(), 0.55)
        add(t + B / 2, hat(), 0.8); add(t, hat(), 0.5)
        add(t, bass(notes[k % 8]), 0.9)
# --- sfx
for i, t in enumerate(np.arange(0.18, 1.2, 0.4)): add(t, noise(0.05, 400, 2500) * env(int(0.05 * SR), 0.001, 0.02) * 0.6, 0.6)   # footsteps
add(1.12, sine(520, 0.3, 0.15, sweep=2) * 0.45, 0.6)                                       # tiny "oh" on step-off
t = np.arange(int(0.8 * SR)) / SR; add(2.9, np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-1.3 * t) + 300 * np.sin(18 * t)) / SR) * env(len(t), 0.01, 0.5) * 0.45, 0.8)   # duck falling
for tt in (3.95, 4.15): add(tt, noise(0.30, 900, 5200) * env(int(0.30 * SR), 0.05, 0.12) * 0.5, 0.8)                                    # sip
add(4.8, noise(0.55, 30, 180) * env(int(0.55 * SR), 0.2, 0.5) * 1.2, 0.9)                                                          # rumble
n = int(2.1 * SR); tt = np.arange(n) / SR; add(5.3, noise(2.1, 200, 6000) * (tt / 2.1) ** 1.5 * np.exp(-((tt - 2.0) ** 2) * 2) * 0.7, 0.9)    # whoosh up
t = np.arange(int(1.4 * SR)) / SR; add(5.6, np.sin(2 * np.pi * np.cumsum(500 + 1100 * t) / SR) * env(len(t), 0.02, 0.9) * 0.3, 0.7)      # duck rising
add(7.33, noise(0.07, 2000, 9000) * 0.6, 0.8)                                                                                         # record-scratch tick
add(7.40, sine(48, 1.4, 0.7, sweep=1.5) * 1.3, 1.0); add(7.40, noise(0.25, 60, 400) * env(int(0.25 * SR), 0.001, 0.1) * 0.6, 0.8)    # bass drop
add(8.2, sine(1200, 0.12, 0.05) * 0.25, 0.5)                                                                                          # glint
add(9.30, noise(0.6, 300, 7000) * np.linspace(1, 0.2, int(0.6 * SR)) * 0.6, 0.8)                                                      # whoosh down
add(9.90, sine(46, 0.5, 0.18, sweep=2) * 1.4, 1.0); add(9.90, noise(0.2, 80, 900) * env(int(0.2 * SR), 0.001, 0.08) * 0.7, 0.8)      # landing thud
out = np.tanh(out * 0.9)
pk = np.max(np.abs(out)); out = out / pk * 0.92
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("ok", D, "s", "bpm", round(bpm, 2))
