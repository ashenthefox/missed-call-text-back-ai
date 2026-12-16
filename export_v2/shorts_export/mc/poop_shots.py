SHOTS_PLACEHOLDER = None
GIANT = (9, -15)
def G(kind, cam=None, x=GIANT[0], y=GIANT[1], yaw=180, **prm):
    d = dict(prm)
    if cam is not None: d['cam'] = cam
    return A('giant', x, y, yaw, kind, **d)
def line_up(xs, y, keys, yaw=0, face='red', kind='hold'): return [A(k, x, y + .35 * math.sin(i * 1.7), yaw, kind, ph=i * .9, face=face) for i, (x, k) in enumerate(zip(xs, keys))]
CROWD = line_up([4 + 3.2 * i for i in range(10)], -.5, NPCS)
def armfx(cx, cy, z):
    return [('foot', 0, (cx, cy, z), 1, 1)]
def dustfx(cx, cy, ct, n=10, r=2.0):
    return [('dust', i, (cx + math.cos(i * .63) * (r + 2.4 * ct), cy + math.sin(i * .63) * (r + 2.4 * ct), .5 + .9 * ct), 1, .5 + ct * 1.1) for i in range(n)]

def poopfx(x, y, z, ct, sc=1.0, idx=0, yaw=0, stink=True, flies=True, t0=0.0):
    if ct < t0: return []
    k = min(1.0, (ct - t0) / .16); sc = sc * k * (1 + .22 * math.sin(k * math.pi))
    out = [('poop', idx, (x, y, z), 1, sc, yaw)]
    if stink: out += [('stink', i, (x + .3 * sc * math.sin(ct * 3 + i * 1.3), y + .1 * sc * math.cos(i * 2.1), z + 1.0 * sc + ((ct * .7 + i * .13) % 1.0) * 1.7 * sc), 1, sc * (1.2 - ((ct * .7 + i * .13) % 1.0) * .8)) for i in range(8)]
    if flies: out += [('fly', i, (x + math.cos(ct * 9 + i * 2.1) * .7 * sc, y + math.sin(ct * 9 + i * 2.1) * .7 * sc, z + 1.0 * sc + .2 * sc * math.sin(ct * 13 + i)), 1, sc) for i in range(5)]
    return out
def stinkfx(x, y, z, ct, n=10, sc=1.0):
    return [('stink', i, (x + math.sin(ct * 2.5 + i * 1.7) * .9 * sc, y + math.cos(ct * 2.1 + i * 2.3) * .5 * sc, z + ((ct * .6 + i * .11) % 1.0) * 1.8), 1, sc * (1.3 - ((ct * .6 + i * .11) % 1.0))) for i in range(n)]
def eyesfx(ct, x=14.5, y=-13.0): return [('geyes', 0, (x, y, .10), 1, 1.7 + .08 * math.sin(ct * 6))]

shot('hook', [K((12, -7, 2.0), (12, 1, 1.5), 26, 'in', .05), K((10.4, -2.6, 1.55), (10.4, .4, 1.5), 40, 'in', .06)], CROWD)
shot('g1', [K((4.5, -3.6, 2.0), (4.5, -10.5, 2.5), 28, 'in', .05)],
     [A('marge', 1.7, -6.6, 0, 'stare', face='smile'), A('kofi', 7.3, -6.6, 0, 'stare', face='smile'), A('piper', 8.4, -7.4, 0, 'stare', face='smile')])
shot('g2', [K((14, -2.6, .62), (14, 1.0, .55), 28, 'in', .05)],
     [A('nora', 12.6, 0.0, 90, 'hwalk', speed=.9, face='red'), A('hank', 15.8, 0.5, 270, 'hwalk', speed=.9, face='red'), A('gus', 14.0, 1.4, 90, 'hwalk', speed=.6, face='red')])
shot('g3', [K((17, -11.5, 2.4), (17, -21, 4.6), 26, 'in', .05)], [A('mayor', 13.2, -17.6, 0, 'stare', face='shades'), A('bram', 20.8, -17.6, 0, 'hold', face='red')])
shot('g4', [K((1.6, 1.3, .75), (-1.5, 2.4, .6), 40, 'in', .06)], [A('dot', 1.0, .6, 0, 'hold', face='red')])
shot('g5', [K((19.0, -9.5, 1.7), (19.0, -4.8, 1.3), 30, 'in', .06)],
     [A('wren', 18.6, -7.2, 0, 'stare', face='flat'), A('finn', 21.6, -7.2, 0, 'stare', face='flat')])
shot('g6', [K((12.5, -7.6, 1.7), (12.5, -3.8, 1.75), 42, 'in', .07)], [A('mayor', 14.6, -2.0, 0, 'stare', face='shades')])
shot('they', [K((10, -7, 1.9), (14, 1, 1.5), 28, 'in', .05), K((14.5, -10.4, 2.3), (14.5, -13, .3), 30, 'in', .05, shake=.07)],
     line_up([8, 11, 14, 17, 20], -.2, NPCS[:5], 0, 'wide', 'stare'), fx=lambda lt, dur, k, ct: (eyesfx(ct) + stinkfx(14.5, -13, .2, ct, 8) + dustfx(14.5, -13, ct, 6, 1.4)) if k == 1 else [])
shot('moved', [K((-9, -3.2, 1.45), (-8, 1.5, 1.4), 30, 'pan', .5), K((-5.2, -2.0, 1.66), (-4, 0.4, 1.62), 50, 'in', .05)],
     [A('milo', -8.6, -.2, 0, 'walk', cam=0, speed=1.6), A('milo', -4.0, .4, 0, 'idle', cam=1, face='neutral')] + line_up([-12, -10, -6.5, -3], 1.2, NPCS[:4]))
shot('broke', [K((-3.2, -4.6, 1.5), (-3, 0, 1.3), 34, 'in', .05), K((-4.6, -3.8, 1.0), (-2.6, 0, 1.0), 30, 'in', .04)],
     [A('milo', -3, 0, 0, 'hold', cam=0, face='smile'), A('milo', -3, 0, 0, 'idle', cam=1, faces=[(0, 'red'), (.55, 'smile')])] + line_up([-6.8, .2], .9, NPCS[4:6], 0, 'wide', 'stare'),
     fx=lambda lt, dur, k, ct: ([('taco', 0, (-3.0, -.6, .95), 1, 1.9)] if k == 0 else []) + (poopfx(-1.9, -1.5, 0, ct, 1.7, 0, 0, t0=.3) if k == 1 else []))
shot('crowd', [K((10, -8, 2.2), (10, 1, 1.3), 26, 'in', .04), K((9.5, -3.4, 1.4), (9.5, 0.2, 1.1), 40, 'in', .05), K((4.2, -3.2, 1.45), (4.2, 0, 1.2), 44, 'in', .06)],
     CROWD[:7] + [A('gus', 9.5, .2, 0, 'faint', cam=1, t0=.25, face='scared'), A('marge', 4.2, .4, 0, 'gasp', cam=2, face='scared'), A('bo', 4.2, -.8, 0, 'stare', cam=2, face='wide'),
                  A('hank', 7.5, .6, 0, 'gasp', cam=1, face='scared')],
     fx=lambda lt, dur, k, ct: poopfx((11.8, 10.8, 5.7)[k], (-2.6, -.2, -1.5)[k], 0, ct, (1.9, 1.4, 1.5)[k], 1) + ([('excl', 0, (9.5, .2, 2.2), 1, 1)] if k == 1 and ct > .3 else []))
shot('school', [K((126.0, -2.0, 3.9), (127.4, 9, 1.7), 26, 'in', .05), K((133.0, 9.0, 1.7), (126.5, 4.4, 1.2), 26, 'in', .05), K((128.2, 9.0, 1.5), (131.2, 6.4, 1.25), 34, 'in', .05)],
     [A(k, 122.7 + 4 * (i % 3) + .5, 3.1 + 2.1 * (i // 3), 180, 'stare', face='wide', ph=i) for i, k in enumerate(NPCS[:6])] +
     [A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, cam=1, face='neutral'), A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, cam=2, face='neutral')] +
     [A('kofi', 129.4, 4.8, 180, 'point', cam=2, face='wide'), A('piper', 132.6, 4.8, 180, 'point', cam=2, face='wide')],
     fx=lambda lt, dur, k, ct: stinkfx(131.2, 7.1, .6, ct, 10, 1.3) if k >= 1 else [])
shot('omen', [K((12, -7, 2.0), (20, 5, 1.5), 26, 'in', .05), K((103.0, 1.2, 1.9), (102, 5.1, .7), 30, 'in', .08, shake=.03), K((6, -6, 1.7), (9, -2, 1.5), 34, 'in', .05, shake=.07)],
     line_up([10 + 3.1 * i for i in range(6)], -.2, NPCS[:6], 0, 'wide', 'stare') + [A('milo', 102, 4.3, 0, 'lie', z=.62, dz=0, cam=1, faces=[(0, 'wide')])] +
     [A('nora', 9.2, -2.6, 0, 'panic', cam=2, face='scared'), A('hank', 6.8, -2.2, 0, 'panic', cam=2, face='scared')], night=True,
     fx=lambda lt, dur, k, ct: stinkfx(102.5, 3.3, .2, ct, 14, 1.2) if k == 1 else (stinkfx(8, -2.4, .1, ct, 10, 1.4) if k == 2 else []))
shot('thu', [K((15.5, -4.5, 1.5), (15.5, .5, 1.4), 40, 'in', .05), K((14.8, -2.4, 1.28), (14.8, .3, 1.2), 56, 'in', .05), K((14.8, -1.8, 1.4), (14.8, .3, 1.35), 90, 'in', .04)],
     [A('pip', 14.8, .3, 0, 'idle', cam=0, face='wide'), A('pip', 14.8, .3, 0, 'sneeze', cam=1, faces=[(0, 'grin'), (.9, 'shut')]), A('pip', 14.8, .3, 0, 'sneeze', cam=2, faces=[(0, 'grin'), (.3, 'red'), (.9, 'scared')])] + line_up([8, 11, 18.5, 21.5], .8, NPCS[:4], 0, 'wide', 'stare'),
     fx=lambda lt, dur, k, ct: [('hat', 0, (14.8, .3, 1.72), 1, 1)])
def step_fx(lt, dur, k, ct):
    if k == 0: return dustfx(14.8, .4, ct, 6, 1.0)
    if k == 1: return armfx(14.8, .4, -2.6 + 9.0 * ease(ct / .35)) + [('hat', 0, (14.8 + 1.2 * ease(ct / .6), .3, 1.8 + 3 * ease(ct / .6)), 1, 1)]
    return armfx(14.8, .4, 6.4 - 6.4 * ease((ct - .35) / .6)) + [('hat', 0, (16.0, .3, .2), 1, 1)]
shot('step', [K((28.5, -0.9, 1.8), (20, 3, 1.6), 30, 'in', .02, shake=.09), K((14.8, -6.2, 1.8), (14.8, .4, 5.4), 22, 'in', .04, shake=.05), K((12.6, -5.4, 2.6), (14.8, .3, 3.4), 24, 'in', .05, shake=.04)],
     line_up([8, 11, 18.5, 21.5, 24.5], 1.2, NPCS[4:9], 0, 'scared', 'panic') + [A('pip', 14.8, .3, 0, 'idle', cam=1, face='scared'), A('pip', 14.8, .3, 0, 'sink', cam=2, face='scared')], fx=step_fx)
shot('ult', [K((14, -9, 22), (14, -9, 0), 30, 'in', .08), K((12, -3.3, 1.95), (12.6, .1, 1.85), 56, 'in', .06), K((12.5, -8.6, 2.0), (14, 1, 1.6), 50, 'in', .05), K((7, -6, 1.8), (12, .1, 1.8), 34, 'in', .05), K((14, -17, 6), (14, -9.5, 1.0), 34, 'in', .04)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), A('milo', 14, -9, 0, 'idle', cam=4, face='neutral')] + [A(k, 14 + 3.0 * math.cos(math.radians(a)), -9 + 3.0 * math.sin(math.radians(a)), 0, 'stare', cam=0, ph=i, face='wide') for i, (k, a) in enumerate(zip(NPCS[:10], range(0, 360, 36)))] +
     [A('mayor', 12.6, .1, 0, 'point', cam=1, face='shades'), A('mayor', 12.6, .1, 0, 'point', cam=3, face='shades')] + line_up([9, 11.4, 16.6, 19], .8, NPCS[:4], 0, 'wide', 'stare') ,
     fx=lambda lt, dur, k, ct: dustfx(9, -15, ct, 6, 1.0) if k == 2 else [])
shot('mid', [K((14, -17, 3), (20, -6, 2), 30, 'in', .05), K((24, -6, 4), (9, -15, 10), 28, 'in', .04, shake=.05)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), G('grise', cam=1, dur=1.6)] + [A(k, 14 + 3.2 * math.cos(math.radians(a)), -9 + 3.2 * math.sin(math.radians(a)), 0, 'stare', cam=0, ph=i, face='wide') for i, (k, a) in enumerate(zip(NPCS[:6], range(30, 360, 60)))],
     fx=lambda lt, dur, k, ct: dustfx(9, -15, ct * 1.6, 10, 3.0) if k == 1 else [], night=True)
shot('real', [K((14, -7.5, .4), (9, -15, 14), 20, 'in', .04), K((28, -8, 3), (9, -15, 12), 20, 'in', .04), K((14, -4, 1.6), (9, -15, 9), 22, 'in', .05), K((12, -5.5, 1.6), (12.5, -9, 1.6), 40, 'in', .05)],
     [G('gbelly', cam=0), G('gbelly', cam=1), G('greach', cam=2, yaw=140), A('milo', 12.5, -9, 0, 'idle', cam=3, faces=[(0, 'scared'), (.7, 'shut')]), A('tilly', 5, -12, 0, 'stare', cam=1, face='wide')], night=True)
shot('reveal', [K((12, -11.6, 1.8), (12.5, -9, 1.7), 54, 'in', .05), K((20, -8, 5), (9, -15, 18), 26, 'in', .04), K((22, -8, 3), (9, -15, 16), 32, 'in', .04), K((16, -9, 6), (9, -15, 18), 30, 'in', .04)],
     [A('milo', 12.5, -9, 0, 'idle', cam=0, face='wide'), G('gcry', cam=1, face='cry'), G('cover', cam=2, face='cry'), G('gbelly', cam=3, face='red')], night=True,
     fx=lambda lt, dur, k, ct: [('tear', i, (9 + (i % 2 * 2 - 1) * 1.9, -17.2 - .6 * (i // 2), 14 - ((ct * 3 + i * .31) % 6)), 1, 6.0) for i in range(6)] if k in (1, 2) else [])
FSPR = lambda ct, base, n=14: [('flow', i, (base[0] + math.cos(i * .9) * (1 + 6 * ct), base[1] + math.sin(i * .9) * (1 + 6 * ct), base[2] + 14 * ct - 12 * ct * ct + (i % 3)), 1, 1.2) for i in range(n)]
shot('fix', [K((12.5, -13.5, 1.7), (12.5, -9.5, 1.8), 34, 'in', .05), K((9, -6, 1.6), (9, -12, 3.5), 26, 'in', .05), K((24, -7, 5), (9, -15, 11), 36, 'in', .04)],
     [A('milo', 12.5, -10.6, 180, 'wave', cam=0, face='smile'), G('gbelly', cam=2, face='red')] + [A(k, 12.5 + 2.6 * math.cos(math.radians(a)), -10.6 + 2.6 * math.sin(math.radians(a)), 180, 'wave2', cam=0, ph=i, face='smile') for i, (k, a) in enumerate(zip(NPCS[:6], range(20, 160, 24)))] +
     [A(k, 6.4 + 1.8 * i, -11.4, 180, 'push', cam=1, ph=i, face='red') for i, k in enumerate(NPCS[:5])] + [G('gbelly', cam=1, face='red')] +
     [A(k, 4.5 + 1.8 * i, -12.0, 180, 'push', cam=2, ph=i, face='red') for i, k in enumerate(NPCS[:7])],
     fx=lambda lt, dur, k, ct: FSPR(ct, (9, -15, 10)) if k == 2 and ct > .5 else [])
BIGP = (14.0, -12.2)
shot('plop', [K((25, -7, 4.5), (11, -14, 9), 28, 'in', .04, shake=.09), K((10.5, -18.6, 1.4), (14, -12.2, 3.4), 28, 'in', .05)],
     [G('gbelly', cam=0, face='red'), G('gbelly', cam=1, face='smile')] + [A(k, 6.0 + 2.3 * i, -16.4, 0, 'jump', cam=1, ph=i, face='smile') for i, k in enumerate(NPCS[:5])] + [A('milo', 18.5, -16.6, 0, 'jump', cam=1, face='smile')],
     fx=lambda lt, dur, k, ct: ([('stink', i, (9 + math.sin(ct * 14 + i) * 1.5, -15, 6 + i * .8), 1, 1.0) for i in range(5)] + dustfx(9, -15, ct, 6, 4.0) + poopfx(BIGP[0], BIGP[1], 0, ct, 6.5, 4, t0=.45) if k == 0 else poopfx(BIGP[0], BIGP[1], 0, ct, 6.5, 4) + FSPR(.4 + ct * .3, (BIGP[0], BIGP[1], 6))))
shot('fin', [K((16, -6, 2), (9, -14, 8), 22, 'in', .04), K((23, -5.5, 2.4), (11.5, -13, 5), 24, 'in', .04), K((20, -8, 4), (9, -15, 14), 22, 'in', .04)],
     [G('greach', cam=0, yaw=160), G('greach', cam=1, yaw=160), A('pip', 11.8, -9.4, 0, 'wave', cam=1, face='smile'), G('gwave', cam=2), A('milo', 14.5, -10.5, 180, 'wave', cam=2, face='smile')],
     fx=lambda lt, dur, k, ct: FSPR(.5 + ct * .3, (9, -15, 3)) + poopfx(BIGP[0], BIGP[1], 0, ct, 6.5, 4))
shot('epi', [K((4.5, -3.6, 1.9), (4.5, -9, 1.8), 34, 'in', .05), K((20, -11.5, 1.7), (20, -6.5, 1.4), 40, 'in', .05)],
     [A(k, 4.5 + .35 * (i % 2 - .5), -5.8 - 1.0 * i, 0, 'hold', cam=0, ph=i, face='red') for i, k in enumerate(NPCS[:5])] +
     [A('marge', 20.1, -8.6, 0, 'wave', cam=1, face='smile'), A('wren', 18.6, -7.2, 0, 'stare', cam=1, face='flat'), A('finn', 21.6, -7.2, 0, 'stare', cam=1, face='flat')])
shot('mayor', [K((12, -3.3, 1.95), (12.6, .1, 1.85), 58, 'in', .06), K((32.5, -11.7, 2.1), (32.5, -14.3, 1.75), 30, 'in', .05), K((12.6, -1.6, 1.88), (12.6, .1, 1.86), 90, 'in', .04)],
     [A('mayor', 12.6, .1, 0, 'idle', cam=0, face='shades'), A('mayor', 32.5, -14.1, 180, 'sit', cam=1, z=1.0, sdz=-.1, face='grin'), A('mayor', 12.6, .1, 0, 'idle', cam=2, faces=[(0, 'shades'), (.5, 'grin')])] + line_up([7, 9.4, 15.8, 18.2], .8, NPCS[:4], 0, 'red', 'hold'))
shot('cta', [K((14, -12.6, 1.7), (14, -9, 1.62), 36, 'in', .05), K((14, -11.0, 1.7), (14, -9, 1.66), 70, 'in', .03)],
     [A('milo', 14, -9, 0, 'point', cam=0, face='smile'), A('milo', 14, -9, 0, 'hold', cam=1, faces=[(0, 'smile'), (.45, 'red')])] + line_up([9, 11.4, 16.6, 19], -8.2, NPCS[:4], 0, 'red', 'hold'))


# ---------------------------------------------------------------- ambient crowd so no shot is empty
_RECTS = [(2, -13.2, 7, -7.8), (26, -13.2, 31, -7.8), (28, -17.2, 37.5, -9.8), (19, -17.2, 27, -13.8), (14.5, -7.2, 25.2, -4.2), (29.5, -6.8, 35, -4.0), (-9.5, -6.8, -3.5, -4.0), (-28, -6.2, -16.5, -3.5), (12.5, -14.5, 16.5, -11.5)]
_SPOTS = [(x + .0, y) for x in range(-30, 39, 3) for y in (.0, 1.3)] + [(x, y) for x in range(1, 34, 3) for y in (-9.0, -12.5, -16.5, -19.5) if not any(r[0] - .6 < x < r[2] + .6 and r[1] - .6 < y < r[3] + .6 for r in _RECTS)]
_MOOD = {'fix': ('wave2', 'smile'), 'plop': ('jump', 'smile'), 'fin': ('wave2', 'smile'), 'epi': ('hold', 'red'), 'mayor': ('stare', 'wide'), 'cta': ('wave2', 'smile'), 'mid': ('stare', 'wide'), 'real': ('panic', 'scared'), 'reveal': ('stare', 'wide'), 'step': ('panic', 'scared'), 'omen': ('stare', 'wide')}
_UNDER_GIANT = ('mid', 'real', 'reveal', 'fix', 'plop', 'fin')
def _vis(cam_, sp, near=2.6, far=26):
    p_ = Vector(cam_['p']); l_ = Vector(cam_['l']); fw = (l_ - p_).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up_ = rt.cross(fw)
    v = Vector((sp[0], sp[1], 1.0)) - p_; zc = v.dot(fw)
    if zc < near or zc > far: return False
    th = 18.0 / cam_['f'] * 0.88; tv = 32.0 / cam_['f'] * 0.88
    return abs(v.dot(rt) / zc) < th and abs(v.dot(up_) / zc) < tv
_rb = random.Random(11)
for s_ in SHOTS:
    mood = _MOOD.get(s_['line'], ('hold', 'red'))
    for k_, c_ in enumerate(s_['cams']):
        if c_['p'][0] > 90: continue
        used = {a[0] for a in s_['actors'] if a[4].get('cam') in (None, k_)}
        pos = [(a[1][0], a[1][1]) for a in s_['actors'] if a[4].get('cam') in (None, k_)]
        pool = [k for k in NPCS if k not in used]; _rb.shuffle(pool)
        cand = [sp for sp in _SPOTS if _vis(c_, sp) and all(math.hypot(sp[0] - q[0], sp[1] - q[1]) > 1.8 for q in pos)]
        if s_['line'] in _UNDER_GIANT: cand = [sp for sp in cand if not (2 < sp[0] < 17 and -21 < sp[1] < -9)]
        _rb.shuffle(cand)
        for sp, key in zip(cand[:6], pool):
            yaw = math.degrees(math.atan2(c_['p'][0] - sp[0], -(c_['p'][1] - sp[1]))) + _rb.uniform(-25, 25)
            s_['actors'].append(A(key, sp[0], sp[1], yaw, mood[0], cam=k_, ph=_rb.uniform(0, 6), face=mood[1]))
