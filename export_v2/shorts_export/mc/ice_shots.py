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
# ================= ICE-CAVE SHORT: why real ice caves glow blue (each phrase = one camera) =================
def _cube(h): return ((-h, -h, -h), (h, h, h))
BUB = prop_pool('bub', 24, [_cube(.09)], (1, 1, 1), 2.0)
DRC = {n: prop_pool(n, 8, [_cube(.075)], c, 2.4) for n, c in (('dr', (1, .2, .2)), ('do', (1, .55, .1)), ('dy', (1, .9, .1)), ('dg', (.3, 1, .4)), ('db', (.35, .6, 1.0)), ('dp', (.7, .4, 1.0)))}
RAYC = {n: prop_pool(n, 1, [((0, -.1, -.1), (1, .1, .1))], c, 2.8) for n, c in (('rr', (1, .15, .15)), ('ro', (1, .55, .1)), ('ry', (1, .9, .1)), ('rg', (.3, 1, .4)), ('rb', (.3, .62, 1.0)), ('rw', (1, 1, 1)))}
SUN = prop_pool('sun', 1, [_cube(.3)], (1, .95, .6), 3.0)
SLAB = prop_pool('slab', 1, [((-1.7, -1.1, 0), (1.7, 1.1, .5))], (.55, .75, 1.0), 1.3)
DRIP = prop_pool('drip', 10, [((-.05, -.05, -.12), (.05, .05, .12))], (.5, .8, 1.0), 2.0)
IBK = prop_pool('ibk', 8, [_cube(.22)], (.5, .78, 1.0), 1.5)
PROPS.update({'bub': BUB, **DRC, **RAYC, 'sun': SUN, 'slab': SLAB, 'drip': DRIP, 'ibk': IBK})
def bubs(cx, cy, cz, ct, n=14, r=.9, up=.55, s=1.0, t0=0.0, seed=3):
    out = []; rr = random.Random(seed)
    for i in range(n):
        ph = rr.random() * 6.28; dx = rr.uniform(-r, r); dz = rr.uniform(-.1, r * .8); d = ct - t0 - i * .04
        if d < 0: continue
        out.append(('bub', i, (cx + dx + .12 * math.sin(ct * 2.2 + ph), cy, cz + dz + up * (d % 1.6)), 1, s * min(1.0, d / .12)))
    return out
def bounce(cx, cy, cz, ct, t0=0.0, s=1.0, spread=1.6, dur=1.6):
    out = []; cols = ('dr', 'do', 'dy', 'dg', 'db', 'dp')
    for i, nme in enumerate(cols):
        for j in range(2):
            d = ct - t0 - (i * .07 + j * .45)
            if d < 0: continue
            d %= dur; a = (i - 2.5) * .5 + (j - .5) * .25; u = d / dur
            out.append((nme, j, (cx + math.sin(a) * spread * u * 1.4, cy - spread * u * 1.7, cz + 1.0 * u - .9 * u * u + .8 * math.sin(u * 3.14)), 1, s * max(0.0, min(1.0, u * 6)) * max(0.0, 1 - max(0, u - .8) * 5)))
    return out
def rayset(x0, y, z, ct, t0=0.0, grow=.7, xin=226.0, xend=234.0, xout=237.0, dead=(2.6, 3.8, 5.0, 6.4), z_step=.17, keep_blue=True):
    """five coloured rays from x0 through the block: r/o/y/g die inside (lengths dead), blue exits to xout. Dead lengths measured from xin"""
    u = max(0.0, min(1.0, (ct - t0) / grow)); out = []
    names = ('rr', 'ro', 'ry', 'rg', 'rb'); lens = [xin - x0 + d for d in dead] + [xout - x0]
    for i, nme in enumerate(names):
        L = lens[i] * u
        if L <= .02: continue
        out.append((nme, 0, (x0, y, z + (2 - i) * z_step), 1, (L, 1, 1)))
    return out
def kdrop(x, y, ct, t0=0.0, z0=3.6, z1=.2, dur=1.0, n=3, s=1.0, off=0.0):
    out = []
    for i in range(n):
        d = ct - t0 - i * .18
        if d < 0: continue
        u = min(1.0, d / dur); out.append(('ibk', i, (x + off + (i - 1) * .9, y, z0 - (z0 - z1) * u * u), 1, s))
    return out
def drips(x, y, ct, n=6, z0=3.8, s=1.0, span=5.0):
    return [('drip', i, (x + span * ((i * 37 % 10) / 10 - .5), y, z0 - ((ct * 1.5 + i * .31) % 1.0) * 3.2), 1, s) for i in range(n)]
X1 = 160.0
# ---- hook : BLUE / real ice caves glow blue / nobody painted them
shot('hook', [K((161.6, 3.0, 3.1), (161.6, 9.9, 3.7), 30, 'in', .04), K((160.0, 0.6, 2.3), (160.0, 9.0, 2.5), 38, 'in', .05), K((157.0, 3.2, 2.0), (157.0, 9.9, 2.0), 30, 'in', .05)],
     [A('milo', 160.2, 5.2, 0, 'wave', cam=1), A('milo', 157.4, 6.6, 0, 'shake', cam=2)],
     fx=lambda lt, dur, k, ct: (em('excl', 0, (161.6, 6.0, 4.2), ct, .25, 1.3, 1.1) if k == 0 else em('excl', 0, (157.4, 6.6, 2.55), ct, .35, 1.4, 1.0) if k == 2 else []))
# ---- b1 : Minecraft just added ice caves / but the real ones / have a better secret
shot('b1', [K((153.6, 0.3, 2.4), (153.6, 9.9, 3.0), 30, 'in', .04), K((160.0, 0.4, 2.2), (160.0, 9.0, 2.4), 36, 'in', .05), K((166.0, 0.3, 2.3), (166.0, 9.9, 3.0), 30, 'in', .05)],
     [A('milo', 154.6, 5.2, 0, 'point', cam=0), A('milo', 160.0, 5.0, 0, 'gasp', cam=1), A('milo', 165.2, 5.2, 0, 'point', cam=2)],
     fx=lambda lt, dur, k, ct: (em('bulb', 0, (154.6, 5.2, 2.6), ct, .3, 1.4, 1.5) if k == 0 else em('qm', 0, (160.0, 5.0, 2.45), ct, .2, 1.6, 1.1) if k == 1 else em('bulb', 0, (165.2, 5.2, 2.6), ct, .3, 1.4, 1.5)))
# ---- b2 : snow is white / full of tiny air bubbles / bounce every color back
shot('b2', [K((189.0, 3.4, 3.8), (189.0, 9.9, 4.3), 30, 'in', .04), K((188.6, 3.0, 1.5), (188.6, 7.4, 1.3), 34, 'in', .05), K((188.6, 2.4, 1.6), (188.6, 7.4, 1.3), 34, 'in', .05)],
     [A('milo', 191.0, 5.4, 0, 'point', cam=0)],
     fx=lambda lt, dur, k, ct: ([] if k == 0 else bubs(188.6, 7.0, 1.2, ct, 14, .9, .5, 1.0, 0.0) if k == 1 else bubs(188.6, 7.0, 1.2, ct, 10, .7, .4, .8, 0.0) + bounce(188.6, 6.9, 1.6, ct, .2, 1.0, 1.5)))
# ---- b3 : in a glacier / the weight of new snow / squeezes those bubbles out
def b3fx(lt, dur, k, ct):
    if k == 0: return []
    stack = bubs(206.0, 6.9, 1.6, ct, 10, .8, .25, .9, 0.0, 5)
    if k == 1:
        u = min(1.0, ct / max(dur * .8, .8)); z = 6.4 - 3.6 * ease(u)
        return stack + [('slab', 0, (206.0, 7.0, z), 1, 1.0)]
    out = [('slab', 0, (206.0, 7.0, 2.8), 1, 1.0)]
    for i in range(12):
        d = ct - .1 - i * .05
        if d < 0: continue
        sd = -1 if i % 2 else 1; out.append(('bub', i, (206.0 + sd * (.9 + 3.2 * min(1.0, d / 1.1)), 6.6, 1.5 + .5 * math.sin(i) + 1.2 * min(1.0, d / 1.1)), 1, 1.1 * max(0.0, 1 - max(0, d - .8) * 4)))
    return out
shot('b3', [K((209.6, 3.2, 3.8), (209.6, 9.9, 4.6), 30, 'in', .04), K((206.0, 1.8, 2.0), (206.0, 7.0, 2.4), 36, 'in', .05), K((206.0, 1.4, 2.0), (206.0, 7.0, 1.9), 34, 'out', .04)],
     [A('milo', 211.0, 4.6, 0, 'point', cam=0)], fx=b3fx)
# ---- b4 : light goes deep into the ice / ice soaks up / the red end of the rainbow
RX, RY, RZ = 223.0, 6.2, 1.7
def b4fx(lt, dur, k, ct):
    sun = [('sun', 0, (RX, RY, RZ), 1, 1.0)]
    if k == 0: return sun + rayset(RX, RY, RZ, ct, .15, .9)
    if k == 1: return sun + rayset(RX, RY, RZ, ct, 0, .01) + sparks(229.3, 5.9, 1.9, ct, .25, 3, 1.1, 1.0, .5)
    return sun + rayset(RX, RY, RZ, ct, 0, .01) + sparks(227.4, 5.9, 2.2, ct, .3, 4, 1.2, 1.2, .55)
shot('b4', [K((224.0, 0.8, 2.0), (224.0, 6.2, 1.7), 44, 'pan', -4.2), K((229.5, 0.8, 2.0), (229.5, 6.2, 1.7), 34, 'in', .05), K((227.4, 3.4, 4.1), (227.4, 9.9, 4.9), 34, 'in', .04)],
     [A('milo', 222.4, 3.4, 0, 'idle', cam=0), A('milo', 224.2, 3.2, 0, 'shake', cam=1)], fx=b4fx)
# ---- b5 : only blue / makes it back to your eyes
def b5fx(lt, dur, k, ct):
    sun = [('sun', 0, (RX, RY, RZ), 1, 1.0)]
    return sun + rayset(RX, RY, RZ, ct, 0, .01) + (em('excl', 0, (237.8, 6.2, 2.5), ct, .6, 1.4, 1.1) if k == 1 else [])
shot('b5', [K((233.6, -1.6, 2.2), (236.0, 6.2, 1.75), 30, 'in', .04), K((237.8, 2.4, 1.9), (237.8, 6.2, 1.8), 34, 'in', .05)],
     [A('milo', 237.8, 6.2, 0, 'stare', cam=0), A('milo', 237.8, 6.2, 0, 'gasp', cam=1)], fx=b5fx)
# ---- b6 : biggest ice cave on Earth / in Austria / 42 km / only the first km is ice
shot('b6', [K((247.4, 0.2, 3.0), (247.4, 9.9, 4.9), 30, 'in', .04), K((256.4, 0.2, 3.0), (256.4, 9.9, 4.9), 30, 'in', .04), K((250.0, 0.6, 2.2), (254.0, 7.5, 2.0), 40, 'pan', .7), K((249.0, 1.8, 2.2), (248.6, 7.4, 2.0), 34, 'in', .05)],
     [A('milo', 248.8, 4.6, 0, 'point', cam=0), A('milo', 256.2, 4.6, 0, 'wave', cam=1), A('milo', 258.4, 3.4, 0, 'idle', cam=2), A('milo', 251.2, 4.2, 0, 'point', cam=3)],
     fx=lambda lt, dur, k, ct: (sparks(247.5, 6.4, 1.6, ct, .3, 4, 1.2, 1.1, .9) if k == 3 else []))
# ---- b7 : in Iceland / glacier caves usually last / just one winter
def b7fx(lt, dur, k, ct):
    if k == 1: return drips(276.0, 6.6, ct, 8, 3.8, 1.0, 7.0)
    if k == 2: return drips(276.0, 6.6, ct, 6, 3.8, 1.0, 7.0) + kdrop(276.0, 6.4, ct, .5, 3.9, .3, .9, 3, 1.0) + em('excl', 0, (273.4, 4.4, 2.75), ct, 1.0, 1.5, 1.1)
    return []
shot('b7', [K((276.0, -0.6, 3.6), (276.0, 9.9, 5.4), 30, 'in', .04), K((276.0, -1.8, 2.4), (276.0, 8.4, 2.5), 36, 'in', .05), K((271.6, 0.2, 2.4), (272.4, 7.4, 2.6), 34, 'in', .05)],
     [A('milo', 276.9, 3.2, 0, 'wave', cam=0), A('milo', 276.0, 4.6, 0, 'idle', cam=1), A('milo', 273.4, 4.4, 0, 'gasp', cam=2)], fx=b7fx)
# ---- end : that is why / real ice caves / glow  (loops into 'Blue.')
shot('end', [K((160.0, 0.6, 2.3), (160.0, 9.0, 2.5), 34, 'in', .05), K((155.9, 4.4, 1.8), (155.9, 9.2, 1.5), 30, 'in', .04), K((161.6, 3.0, 3.1), (161.6, 9.9, 3.7), 30, 'in', .04)],
     [A('milo', 160.2, 5.2, 0, 'idle', cam=0), A('milo', 158.6, 6.6, 0, 'gasp', cam=1)],
     fx=lambda lt, dur, k, ct: (em('bulb', 0, (160.2, 5.2, 2.6), ct, .4, 1.5, 1.4) if k == 0 else sparks(155.9, 9.0, 1.4, ct, .2, 4, 1.2, 1.0, .9) if k == 1 else sparks(161.6, 7.0, 3.6, ct, .15, 5, 1.2, 1.2, 1.3)))

