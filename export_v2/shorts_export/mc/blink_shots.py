# ---------------------------------------------------------------- shot table
import blink_script
SHOTS = []
hz = lambda x, y: (lambda r: int(round(HILL[3] * (1 - r / HILL[2]) ** 1.3)) if r < HILL[2] else 0)(math.hypot(x - HILL[0], y - HILL[1]))
def K(p, l, f=28, kind='in', amt=None, shake=0.0, at=None):
    p = Vector(p); l = Vector(l); d = l - p; push = Vector((0, 0, 0)); lp = Vector((0, 0, 0))
    if kind == 'in': push = d * (amt if amt is not None else .08)
    elif kind == 'out': push = -d * (amt if amt is not None else .06)
    elif kind == 'pan': side = Vector((-d.y, d.x, 0)).normalized(); lp = side * (amt if amt is not None else .8); push = d * .03
    elif kind == 'rise': push = Vector((0, 0, amt if amt is not None else 1.2)); lp = Vector((0, 0, (amt if amt is not None else 1.2) * .5))
    return dict(p=tuple(p), l=tuple(l), f=f, push=tuple(push), lpush=tuple(lp), shake=shake, at=at)
def A(key, x, y, yaw=0, kind='idle', z=0, **prm): return (key, (x, y, z), yaw, kind, prm)
def shot(line, cams, actors, fx=None, night=False): SHOTS.append(dict(line=line, cams=cams, actors=actors, fx=fx, night=night))
GX, GY0 = 42, 92
GSIT = lambda y=GY0, x=GX: A('giant', x, y, 0, 'gsit', z=hz(x, y))
def line_up(xs, y, keys, yaw=0, face='wide', kind='stare'): return [A(k, x, y + .35 * math.sin(i * 1.7), yaw, kind, ph=i * .9, face=face) for i, (x, k) in enumerate(zip(xs, keys))]
CROWD = line_up([6 + 3.1 * i for i in range(12)], -.5, NPCS)

shot('hook', [K((26, -9, 2.6), (30, 38, 12), 24, 'in', .03), K((24, -3.4, 1.55), (24, 0, 1.5), 50, 'in', .06), K((30, -6, 3), (42, 94, 27), 80, 'in', .06)],
     CROWD + [GSIT()])
shot('g1', [K((103.0, 1.2, 1.9), (102, 5.1, .7), 30, 'in', .08)], [A('nora', 102, 4.3, 0, 'lie', z=.62, dz=0, face='wide')])
shot('g2', [K((3.4, -5.0, 1.7), (4.3, -9.6, 1.3), 30, 'in', .08)],
     [A('marge', 2.6, -7.6, 180, 'drop', face='shut'), A('kofi', 6.1, -7.6, 180, 'drop', face='shut'), A('piper', 4.4, -7.0, 180, 'stare', face='wide')],
     fx=lambda lt, dur, k, ct: [('tear', i, (2.6 + (i % 2) * 3.5 + .02, -7.95, 1.9 - ((ct * 1.6 + i * .21) % .5)), 1, 1) for i in range(4)])
shot('g3', [K((17, -11.5, 2.4), (17, -21, 4.6), 26, 'in', .05)], [A('mayor', 14.2, -17.6, 0, 'stare', face='shades'), A('bram', 20.5, -17.6, 0, 'stare', face='wide')])
shot('g4', [K((1.6, 1.3, .75), (-1.5, 2.4, .6), 40, 'in', .06)], [A('dot', 1.0, .6, 0, 'stare', face='wide')])
shot('g5', [K((23, -8.5, 1.9), (23, -15.5, 1.5), 32, 'in', .07)],
     [A('wren', 22.0, -14.8, -90, 'stare', face='wide'), A('finn', 24.0, -14.8, 90, 'stare', face='wide')] + line_up([19.4, 20.6, 25.6, 26.8], -12.0, ['skye', 'otis', 'ziggy', 'dash'], 0, 'wide'),
     fx=lambda lt, dur, k, ct: [('tear', i, (22.0 + (i % 2) * 2.0 + .3 * (1 if i % 2 else -1), -14.5, 1.65 - ((ct * 1.2 + i * .19) % .6)), 1, 1) for i in range(4)])
shot('g6', [K((12.5, -7.6, 1.7), (12.5, -3.8, 1.75), 42, 'in', .07)], [A('mayor', 14.6, -2.0, 0, 'stare', face='shades')])
shot('they', [K((28, -6, 1.7), (30, 5, 1.8), 30, 'in', .05), K((30, -6, 3), (42, 94, 27), 85, 'in', .06)], line_up([22 + 3.2 * i for i in range(5)], -.2, NPCS[:5]) + [GSIT()])
shot('moved', [K((-9, -3.2, 1.45), (-8, 1.5, 1.4), 30, 'pan', .5), K((-5.2, -2.0, 1.66), (-4, 0.4, 1.62), 50, 'in', .05)],
     [A('milo', -8.6, -.2, 0, 'walk', cam=0, speed=1.6), A('milo', -4.0, .4, 0, 'idle', cam=1, face='neutral')] + line_up([-12, -10, -6.5, -3], 1.2, NPCS[:4]))
shot('broke', [K((-3, -4.4, 1.6), (-3, 0, 1.5), 40, 'in', .06), K((-3, -1.5, 1.66), (-3, 0, 1.62), 80, 'in', .04)],
     [A('milo', -3, 0, 0, 'rub', cam=0), A('milo', -3, 0, 0, 'idle', cam=1, faces=[(0, 'wide'), (.18, 'shut'), (.46, 'wide')])] + line_up([-6.5, -.8], .8, NPCS[4:6], 0, 'wide'))
shot('crowd', [K((10, -8, 2.2), (30, 40, 12), 26, 'in', .03), K((9.5, -3.4, 1.4), (9.5, 0.2, 1.1), 40, 'in', .05), K((4.2, -3.2, 1.45), (4.2, 0, 1.2), 44, 'in', .06)],
     CROWD[:8] + [A('gus', 9.5, .2, 0, 'faint', cam=1, t0=.25, face='scared'), A('marge', 4.2, .4, 0, 'point', cam=2, face='wide'), A('dot', 4.2, -.8, 0, 'stare', cam=2, face='wide'),
                  A('hank', 7.5, .6, 0, 'gasp', cam=1, face='scared')] + [GSIT()],
     fx=lambda lt, dur, k, ct: [('excl', 0, (9.5, .2, 2.2), 1, 1)] if k == 1 and ct > .3 else [])
shot('school', [K((127, -2.0, 2.6), (127, 9, 2.0), 26, 'in', .05), K((123.5, 2.0, 1.8), (131.4, 7.2, 1.0), 28, 'pan', .5), K((130.4, 2.6, 1.5), (130.4, 7.2, 1.35), 46, 'in', .05)],
     [A(k, 122.7 + 4 * (i % 3) + .5, 3.1 + 2.1 * (i // 3), 180, 'stare', z=-.0, face='wide', ph=i) for i, k in enumerate(NPCS[:6])] +
     [A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, z=0, cam=1, face='neutral'), A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, cam=2, face='neutral')] +
     [A('kofi', 129.8, 4.0, 0, 'point', cam=2, face='wide'), A('piper', 131.2, 4.0, 0, 'point', cam=2, face='wide')])
shot('omen', [K((12, -7, 2.0), (20, 5, 1.5), 26, 'in', .05), K((30, -6, 3), (42, 94, 25), 80, 'in', .05), K((24, -6, 3), (42, 62, 20), 44, 'in', .05)],
     line_up([10 + 3.1 * i for i in range(6)], -.2, NPCS[:6]) + [GSIT(), A('giant', 42, 66, 0, 'gsit', z=hz(42, 66), cam=2), A('giant', 42, 92, 0, 'gcry', z=hz(42, 92)) if False else GSIT()],
     fx=lambda lt, dur, k, ct: [('tear', i, (42 + (i % 2 * 2 - 1) * 2.2, 90.8 - .8 * (i // 2), hz(42, 92) + 8 - ((ct * 2.5 + i * .3) % 6)), 1, 6.0) for i in range(6)] if k == 1 else [],
     night=True)
shot('thu', [K((15.5, -4.5, 1.5), (15.5, .5, 1.4), 40, 'in', .05), K((14.8, -2.4, 1.28), (14.8, .3, 1.2), 56, 'in', .05), K((14.8, -1.8, 1.4), (14.8, .3, 1.35), 90, 'in', .04)],
     [A('pip', 14.8, .3, 0, 'idle', cam=0, face='wide'), A('pip', 14.8, .3, 0, 'sneeze', cam=1, faces=[(0, 'wide'), (.5, 'shut'), (.95, 'wide')]), A('pip', 14.8, .3, 0, 'idle', cam=2, faces=[(0, 'wide'), (.12, 'shut'), (.5, 'wide')])] + line_up([8, 11, 18.5, 21.5], .8, NPCS[:4]),
     fx=lambda lt, dur, k, ct: [('hat', 0, (14.8, .3, 1.72), 1, 1)])
def step_fx(lt, dur, k, ct):
    out = []
    if k == 1: out.append(('foot', 0, (14.8, .4, 14 - 14 * ease(ct / .85)), 1, 1))
    if k == 2:
        out.append(('foot', 0, (14.8, .4, 0), 1, 1)); out.append(('hat', 0, (18.6, 1.9, .2 + 1.2 * (1 - abs(ease(ct / .45) * 2 - 1))), 1, 1))
        out += [('dust', i, (14.8 + math.cos(i * .63) * (2.2 + 3 * ct), .4 + math.sin(i * .63) * (4.6 + 3 * ct), .6 + .8 * ct), 1, .5 + ct * 1.2) for i in range(10)]
    return out
shot('step', [K((20, -6, 1.8), (20, 3, 1.6), 30, 'st', shake=.09), K((14.8, -2.7, .4), (14.8, .5, 10), 22, 'st', shake=.05), K((17.5, -7, 2.2), (14.8, .3, 1.3), 30, 'in', .05, shake=.04)],
     line_up([8, 11, 18.5, 21.5, 24.5], 1.2, NPCS[4:9], 0, 'scared', 'panic'), fx=step_fx)
shot('ult', [K((14, -9, 22), (14, -9, 0), 30, 'in', .08), K((12, -3.3, 1.95), (12.6, .1, 1.85), 56, 'in', .06), K((18, -8, 2.0), (42, 38, 18), 50, 'in', .05), K((7, -6, 1.8), (12, .1, 1.8), 34, 'in', .05), K((14, -17, 6), (14, -9.5, 1.0), 34, 'in', .04)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), A('milo', 14, -9, 0, 'idle', cam=4, face='neutral')] + [A(k, 14 + 3.0 * math.cos(math.radians(a)), -9 + 3.0 * math.sin(math.radians(a)), face(14 + 3.0 * math.cos(math.radians(a)), -9 + 3.0 * math.sin(math.radians(a)), 14, -9) if False else 0, 'stare', cam=0, ph=i, face='wide') for i, (k, a) in enumerate(zip(NPCS[:10], range(0, 360, 36)))] +
     [A('mayor', 12.6, .1, 0, 'point', cam=1, face='shades'), A('mayor', 12.6, .1, 0, 'point', cam=3, face='shades'), A('giant', 42, 40, 0, 'gsit', z=hz(42, 40), cam=2)])
shot('mid', [K((14, -17, 3), (20, -6, 2), 30, 'in', .05), K((30, -10, 3), (42, 60, 28), 50, 'in', .05)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), A('giant', 42, 60, 0, 'gup', z=hz(42, 60), cam=1, dur=1.2)], night=True)
shot('real', [K((24, -6, .4), (40, 4, 14), 20, 'in', .04), K((6, -12, 2.5), (30, -8, 12), 20, 'in', .04), K((14, -14.5, 1.3), (14, 2, 14), 22, 'in', .05)],
     [A('giant', 40, 8, 0, 'gwalk', cam=0, f=0.0), A('giant', 34, -2, 0, 'greach', cam=1), A('giant', 14, 4, 0, 'greach', cam=2), A('milo', 14, -9.2, 0, 'idle', cam=2, faces=[(0, 'scared'), (.7, 'shut')])] + [A('tilly', 5, -12, 0, 'stare', cam=1, face='wide')], night=True)
shot('reveal', [K((13.4, -11.6, 1.8), (14, -9, 1.7), 54, 'in', .05), K((22, -14, 5), (40, 4, 18), 26, 'in', .04), K((24, -6, 3), (40, 6, 16), 32, 'in', .04), K((30, -4, 5), (38, 0, 18), 30, 'in', .04)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='wide'), A('giant', 40, 4, 0, 'cover', cam=1), A('giant', 40, 4, 0, 'gcry', cam=2), A('giant', 38, 0, 0, 'cover', cam=3)], night=True,
     fx=lambda lt, dur, k, ct: [('tear', i, (40 + (i % 2 * 2 - 1) * 1.9, 2.2 - .6 * (i // 2), 14 - ((ct * 3 + i * .31) % 6)), 1, 6.0) for i in range(6)] if k == 2 else [])
shot('fix', [K((14, -6.5, 1.6), (14, -9.5, 1.9), 34, 'in', .05), K((14, -3.6, 2.4), (14, -12, 1.4), 26, 'in', .05), K((14, -3.0, .55), (14, -11, .9), 36, 'in', .05)],
     [A('milo', 14, -10.6, 0, 'wave', cam=0, face='smile')] + [A(k, 14 + 2.6 * math.cos(math.radians(a)), -10.6 + 2.6 * math.sin(math.radians(a)), 0, 'wave2', cam=0, ph=i, face='smile') for i, (k, a) in enumerate(zip(NPCS[:6], range(20, 160, 24)))] +
     [A(k, 14 + 3.2 * math.cos(math.radians(a)), -10.6 + 3.2 * math.sin(math.radians(a)), 0, 'stare', cam=1, ph=i, face='shut') for i, (k, a) in enumerate(zip(NPCS[:9], range(0, 360, 40)))] +
     [A(k, 14 + 2.2 * math.cos(math.radians(a)), -10.6 + 2.2 * math.sin(math.radians(a)), 0, 'cry', cam=2, ph=i, face='cry') for i, (k, a) in enumerate(zip(NPCS[:5], range(-30, 230, 60)))],
     fx=lambda lt, dur, k, ct: [('water', 0, (0, 0, 0), 1, (1, 1, .02 if k < 2 else .02 + .7 * ease(ct / (dur / 3 * .9))))] if k == 2 else [])
shot('fin', [K((8, -19, 2), (14, -8, 8), 22, 'in', .04), K((17, -14, 2.2), (14, -8.5, 7.5), 26, 'in', .04), K((9, -22.5, 2.0), (14, -6, 15), 22, 'in', .04)],
     [A('giant', 14, -2, 0, 'gwalk', cam=0, f=2.2, to=(14, -10), dur=1.4), A('giant', 14, -9, 0, 'greach', cam=1), A('pip', 9.0, -8.2, 0, 'wave', cam=1, face='smile'), A('giant', 14, -9, 0, 'gwave', cam=2), A('milo', 8.5, -11, 0, 'wave', cam=2, face='smile')],
     fx=lambda lt, dur, k, ct: [('water', 0, (0, 0, 0), 1, (1, 1, .55))])
shot('epi', [K((14, -3.5, 1.4), (14, -9, 1.0), 40, 'in', .05), K((4.4, -4.6, 1.6), (4.4, -8.6, 1.4), 42, 'in', .06)],
     [A(k, 14 + 2.0 * math.cos(math.radians(a)), -9.2 + 1.6 * math.sin(math.radians(a)), 0, 'jump', cam=0, ph=i, faces=[(0, 'smile'), (.3, 'shut'), (.5, 'smile'), (.8, 'shut'), (1.0, 'smile')]) for i, (k, a) in enumerate(zip(NPCS[:6], range(0, 360, 60)))] +
     [A('marge', 4.4, -7.4, 180, 'drop', cam=1, face='shut'), A('kofi', 6.4, -7.6, 180, 'stare', cam=1, face='smile')],
     fx=lambda lt, dur, k, ct: ([('tear', i, (4.4 + .1 * i - .3, -7.55, 1.85 - ((ct * 2 + i * .17) % .5)), 1, 1.4) for i in range(4)] if k == 1 else []) + [('water', 0, (0, 0, 0), 1, (1, 1, .3))])
shot('mayor', [K((12, -3.3, 1.95), (12.6, .1, 1.85), 58, 'in', .06), K((12.6, -1.6, 1.88), (12.6, .1, 1.86), 90, 'in', .04), K((10, -5, 1.8), (13, .1, 1.7), 34, 'in', .05)],
     [A('mayor', 12.6, .1, 0, 'idle', cam=0, face='shades'), A('mayor', 12.6, .1, 0, 'idle', cam=1, faces=[(0, 'shades'), (.3, 'flat'), (.55, 'shades')]), A('mayor', 12.6, .1, 0, 'idle', cam=2, face='shades')] + line_up([7, 9.4, 15.8, 18.2], .8, NPCS[:4], 0, 'wide'))
shot('cta', [K((14, -6.4, 1.7), (14, -9, 1.62), 36, 'in', .05), K((14, -7.9, 1.7), (14, -9, 1.66), 70, 'in', .03)],
     [A('milo', 14, -9, 0, 'point', cam=0, face='smile'), A('milo', 14, -9, 0, 'idle', cam=1, faces=[(0, 'smile'), (.45, 'shut'), (1.2, 'smile')])] +
     line_up([9, 11.4, 16.6, 19], -8.2, NPCS[:4], 0, 'smile', 'wave2'))
