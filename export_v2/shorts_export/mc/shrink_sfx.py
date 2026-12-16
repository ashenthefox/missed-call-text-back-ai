"""SFX track for the shrink short. usage: python3 shrink_sfx.py shots_blink.json total_s out.wav"""
import json, sys, numpy as np, wave
SR = 48000
shots = {s['line']: s for s in json.load(open(sys.argv[1]))}; T = float(sys.argv[2]); out = np.zeros(int((T + 1) * SR))
def put(t, y, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(out): return
    n = min(len(y), len(out) - i); out[i:i + n] += y[:n] * g
def sweep(f0, f1, d, g=.5, wob=0):
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + .35 * np.sin(2 * ph); env = np.minimum(1, t / .01) * np.exp(-t * 4.0 / d); return y * env * g
def thump(d=.5, g=.8):
    t = np.arange(int(d * SR)) / SR; f = 70 * np.exp(-t * 6) + 35; ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.exp(-t * 7) * g
def rumble(d, g=.5):
    n = np.random.RandomState(3).randn(int(d * SR)); k = np.ones(220) / 220; y = np.convolve(n, k, 'same'); t = np.arange(len(y)) / SR
    return y * 6 * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .4) * g
def ev(line, cam, off): s = shots[line]; return s['cuts'][cam] + off
ev_shrink = [('hook', 1, .75), ('g1', 0, .9), ('broke', 1, .55), ('thu', 1, .5), ('mayor', 2, .3), ('cta', 1, 1.0), ('crowd', 0, 0.0)]
for (l, c, o) in ev_shrink: t = ev(l, c, o); put(t, sweep(900, 140, .5, .55)); put(t + .02, thump(.35, .3))
t = ev('plop', 0, .35); put(t, sweep(180, 1100, .9, .5)); put(t + .9, sweep(1100, 1500, .25, .3))
for l, c, o, d in (('step', 0, 0, 2.2), ('mid', 0, .5, 3.2), ('mid', 1, 0, 2.4), ('they', 1, 0, 2.0)): put(ev(l, c, o), rumble(d, .45))
put(ev('step', 1, .0), thump(.7, .9)); put(ev('mid', 1, 1.5), thump(.9, .9))
put(ev('epi', 1, .5), sweep(700, 1400, .2, .3)); put(ev('epi', 1, .75), sweep(1000, 1800, .25, .25))
pk = np.abs(out).max(); out = out / max(pk, 1e-6) * .6
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print('sfx ok', len(out) / SR)
