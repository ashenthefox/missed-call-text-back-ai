# ================= HYBRID SHORT 1: THE FIRST COMPUTER BUG WAS A REAL BUG (each phrase = one camera) =================
_A = A
def A(key, x, y, yaw=0, kind='idle', z=0, **prm):
    prm.setdefault('face', 'neutral'); return _A(key, x, y, yaw, kind, z, **prm)      # rule N: faces stay as the skin
def em(pool, i, pos, ct, t0, dur=1.2, s=1.0, rot=None):
    d = ct - t0
    if d < 0 or d > dur: return []
    k = min(1.0, d / .14); sc = s * k * (1 + .28 * math.sin(k * math.pi)) * max(0.0, min(1.0, (dur - d) / .15))
    return [(pool, i, pos, 1, sc) + ((rot,) if rot is not None else ())]
def sweat(cx, cy, z, ct, t0=0.0, dur=1.6, s=2.4):
    out = []
    for i in range(3):
        d = ct - t0 - i * .16
        if d < 0 or d > dur: continue
        sc = s * min(1.0, d / .1) * max(0.0, min(1.0, (dur - d) / .2))
        out.append(('tear', i, (cx + .26 * (i - 1), cy, z + .12 - .32 * (d % .6)), 1, sc))
    return out
def sparks(cx, cy, cz, ct, t0, n=4, dur=1.1, s=2.2, r=.75):
    out = []
    for i in range(n):
        out += em('spk', i, (cx + r * math.cos(i * 1.7 + ct * 1.5), cy, cz + r * .8 * math.sin(i * 1.7 + ct * 1.5) + .1 * i), ct, t0 + .08 * i, dur, s, rot=ct * 160)
    return out

CR_, FR_ = 'biff', 'nora'
def moth(pos, s=1.0, ct=0.0, flap=True, rot=0.0, vis=1):
    sx = s * (.30 + .70 * abs(math.sin(ct * 21))) if flap else s
    return [('mothw', 0, pos, vis, (sx, s, s), rot), ('mothd', 0, pos, vis, (sx, s, s), rot), ('mothb', 0, pos, vis, s, rot)]
def lerp(a, b, u): return a + (b - a) * u
def L3(p, q, u): return (lerp(p[0], q[0], u), lerp(p[1], q[1], u), lerp(p[2], q[2], u))
RELAY = (164.5, 8.74, 1.9); PAGE_MOTH = (164.5, 4.86, 1.9); MUSE_MOTH = (188.0, 7.46, 1.87)
# ---- hook : giant moth
shot('hook', [K((159.0, 1.6, 1.8), (159.0, 9.0, 2.0), 30, 'in', .04), K((159.0, 5.4, 2.2), (159.0, 9.0, 2.15), 38, 'in', .05)],
     [A('milo', 158.7, 4.2, 0, 'wave', cam=0)],
     fx=lambda lt, dur, k, ct: (em('excl', 0, (158.7, 4.2, 2.35), ct, .3, 1.4, 1.0) if k == 0 else moth((159.0, 8.2, 2.15), 2.3, ct) + sparks(159.0, 8.0, 2.2, ct, .2, 4, 1.3, 1.0, 1.1)))
# ---- a1 : September 1947 / Harvard Mark Two / kept failing
shot('a1', [K((156.2, 4.2, 2.1), (156.2, 9.9, 3.4), 30, 'in', .04), K((159.0, 0.8, 2.2), (159.0, 9.5, 2.3), 26, 'in', .04), K((161.4, 5.3, 1.9), (161.4, 9.0, 1.9), 32, 'in', .05)],
     [A('milo', 156.4, 7.0, 0, 'point', cam=0), A(CR_, 160.6, 7.1, 0, 'shake', cam=2), A(FR_, 162.2, 7.2, 0, 'gasp', cam=2)],
     fx=lambda lt, dur, k, ct: (sparks(156.2, 8.6, 2.2, ct, .2, 3, 1.0, 1.0, 1.0) if k == 0 else [] ) + ((em('excl', 0, (160.6, 7.1, 2.4), ct, .2, 1.3, .9) + em('excl', 1, (162.2, 7.2, 2.4), ct, .35, 1.2, .9) + sweat(160.2, 7.1, 2.0, ct, .2, 1.5, 1.2)) if k == 2 else []))
# ---- a2 : engineers traced the fault to relay seventy
shot('a2', [K((159.7, 4.0, 1.5), (159.7, 7.4, 1.4), 24, 'in', .03), K((164.5, 6.0, 1.9), (164.5, 8.9, 1.9), 30, 'in', .05)],
     [A(CR_, 158.0, 7.4, 90, 'walk', cam=0, to=(161.2, 7.4), speed=1.6), A(FR_, 157.0, 7.4, 90, 'walk', cam=0, to=(160.2, 7.4), speed=1.6)],
     fx=lambda lt, dur, k, ct: ([('arrow', 0, (164.5, 8.62, 2.55 + .12 * abs(math.sin(ct * 7))), 1, 1.1)] + sparks(164.5, 8.5, 1.9, ct, .25, 3, 1.1, .9, .7)) if k == 1 else [])
# ---- a3 : inside the relay: a moth
shot('a3', [K((164.5, 7.2, 1.9), (164.5, 8.9, 1.95), 40, 'in', .05), K((164.5, 7.0, 1.9), (164.5, 8.9, 1.9), 40, 'in', .08)],
     [], fx=lambda lt, dur, k, ct: (em('qm', 0, (164.5, 8.6, 2.75), ct, .15, 1.5, 1.0) if k == 0 else moth(RELAY, .85, ct, flap=False) + em('excl', 0, (164.5, 8.6, 2.75), ct, .3, 1.4, 1.1) + sparks(164.5, 8.5, 1.9, ct, .35, 4, 1.0, .8, .6)))
# ---- a4 : pulled it out / taped it into the logbook
def a4fx(lt, dur, k, ct):
    if k == 0:
        u = min(1.0, ct / max(dur * .8, .5)); p = L3(RELAY, (164.5, 7.9, 2.35), ease(u))
        return moth(p, .85, ct, flap=False, rot=18 * math.sin(ct * 5)) + [('tw', 0, (p[0], p[1] - .02, p[2] + .18), 1, 1.0)]
    u = min(1.0, ct / .55); p = L3((164.5, 4.4, 3.3), PAGE_MOTH, ease(u)); out = moth(p, .95, ct, flap=False)
    if ct > .6: d = ct - .6; sc = 1 + .3 * math.sin(min(1, d / .2) * math.pi); out += [('tape', 0, (PAGE_MOTH[0], PAGE_MOTH[1] - .03, PAGE_MOTH[2]), 1, sc)] + sparks(164.5, 4.6, 2.1, ct, .6, 3, 1.0, .8, .8)
    return out
shot('a4', [K((164.5, 6.0, 2.3), (164.5, 8.9, 2.1), 34, 'in', .04), K((164.5, 1.8, 1.9), (164.5, 5.0, 1.85), 30, 'in', .04)], [], fx=a4fx)
# ---- a5 : then they wrote / first actual case / of bug being found
def a5fx(lt, dur, k, ct):
    base = moth(PAGE_MOTH, .95, ct, flap=False) + [('tape', 0, (PAGE_MOTH[0], PAGE_MOTH[1] - .03, PAGE_MOTH[2]), 1, 1.0)]
    if k == 0: return base + sparks(164.5, 4.4, 2.0, ct, .2, 3, 1.0, .8, .8)
    if k == 2: return base + em('excl', 0, (164.5, 4.6, 3.05), ct, .3, 1.4, 1.0) + sparks(164.5, 4.6, 1.9, ct, .35, 4, 1.0, .9, .9)
    return base
shot('a5', [K((164.4, 2.0, 1.6), (164.4, 4.8, 1.7), 30, 'in', .04), K((164.5, 3.3, 1.95), (164.5, 5.0, 1.95), 40, 'in', .06), K((164.5, 3.0, 1.55), (164.5, 4.9, 1.85), 40, 'in', .05)],
     [A(CR_, 163.9, 3.8, YW(163.9, 3.8, 164.5, 4.9), 'point', cam=0)], fx=a5fx)
# ---- a6 : Actual? / because engineers / already called faults bugs
shot('a6', [K((159.0, 1.2, 1.4), (159.0, 4.0, 1.5), 36, 'in', .04), K((158.4, 1.0, 1.5), (158.4, 5.0, 1.5), 30, 'in', .04), K((164.0, 3.3, 2.2), (169.0, 3.3, 2.2), 26, 'in', .04)],
     [A('milo', 159.0, 4.0, 0, 'shake', cam=0), A(CR_, 157.7, 4.3, 0, 'point', cam=1), A(FR_, 159.1, 4.3, 0, 'point', cam=1)],
     fx=lambda lt, dur, k, ct: (em('qm', 0, (159.0, 4.0, 2.4), ct, .1, 1.6, 1.1) if k == 0 else em('bulb', 0, (158.4, 4.3, 2.55), ct, .25, 1.4, 1.6) if k == 1 else [('fly', i, (167.9 + .5 * math.sin(ct * 3 + i * 1.3), 1.9 + 2.8 * ((i * 37 % 10) / 10) + .4 * math.cos(ct * 2 + i), 3.45 + .5 * math.sin(ct * 4 + i)), 1, 2.2) for i in range(8)]))
# ---- a7 : Thomas Edison used the word / back in 1878  (Edison nook)
shot('a7', [K((206.0, 1.2, 1.8), (206.0, 7.0, 1.9), 28, 'in', .04), K((206.0, 3.4, 2.1), (206.0, 9.9, 2.0), 36, 'in', .06)],
     [A(CR_, 206.0, 7.9, 0, 'point', cam=0)],
     fx=lambda lt, dur, k, ct: (em('bulb', 0, (206.0, 7.9, 2.6), ct, .3, 1.5, 3.4) + sparks(206.0, 7.4, 2.2, ct, .35, 3, 1.1, 1.0, .9) if k == 0 else sparks(206.0, 9.4, 2.0, ct, .25, 5, 1.2, 1.1, 1.3)))
# ---- a8 : so the moth / didn't invent the word / it made the joke real
shot('a8', [K((159.0, 3.0, 2.0), (159.0, 6.0, 2.0), 38, 'in', .05), K((164.0, 7.2, 2.2), (169.0, 7.2, 2.2), 26, 'in', .04), K((159.0, 2.4, 1.5), (159.0, 5.6, 1.45), 36, 'in', .05)],
     [A('milo', 166.4, 7.2, 270, 'shake', cam=1), A('milo', 159.0, 5.2, 0, 'jump', cam=2)],
     fx=lambda lt, dur, k, ct: (moth((159.0, 5.6, 2.1), 1.6, ct) + sparks(159.0, 5.4, 2.1, ct, .2, 4, 1.4, 1.0, 1.0) if k == 0 else [] ) + (moth((159.9, 5.0, 2.4), .9, ct) + sparks(159.0, 4.9, 2.2, ct, .3, 4, 1.4, 1.0, .9) if k == 2 else []))
# ---- a9 : the page is now kept / by the Smithsonian (museum)
shot('a9', [K((188.0, 2.4, 2.0), (188.0, 8.0, 2.5), 28, 'in', .04), K((188.0, 4.2, 1.9), (188.0, 7.4, 2.3), 40, 'in', .05)],
     [], fx=lambda lt, dur, k, ct: moth(MUSE_MOTH, .95, ct, flap=False) + [('tape', 0, (MUSE_MOTH[0], MUSE_MOTH[1] - .03, MUSE_MOTH[2]), 1, 1.0)] + (sparks(188.0, 7.2, 2.1, ct, .3, 4, 1.2, 1.0, .9) if k == 1 else []))
# ---- end : next time your code breaks / at least it / probably isn't a moth
def endfx(lt, dur, k, ct):
    if k == 0: return em('excl', 0, (154.5, 6.1, 2.45), ct, .3, 1.5, 1.0) + sweat(154.1, 6.1, 2.1, ct, .3, 1.6, 1.2)
    if k == 2:
        u = min(1.0, ct / max(dur * .55, .6)); p = L3((157.5, 6.4, 3.2), (153.0, 7.72, 2.45), ease(u)); out = moth(p, .75, ct, flap=(u < 1.0))
        if u >= 1.0: out += em('excl', 0, (154.5, 6.1, 2.5), ct, dur * .55 + .1, 1.4, 1.0)
        return out
    return []
shot('end', [K((153.8, 3.2, 1.75), (153.8, 8.0, 1.5), 28, 'in', .04), K((154.5, 3.6, 1.6), (154.5, 6.5, 1.62), 44, 'in', .05), K((153.8, 3.2, 1.8), (153.8, 7.8, 1.9), 28, 'in', .05)],
     [A('milo', 154.5, 6.1, 0, 'gasp', cam=0), A('milo', 154.5, 6.1, 0, 'shake', cam=1), A('milo', 154.5, 6.1, 0, 'wave', cam=2)], fx=endfx)
