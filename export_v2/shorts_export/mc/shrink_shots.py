SHOTS_PLACEHOLDER = None
GIANT = (9, -15)
def G(kind, cam=None, x=GIANT[0], y=GIANT[1], yaw=180, **prm):
    d = dict(prm)
    if cam is not None: d['cam'] = cam
    return A('giant', x, y, yaw, kind, **d)
def YW(ax, ay, tx, ty): return math.degrees(math.atan2(tx - ax, -(ty - ay)))
def sv(t0, a, b, d=.55): return [(0, a), (t0, a), (t0 + d, b)]
def poof(x, y, ct, t0, r=.35, z0=.1, off=0):
    d = ct - t0
    return [] if (d < 0 or d > .9) else [('dust', off + i, (x + math.cos(i * 1.05) * (r + 1.3 * d), y + math.sin(i * 1.05) * (r + 1.3 * d), z0 + .5 * d), 1, .2 + .5 * d) for i in range(6)]
def pop(txt, x, y, z, ct, t0, s=1.0, dur=1.5, rise=.6):
    d = ct - t0
    return [] if (d < 0 or d > dur) else [(txt, 0, (x, y, z + rise * ease(d / dur)), 1, s)]
def ring(cx, cy, r, keys, a0=0, kind='stare', faces=None, sc=1.0, **kw):
    out = []
    for i, k in enumerate(keys):
        a = a0 + 2 * math.pi * i / len(keys); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        out.append(A(k, x, y, YW(x, y, cx, cy), kind, faces=faces, sc=sc, ph=i * .8, **kw))
    return out
def crowd(pts, keys, yaw, kind='stare', face='wide', scl=None, **kw):
    return [A(k, x, y, yaw if not callable(yaw) else yaw(x, y), kind, face=face, sc=(scl[i % len(scl)] if scl else 1.0), ph=i * .9, **kw) for i, ((x, y), k) in enumerate(zip(pts, keys))]
def armfx(cx, cy, z): return [('foot', 0, (cx, cy, z), 1, 1)]
def dustfx(cx, cy, ct, n=10, r=2.0):
    return [('dust', i, (cx + math.cos(i * .63) * (r + 2.4 * ct), cy + math.sin(i * .63) * (r + 2.4 * ct), .5 + .9 * ct), 1, .5 + ct * 1.1) for i in range(n)]
def eyesfx(ct, x=14.5, y=-13.0): return [('geyes', 0, (x, y, .10), 1, 1.7 + .08 * math.sin(ct * 6))]
SZ = [1.0, .7, .45, .85, .3, .6, 1.0, .5, .75, .38]

# ---- hook
shot('hook', [K((11, -8.2, 1.5), (11, -12, 1.3), 28, 'in', .05), K((10, -8.6, .75), (10, -12.6, .95), 40, 'in', .06)],
     crowd([(5.5 + 1.7 * i, -11.7 + .5 * math.sin(i * 1.9)) for i in range(8)], NPCS[2:10], 180, 'stare', 'wide', SZ) +
     [A('nora', 10, -12.6, 180, 'idle', cam=0, face='wide'), A('nora', 10, -12.6, 180, 'idle', cam=1, faces=[(0, 'wide'), (.9, 'scared')], sc=1.0, scs=sv(.75, 1.0, .38, .5), bub='bFN', bt=(0, 1.1), bz=2.2)],
     fx=lambda lt, dur, k, ct: (poof(10, -12.6, ct, .75, .3) + pop('bIN', 10, -12.6, 1.4, ct, .85, 1.2)) if k == 1 else [])
# ---- g1  I'm fine / lose an inch
shot('g1', [K((3.6, -3.0, 1.15), (3.6, .2, 1.05), 30, 'in', .05), K((3.9, -1.3, .5), (3.9, .4, .55), 30, 'in', .05)],
     [A('marge', 3.0, .2, 0, 'idle', cam=0, face='smile', scs=sv(.9, 1.0, .6), bub='bFN', bt=(0, 1.5)), A('kofi', 5.0, .3, 0, 'idle', cam=0, faces=[(0, 'smile'), (1.0, 'scared')]),
      A('marge', 3.0, .2, 0, 'idle', cam=1, face='scared', sc=.6), A('kofi', 5.2, .35, 0, 'point', cam=1, faces=[(0, 'wide'), (.4, 'smile')])],
     fx=lambda lt, dur, k, ct: (poof(3.0, .2, ct, .9, .3) + pop('bIN', 3.0, .2, 1.5, ct, 1.0, 1.1)) if k == 0 else pop('bIN', 3.4, .3, .9, ct, .15, .5, 1.2, .4))
# ---- g3  mayor / carrot
shot('g3', [K((17, -11.0, 2.4), (17, -21, 4.4), 26, 'in', .05), K((15.95, -15.7, .30), (15.95, -17.6, .20), 75, 'in', .03)],
     crowd([(11, -15), (13.5, -14.5), (20.5, -14.8), (23, -15.5)], NPCS[4:8], 180, 'stare', 'red', [1.0, .6, .8, .4]) + [A('mayor', 16.15, -17.6, 180, 'stare', cam=1, face='shades', sc=.13)])
# ---- g4  dog / cake
shot('g4', [K((2.6, -2.0, .75), (.5, -.4, .25), 32, 'in', .06), K((1.55, -1.45, .24), (1.2, -.4, .16), 60, 'in', .03)],
     [A('hank', 3.6, .2, 90, 'point', cam=0, faces=[(0, 'red'), (.8, 'wide')]), A('bo', 2.2, -1.0, 45, 'idle', cam=0, face='scared')],
     fx=lambda lt, dur, k, ct: [('bCK', 0, (1.2, -.4, .75), 1, .9)] if k == 1 else [])
# ---- g5  weddings
shot('g5', [K((23.5, -11.6, .95), (23.5, -15.4, .4), 34, 'in', .05)],
     [A('marge', 23.1, -15.4, 180, 'idle', face='smile', sc=.14), A('hank', 23.9, -15.4, 180, 'idle', face='smile', sc=.14)] +
     [A(NPCS[i + 6], 20.6 + .0, -13.6 + 1.5 * (i % 3) - .4, 90, 'wave2', face='smile', ph=i) for i in range(3)] + [A(NPCS[i + 9], 26.4, -13.4 + 1.5 * (i % 3), 270, 'wave2', face='smile', ph=i + 2) for i in range(3)])
# ---- g6  nobody says nice haircut
shot('g6', [K((31.8, -10.6, 1.55), (31.9, -4.8, 1.4), 28, 'in', .05)],
     [A('wren', 30.9, -7.2, 0, 'stare', face='flat'), A('finn', 33.0, -7.2, 0, 'stare', face='flat'), A('piper', 35.2, -7.0, 0, 'stare', face='flat')],
     fx=lambda lt, dur, k, ct: [('bDT', 0, (30.9, -7.2, 2.35), 1, 1.0), ('bDT', 1, (33.0, -7.2, 2.35), 1, 1.0)] if ct > .6 else [])
# ---- they
shot('they', [K((21, -9.0, 2.7), (14, -14, 1.2), 28, 'in', .05), K((14.5, -10.0, .32), (14.5, -12.9, .22), 34, 'in', .05, shake=.07)],
     ring(14.5, -13.0, 3.4, NPCS[:7], .3, 'stare', [(0, 'wide'), (1.2, 'scared')], 1.0) + [A('milo', 18.5, -9.0, 180, 'idle', cam=0)],
     fx=lambda lt, dur, k, ct: (eyesfx(ct) + dustfx(14.5, -13, ct, 6, 1.4)) if k == 1 else [])
# ---- moved
shot('moved', [K((-8.4, -3.3, 1.1), (-8.4, -.2, 1.1), 34, 'in', .04), K((-4.6, -2.2, 1.5), (-3.4, .3, 1.5), 50, 'in', .05)],
     [A('milo', -10.0, -.2, 90, 'walk', cam=0, speed=1.7), A('milo', -3.4, .2, 0, 'idle', cam=1)] +
     [A('hank', -6.8, 1.9, 0, 'wave', cam=0, face='smile'), A('nora', -10.2, 1.9, 0, 'wave', cam=0, face='smile'), A('hank', -1.6, 1.5, 0, 'wave', cam=1, face='smile'), A('nora', -5.2, 1.6, 0, 'wave', cam=1, face='smile')])
# ---- broke  casserole
shot('broke', [K((-5.0, -3.0, 1.4), (-3.2, -.2, 1.0), 34, 'in', .05), K((-3.9, -2.3, .85), (-3.9, -.2, .8), 46, 'in', .05)],
     [A('marge', -2.2, -.2, 270, 'idle', cam=0, face='smile'), A('milo', -3.9, -.2, 90, 'idle', cam=0),
      A('milo', -3.9, -.2, 0, 'idle', cam=1, scs=sv(.55, 1.0, .4, .6), bub='bLV', bt=(0, 1.3), bz=2.0), A('marge', -3.0, .9, 0, 'gasp', cam=1, face='scared')],
     fx=lambda lt, dur, k, ct: ([('cass', 0, (-2.85, -.2, .95), 1, 1.0), ('cassf', 0, (-2.85, -.2, 1.06), 1, 1.0)] if k == 0 else []) + (poof(-3.9, -.2, ct, .55, .3) if k == 1 else []))
# ---- crowd  shorty
shot('crowd', [K((-3.6, -1.15, .35), (-3.6, .2, .9), 24, 'in', .04), K((-3.6, -1.1, .32), (-3.5, .9, .8), 40, 'in', .05)],
     ring(-3.6, .2, 2.0, NPCS[:8], -math.pi / 2 + math.pi / 8, 'gasp', [(0, 'scared')], 1.0) + [A('milo', -3.6, .2, 180, 'idle', sc=.4), A('dot', -3.5, .75, 180, 'point', cam=1, face='grin', bub='bSY', bt=(.3, 2.0), bz=2.0)],
     fx=lambda lt, dur, k, ct: (poof(-3.6, .2, ct, .0, .2) if k == 0 else []))
# ---- school
shot('school', [K((128.6, .8, 1.5), (130.8, 6.8, .5), 30, 'in', .05)],
     [A(k, 122.7 + 4 * (i % 3) + .5, 3.1 + 2.1 * (i // 3), 180, 'stare', face='wide', ph=i) for i, k in enumerate(NPCS[:5])] +
     [A('milo', 130.3, 6.3, 0, 'idle', sc=.4), A('kofi', 132.3, 5.3, 180, 'point', face='grin'), A('piper', 127.0, 5.4, 180, 'point', face='grin')])
# ---- omen (night)
shot('omen', [K((104.4, 2.2, 1.6), (102, 4.8, .6), 28, 'in', .05), K((102.8, 2.6, .8), (101.4, 4.6, .55), 34, 'in', .05, shake=.04)],
     [A('milo', 102, 4.4, 0, 'lie', z=.62, dz=0, sc=.4)], night=True,
     fx=lambda lt, dur, k, ct: [('bSH', 0, (100.7, 3.4, .9), 1, 1.0)] if k == 0 else [('bTR', 0, (101.3, 3.9, .95), 1, .8 + .06 * math.sin(ct * 14))])
# ---- thu  Pip
shot('thu', [K((15.4, -3.4, 1.4), (14.8, .2, 1.3), 34, 'in', .05), K((14.8, -1.35, .30), (14.8, .3, .32), 50, 'in', .04)],
     [A('pip', 14.8, .3, 0, 'idle', cam=0, face='grin'), A('pip', 14.8, .3, 0, 'idle', cam=1, faces=[(0, 'grin'), (.5, 'scared')], scs=sv(.5, .9, .12, .7), bub='bNG', bt=(.2, 2.4), bz=2.2)],
     fx=lambda lt, dur, k, ct: [('hat', 0, (14.8, .3, 1.72), 1, 1)] if k == 0 else ([('hat', 0, (14.2, .25, .0), 1, 1)] + poof(14.8, .3, ct, .5, .2)))
def step_fx(lt, dur, k, ct):
    if k == 0: return dustfx(14.8, .4, ct, 6, 1.0)
    if k == 1: return armfx(14.8, .4, -2.6 + 9.0 * ease(ct / .35)) + [('hat', 0, (14.2, .25, 0), 1, 1)]
    return []
shot('step', [K((18.0, -5.0, 1.2), (14.8, 0, .6), 28, 'in', .05, shake=.08), K((20.0, -4.8, 1.0), (14.8, .6, 2.4), 22, 'in', .04, shake=.05)],
     [A('pip', 14.8, .3, 0, 'idle', cam=1, face='scared', sc=.12)] + crowd([(10.5, -1.0), (12.5, -1.2), (17.5, -1.1), (19.5, -1.0)], NPCS[:4], 0, 'panic', 'scared', cam=0), fx=step_fx)
# ---- ult
shot('ult', [K((-3.5, -3.3, .45), (-3.6, .3, 1.2), 24, 'in', .05), K((-3.6, -1.35, .55), (-3.6, .5, .85), 52, 'in', .04)],
     ring(-3.6, .2, 1.7, NPCS[:9], 1.0, 'point', [(0, 'red')], 1.0) + [A('milo', -3.6, .2, 180, 'idle', sc=.4)])
# ---- mid (night)
shot('mid', [K((14, -5.0, 2.0), (14, -16, 1.5), 26, 'in', .05), K((9, -7.0, .6), (9, -15, 5.5), 28, 'in', .05, shake=.09)],
     [G('grise', cam=1, dur=2.2)], night=True,
     fx=lambda lt, dur, k, ct: dustfx(9, -15, ct, 8, 1.8) if k == 1 else dustfx(14, -14, ct, 5, 2.4))
# ---- real
shot('real', [K((9.0, -4.0, .6), (9, -15, 11), 24, 'in', .03), K((9.0, -5.0, .55), (9, -10.0, 6.5), 30, 'in', .04)],
     [G('gwalk', cam=0, f=.01, face='wide'), G('greach', cam=1, face='wide'), A('milo', 9.0, -3.2, 180, 'idle', cam=0, sc=.4), A('milo', 9.0, -4.2, 180, 'idle', cam=1, sc=.4)], night=True)
# ---- reveal
shot('reveal', [K((9, 3.0, 22), (9, -15, 24), 22, 'in', .04), K((9, -2.0, 22.5), (9, -15, 25.5), 32, 'in', .03), K((7.0, 2.0, 2.0), (9, -14, 12), 24, 'in', .04)],
     [G('cover', cam=0, face='wide'), G('gcry', cam=1, face='wide'), G('gsit', cam=2, face='wide'), A('milo', 9.0, -4.4, 180, 'idle', cam=2, sc=.4)], night=True)
# ---- fix
shot('fix', [K((6.2, -.8, 1.3), (8.5, -12, 3.5), 26, 'in', .05), K((8.6, -8.4, .5), (8.0, -5.2, .65), 46, 'in', .04)],
     [A('milo', 8.0, -3.4, 0, 'walk', cam=0, speed=.9, sc=.4), A('milo', 8.0, -5.2, 0, 'idle', cam=1, sc=.4, bub='bGR', bt=(.2, 2.2), bz=2.2), G('gcrouch', cam=0, face='wide'), G('gcrouch', cam=1, face='wide')], night=True)
# ---- plop (sunrise: everyone grows back)
GR = [(0, .35), (.35, .35), (1.2, 1.0)]
BL = ['bLI', 'bME', 'bLI', 'bME', 'bLI', 'bME', 'bLI', 'bME', 'bLI', 'bME']
shot('plop', [K((8.2, -2.6, 1.0), (8.2, -7.4, 1.5), 24, 'rise', .6)],
     [A(k, 5.2 + .95 * i, -6.4 + .7 * math.sin(i * 2.1), 0, 'idle', scs=GR, faces=[(0, 'red'), (.5, 'wide')], bub=BL[i], bt=(.1, 1.7), bz=2.1, ph=i) for i, k in enumerate(NPCS[:8])] +
     [A('milo', 8.2, -4.2, 0, 'idle', scs=[(0, .4), (.35, .4), (1.2, 1.0)]), G('gwave', face='wide')])
# ---- fin
shot('fin', [K((9, -5.0, 14), (9, -15, 24), 28, 'in', .04), K((6.5, -4.6, 1.0), (9.0, -6.2, 2.4), 30, 'in', .05)],
     [G('gwave', cam=0, face='smile'), G('gwave', cam=1, face='smile'), A('milo', 9.0, -6.2, 0, 'wave', cam=1)])
# ---- epi
shot('epi', [K((10, -1.2, 1.3), (10, -9.0, 1.6), 26, 'in', .05), K((31.6, -9.2, 1.55), (31.8, -4.8, 1.4), 32, 'in', .05)],
     [A(k, 5.0 + 2.0 * i, -6.0 + .4 * math.sin(i * 2.3), 0, 'jump', cam=0, face='grin', ph=i * .7) for i, k in enumerate(NPCS[:7])] +
     [A('wren', 30.9, -7.2, 0, 'idle', cam=1, face='smile', bub='bNH', bt=(.5, 2.4), bz=2.2), A('finn', 33.0, -7.2, 0, 'gasp', cam=1, face='scared'), A('piper', 35.2, -7.0, 0, 'gasp', cam=1, face='scared')])
# ---- mayor
shot('mayor', [K((17, -10.4, 1.9), (17, -17.6, 1.7), 28, 'in', .05), K((17.0, -13.6, 1.8), (17, -17.6, 1.8), 46, 'in', .04), K((17.0, -14.6, .55), (17, -17.6, .55), 38, 'in', .04)],
     [A('mayor', 17, -17.6, 180, 'stare', cam=0, face='shades'), A('mayor', 17, -17.6, 180, 'idle', cam=1, face='shades', bub='bFN', bt=(.3, 1.8), bz=2.3),
      A('mayor', 17, -17.6, 180, 'idle', cam=2, face='shades', scs=sv(.3, 1.0, .12, .6))],
     fx=lambda lt, dur, k, ct: (poof(17, -17.6, ct, .3, .3) + pop('bIN', 17, -17.6, 1.5, ct, .4, 1.2)) if k == 2 else [])
# ---- cta
shot('cta', [K((-3, -3.6, 1.45), (-3, 0, 1.3), 34, 'in', .05), K((-3, -3.0, 1.2), (-3, 0, 1.0), 38, 'in', .05)],
     [A('milo', -3, 0, 0, 'wave', cam=0), A('milo', -3, 0, 0, 'idle', cam=1, scs=sv(1.0, 1.0, .72, .5), bub='bNL', bt=(.2, 2.6), bz=2.0)],
     fx=lambda lt, dur, k, ct: poof(-3, 0, ct, 1.0, .3) if k == 1 else [])
