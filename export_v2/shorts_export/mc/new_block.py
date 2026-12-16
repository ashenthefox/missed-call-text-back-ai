# ---------------------------------------------------------------- shot table (sitting story)
import sit_script
SHOTS = []
def K(p, l, f=28, kind='in', amt=None, shake=0.0):
    p = Vector(p); l = Vector(l); d = l - p; push = Vector((0, 0, 0)); lp = Vector((0, 0, 0))
    if kind == 'in': push = d * (amt or .10)
    elif kind == 'out': push = -d * (amt or .08)
    elif kind == 'pan': side = Vector((-d.y, d.x, 0)).normalized(); lp = side * (amt or .8); push = d * .03
    return dict(p=tuple(p), l=tuple(l), f=f, push=tuple(push), lpush=tuple(lp), shake=shake)
def A(key, x, y, yaw=0, kind='idle', z=0, **prm): return (key, (x, y, z), yaw, kind, prm)
def shot(line, cams, actors, doors=None, fx=None, night=False): SHOTS.append(dict(line=line, cams=cams, actors=actors, doors=doors or {}, fx=fx, night=night))
def face(x, y, tx, ty): return math.degrees(math.atan2(tx - x, -(ty - y)))
GS = -.64
BX = (-1.5, -3.05)   # bench seat centre
shot('hook', [K((-7, -9.5, 3.0), (-1, 0, 1.3), 24), K((-4.25, -3.9, 1.5), (-4.25, 0, 1.2), 32), K((-1.5, -6.0, 1.0), (-1.5, -3.0, .7), 32)],
     [A('piper', -10.5, -.2), A('dot', -8.2, .2, ph=1), A('marge', -5.5, -.2, ph=2), A('nora', -3.0, .3, ph=3), A('milo', -.6, -.5, ph=4), A('hank', 1.8, .2, ph=5), A('gus', 4.5, -.1, ph=6), A('kofi', 7.0, .2, ph=7)])
shot('g1', [K((25.0, -1.8, 1.8), (28.5, -4.3, 1.0), 30)], [A('kofi', 27.7, -3.4, 0, 'bang'), A('piper', 28.7, -3.4, 0, 'idle', ph=1), A('biff', 29.6, -3.4, 0, 'bang', ph=2), A('bo', 28.5, -5.8, 180)])
shot('g2', [K((-13.8, -8.6, 1.6), (-10.2, -7.6, 1.2), 30, 'pan')], [A('hank', -10.5, -9.6, 180, 'point')] + [A(k, -12.2 + i, -6.9, 0, 'idle', ph=i) for i, k in enumerate(('kofi', 'piper', 'biff', 'juno'))])
shot('g3', [K((8, -4.8, 1.6), (8, 1.4, 1.3), 28)], [A('wren', 7.4, 1.2), A('finn', 8.6, 1.2, ph=1), A('otis', 5.3, -.5, 180), A('skye', 6.4, -.5, 180, ph=1), A('ziggy', 10.0, -.5, 180, 'faint', t0=.55), A('dash', 11.1, -.5, 180, ph=2)])
shot('g4', [K((-1.5, -9, 1.7), (-1.5, -3.3, .9), 28)], [A('nora', -2.8, -5.4, 180, 'bow', amt=55, hold=1.2), A('hank', -.4, -5.4, 180, 'bow', amt=55, hold=1.2)])
shot('g5', [K((-6.4, -4.2, 1.3), (-6, -1, 1.0), 38)], [A('marge', -6.0, -1.0, 0, 'knit')])
shot('g6', [K((14, -.5, 1.9), (14, -6.1, 1.5), 30)], [A('mayor', 14, -6.4, 180, 'idle', z=.5)])
shot('g7', [K((5, -12.5, 1.8), (5, -8, 1.3), 34)], [A('biff', 4.0, -10.6, 180), A('juno', 6.0, -10.6, 180, 'gasp')])
shot('they', [K((-1.5, -6.4, 1.0), (-1.5, -3, .7), 32), K((-24, -13, 2.0), (-24, -3, 1.6), 26)], [], doors={'IRON': lambda lt, k, ct: 22 * ease(ct / 1.0) if k == 1 else 0})
shot('moved', [K((-7.5, -.6, 1.6), (-8.6, 2.8, 1.0), 30, 'pan'), K((-9.2, -.4, 1.5), (-8.2, 1.6, 1.45), 44)],
     [A('milo', -8.0, 1.6, 25), A('nora', -6.6, 1.7, 0, 'idle', ph=1), A('hank', -10.5, 1.5, -20, 'idle', ph=2)])
shot('broke', [K((-5, -6.5, 1.7), (-2.5, -3, 1.0), 28), K((-1.5, -6.4, 1.2), (-1.5, -3.0, 1.0), 36)],
     [A('milo', -4.3, -3.0, 90, 'walk', cam=0, speed=1.7), A('milo', BX[0], BX[1], 0, 'sit', cam=1)])
shot('crowd', [K((-1.5, -7, 1.6), (-1.5, -3, 1.0), 26), K((1.2, -6.0, 1.0), (3.0, -3.7, .7), 30), K((-6.0, -6.2, 1.5), (-6.0, -3.5, 1.0), 38)],
     [A('milo', BX[0], BX[1], 0, 'sit'), A('gus', 3.0, -3.8, 0, 'faint', cam=1, t0=.1), A('marge', -6.2, -3.7, 0, 'gasp', cam=2), A('pip', -5.3, -3.7, 0, 'idle', cam=2)],
     fx=lambda lt, dur, k, ct: [('excl', 0, (3.0, -3.8, 2.1), 1, 1)] if k == 1 and ct > .25 else [('excl', 1, (-6.2, -3.7, 2.1), 1, 1)] if k == 2 else [])
shot('school', [K((24.5, -.4, 2.4), (28.5, 0, 1.2), 24), K((24.4, 1.4, 1.8), (28.3, 4.6, 1.1), 30), K((28.5, 2.9, 1.2), (28.5, 5.6, 1.15), 48), K((28.5, -.5, 1.5), (28.4, -3.4, 1.4), 34)],
     [A('milo', 28.5, 5.6, 0, 'sit', sad=1)] + [A(k, 27.7 + .95 * i, -3.4, 180, 'point' if i % 2 == 0 else 'shake', ph=i) for i, k in enumerate(('kofi', 'piper', 'biff'))] + [A('bo', 28.5, -5.8, 0, 'idle')])
shot('night', [K((0, -9, 3.2), (0, 2, 1.3), 22), K((103.0, 1.6, 1.7), (102.2, 5.2, .6), 28)],
     [A(k, x, y, 0, 'idle', cam=0, ph=i) for i, (k, x, y) in enumerate((('dot', -7, 0), ('marge', -4.2, .6), ('gus', -1.2, -.2), ('hank', 1.8, .5), ('kofi', 4.6, -.3), ('nora', 7.4, .4)))] + [A('milo', 102, 4.2, 0, 'lie', z=.62, cam=1, dz=0)], night=True)
shot('thu', [K((9, -1.2, 1.5), (11, 2, 1.0), 30), K((11.5, -2.2, 1.5), (11.5, 2.5, 1.0), 34)],
     [A('gus', 9.2, 0.2, 90, 'walk', cam=0, speed=1.3), A('gus', 11.5, 2.5, 0, 'sit', z=.5, cam=1, sad=1)])
shot('lock', [K((8.5, -2, 1.6), (8.5, 3, 1.2), 30), K((8.5, .4, 1.6), (8.5, 3, 1.3), 32)],
     [A('gus', 8.5, -.6, 180, 'run', cam=0, speed=3.6)],
     doors={'BARN': lambda lt, k, ct: 85 * (1 - ease((ct - .5) / .12)) if k == 1 else 85 * ease(ct / .2)},
     fx=lambda lt, dur, k, ct: [('lock', 0, (8.5, 2.9, 1.0), 1, 1)] if k == 1 and ct > .35 else [])
RING = [('gus', 20), ('marge', 55), ('dot', 95), ('kofi', 135), ('piper', 175), ('zombie', 215), ('biff', 325), ('nora', 355)]
shot('ult', [K((-1.5, -8.5, 3.6), (-1.5, -1, 1.2), 24), K((14, 0, 2.4), (14, -6, 1.7), 26), K((14, -3.3, 2.1), (14, -6.3, 2.05), 36), K((-1.5, -9, 2.2), (-1.5, -3, .9), 22)],
     [A('milo', -1.5, -.2, 0, 'idle', cam=0)] + [A(k, -1.5 + 3.0 * math.cos(math.radians(a)), -.2 + 3.0 * math.sin(math.radians(a)), face(-1.5 + 3.0 * math.cos(math.radians(a)), -.2 + 3.0 * math.sin(math.radians(a)), -1.5, -.2), 'idle', cam=0, ph=i) for i, (k, a) in enumerate(RING)]
     + [A('mayor', 14, -6.4, 180, 'point', z=.5), A('milo', BX[0], BX[1], 0, 'sit', cam=3, sad=1)])
shot('mid', [K((-1.5, -5.2, 1.3), (-1.5, -3, 1.1), 30, 'st', shake=.06), K((-24, -10.5, 1.8), (-24, -3, 1.6), 28)],
     [A('milo', BX[0], BX[1], 0, 'sit', sad=1)], doors={'IRON': lambda lt, k, ct: 85 * ease(ct / .8) if k == 1 else 0}, night=True)
shot('real', [K((-24, -10.8, 1.6), (-24, -2.4, 2.0), 28), K((-24, -6.2, .35), (-24, -2.4, 2.5), 26), K((-24, -5.4, 2.4), (-24, -2.3, 2.5), 40), K((-3, -7.5, 1.2), (-3.5, -3.1, 1.5), 30)],
     [A('golem', -24, -2.0, 0, 'idle', cam=0), A('golem', -24, -2.0, 0, 'idle', cam=1), A('golem', -24, -2.0, 0, 'idle', cam=2), A('milo', BX[0], BX[1], 0, 'sit', sad=1), A('golem', -6.8, -3.2, 90, 'point', cam=3)],
     doors={'IRON': lambda lt, k, ct: 85}, night=True)
shot('reveal', [K((-1.5, -5.3, 1.2), (-1.5, -3.8, 1.2), 48), K((-9.5, -9, 1.9), (-4.5, -3.5, 1.6), 26, 'pan'), K((-7.2, -4.5, 2.4), (-4.6, -3.4, 2.4), 38)],
     [A('milo', -1.5, -4.0, 0, 'gasp', cam=0), A('milo', BX[0], BX[1], 0, 'sit', cam=1), A('milo', BX[0], BX[1], 0, 'sit', cam=2), A('golem', -4.8, -3.4, 90, 'idle', cam=1), A('golem', -4.8, -3.4, 90, 'cry', cam=2)], night=True)
shot('sat', [K((-3, -8, 1.7), (-3, -3.2, 1.1), 28), K((0, -7, 2.2), (0, 0, 1.2), 24, 'st', shake=.12)],
     [A('milo', BX[0], BX[1], 0, 'sit'), A('golem', -4.9, -3.1, 0, 'sit', cam=0, sdz=-.95)] + [A(k, x, y, 0, 'faint' if i % 2 == 0 else 'gasp', cam=1, t0=.15 + .05 * i) for i, (k, x, y) in enumerate((('dot', -4, 0), ('marge', -1.8, .8), ('gus', 1, -.3), ('kofi', 3.2, .6), ('nora', -6, -.6)))], night=True)
SIT_ST = [('dot', -7, -.2), ('marge', -4.5, .3), ('nora', -2, -.4), ('hank', .5, .2), ('kofi', 3, -.3), ('piper', -5.8, -1.4), ('biff', -.8, -1.5), ('juno', 1.9, -1.2), ('otis', 4.5, .4)]
shot('open', [K((-5, -9.5, 2.6), (0, -.5, .8), 22), K((8.5, -.5, 1.8), (8.5, 3, 1.3), 30), K((8.5, -.2, 1.6), (8.5, 2.2, 1.6), 50)],
     [A(k, x, y, 0, 'sit', cam=0, sdz=GS, laugh=i % 2, point=(i + 1) % 2 and i % 3 == 0) for i, (k, x, y) in enumerate(SIT_ST)] + [A('gus', 8.5, 1.4, 0, 'cry', cam=1), A('gus', 8.5, 1.4, 0, 'cry', cam=2)],
     doors={'BARN': lambda lt, k, ct: 85 * ease(ct / .3) if k >= 1 else 0},
     fx=lambda lt, dur, k, ct: [('tear', i, (8.35 + .3 * (i % 2), 1.9 - .3 * ct, 1.5 - ((ct * 1.4 + i * .17) % .8)), 1, 1) for i in range(6)] if k == 2 else [])
shot('end1', [K((-1.7, -7, 1.4), (-1.7, -3, 1.0), 30), K((.6, -5.4, 1.0), (0, -3, .95), 42)],
     [A(k, -3.0 + i, BX[1], 0, 'sit', laugh=1, ph=i) for i, k in enumerate(('kofi', 'piper', 'biff'))] + [A('marge', 0.0, BX[1], 0, 'sit', laugh=1)])
shot('mayor', [K((14, 0, 2.4), (14, -6, 1.7), 26), K((17.5, -17.5, 2.3), (17.5, -13, 1.2), 28), K((17.5, -15.4, 1.0), (17.5, -13.3, .9), 44)],
     [A('mayor', 14, -6.4, 180, 'idle', z=.5, cam=0), A('mayor', 17.5, -13.3, 0, 'sit', z=-.15, cam=1, laugh=1), A('mayor', 17.5, -13.3, 0, 'sit', z=-.15, cam=2, laugh=1)])
shot('cta', [K((0, -3.3, 1.65), (0, 0, 1.6), 38)], [A('milo', 0, 0, 0, 'point')])

# ---------------------------------------------------------------- timings
lines = json.load(open(os.path.join(VO, 'lines.json'))); order = [L['id'] for L in lines]
tp = os.path.join(VO, 'timings.json'); pp = os.path.join(VO, 'phr.json')
if os.path.exists(tp): tm = {t['id']: t for t in json.load(open(tp))}
else:
    tm = {}; t = 0.2
    for L in lines:
        d = len(L['text'].split()) / 3.4; tm[L['id']] = {'start': t, 'end': t + d}; t += d + .38
PHR = json.load(open(pp)) if os.path.exists(pp) else {}
for s_ in SHOTS:
    i = order.index(s_['line']); s_['t0'] = 0.0 if i == 0 else tm[s_['line']]['start'] - 0.08
for i, s_ in enumerate(SHOTS): s_['t1'] = SHOTS[i + 1]['t0'] if i + 1 < len(SHOTS) else tm[order[-1]]['end'] + 0.7
for s_ in SHOTS:
    ph = next(L['phrases'] for L in lines if L['id'] == s_['line']); n = len(s_['cams']); assert n == len(ph), (s_['line'], n, len(ph))
    if s_['line'] in PHR: s_['cuts'] = [s_['t0']] + [PHR[s_['line']][j] - 0.09 for j in range(1, n)]
    else: s_['cuts'] = [s_['t0'] + j * (s_['t1'] - s_['t0']) / n for j in range(n)]
TOTAL = SHOTS[-1]['t1']; NF = int(math.ceil(TOTAL * FPS))

# ---------------------------------------------------------------- per-frame apply
def apply(f):
    t = f / FPS; si = next((i for i, s_ in enumerate(SHOTS) if s_['t0'] <= t < s_['t1']), len(SHOTS) - 1); S_ = SHOTS[si]; lt = t - S_['t0']
    cuts = S_['cuts'] + [S_['t1']]; k = max(j for j in range(len(S_['cams'])) if cuts[j] <= t + 1e-6); ct = t - cuts[k]; cd = cuts[k + 1] - cuts[k]
    for c in chars.values(): c.show(False)
    HATCH.piv.rotation_euler = (0, 0, 0); GATE.piv.rotation_euler = (0, 0, 0)
    for name, d in DOORS.items():
        set_face(d, None); d.piv.rotation_euler = (0, 0, 0)
        if name in S_['doors']: d.piv.rotation_euler = (0, 0, D(d.sign_open * S_['doors'][name](lt, k, ct)))
    for (key, pos, yaw, kind, prm) in S_['actors']:
        if prm.get('cam') is not None and prm['cam'] != k: continue
        ch = chars[key]; tl = ct if prm.get('cam') is not None else lt
        P, fwd, dz, sh = anim(kind, tl, prm)
        fx_, fy_ = math.sin(D(yaw)), -math.cos(D(yaw))
        ch.pose((pos[0] + fx_ * fwd + sh, pos[1] + fy_ * fwd, pos[2] + dz), yaw, P); ch.show(True)
    for ob in sum(PROPS.values(), []): ob.hide_render = True
    if S_['fx']:
        for (pn, idx, loc, vis, sc_) in S_['fx'](lt, S_['t1'] - S_['t0'], k, ct):
            ob = PROPS[pn][idx]; ob.location = loc; ob.scale = (sc_, sc_, sc_); ob.hide_render = not vis
    u = min(1.0, ct / max(cd, 1e-3)); c = S_['cams'][k]
    p = Vector(c['p']) + Vector(c['push']) * u; l = Vector(c['l']) + Vector(c['lpush']) * u
    if c.get('shake'): a = c['shake']; p = p + Vector((math.sin(t * 47) * a, math.sin(t * 53 + 1) * a, math.sin(t * 61 + 2) * a * .6))
    cam.location = p; cam.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = c['f']
    night = S_['night']; sky('night' if night else 'day'); sc.view_settings.exposure = -1.45 if night else 0.0
    stars.hide_render = not night; moon.hide_render = not night
    for o in clouds_mat_objs: o.hide_render = night

def shot_frame(tok):
    if tok.startswith('s'):
        a = tok[1:].split(':'); i = int(a[0]) - 1; fr = float(a[1]) if len(a) > 1 else .5; s_ = SHOTS[i]
        return int((s_['t0'] + fr * (s_['t1'] - s_['t0'])) * FPS)
    return int(tok)
def cam_frames():   # first-third frame of every camera setup
    out = []
    for i, s_ in enumerate(SHOTS):
        cu = s_['cuts'] + [s_['t1']]
        for j in range(len(s_['cams'])): out.append((f"{i + 1}.{j}", int((cu[j] + .45 * (cu[j + 1] - cu[j])) * FPS)))
    return out

if mode == 'plan':
    json.dump([dict(line=x['line'], t0=x['t0'], t1=x['t1'], cuts=x['cuts']) for x in SHOTS], open(os.path.join(HERE, 'shots.json'), 'w'))
    ncam = sum(len(x['cams']) for x in SHOTS); print(f'total {TOTAL:.1f}s  {NF} frames @ {FPS}  shots {ncam}  cuts/s {(ncam - 1) / TOTAL:.2f}')
elif mode == 'stills':
    todo = cam_frames() if sys.argv[3] == 'all' else [(tok, shot_frame(tok)) for tok in sys.argv[3:]]
    for name, f in todo:
        apply(f); sc.render.filepath = os.path.join(out, f"c_{name.replace(':', '_')}.png"); bpy.ops.render.render(write_still=True)
else:
    a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, NF - 1)
    for f in range(a, b + 1):
        p_ = os.path.join(out, f"f_{f:05d}.png")
        if os.path.exists(p_) or os.path.exists(p_[:-4] + '.jpg'): continue
        apply(f); sc.render.filepath = p_; bpy.ops.render.render(write_still=True)
    print('DONE', a, b, flush=True)
