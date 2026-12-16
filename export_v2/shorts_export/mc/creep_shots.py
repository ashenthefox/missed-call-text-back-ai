# ================= HYBRID SHORT 1: THE CREEPER WAS A MISTAKE (each phrase = one camera) =================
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
LP = (159.0, 6.0, .52)
def pig_long(rot=0.0, s=1.0, dx=-.2, dz=0.0):
    p = (LP[0] + dx, LP[1], LP[2] + dz); return [('pigb', 0, p, 1, s, rot), ('pigs', 0, p, 1, s, rot), ('pige', 0, p, 1, s, rot)]
def pig_tall(col='p', rot=0.0, s=1.0, dz=0.0):
    p = (LP[0], LP[1], LP[2] + dz)
    if col == 'g': return [('pgb', 0, p, 1, s, rot), ('pgs', 0, p, 1, s, rot), ('pge', 0, p, 1, s, rot), ('pgm', 0, p, 1, s, rot)]
    return [('ptb', 0, p, 1, s, rot), ('pts', 0, p, 1, s, rot), ('pte', 0, p, 1, s, rot)]
def bm(x, y, z, ct, t0, deb='debg', ndeb=14, big=1.0):
    d = ct - t0
    if d < 0 or d > 1.5: return []
    k = ease(d / .28); fade = max(0.0, 1 - ease((d - .22) / .7)); out = []
    for i in range(10):                                  # fireball: orange/yellow cubes bursting outward
        a = i * 2.399; r = (.25 + 1.5 * k) * (.55 + .45 * ((i * 7) % 5) / 4) * big; zz = z + .6 + .9 * math.sin(a * 1.3) * k * big
        out.append(('flame', i, (x + math.cos(a) * r, y + math.sin(a) * r * .8, zz), 1, (.2 + .32 * k * (1 - .4 * ((i * 3) % 4) / 3)) * fade * big))
    for i in range(10):                                  # smoke puffs: grey-white, linger and rise
        a = i * 1.7 + .6; r = (.4 + 2.2 * ease(d / .9)) * big * (.6 + .4 * ((i * 5) % 4) / 3)
        out.append(('puff', i, (x + math.cos(a) * r, y + math.sin(a) * r * .8, z + .5 + 1.1 * ease(d / 1.1) + .25 * (i % 3)), 1, (.2 + .4 * ease(d / .5)) * big * (1 - ease((d - .8) / .7))))
    out += [(deb, i, (x + math.cos(i * 1.9) * (1.2 + 2.2 * (i % 3)) * d * big, y + math.sin(i * 1.9) * (1.0 + 1.6 * (i % 3)) * d * big, z + .5 + (3.2 + .5 * (i % 4)) * d - 5.0 * d * d), 1, .6 + .35 * (i % 3)) for i in range(ndeb)]
    return out
CAM = lambda *a, **k: K(*a, **k)
CR_, FR_ = 'biff', 'nora'

# ---- hook : town, Ashen waves; creeper; oops
shot('hook', [K((-2.0, -4.4, 1.5), (-2.0, 0.0, 1.35), 30, 'in', .05), K((4.8, -2.3, 1.65), (4.8, 0.0, 1.6), 46, 'in', .04), K((0.0, -4.2, 1.5), (0.0, 0.0, 1.4), 32, 'in', .05)],
     [A('milo', -2.0, 0.0, 0, 'wave', cam=0), A('creeper', 4.8, 0.0, 0, 'idle', cam=1), A('milo', -1.2, 0.0, 0, 'gasp', cam=2), A('creeper', 1.0, 0.0, 0, 'idle', cam=2)],
     fx=lambda lt, dur, k, ct: (em('excl', 0, (-1.2, 0.0, 2.35), ct, .25, 1.5, 1.5) + sweat(-1.5, 0.0, 2.0, ct, .2, 1.6, 1.3) if k == 2 else []))
# ---- g1 : it started as a pig
shot('g1', [K((158.8, 3.4, 1.15), (159.4, 6.0, .9), 42, 'in', .04), K((161.0, 3.3, .75), (159.2, 6.0, .8), 50, 'in', .05), K((159.0, 0.8, 1.55), (159.0, 6.0, 1.1), 30, 'in', .04)],
     [A('milo', 158.2, 4.3, YW(158.2, 4.3, 159, 6), 'point', cam=2)],
     fx=lambda lt, dur, k, ct: pig_long(7 * math.sin(ct * 5)) + (sparks(159.0, 5.4, 1.5, ct, .2, 4, 1.4, 1.0, .8) if k == 0 else []) + (sparks(159.0, 5.4, 1.9, ct, .3, 4, 1.3, 1.0, .9) if k == 2 else []))
# ---- g3 : the creator mixed up the dimensions
def g3fx(lt, dur, k, ct):
    if k == 1: return em('qm', 0, (156.0, 9.0, 3.5), ct, .2, 1.6, 1.6)
    if k == 2:
        u = ease((ct - .45) / .3); hz = 1.4 + (.55 - 1.4) * u; vz = .55 + (1.4 - .55) * u
        return pig_long(0, 1.0) + [('ruh', 0, (158.3, 5.55, .5), 1, (hz, 1, 1)), ('ruv', 0, (160.15, 6.0, .52), 1, (1, 1, vz))]
    return []
shot('g3', [K((152.7, 3.8, 1.75), (152.5, 8.0, 1.95), 32, 'in', .05), K((156.0, 4.6, 2.2), (156.0, 9.8, 2.3), 34, 'in', .05), K((159.0, 2.6, 1.2), (159.0, 6.0, .95), 36, 'in', .04)],
     [A(CR_, 152.3, 6.6, 180, 'point', cam=0)], fx=g3fx)
# ---- g4 : the pig stood straight up
def g4fx(lt, dur, k, ct):
    if k == 0:
        if ct < .35: return pig_long(6 * math.sin(ct * 9))
        d = ct - .35; return pig_tall('p', 0, 1 + .18 * math.sin(min(1, d / .25) * math.pi)) + sparks(159.0, 5.4, 1.2, ct, .35, 5, .9, 1.1, .9)
    if k == 1: return pig_tall('p', 0, 1.0)
    if k == 2: return pig_tall('p', 0, 1.0) + sweat(160.3, 4.3, 2.1, ct, .15, 1.6, 1.3)
    return pig_tall('p', 4 * math.sin(ct * 7), 1.0) + em('qm', 0, (160.0, 6.0, 2.3), ct, .1, 1.5, 1.0)
shot('g4', [K((158.2, 3.4, 1.15), (159.1, 6.0, 1.0), 42, 'in', .04), K((159.0, 3.4, .35), (159.0, 6.0, 1.2), 30, 'rise', 1.0), K((161.2, 3.0, 1.2), (159.0, 6.0, 1.0), 40, 'in', .04), K((159.0, 3.5, 1.3), (159.0, 6.0, 1.62), 50, 'in', .06)],
     [A('milo', 161.6, 3.0, YW(161.6, 3.0, 159, 6), 'gasp', cam=2)], fx=g4fx)
# ---- g5 : it still looked at the player
def g5fx(lt, dur, k, ct):
    if k == 0:
        ax = 156.6 + 4.8 * min(1.0, ct / max(dur * .45, .3)); return pig_tall('p', math.degrees(math.atan2(ax - 159.0, 2.2)))
    return pig_tall('p', 0, 1.0) + em('excl', 0, (159.9, 5.4, 2.0), ct, .35, 1.2, .9)
shot('g5', [K((159.0, 1.4, 1.5), (159.0, 6.0, 1.2), 30, 'in', .04), K((159.0, 3.3, 1.35), (159.0, 6.0, 1.65), 52, 'in', .05)],
     [A('milo', 156.6, 3.8, 90, 'walk', cam=0, to=(161.4, 3.8), speed=1.4)], fx=g5fx)
# ---- g5b : he thought it was creepy
shot('g5b', [K((152.5, 3.4, 1.65), (152.4, 6.2, 1.7), 36, 'in', .05)], [A(CR_, 152.4, 6.2, 0, 'gasp')],
     fx=lambda lt, dur, k, ct: em('excl', 0, (152.4, 6.2, 2.45), ct, .2, 1.4, 1.0) + sweat(151.9, 6.2, 2.1, ct, .3, 1.4, 1.2))
# ---- g6 : he could have deleted it
shot('g6', [K((163.4, 4.2, 1.8), (164.5, 9.8, 2.0), 32, 'in', .05)], [A(CR_, 164.5, 6.8, 180, 'point')],
     fx=lambda lt, dur, k, ct: em('qm', 0, (165.6, 8.4, 3.3), ct, .3, 1.6, 1.5))
# ---- g7 : instead he painted it green
def g7fx(lt, dur, k, ct):
    if k == 0: return pig_tall('p', 0, 1.0)
    if ct < .45: return pig_tall('p', 0, 1.0)
    d = ct - .45; return pig_tall('g', 0, 1 + .15 * math.sin(min(1, d / .25) * math.pi)) + [('gas', i, (159.0 + .55 * math.cos(i * 1.1 + d * 3), 5.5, 1.0 + .22 * i + .5 * d), 1, .55 * max(0, 1 - d / 1.2)) for i in range(5)]
shot('g7', [K((160.6, 2.4, 1.5), (158.9, 6.0, 1.3), 30, 'in', .04), K((159.6, 2.8, 1.3), (158.8, 6.0, 1.2), 36, 'in', .05)],
     [A(CR_, 158.0, 4.6, YW(158.0, 4.6, 159, 6), 'shake', cam=0), A(CR_, 157.5, 4.9, YW(157.5, 4.9, 159, 6), 'wave', cam=1)], fx=g7fx)
# ---- g8 : a friend said, what if it exploded?
shot('g8', [K((165.0, 0.8, 1.6), (165.0, 4.2, 1.5), 26, 'in', .04), K((162.6, 3.4, 1.7), (162.4, 6.0, 1.65), 46, 'in', .05)],
     [A(FR_, 168.2, 4.2, 270, 'walk', cam=0, to=(162.4, 4.2), speed=1.6), A(FR_, 162.4, 6.0, 0, 'jump', cam=1, bub='bWI', bt=(.05, 2.2), bz=2.3)],
     fx=lambda lt, dur, k, ct: (sparks(163.0, 5.4, .9, ct, .15, 4, 1.4, 1.0, .6) if k == 1 else []) + pig_tall('g', 0, 1.0))
# ---- g9 : boom, the creeper was born
def g9fx(lt, dur, k, ct):
    if k == 0:
        if ct < .08: return pig_tall('g', 0, 1.35)
        return bm(159.0, 6.0, .6, ct, .08)
    return sparks(159.0, 5.3, 2.1, ct, .35, 5, 1.3, 1.2, .9)
shot('g9', [K((159.0, 1.2, 1.4), (159.0, 6.0, 1.1), 30, 'in', .04, shake=.07), K((159.0, 3.4, .55), (159.0, 6.0, 1.5), 30, 'in', .05)],
     [A('creeper', 159.0, 6.0, 0, 'idle', z=.52, cam=1), A('milo', 156.4, 4.4, YW(156.4, 4.4, 159, 6), 'wave2', cam=1), A(FR_, 161.6, 4.4, YW(161.6, 4.4, 159, 6), 'jump', cam=1)], fx=g9fx)
# ---- end : blows up your house / remember / supposed to be a pig
HUT = (6.0, 0.0, 0.0)
def hut(sc=1.25): return [('hutw', 0, HUT, 1, sc), ('hutr', 0, HUT, 1, sc), ('hutd', 0, HUT, 1, sc)]
def endfx(lt, dur, k, ct):
    if k == 0:
        t_ = 1.45
        return (hut() if ct < t_ else bm(6.0, 0.0, .3, ct, t_, 'deb', 14, 1.1)) if True else []
    if k == 1: return sweat(2.95, -.5, 2.0, ct, .2, 1.6, 1.3)
    return [('pigb', 0, (6.1, -.2, 2.75 + .08 * math.sin(ct * 4)), 1, .9, 15 * math.sin(ct * 3)), ('pigs', 0, (6.1, -.2, 2.75 + .08 * math.sin(ct * 4)), 1, .9, 15 * math.sin(ct * 3)), ('pige', 0, (6.1, -.2, 2.75 + .08 * math.sin(ct * 4)), 1, .9, 15 * math.sin(ct * 3))] + sparks(6.1, -.4, 3.0, ct, .3, 4, 1.6, 1.0, .8)
shot('end', [K((4.4, -6.0, 2.0), (4.4, 0.0, 1.2), 28, 'in', .04), K((3.4, -3.6, 1.5), (3.4, -0.5, 1.45), 44, 'in', .05), K((5.4, -4.4, 1.6), (5.4, -0.2, 1.5), 32, 'in', .04)],
     [A('creeper', 4.3, -1.3, YW(4.3, -1.3, 6, 0), 'idle', cam=0, scs=[(0, 1.0), (.5, 1.0), (1.4, 1.35)], bub='bSS', bt=(.2, 1.6), bz=2.2), A('milo', 2.7, -1.8, 0, 'gasp', cam=0),
      A('milo', 3.0, -0.5, 0, 'point', cam=1), A('creeper', 4.5, -0.4, 0, 'idle', cam=1),
      A('milo', 4.5, -0.2, 0, 'wave', cam=2), A('creeper', 6.1, -0.2, 0, 'idle', cam=2)], fx=endfx)

