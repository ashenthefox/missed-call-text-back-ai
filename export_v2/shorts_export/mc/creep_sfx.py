"""SFX for hybrid short 1 (creeper). Layered foley synthesis + light room reverb. usage: python3 creep_sfx.py shots_blink.json total_s out.wav"""
import json, sys, numpy as np, wave
SR = 48000
shots = {s['line']: s for s in json.load(open(sys.argv[1]))}; T = float(sys.argv[2]); out = np.zeros(int((T + 2) * SR))
RS = np.random.RandomState(21)
def put(t, y, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(out): return
    n = min(len(y), len(out) - i); out[i:i + n] += y[:n] * g
def lp(y, k): return np.convolve(y, np.ones(k) / k, 'same')
def bp(y, lo, hi):                              # FFT band-pass
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(y))
def env(n, a=.005, r=.1):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / r)
def noise(n): return RS.randn(n)
def boom(g=1.0, d=2.2):
    n = int(d * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(46 * np.exp(-t * 2.2) + 24) / SR) * np.exp(-t * 2.1)
    body = bp(noise(n), 40, 400) * np.exp(-t * 4.5) * 2.2
    crack = bp(noise(n), 1200, 9000) * np.exp(-t * 28) * 1.6
    deb = bp(noise(n), 800, 6000) * (RS.rand(n) > .9985).astype(float) * 0   # placeholder
    rub = np.zeros(n)
    for _ in range(60):                         # debris ticks and clatter
        i = int(RS.uniform(.12, 1.6) * SR); k = int(RS.uniform(.004, .02) * SR)
        if i + k < n: rub[i:i + k] += bp(noise(k), 500, 5000) * np.exp(-np.arange(k) / SR * 220) * RS.uniform(.1, .5)
    y = sub * 1.0 + body + crack + rub * 1.2
    return y / np.abs(y).max() * g
def hiss(d=1.0, g=.5, swell=True):
    n = int(d * SR); t = np.arange(n) / SR; y = bp(noise(n), 2500, 11000) + .5 * bp(noise(n), 700, 2500)
    e = (t / d) ** 1.4 if swell else np.exp(-t * 3)
    return y * e * env(n, .02, .03) * g * .6
def oink(g=.5, f0=170, d=.38, seed=0):
    r = np.random.RandomState(40 + seed); n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1.35 - .5 * t / d) * (1 + .05 * np.sin(2 * np.pi * 38 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    src = np.sign(np.sin(ph)) * .5 + np.sin(ph) * .5 + lp(r.randn(n), 3) * .15
    y = bp(src, 300, 1100) * 1.8 + bp(src, 1800, 2600) * .8                # two formants, nasal
    return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 * g
def whoosh(d=.45, g=.35, up=True):
    n = int(d * SR); t = np.arange(n) / SR; y = noise(n); y = lp(y, 10) - lp(y, 120); k = (t / d) if up else (1 - t / d)
    return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6 * (.3 + k) * g * 4
def pop(g=.5):
    t = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (900 * np.exp(-t * 28) + 140) * t) * np.exp(-t * 32) * g
def ding(g=.35, f=1318):
    t = np.arange(int(.9 * SR)) / SR; return (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 2.76 * t) + .25 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 6.5) * g
def twinkle(g=.3):
    y = np.zeros(int(.9 * SR))
    for k, f in enumerate((1568, 2093, 2637, 3136)):
        i = int(k * .07 * SR); t = np.arange(int(.35 * SR)) / SR; y[i:i + len(t)] += np.sin(2 * np.pi * f * t) * np.exp(-t * 11) * g * .6
    return y
def oops(g=.35):
    n = int(.6 * SR); t = np.arange(n) / SR; f = 520 * np.exp(-t * 1.6); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .4 * np.sin(2 * ph)) * (.7 + .3 * np.sin(2 * np.pi * 8 * t)) * env(n, .01, .12) * g
def typing(d=1.2, g=.35):
    y = np.zeros(int(d * SR)); t = .02
    while t < d - .05:
        k = int(.018 * SR); i = int(t * SR); y[i:i + k] += bp(noise(k), 1500, 6000) * np.exp(-np.arange(k) / SR * 260) * RS.uniform(.5, 1.0) * g * 3; t += RS.uniform(.07, .16)
    return y
def steps(d, g=.4, per=.46):
    y = np.zeros(int(d * SR)); k = 0
    while k * per < d - .15:
        i = int(k * per * SR); n = int(.12 * SR); tt = np.arange(n) / SR
        y[i:i + n] += (bp(noise(n), 100, 900) * np.exp(-tt * 45) * 2.0 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 40)) * g * (1 + .2 * RS.randn()); k += 1
    return y
def thump(d=.5, g=.8):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 6) + 35) / SR) * np.exp(-t * 7) * g
def drone(d=1.5, g=.3, f0=62):
    n = int(d * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * f0 * t) + .7 * np.sin(2 * np.pi * f0 * 1.06 * t) + .5 * np.sin(2 * np.pi * f0 * 2.99 * t)
    return y * (.6 + .4 * np.sin(2 * np.pi * 5 * t)) * env(n, .2, .3) * g
def riser(d=1.0, g=.35):
    n = int(d * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / d) ** 2) / SR) * .5 + bp(noise(n), 1500, 9000) * .5 * (t / d)
    return y * env(n, .05, .04) * (t / d) * g
def swish(d=.5, g=.35):
    n = int(d * SR); t = np.arange(n) / SR; y = bp(noise(n), 800, 5000) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.2; return y * g * 2.2
def splat(g=.4):
    n = int(.25 * SR); t = np.arange(n) / SR; return (bp(noise(n), 200, 2500) * np.exp(-t * 22) * 2 + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 30)) * g
def gasp(g=.35):
    n = int(.3 * SR); t = np.arange(n) / SR; return bp(noise(n), 500, 4000) * np.sin(np.pi * np.clip(t / .3, 0, 1)) ** 2 * g * 3
def click(g=.4):
    k = int(.03 * SR); return bp(noise(k), 1200, 7000) * np.exp(-np.arange(k) / SR * 200) * g * 3
def ev(line, cam, off):
    s = shots[line]; return s['cuts'][min(cam, len(s['cuts']) - 1)] + off
# ---- hook
put(ev('hook', 0, .1), whoosh(.5, .22)); put(ev('hook', 1, .05), hiss(1.2, .35)); put(ev('hook', 1, .1), drone(1.4, .12, 58)); put(ev('hook', 2, .25), oops(.4)); put(ev('hook', 2, .22), pop(.35))
# ---- g1 pig
put(ev('g1', 0, .30), oink(.45, 175, .36, 1)); put(ev('g1', 0, .2), twinkle(.2)); put(ev('g1', 1, .15), oink(.45, 150, .42, 2)); put(ev('g1', 2, .25), twinkle(.3)); put(ev('g1', 2, .3), oink(.35, 200, .3, 3))
# ---- g3 mix-up
put(ev('g3', 0, .1), typing(1.3, .35)); put(ev('g3', 0, 1.3), click(.5)); put(ev('g3', 1, .2), pop(.45)); put(ev('g3', 1, .22), oops(.25)); put(ev('g3', 2, .45), whoosh(.4, .35)); put(ev('g3', 2, .75), thump(.4, .45))
# ---- g4 stands up
put(ev('g4', 0, .35), whoosh(.35, .4, True)); put(ev('g4', 0, .55), thump(.4, .55)); put(ev('g4', 0, .4), twinkle(.25)); put(ev('g4', 1, 0), riser(.7, .3)); put(ev('g4', 2, .1), gasp(.4)); put(ev('g4', 3, .05), drone(1.0, .22, 55)); put(ev('g4', 3, .12), oops(.3))
# ---- g5 stare
put(ev('g5', 0, 0), steps(1.6, .3)); put(ev('g5', 1, 0), drone(1.6, .25, 60)); put(ev('g5', 1, .35), pop(.4)); put(ev('g5', 1, .5), thump(.4, .4))
put(ev('g5b', 0, .1), gasp(.45)); put(ev('g5b', 0, .2), pop(.4))
put(ev('g6', 0, .3), click(.5)); put(ev('g6', 0, .9), click(.5)); put(ev('g6', 0, .35), pop(.3))
# ---- g7 paint
put(ev('g7', 0, .2), whoosh(.3, .25)); put(ev('g7', 1, .35), swish(.6, .4)); put(ev('g7', 1, .45), splat(.5)); put(ev('g7', 1, .5), twinkle(.3))
# ---- g8 idea
put(ev('g8', 0, 0), steps(1.8, .3)); put(ev('g8', 1, .15), ding(.45, 1568)); put(ev('g8', 1, .15), pop(.4))
# ---- g9 boom
put(ev('g9', 0, -.5), hiss(.58, .5)); put(ev('g9', 0, .08), boom(1.0)); put(ev('g9', 1, .0), thump(.5, .5)); put(ev('g9', 1, .35), twinkle(.35)); put(ev('g9', 1, .4), ding(.3, 1046))
# ---- end
put(ev('end', 0, .2), hiss(1.25, .5)); put(ev('end', 0, 1.45), boom(1.0)); put(ev('end', 1, .15), gasp(.4)); put(ev('end', 1, .22), pop(.35)); put(ev('end', 2, .3), twinkle(.35)); put(ev('end', 2, .6), oink(.5, 180, .4, 5)); put(ev('end', 2, .65), ding(.25, 1318))
# ---- light room reverb (synthetic IR) + normalise
n_ir = int(.55 * SR); ir = noise(n_ir) * np.exp(-np.arange(n_ir) / SR * 7.5); ir[0] = 1.0; ir /= np.abs(ir).sum() ** .5
N = 1 << int(np.ceil(np.log2(len(out) + n_ir))); wet = np.fft.irfft(np.fft.rfft(out, N) * np.fft.rfft(ir, N), N)[:len(out)]
out = out + .14 * wet / max(np.abs(wet).max(), 1e-6) * np.abs(out).max()
pk = np.abs(out).max(); out = out / max(pk, 1e-6) * .6
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print('sfx ok', len(out) / SR)
