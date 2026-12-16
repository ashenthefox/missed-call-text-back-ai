"""SFX track for the mayor-farts short. usage: python3 fart_sfx.py shots_blink.json total_s out.wav"""
import json, sys, numpy as np, wave
SR = 48000
shots = {s['line']: s for s in json.load(open(sys.argv[1]))}; T = float(sys.argv[2]); out = np.zeros(int((T + 1) * SR))
RS = np.random.RandomState(11)
def put(t, y, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(out): return
    n = min(len(y), len(out) - i); out[i:i + n] += y[:n] * g
def lp(y, k): return np.convolve(y, np.ones(k) / k, 'same')
def fart(d=.7, g=.9, f0=95, seed=0):
    """cartoon fart: flutter-modulated low buzz + breath noise, pitch sags"""
    r = np.random.RandomState(seed + 5); n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1.0 + .5 * np.exp(-t * 3)) * (1 + .12 * np.sin(2 * np.pi * 23 * t)) * (1 - .35 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = (ph / np.pi) % 2 - 1; flutter = .55 + .45 * np.sign(np.sin(2 * np.pi * (28 - 8 * t / d) * t)) * (.6 + .4 * r.rand(n))
    y = (saw * .8 + np.sin(ph) * .4) * flutter + lp(r.randn(n), 7) * 1.4 * (.4 + .6 * np.exp(-t * 3))
    env = np.minimum(1, t / .02) * np.minimum(1, (d - t) / .12) * (1 - .3 * t / d)
    return lp(y, 3) * env * g * .5
def pop(g=.5):
    t = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (900 * np.exp(-t * 28) + 140) * t) * np.exp(-t * 32) * g
def whoosh(d=.45, g=.35, up=True):
    n = int(d * SR); t = np.arange(n) / SR; y = RS.randn(n); y = lp(y, 14) - lp(y, 90); k = (t / d) if up else (1 - t / d)
    return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5 * (.4 + k) * g * 4
def groan(d=1.1, g=.5, f0=110):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 - .35 * t / d) * (1 + .06 * np.sin(2 * np.pi * 5.5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + .5 * np.sin(2 * ph + 1) + .3 * np.sin(3 * ph)) * (.7 + .3 * np.sin(2 * np.pi * 9 * t)) + lp(RS.randn(n), 12) * .3
    return y * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .25) * g
def alarm(d=1.5, g=.35):
    n = int(d * SR); t = np.arange(n) / SR; f = np.where((t * 4.5) % 1 < .5, 880, 660); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sign(np.sin(ph)) * .5 * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05) * g
def gag(g=.4):
    n = int(.45 * SR); t = np.arange(n) / SR; f = 180 + 120 * np.sin(2 * np.pi * 6 * t) * np.exp(-t * 3); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 16 * t))) + lp(RS.randn(n), 20) * .6) * np.exp(-t * 4) * g
def sniff(g=.4):
    n = int(.22 * SR); t = np.arange(n) / SR; y = lp(RS.randn(n), 6) - lp(RS.randn(n), 40) * 0; return y * np.sin(np.pi * t / .22) ** 2 * g * 2.2
def buzz(d=2.0, g=.3):
    n = int(d * SR); t = np.arange(n) / SR; f = 210 + 30 * np.sin(2 * np.pi * 3 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .4 * np.sin(2 * ph)) * (.6 + .4 * np.sin(2 * np.pi * 40 * t)) * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .3) * g
def hiss(d=.9, g=.45):
    n = int(d * SR); t = np.arange(n) / SR; y = RS.randn(n) - lp(RS.randn(n), 4); return y * (t / d) ** 1.3 * np.minimum(1, (d - t) / .05) * g * .6
def boom(g=1.0):
    n = int(1.6 * SR); t = np.arange(n) / SR; f = 55 * np.exp(-t * 3) + 28; ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 2.6) * 1.0 + lp(RS.randn(n), 30) * 3 * np.exp(-t * 4)) * g
def ding(g=.35):
    t = np.arange(int(.7 * SR)) / SR; return (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 6) * g
def thump(d=.5, g=.8):
    t = np.arange(int(d * SR)) / SR; f = 70 * np.exp(-t * 6) + 35; ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.exp(-t * 7) * g
def steps(d, g=.4):
    y = np.zeros(int(d * SR)); k = 0
    while k * .5 < d - .2:
        i = int(k * .5 * SR); n = int(.08 * SR); y[i:i + n] += lp(RS.randn(n), 30) * np.exp(-np.arange(n) / SR * 40) * 6 * g; k += 1
    return y
def ev(line, cam, off):
    s = shots[line]; return s['cuts'][min(cam, len(s['cuts']) - 1)] + off
# --- hook / brk / chase / may2 : the farts
put(ev('hook', 1, .55), fart(.7, 1.0, 90, 1)); put(ev('hook', 2, .1), fart(.55, .8, 110, 2)); put(ev('hook', 0, 0), pop(.4))
put(ev('g1', 1, .4), pop(.5)); put(ev('g2', 0, .5), alarm(1.4, .3)); put(ev('g2', 1, .2), pop(.4))
put(ev('g3', 1, 0), whoosh(.5, .3)); put(ev('rule', 0, .2), thump(.4, .6)); put(ev('rule', 1, .1), pop(.5))
put(ev('arr', 0, 0), steps(2.4, .35)); put(ev('arr', 1, .3), pop(.5))
put(ev('brk', 0, .85), fart(.9, 1.0, 85, 3)); put(ev('brk', 0, .85), alarm(1.0, .3)); put(ev('brk', 1, 0), whoosh(.7, .45))
put(ev('chase', 0, 0), whoosh(.8, .35, True)); put(ev('chase', 1, .1), pop(.5)); put(ev('chase', 2, .4), fart(.8, 1.0, 100, 4))
put(ev('lunch', 1, .6), whoosh(.6, .3)); put(ev('lunch', 0, .2), pop(.4))
put(ev('night', 0, .3), groan(1.5, .45, 90)); put(ev('night', 1, .2), groan(1.2, .5, 80))
put(ev('clue', 0, 0), groan(1.0, .45, 100)); put(ev('clue', 1, .3), groan(1.2, .4, 85)); put(ev('clue', 0, .9), thump(.5, .5))
put(ev('mabel', 2, 0), buzz(2.4, .3)); put(ev('mabel', 1, .2), pop(.5)); put(ev('mabel', 0, 0), whoosh(.6, .3))
put(ev('sniff', 0, .3), sniff(.5)); put(ev('sniff', 1, .1), sniff(.5)); put(ev('sniff', 2, .0), sniff(.5)); put(ev('sniff', 3, .1), pop(.5))
put(ev('may', 0, .2), thump(.4, .5)); put(ev('may', 1, .15), pop(.5)); put(ev('may', 2, .2), pop(.4))
put(ev('mid', 0, 0), steps(3.0, .5)); put(ev('mid', 0, .3), groan(1.4, .4, 95)); put(ev('mid', 1, 0), steps(2.4, .5)); put(ev('mid', 1, .6), thump(.8, .7))
put(ev('wall', 0, .25), gag(.5)); put(ev('wall', 0, .6), gag(.4)); put(ev('wall', 1, .1), gag(.5)); put(ev('wall', 0, 0), fart(.6, .7, 100, 6))
put(ev('only', 0, 0), thump(.5, .6)); put(ev('only', 1, .3), pop(.4)); put(ev('only', 2, .2), ding(.3))
put(ev('reveal', 0, .1), ding(.5)); put(ev('reveal', 1, .0), whoosh(.7, .4, False)); put(ev('reveal', 1, .2), gag(.5))
put(ev('motive', 0, .2), pop(.4)); put(ev('motive', 1, .2), pop(.4))
put(ev('fix', 0, 0), thump(.5, .5)); put(ev('fix', 1, .0), whoosh(.9, .4, True)); put(ev('fix', 1, .85), fart(1.6, 1.1, 75, 7))
put(ev('res', 0, .0), whoosh(.8, .45)); put(ev('res', 1, .0), pop(.6)); put(ev('res', 2, .3), pop(.4)); put(ev('res', 3, .6), gag(.5)); put(ev('res', 0, .2), thump(.5, .5))
put(ev('epi', 0, .1), pop(.4)); put(ev('epi', 1, .2), steps(2.2, .3)); put(ev('epi', 2, .0), ding(.4))
put(ev('may2', 0, .5), fart(.7, .9, 100, 8)); put(ev('may2', 1, .15), hiss(1.2, .55)); put(ev('may2', 2, .18), boom(1.0))
put(ev('cta', 0, .4), pop(.4)); put(ev('cta', 1, .5), pop(.5))
pk = np.abs(out).max(); out = out / max(pk, 1e-6) * .6
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print('sfx ok', len(out) / SR)
