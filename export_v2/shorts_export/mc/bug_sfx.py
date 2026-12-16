"""SFX for hybrid short 1 (first computer bug). Layered foley synthesis + light room reverb. usage: python3 bug_sfx.py shots_blink.json total_s out.wav"""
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

def hum(d=2.0, g=.12):
    n = int(d * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * 100 * t) + .6 * np.sin(2 * np.pi * 200.5 * t) + .3 * np.sin(2 * np.pi * 300 * t) + bp(noise(n), 200, 900) * .25
    return y * env(n, .3, .4) * g
def relay_chatter(d=1.8, g=.3):
    y = np.zeros(int(d * SR)); t = .03
    while t < d - .08:
        n = int(.05 * SR); i = int(t * SR); tt = np.arange(n) / SR
        y[i:i + n] += (bp(noise(n), 1800, 7500) * np.exp(-tt * 140) * 1.3 + np.sin(2 * np.pi * 380 * tt) * np.exp(-tt * 90) * .8) * RS.uniform(.4, 1.0) * g; t += RS.uniform(.05, .22)
    return y
def flutter(d=1.3, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; am = (.55 + .45 * np.sin(2 * np.pi * 26 * t + .8 * np.sin(2 * np.pi * 3 * t))) ** 2
    return (bp(noise(n), 900, 4200) * 1.2 + bp(noise(n), 120, 400) * .5) * am * env(n, .06, .15) * g
def tape_rip(d=.55, g=.4):
    n = int(d * SR); t = np.arange(n) / SR; am = .5 + .5 * np.sign(np.sin(2 * np.pi * 70 * t)) * RS.rand(n)
    return bp(noise(n), 1500, 9000) * am * (1 - t / d * .5) * env(n, .01, .08) * g * 1.6
def scratch(d=1.4, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; am = np.abs(np.sin(2 * np.pi * 4.2 * t + 2 * np.sin(2 * np.pi * .7 * t))) ** 1.5
    return bp(noise(n), 2500, 9000) * am * env(n, .05, .1) * g * 1.2
def tick(g=.4): 
    k = int(.04 * SR); tt = np.arange(k) / SR; return (bp(noise(k), 2500, 9000) * np.exp(-tt * 160) + np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 120) * .6) * g * 2
def stamp(g=.6):
    n = int(.35 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (140 * np.exp(-t * 14) + 55) * t) * np.exp(-t * 11) + bp(noise(n), 300, 2500) * np.exp(-t * 60) * .8) * g
def beep(f=880, d=.13, g=.28, sq=True):
    n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * f * t; y = (np.sign(np.sin(ph)) * .6 + np.sin(ph) * .4) if sq else np.sin(ph); return y * env(n, .004, .02) * g
def buzzer(d=.4, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * 140 * t)) * .5 * env(n, .01, .05) * g + bp(noise(n), 200, 900) * .2 * g
def zap(d=.35, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; return bp(noise(n), 1500, 8000) * (RS.rand(n) > .55) * np.exp(-t * 7) * g * 2.2
def seq(items, total):
    y = np.zeros(int(total * SR))
    for t0, f, g_ in items:
        b = beep(f, .13, g_); i = int(t0 * SR); y[i:i + len(b)] += b
    return y
# ---- hook
put(ev('hook', 0, 0), hum(2.6, .12)); put(ev('hook', 0, .15), relay_chatter(2.0, .22)); put(ev('hook', 1, .02), flutter(1.4, .38)); put(ev('hook', 1, .12), twinkle(.2)); put(ev('hook', 1, .3), pop(.3))
# ---- a1 date / Mark Two / kept failing
put(ev('a1', 0, 0), hum(2.0, .12)); put(ev('a1', 0, .25), tick(.4)); put(ev('a1', 0, .3), pop(.3)); put(ev('a1', 1, 0), relay_chatter(2.0, .3)); put(ev('a1', 1, .1), whoosh(.5, .2)); put(ev('a1', 2, .15), seq([(0, 880, .25), (.2, 880, .25), (.4, 880, .25)], .9)); put(ev('a1', 2, .25), gasp(.35)); put(ev('a1', 2, .4), pop(.3))
# ---- a2 engineers walk / relay seventy
put(ev('a2', 0, 0), steps(1.6, .3, .42)); put(ev('a2', 0, .1), relay_chatter(1.4, .15)); put(ev('a2', 1, .05), pop(.4)); put(ev('a2', 1, .1), zap(.3, .3)); put(ev('a2', 1, .35), ding(.3, 1175))
# ---- a3 inside the relay: a moth
put(ev('a3', 0, 0), hum(1.2, .1)); put(ev('a3', 0, .15), pop(.3)); put(ev('a3', 0, .45), click(.45)); put(ev('a3', 1, .05), gasp(.4)); put(ev('a3', 1, .1), thump(.35, .35)); put(ev('a3', 1, .3), pop(.4))
# ---- a4 pull out / tape
put(ev('a4', 0, .05), tick(.5)); put(ev('a4', 0, .25), swish(.5, .22)); put(ev('a4', 1, .1), swish(.5, .22)); put(ev('a4', 1, .5), tape_rip(.5, .45)); put(ev('a4', 1, .72), thump(.3, .35)); put(ev('a4', 1, .8), twinkle(.25))
# ---- a5 wrote
put(ev('a5', 0, .1), scratch(1.3, .35)); put(ev('a5', 1, .05), scratch(.9, .3)); put(ev('a5', 1, .9), tick(.4)); put(ev('a5', 2, .1), stamp(.5)); put(ev('a5', 2, .3), twinkle(.3)); put(ev('a5', 2, .35), pop(.3))
# ---- a6 actual? engineers / faults
put(ev('a6', 0, .1), ding(.35, 988)); put(ev('a6', 0, .12), pop(.3)); put(ev('a6', 1, .25), ding(.4, 1760)); put(ev('a6', 1, .25), pop(.35)); put(ev('a6', 2, .05), flutter(1.4, .25)); put(ev('a6', 2, .2), whoosh(.4, .18))
# ---- a7 Edison
put(ev('a7', 0, .3), ding(.4, 2093)); put(ev('a7', 0, .3), pop(.35)); put(ev('a7', 0, .4), twinkle(.25)); put(ev('a7', 1, .05), riser(.6, .22)); put(ev('a7', 1, .25), twinkle(.35)); put(ev('a7', 1, .3), thump(.3, .35))
# ---- a8 moth did not invent the word
put(ev('a8', 0, 0), flutter(1.4, .35)); put(ev('a8', 0, .2), twinkle(.2)); put(ev('a8', 1, .1), whoosh(.3, .25)); put(ev('a8', 1, .75), buzzer(.4, .3)); put(ev('a8', 2, .15), thump(.35, .45)); put(ev('a8', 2, .2), flutter(1.2, .28)); put(ev('a8', 2, .35), twinkle(.35))
# ---- a9 Smithsonian
put(ev('a9', 0, 0), whoosh(.6, .2)); put(ev('a9', 0, .1), hum(1.6, .05)); put(ev('a9', 0, .6), ding(.3, 1046)); put(ev('a9', 1, .15), twinkle(.35)); put(ev('a9', 1, .2), ding(.3, 1568)); put(ev('a9', 1, .3), pop(.25))
# ---- end
put(ev('end', 0, .15), seq([(0, 988, .22), (.2, 988, .22)], .6)); put(ev('end', 0, .3), gasp(.4)); put(ev('end', 0, .35), pop(.3)); put(ev('end', 1, .1), swish(.4, .25)); put(ev('end', 1, .2), oops(.3))
put(ev('end', 2, .1), flutter(1.2, .32)); put(ev('end', 2, .1), whoosh(.45, .18)); put(ev('end', 2, 1.0), tick(.45)); put(ev('end', 2, 1.1), pop(.4)); put(ev('end', 2, 1.15), twinkle(.35)); put(ev('end', 2, 1.5), ding(.3, 1318))
# ---- light room reverb (synthetic IR) + normalise
n_ir = int(.55 * SR); ir = noise(n_ir) * np.exp(-np.arange(n_ir) / SR * 7.5); ir[0] = 1.0; ir /= np.abs(ir).sum() ** .5
N = 1 << int(np.ceil(np.log2(len(out) + n_ir))); wet = np.fft.irfft(np.fft.rfft(out, N) * np.fft.rfft(ir, N), N)[:len(out)]
out = out + .14 * wet / max(np.abs(wet).max(), 1e-6) * np.abs(out).max()
pk = np.abs(out).max(); out = out / max(pk, 1e-6) * .6
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print('sfx ok', len(out) / SR)
