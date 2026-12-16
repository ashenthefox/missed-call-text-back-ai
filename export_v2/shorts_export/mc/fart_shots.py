def Z(i): return 'zombie' if i == 0 else 'zombie%d' % (i + 1)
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


# ================= MAYOR-FARTS SHORT: shots (each phrase = one camera) =================
def gas(x, y, z, ct, t0, dx=-1, n=8, life=1.9, spd=1.0):
    d = ct - t0
    if d < 0 or d > life: return []
    return [('gas', i, (x + dx * (.2 + spd * d * (.55 + .22 * i)), y + .26 * math.sin(i * 2.3 + d * 3), z + .1 * (i % 3) + .22 * d), 1, .35 + .75 * d * (1 - .25 * i / n)) for i in range(n)]
def PN(lst, off=0, ks=None):
    """clothespin on each (x, y, yaw[, sc]) nose"""
    def f(lt, dur, k, ct):
        if ks is not None and k not in ks: return []
        out = []
        for i, a in enumerate(lst):
            x, y, yw = a[0], a[1], a[2]; s_ = a[3] if len(a) > 3 else 1.0
            out.append(('pin', off + i, (x + math.sin(D(yw)) * .30 * s_, y - math.cos(D(yw)) * .30 * s_, 1.50 * s_), 1, 1.0))
        return out
    return f
def FXS(*fs):
    return lambda lt, dur, k, ct: sum([f(lt, dur, k, ct) for f in fs], [])
def ONLY(kk, f):
    return lambda lt, dur, k, ct: f(lt, dur, k, ct) if k == kk else []
def line_ps(x0, y0, n, dx, yaw, keys, **kw):
    return [(keys[i % len(keys)], x0 + dx * i, y0 + .35 * math.sin(i * 1.7), yaw) for i in range(n)]
def npcs(pos, face='wide', kind='sway', **kw):
    return [A(k, x, y, yw, kind, face=face, ph=i * .9, **kw) for i, (k, x, y, yw) in enumerate(pos)]
def bees(cx, cy, cz, ct, n=8, r=.9):
    return [('bee', i, (cx + r * math.cos(ct * (2.5 + .3 * i) + i), cy + r * math.sin(ct * (2.2 + .25 * i) + i * 1.3), cz + .35 * math.sin(ct * 3 + i)), 1, 1.8) for i in range(n)]
N = NPCS


def arc(cx, cy, r, n, a0, a1, keys):
    out = []
    for j in range(n):
        a = math.radians(a0 + (a1 - a0) * j / max(1, n - 1)); x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        out.append((keys[j % len(keys)], x, y, YW(x, y, cx, cy)))
    return out
def PNL(lst): return [(x, y, yw) for (_, x, y, yw) in lst]
def bedfx(x0, y0, sp, k_on):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        x = x0 + sp * ct
        return [('bed', 0, (x + .55, y0, 1.05), 1, 1.0), ('bedp', 0, (x + .55 - .28, y0, 1.18), 1, 1.0)]
    return f
def boom(x, y, z, ct, t0):
    d = ct - t0
    if d < 0 or d > 1.2: return []
    return [('expl', 0, (x, y, z + 1.0 * d), 1, .3 + 1.4 * ease(d / .5) * (1 - .4 * ease((d - .5) / .7)))] + [('dust', i, (x + math.cos(i * .63) * (.8 + 2.4 * d), y + math.sin(i * .63) * (.8 + 2.4 * d), 1 + 1.0 * d), 1, .5 + d) for i in range(10)]
def cloudx(k_on, x0, x1, y, n, big=1.1):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        return [('gas', i, (x0 + (x1 - x0) * i / max(1, n - 1), y + .35 * math.sin(i * 2.1 + ct), .8 + .34 * (i % 3) + .06 * math.sin(ct * 4 + i)), 1, big * (.8 + .22 * ((i * 5) % 3)) + .05 * math.sin(ct * 3 + i)) for i in range(n)]
    return f
def cloud(k_on, x0, x1, y0, y1, n, ct_s=3.0, big=1.4):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        return [('gas', i, (x0 + (x1 - x0) * ((i * 7) % n) / n + .12 * math.sin(ct * 2 + i), y0 + (y1 - y0) * i / max(1, n - 1), .9 + .28 * (i % 4) + .06 * math.sin(ct * 4 + i)), 1, big + .1 * math.sin(ct * ct_s + i)) for i in range(n)]
    return f

# ---- hook
_h = line_ps(-30.5, -.7, 6, 1.3, 0, N[2:9])
shot('hook', [K((-27.6, -3.3, 1.3), (-27.6, -.7, 1.45), 30, 'in', .05), K((-27.3, -3.3, 1.2), (-27.3, -.3, 1.25), 30, 'in', .05), K((-28.2, -2.2, 1.7), (-27.9, -.3, 1.65), 40, 'in', .06)],
     npcs(_h, 'wide', 'sway', cam=0) + [A('sage', -27.9, -.3, 90, 'stoic', cam=1, face='wide'), A('mayor', -26.6, -.3, 90, 'coat', cam=1, face='grin'),
      A('sage', -27.9, -.3, 90, 'stoic', cam=2, faces=[(0, 'wide'), (.6, 'red')], bub='bPW', bt=(.5, 1.6), bz=2.1)],
     fx=FXS(PN(PNL(_h), 0, (0,)), ONLY(1, lambda lt, dur, k, ct: gas(-27.2, -.3, 1.0, ct, .65, -1, 8, 1.3)), ONLY(2, lambda lt, dur, k, ct: gas(-27.3, -.3, 1.0, ct + .3, .0, -1, 8, 1.8) + PN([(-27.9, -.3, 90)], 0)(lt, dur, k, ct))))
# ---- g1 clothespins
_g1 = [('kofi', -20.4, 1.3, 0), ('piper', -19.2, 1.2, 0), ('biff', -18.0, 1.3, 0)]
shot('g1', [K((-19.2, -.9, 1.5), (-19.2, 1.3, 1.45), 28, 'in', .05), K((-19.3, .1, 1.66), (-19.2, 1.2, 1.62), 40, 'in', .05)],
     npcs(_g1, 'smile', 'sway', cam=0) + [A('piper', -19.2, 1.2, 0, 'pinch', cam=1, faces=[(0, 'flat'), (.5, 'red')])],
     fx=FXS(PN(PNL(_g1), 0, (0,)), PN([(-19.2, 1.2, 0)], 0, (1,))))
# ---- g2 gas-alarm mat
shot('g2', [K((-31.6, -3.2, 1.0), (-31.2, -.5, .55), 28, 'in', .05), K((-31.6, -3.8, 1.5), (-30.6, -.6, 1.35), 34, 'in', .05)],
     [A('gus', -30.7, -1.0, 0, 'sway', cam=1, face='wide', bub='bAL', bt=(.4, 1.6), bz=2.1)],
     fx=ONLY(1, lambda lt, dur, k, ct: PN([(-30.7, -1.0, 0)], 0)(lt, dur, k, ct) + ([('flow', i, (-29.25, -1.45, .8 + .22 * i), 1, .5) for i in range(2)] if ct > .4 else [])))
# ---- g3 no walls, no guards, no zombie
_cheer = [('nora', 14.4, -18.2, 180), ('hank', 15.8, -18.0, 180), ('gus', 17.2, -18.3, 180), ('marge', 18.6, -18.0, 180), ('dot', 20.0, -18.2, 180)]
shot('g3', [K((37.6, .6, 1.8), (37.5, -3.5, 2.1), 28, 'in', .05), K((17.0, -13.0, 3.0), (17.0, -20.9, 3.6), 30, 'in', .06), K((17.2, -13.4, 1.5), (17.2, -18.4, 1.7), 30, 'in', .05)],
     [A('mayor', 17, -19.4, 180, 'wave', cam=1, face='grin')] + [A(k, x, y, yw, 'wave2', cam=2, face='smile', ph=i) for i, (k, x, y, yw) in enumerate(_cheer)],
     fx=PN(PNL(_cheer), 0, (2,)))
# ---- rule : law at the hall, far arc of nose-pinchers around the hero
_ring = arc(12.5, -11.4, 2.7, 8, 15, 165, N)
shot('rule', [K((17.0, -15.0, 1.3), (17.0, -20.4, 1.9), 28, 'in', .05), K((12.4, -8.2, 1.0), (12.5, -11.4, 1.5), 28, 'in', .06)],
     [A('mayor', 17, -19.8, 180, 'point', cam=0, face='grin')] + [A(k, x, y, yw, 'pinch', cam=1, faces=[(0, 'scared'), (.7, 'red')], ph=i) for i, (k, x, y, yw) in enumerate(_ring)] + [A('milo', 12.5, -11.4, 180, 'stoic', cam=1), A('mayor', 13.9, -10.0, 180, 'coat', cam=1, face='grin')],
     fx=PN(PNL(_ring), 0, (1,)))
# ---- arr : hero walks in with bed, then the welcome sign
shot('arr', [K((-26.4, -3.3, 1.2), (-30.8, -.4, 1.2), 30, 'in', .04), K((-35.0, -8.6, 2.3), (-35.0, -3.6, 2.5), 26, 'in', .05)],
     [A('milo', -31.8, -.4, 90, 'hwalk', cam=0, speed=1.2)] + [A('nora', -30.0, 1.4, 0, 'sway', cam=0, face='wide')] + [A('milo', -37.8, -5.3, 90, 'walk', cam=1, speed=1.2)],
     fx=FXS(bedfx(-31.8, -.4, 1.2, 0), PN([(-30.0, 1.4, 0)], 0, (0,))))
# ---- brk : coat, run
shot('brk', [K((-27.4, -3.3, 1.2), (-27.6, -.2, 1.3), 28, 'in', .05), K((-22.3, -3.2, .85), (-27.4, -.2, 1.1), 40, 'in', .05, shake=.04)],
     [A('mayor', -26.9, -.2, 90, 'coat', cam=0, face='grin'), A('milo', -28.3, -.2, 90, 'stoic', cam=0), A('milo', -30.0, -.2, 90, 'run', cam=1, speed=4.2), A('mayor', -26.0, -.2, 90, 'coat', cam=1, face='grin')],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: gas(-27.5, -.2, 1.0, ct, .85, -1, 8, 1.2)), ONLY(1, lambda lt, dur, k, ct: gas(-26.6, -.2, 1.0, ct + .3, .0, -1, 8, 1.6))))
# ---- chase : bakery stall (x 30-34), barrel (35.6,-4.6)
shot('chase', [K((24.5, -9.0, 1.3), (29.5, -7.0, 1.2), 28, 'in', .05), K((35.6, -8.6, 1.5), (35.6, -4.6, 1.0), 28, 'in', .06), K((31.4, -8.0, 1.3), (34.6, -4.6, 1.1), 36, 'in', .05)],
     [A('milo', 24.5, -7.2, 90, 'run', cam=0, speed=3.6), A('mayor', 22.6, -7.2, 90, 'run', cam=0, face='grin'), A('kofi', 31.6, -6.2, 180, 'gasp', cam=0, face='scared')] +
     [A('milo', 35.6, -4.6, 0, 'idle', z=-.55, cam=1), A('mayor', 33.4, -4.6, 270, 'coat', cam=2, face='grin'), A('milo', 35.6, -4.6, 0, 'idle', z=-.55, cam=2, bub='bNN', bt=(.7, 2.0), bz=2.3)],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: [('fly', i, (31.0 + .5 * math.cos(ct * 6 + i), -5.6 + .4 * math.sin(ct * 5 + i), 1.5 + .2 * i), 1, 1.0) for i in range(5)]), ONLY(2, lambda lt, dur, k, ct: gas(33.9, -4.6, .95, ct, .45, 1, 8, 1.4))))
# ---- lunch : everyone moves away
_t1 = [(N[i], 30.9 + .85 * i, -14.65, 180) for i in range(4)] + [(N[4 + i], 30.9 + .85 * i, -13.25, 0) for i in range(4)]
shot('lunch', [K((32.5, -7.2, 2.2), (32.5, -13.5, 1.5), 26, 'in', .04), K((34.8, -8.4, 2.6), (32.4, -12.2, 1.6), 40, 'in', .05)],
     [A(k, x, y, yw, 'sit', z=1.0, cam=0, face='smile', ph=i) for i, (k, x, y, yw) in enumerate(_t1)] + [A('milo', 34.1, -11.0, 180, 'sit', z=1.0, cam=0)] +
     [A(k, x, y, yw, 'walk', z=1.0, cam=1, speed=1.8, face='flat', ph=i) for i, (k, x, y, yw) in enumerate([('kofi', 31.6, -11.6, 270), ('piper', 33.0, -11.9, 270), ('biff', 34.5, -11.5, 270)])] + [A('milo', 32.4, -12.4, 180, 'sit', z=1.0, cam=1, bub='bPW', bt=(.9, 2.2), bz=1.9)],
     fx=PN(PNL(_t1), 0, (0,)))
# ---- night : hay pile + groan  (night)
shot('night', [K((-12.6, .5, 1.2), (-16.0, 5.6, 1.9), 30, 'in', .05), K((-12.6, 1.8, 3.4), (-16.5, 5.2, 2.5), 34, 'in', .06, shake=.03)],
     [A('milo', -16.5, 5.2, 90, 'lie', z=2.3, dz=0, cam=0), A('milo', -16.5, 5.2, 90, 'lie', z=2.3, dz=0, cam=1)], night=True,
     fx=lambda lt, dur, k, ct: [('geyes', 0, (-21.0, 1.4, .7), 1, 1.6 + .1 * math.sin(ct * 6))] if k == 1 else [])
# ---- clue : zombie
shot('clue', [K((-9.3, -.9, 1.6), (-9.0, .4, 1.6), 38, 'in', .06), K((-14.0, -1.6, 1.4), (-10.5, .4, 1.2), 28, 'in', .05)],
     [A('zombie', -9.0, .4, 0, 'idle', cam=0, face='wide'), A('zombie', -10.8, .4, 270, 'zwalk', cam=1, speed=.5, face='wide')], night=True)
# ---- mabel : third night, well, bees (night)
shot('mabel', [K((0.0, -2.8, 6.5), (6.0, -9.0, 1.5), 24, 'in', .05), K((3.2, -4.6, 1.5), (4.5, -8.6, 1.5), 32, 'in', .05), K((.2, -7.4, 1.1), (.9, -9.3, .8), 34, 'in', .05)],
     [A('mabel', 4.5, -8.2, 180, 'rub', cam=1, face='smile'), A('zombie', 4.5, -14.6, 180, 'zwalk', cam=1, speed=.4, face='wide')], night=True,
     fx=lambda lt, dur, k, ct: bees(.9, -9.3, 1.1, ct, 8, .6) if k == 2 else [])
# ---- sniff : morning, town sniffs hero (camera in the ring gap)
_sn = [(N[i], 14.0 + 2.2 * math.cos(math.radians(40 * i)), -9.6 + 2.2 * math.sin(math.radians(40 * i)), YW(14.0 + 2.2 * math.cos(math.radians(40 * i)), -9.6 + 2.2 * math.sin(math.radians(40 * i)), 14.0, -9.6)) for i in range(9)]
shot('sniff', [K((14.0, -3.6, 2.2), (14.0, -9.6, 1.2), 26, 'in', .05), K((17.2, -8.4, 1.1), (14.0, -9.6, 1.5), 34, 'in', .05), K((16.2, -6.7, 1.6), (16.2, -8.4, 1.58), 42, 'in', .05), K((12.0, -7.0, 1.7), (14.0, -9.0, 1.7), 34, 'in', .06)],
     [A(k, x, y, yw, 'sniff', face='flat', ph=i) for i, (k, x, y, yw) in enumerate(_sn)] + [A('milo', 14.0, -9.6, 180, 'stoic')] +
     [A('ivy', 16.2, -8.4, 270, 'sway', cam=2, faces=[(0, 'wide'), (.6, 'flat')], bub='bSH', bt=(.1, 1.6), bz=2.0), A('sage', 14.0, -8.6, 0, 'sway', cam=3, face='flat', bub='bNT', bt=(.2, 2.0), bz=2.2)],
     fx=PN(PNL(_sn), 0, (0, 1, 2)))
# ---- may : mayor scene
shot('may', [K((14.5, -13.8, 1.4), (16.2, -18.6, 1.5), 28, 'in', .05), K((17.2, -15.4, 1.9), (17.0, -19.2, 1.7), 36, 'in', .05), K((17.2, -15.6, 1.3), (17.0, -19.2, 1.2), 34, 'in', .06)],
     [A('milo', 15.4, -17.6, 0, 'stoic'), A('mayor', 17.0, -19.2, 180, 'point', cam=0, face='shades'), A('mayor', 17.0, -19.2, 180, 'idle', cam=1, face='shades', bub='bST', bt=(.1, 1.6), bz=2.3), A('mayor', 17.0, -19.2, 180, 'coat', cam=2, face='grin', bub='bTD', bt=(.2, 1.8), bz=2.3)])
# ---- mid : zombies march across the square (night)
_zm = [(17.0 + 2.2 * i, -11.0 + (.9 if i % 2 else -.1) + .3 * math.sin(i), 270) for i in range(6)]
shot('mid', [K((13.0, -11.0, 1.3), (22.0, -11.0, 1.3), 26, 'in', .05), K((14.0, -10.6, .4), (24.0, -11.0, .9), 24, 'in', .05, shake=.05)],
     [A(Z(i), x, y, yw, 'zwalk', speed=1.1, face='wide', ph=i) for i, (x, y, yw) in enumerate(_zm)], night=True,
     fx=lambda lt, dur, k, ct: [('geyes', 0, (30.0 - 1.0 * lt, -11.4, .9), 1, 1.0)])
# ---- wall : they gag at the cloud (crowd near camera, zombies far, cloud between)
_cr = [(N[i], 11.8 + 1.2 * (i % 3), -8.4 - 1.2 * (i // 3), 0) for i in range(9)]
_zg = [(Z(i), 12.2 + 1.4 * i, -15.2 - .3 * (i % 2), 180) for i in range(3)]
shot('wall', [K((13.0, -5.4, 1.9), (13.2, -13.6, 1.4), 26, 'in', .05, shake=.02), K((17.5, -10.5, 1.3), (13.5, -15.2, 1.3), 28, 'in', .05)],
     [A(k, x, y, yw, 'pinch', cam=0, face='scared', ph=i) for i, (k, x, y, yw) in enumerate(_cr)] + [A(k, x, y, yw, 'gag', cam=0, face='red', ph=i) for i, (k, x, y, yw) in enumerate(_zg)] +
     [A(Z(i), 12.2 + 1.4 * i, -15.2 - .3 * (i % 2), 0, 'zwalk', cam=1, speed=1.4, face='wide', ph=i) for i in range(3)], night=True,
     fx=cloudx(0, 11.6, 15.6, -12.6, 8, 1.1))
# ---- only : they look at me
shot('only', [K((16.5, -13.0, 1.5), (16.6, -11.0, 1.5), 34, 'in', .06), K((21.0, -11.8, 1.5), (10.6, -11.0, 1.4), 36, 'in', .05), K((12.6, -11.0, 1.72), (10.9, -11.0, 1.72), 50, 'in', .06)],
     [A('zombie', 16.6, -11.0, 0, 'idle', cam=0, faces=[(0, 'flat'), (.5, 'wide')]), A('zombie2', 18.0, -10.0, 0, 'idle', cam=0, face='wide')] +
     [A('milo', 10.9, -11.0, 90, 'stoic', cam=1), A('milo', 10.9, -11.0, 90, 'stoic', cam=2)] + [A(N[i], 9.2 + 1.0 * (i % 3), -13.0 + 1.4 * (i // 3), 90, 'pinch', cam=1, face='scared', ph=i) for i in range(6)] + [A('zombie', 16.2, -11.4, 270, 'idle', cam=1, face='wide'), A('zombie2', 15.2, -10.2, 270, 'idle', cam=1, face='wide')], night=True,
     fx=PN([(9.2 + 1.0 * (i % 3), -13.0 + 1.4 * (i // 3), 90) for i in range(6)], 0, (1,)))
# ---- reveal : the smell is the wall
shot('reveal', [K((13.6, -9.0, 1.3), (13.6, -12.6, 1.3), 28, 'in', .06), K((14.0, -4.6, 5.8), (14.0, -12.6, 1.0), 24, 'in', .05)],
     [A(Z(i), 11.8 + 1.4 * i, -15.6 - .3 * (i % 2), 180, 'gag', cam=1, face='red', ph=i) for i in range(4)] + [A(N[i], 11.2 + 1.2 * i, -8.6, 0, 'pinch', cam=1, face='smile', ph=i) for i in range(4)], night=True,
     fx=FXS(cloudx(0, 11.4, 16.0, -12.6, 12, 1.0), cloudx(1, 10.6, 17.0, -12.6, 14, 1.2), ONLY(0, lambda lt, dur, k, ct: [('fly', i, (13.6 + .4 * math.cos(ct * 6 + i), -12.0 + .4 * math.sin(ct * 5 + i), 1.6 + .2 * i), 1, 1.0) for i in range(5)])))
# ---- motive : mayor protects
shot('motive', [K((17.0, -16.5, 1.7), (17.0, -19.0, 1.7), 40, 'in', .05), K((11.6, -17.4, .75), (15.4, -18.8, 1.2), 30, 'in', .05)],
     [A('mayor', 17.0, -19.0, 180, 'idle', cam=0, face='smile'), A('mayor', 16.0, -18.9, 90, 'point', cam=1, face='smile'), A('milo', 14.4, -18.9, 90, 'stoic', cam=1)])
# ---- fix : stand still, deep breath
_fr = arc(12.5, -11.6, 2.5, 7, 15, 165, N)
shot('fix', [K((12.5, -7.6, .9), (12.5, -11.6, 1.5), 28, 'in', .05), K((14.5, -6.4, 1.3), (12.8, -10.6, 1.5), 40, 'in', .06)],
     [A('milo', 12.5, -11.6, 180, 'stoic')] + [A(k, x, y, yw, 'pinch', cam=0, face='scared', ph=i) for i, (k, x, y, yw) in enumerate(_fr)] +
     [A('mayor', 12.8, -9.9, 180, 'coat', cam=1, face='grin', scs=[(0, 1.0), (.9, 1.12), (1.8, 1.0)])], night=True,
     fx=PN(PNL(_fr), 0, (0,)))
# ---- res : zombies flee, Mabel rises, hug, gag-hug
shot('res', [K((24.5, -7.0, 1.5), (17.5, -11.5, 1.3), 26, 'in', .05, shake=.03), K((4.5, -6.6, .8), (4.5, -10.4, 1.9), 26, 'in', .05), K((7.4, -6.6, 1.6), (4.9, -8.8, 1.5), 34, 'in', .05), K((3.4, -6.4, 1.75), (4.9, -8.8, 1.7), 40, 'in', .06)],
     [A(Z(i), 15.0 + 1.5 * i, -12.0 + 1.1 * i, 90, 'run', cam=0, speed=3.8, face='scared', ph=i) for i in range(4)] + [A('mabel', 4.5, -10.4, 180, 'wrise', z=1.0, cam=1, face='wide'), A('mabel', 4.9, -8.8, 90, 'hug', cam=2, face='smile'), A('milo', 5.9, -8.8, 270, 'hug', cam=2),
      A('mabel', 4.9, -8.8, 90, 'hug', cam=3, faces=[(0, 'smile'), (.6, 'red')], bub='bGG', bt=(.5, 2.0), bz=2.2), A('milo', 5.9, -8.8, 270, 'hug', cam=3)],
     fx=lambda lt, dur, k, ct: (gas(14.5, -11.0, 1.0, ct, 0, 1, 10, 1.9, 1.3) if k == 0 else []) + (poof(4.5, -10.4, ct, .1, .5, 1.2) if k == 1 else []))
# ---- epi : new player arrives -> creeper
shot('epi', [K((-15.4, -2.8, 1.6), (-15.4, 1.6, 1.5), 28, 'in', .05), K((-31.5, -3.4, 1.2), (-34.0, -.4, 1.3), 30, 'in', .04), K((-30.8, -3.0, 1.2), (-30.0, -.5, 1.2), 30, 'in', .04)],
     npcs([(N[i], -18 + 1.3 * i, 1.6, 0) for i in range(5)], 'smile', 'wave', cam=0) + [A('creeper', -34.5, -.4, 90, 'walk', cam=1, speed=1.3), A('creeper', -30.2, -.4, 90, 'idle', cam=2)] +
     [A('nora', -30.0, 1.4, 0, 'sway', cam=1, face='wide')],
     fx=PN([(-18 + 1.3 * i, 1.6, 0) for i in range(5)], 0, (0,)))
# ---- may2 : coat, hiss, BOOM
shot('may2', [K((-27.9, -2.6, 1.3), (-27.8, -.2, 1.35), 30, 'in', .05), K((-31.2, -2.8, 1.65), (-30.0, -.2, 1.6), 40, 'in', .07, shake=.03), K((-22.2, -.2, 2.0), (-29.0, -.2, 1.4), 24, 'in', .04, shake=.06)],
     [A('mayor', -27.0, -.2, 90, 'coat', cam=0, face='grin'), A('creeper', -28.6, -.2, 90, 'idle', cam=0), A('creeper', -30.0, -.4, 90, 'idle', cam=1, scs=[(0, 1.0), (.5, 1.0), (1.4, 1.3)]), A('mayor', -28.0, -.2, 90, 'coat', cam=2, face='grin')],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: gas(-27.6, -.2, 1.0, ct, .5, -1, 8, 1.2)), ONLY(2, lambda lt, dur, k, ct: boom(-29.0, -.2, 1.2, ct, .18))))
# ---- cta : outro, hero centre-front
shot('cta', [K((-2.0, -4.4, 1.5), (-2.0, 0.0, 1.35), 34, 'in', .05), K((-2.0, -3.6, 1.35), (-2.0, 0.0, 1.45), 38, 'in', .05)],
     [A('milo', -2.0, 0.0, 0, 'wave', cam=0), A('milo', -2.0, 0.0, 0, 'pinch', cam=1, bub='bPW', bt=(.3, 2.2), bz=2.1), A('mayor', -.7, -.4, 0, 'coat', cam=1, face='grin')])
