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
# ================= KFC JAPAN CHRISTMAS (each phrase = one camera) =================
TOW = prop_pool('tow', 1, [((-.8, -.8, 0), (.8, .8, 1))], (.85, .08, .06), .55)
GLD = prop_pool('gld', 5, [((-1.0, -1.0, 0), (1.0, 1.0, 1))], (.95, .62, .06), .55)
PROPS.update({'tow': TOW, 'gld': GLD})
QN = ['nora', 'hank', 'gus', 'marge', 'kofi', 'piper', 'biff', 'juno', 'wren', 'finn']
def queue(n=13, x=316.9, y0=5.9, dy=.9):
    out = []
    for i in range(n):
        xx = x + (.14 if i % 2 else -.14); yy = y0 - dy * i
        out.append(A(QN[i % len(QN)], xx, yy, 180, 'sway' if i % 4 == 1 else 'idle'))
    return out
def crowd(xs, y, tx, ty, names, kinds):
    return [A(n, x, y + (.3 if i % 2 else 0), YW(x, y, tx, ty), k) for i, (x, n, k) in enumerate(zip(xs, names, kinds))]
# ---- hook : Dec 24 / huge lines / outside KFC
shot('hook', [K((315.2, -1.8, 1.7), (317.0, 5.0, 2.3), 28, 'in', .05), K((322.4, -5.0, 1.7), (317.0, 3.0, 1.9), 28, 'in', .04), K((316.8, -1.2, 3.2), (316.8, 9.0, 5.0), 30, 'in', .05)],
     [A('milo', 315.4, 1.0, 0, 'wave', cam=0)] + queue(), fx=lambda lt, dur, k, ct: [])
# ---- b1 : But this / is not an old tradition
shot('b1', [K((314.4, -0.6, 1.8), (314.4, 2.4, 1.9), 34, 'in', .06), K((309.5, -3.4, 2.6), (317.0, 5.0, 3.0), 24, 'in', .05)],
     [A('milo', 314.4, 2.4, 0, 'shake', cam=0), A('milo', 313.4, 1.2, 0, 'point', cam=1)] + queue(),
     fx=lambda lt, dur, k, ct: (em('qm', 0, (314.4, 2.4, 2.65), ct, .2, 1.6, 1.1) if k == 0 else []))
# ---- b2 : KFC opened in Japan / in 1970
shot('b2', [K((350.0, -1.8, 2.2), (350.0, 8.0, 2.4), 30, 'in', .05), K((358.5, 1.6, 3.6), (358.5, 9.0, 4.4), 34, 'in', .05)],
     [A('milo', 346.4, 3.6, 0, 'point', cam=0), A('kofi', 351.6, 4.8, 180, 'idle', cam=0), A('milo', 355.4, 4.4, 0, 'point', cam=1)],
     fx=lambda lt, dur, k, ct: (sparks(350.0, 6.0, 3.8, ct, .3, 4, 1.2, 1.0, 1.0) if k == 0 else []))
# ---- b3 : 1974 / an ad told the whole country / Kentucky for Christmas
shot('b3', [K((383.0, -0.2, 3.6), (383.0, 9.0, 5.0), 28, 'in', .04), K((383.0, -2.8, 2.4), (383.0, 9.0, 5.5), 26, 'out', .05), K((383.0, 3.6, 5.2), (383.0, 9.0, 5.4), 30, 'in', .04)],
     crowd((379.4, 381.2, 383.0, 384.8, 386.6), 4.2, 383.0, 9.0, ('nora', 'hank', 'gus', 'marge', 'kofi'), ('gasp', 'point', 'idle', 'gasp', 'point')),
     fx=lambda lt, dur, k, ct: [])
# ---- b4 : chicken bucket / bottle of wine
shot('b4', [K((409.0, 2.0, 3.4), (409.0, 6.6, 3.0), 30, 'in', .06), K((413.8, 2.0, 2.8), (413.8, 6.6, 3.0), 30, 'in', .06)],
     [A('milo', 405.0, 3.6, 0, 'point', cam=0), A('milo', 417.2, 3.6, 0, 'point', cam=1)],
     fx=lambda lt, dur, k, ct: (sparks(409.0, 5.4, 3.7, ct, .3, 4, 1.1, 1.0, 1.1) if k == 0 else sparks(413.8, 5.6, 3.8, ct, .3, 4, 1.1, 1.0, .8)))
# ---- b5 : normal days / Christmas Eve tower grows / 10x
def b5fx(lt, dur, k, ct):
    out = []
    if k >= 1:
        u = ease(ct / 1.1) if k == 1 else 1.0
        out.append(('tow', 0, (452.0, 6.1, 0.0), 1, (1.0, 1.0, .6 + 5.9 * u)))
    if k == 2: out += em('excl', 0, (452.0, 6.1, 7.6), ct, .5, 1.4, 1.2)
    return out
shot('b5', [K((441.0, -3.0, 2.6), (441.0, 6.0, 2.0), 24, 'in', .05), K((451.0, -1.8, 3.6), (452.0, 6.2, 3.4), 26, 'in', .04), K((452.0, 1.0, 5.5), (452.0, 6.2, 5.5), 28, 'in', .04)],
     [A('milo', 443.0, 2.4, 0, 'jump', cam=0)], fx=b5fx)
# ---- b6 : 2018 / sixty million dollars / five days
def b6fx(lt, dur, k, ct):
    out = []
    if k >= 1:
        for i in range(5):
            u = ease((ct - (i * .22 if k == 1 else -9)) / .5)
            if u > 0: out.append(('gld', i, (475.6 + i * 3.6, 6.4, 0.2), 1, (1.0, 1.0, 3.8 * u)))
    if k == 1: out += sparks(479.2, 5.0, 4.2, ct, .6, 5, 1.2, 1.2, 2.4)
    return out
shot('b6', [K((479.2, -1.0, 2.6), (479.2, 7.0, 3.0), 24, 'in', .05), K((479.2, -1.0, 3.0), (479.2, 7.0, 3.6), 26, 'in', .04), K((479.2, -3.5, 3.4), (479.2, 7.0, 3.4), 22, 'in', .05)],
     [A('milo', 476.5, 2.6, 0, 'wave', cam=0), A('milo', 483.0, 2.6, 0, 'gasp', cam=1)], fx=b6fx)
# ---- end : one ad / chicken is Christmas
shot('end', [K((383.0, 0.8, 4.2), (383.0, 9.0, 5.2), 30, 'in', .04), K((316.8, -9.5, 3.4), (316.8, 6.0, 4.2), 30, 'in', .05)],
     crowd((380.0, 381.8, 383.6, 385.4), 4.2, 383.0, 9.0, ('nora', 'hank', 'gus', 'marge'), ('point', 'idle', 'gasp', 'idle')) + [A('milo', 314.0, 0.6, 0, 'wave', cam=1)] + queue(),
     fx=lambda lt, dur, k, ct: (sparks(316.8, 7.0, 6.6, ct, .2, 5, 1.4, 1.2, 1.8) if k == 1 else []))
