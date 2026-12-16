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
def wind(d=2.0, g=.2):
    n = int(d * SR); t = np.arange(n) / SR; am = .6 + .4 * np.sin(2 * np.pi * .7 * t + 1.3 * np.sin(2 * np.pi * .23 * t))
    return (bp(noise(n), 250, 1400) * am * .8 + bp(noise(n), 1400, 4200) * am * .25) * env(n, .3, .4) * g
def crystal(g=.3):
    y = np.zeros(int(1.2 * SR))
    for k, f in enumerate((2093, 2794, 3322, 4186, 3136)):
        i = int(k * .055 * SR); t = np.arange(int(.7 * SR)) / SR; y[i:i + len(t)] += (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.4 * t)) * np.exp(-t * 5.5) * g * .5
    return y
def icecrack(d=.7, g=.5):
    n = int(d * SR); t = np.arange(n) / SR; y = bp(noise(n), 2500, 11000) * np.exp(-t * 40) * 1.6
    for _ in range(7):
        i = int(RS.uniform(0, .45) * SR); k = int(.012 * SR); y[i:i + k] += bp(noise(k), 3000, 10000) * np.exp(-np.arange(k) / SR * 300) * RS.uniform(.5, 1.2)
    return (y + np.sin(2 * np.pi * (180 * np.exp(-t * 9) + 60) * t) * np.exp(-t * 9) * .6) * g
def drip(g=.3):
    n = int(.35 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (1500 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 26) * g
def rumble(d=1.4, g=.4):
    n = int(d * SR); t = np.arange(n) / SR; y = bp(noise(n), 30, 160) * 2.5 + np.sin(2 * np.pi * 48 * t) * .6
    return y * env(n, .2, .5) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) * g
def squeeze(d=1.0, g=.35):
    n = int(d * SR); t = np.arange(n) / SR; y = bp(noise(n), 600, 2200) * (.5 + .5 * np.sin(2 * np.pi * 11 * t * (1 + t / d))) + np.sin(2 * np.pi * (90 - 40 * t / d) * t) * .8
    return y * env(n, .05, .2) * g
def bubpops(d=1.0, g=.3):
    y = np.zeros(int(d * SR)); t = .02
    while t < d - .1:
        i = int(t * SR); p = pop(g * RS.uniform(.4, 1.0)); k = min(len(p), len(y) - i); y[i:i + k] += p[:k]; t += RS.uniform(.05, .13)
    return y
def zing(d=.7, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(500 + 1400 * (t / d)) / SR) * env(n, .01, .25) * g
# ---- hook : BLUE / real ice caves glow blue / nobody painted them
put(ev('hook', 0, 0), wind(2.6, .16)); put(ev('hook', 0, .02), crystal(.4)); put(ev('hook', 0, .05), pop(.35)); put(ev('hook', 1, .02), whoosh(.4, .25)); put(ev('hook', 1, .3), twinkle(.25)); put(ev('hook', 2, .05), whoosh(.3, .2)); put(ev('hook', 2, .5), buzzer(.25, .12)); put(ev('hook', 2, .3), pop(.3))
# ---- b1 Minecraft ice caves / real ones / better secret
put(ev('b1', 0, .05), whoosh(.4, .22)); put(ev('b1', 0, .3), ding(.4, 1568)); put(ev('b1', 0, .35), pop(.3)); put(ev('b1', 1, .02), whoosh(.35, .2)); put(ev('b1', 1, .25), gasp(.35)); put(ev('b1', 1, .3), pop(.3)); put(ev('b1', 2, .05), whoosh(.3, .2)); put(ev('b1', 2, .3), ding(.4, 1760)); put(ev('b1', 2, .35), twinkle(.3))
# ---- b2 snow white / air bubbles / bounce colors
put(ev('b2', 0, .05), whoosh(.4, .2)); put(ev('b2', 0, .3), pop(.35)); put(ev('b2', 1, .05), bubpops(2.0, .22)); put(ev('b2', 1, .02), wind(1.8, .08)); put(ev('b2', 2, .05), bubpops(1.2, .2)); put(ev('b2', 2, .4), zing(.6, .22)); put(ev('b2', 2, .7), twinkle(.3))
# ---- b3 glacier / weight / squeeze
put(ev('b3', 0, .05), whoosh(.4, .2)); put(ev('b3', 0, .3), rumble(1.2, .22)); put(ev('b3', 1, .05), riser(1.1, .2)); put(ev('b3', 1, .9), stamp(.7)); put(ev('b3', 1, 1.0), icecrack(.6, .35)); put(ev('b3', 2, .0), squeeze(1.2, .4)); put(ev('b3', 2, .1), bubpops(1.2, .3)); put(ev('b3', 2, .6), twinkle(.3))
# ---- b4 light into ice / soaks red / red end
put(ev('b4', 0, .05), zing(.8, .25)); put(ev('b4', 0, .2), hum(1.2, .06)); put(ev('b4', 1, .05), twinkle(.3)); put(ev('b4', 1, .3), buzzer(.35, .15)); put(ev('b4', 2, .05), whoosh(.35, .2)); put(ev('b4', 2, .3), thump(.35, .35)); put(ev('b4', 2, .35), ding(.3, 880))
# ---- b5 only blue / back to your eyes
put(ev('b5', 0, .05), zing(.6, .25)); put(ev('b5', 0, .45), crystal(.45)); put(ev('b5', 1, .05), whoosh(.3, .2)); put(ev('b5', 1, .55), gasp(.4)); put(ev('b5', 1, .6), pop(.4)); put(ev('b5', 1, .65), ding(.35, 1976))
# ---- b6 Austria
put(ev('b6', 0, .05), whoosh(.4, .22)); put(ev('b6', 0, .3), ding(.35, 1319)); put(ev('b6', 1, .05), whoosh(.4, .2)); put(ev('b6', 1, .3), pop(.3)); put(ev('b6', 2, .05), swish(.8, .25)); put(ev('b6', 2, .5), steps(.8, .2, .4)); put(ev('b6', 3, .05), whoosh(.3, .2)); put(ev('b6', 3, .3), crystal(.4)); put(ev('b6', 3, .35), pop(.35))
# ---- b7 Iceland
put(ev('b7', 0, .05), whoosh(.4, .22)); put(ev('b7', 0, .3), wind(1.6, .12)); put(ev('b7', 1, .05), drip(.3)); put(ev('b7', 1, .45), drip(.25)); put(ev('b7', 1, .9), drip(.3)); put(ev('b7', 1, 1.3), drip(.22)); put(ev('b7', 2, .0), rumble(1.3, .4)); put(ev('b7', 2, .45), icecrack(.7, .45)); put(ev('b7', 2, .9), thump(.4, .55)); put(ev('b7', 2, 1.0), gasp(.4)); put(ev('b7', 2, 1.1), pop(.35))
# ---- end loop
put(ev('end', 0, .05), wind(2.0, .14)); put(ev('end', 0, .3), twinkle(.3)); put(ev('end', 1, .05), whoosh(.3, .2)); put(ev('end', 1, .25), crystal(.4)); put(ev('end', 2, .05), whoosh(.35, .24)); put(ev('end', 2, .3), crystal(.5)); put(ev('end', 2, .35), pop(.35))
# ---- light room reverb (synthetic IR) + normalise
n_ir = int(.55 * SR); ir = noise(n_ir) * np.exp(-np.arange(n_ir) / SR * 7.5); ir[0] = 1.0; ir /= np.abs(ir).sum() ** .5
N = 1 << int(np.ceil(np.log2(len(out) + n_ir))); wet = np.fft.irfft(np.fft.rfft(out, N) * np.fft.rfft(ir, N), N)[:len(out)]
out = out + .14 * wet / max(np.abs(wet).max(), 1e-6) * np.abs(out).max()
pk = np.abs(out).max(); out = out / max(pk, 1e-6) * .6
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print('sfx ok', len(out) / SR)
