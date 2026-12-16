"""'In this town, you must say goodbye to every door' - Minecraft Gelo-format short.
usage: python mc_town.py <outdir> plan|stills|anim [args]
  stills: frame numbers or sN (middle of shot N) or sN:0.2 (fraction)   anim: a b (frame range, resumable)
env: W H SPP FPS VO(dir with timings.json)"""
import bpy, math, json, os, sys, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mc_lib import *

W_ = int(os.environ.get('W', 720)); H_ = int(os.environ.get('H', 1280)); SPP = int(os.environ.get('SPP', 4)); FPS = int(os.environ.get('FPS', 30))
VO = os.environ.get('VO', '/home/claude/work/vo30')
out = sys.argv[1]; mode = sys.argv[2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.diffuse_bounces = 0; sc.cycles.glossy_bounces = 0; sc.cycles.transparent_max_bounces = 8
sc.cycles.use_adaptive_sampling = False; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = 1.0
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.display_settings.display_device = 'sRGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
sc.render.fps = FPS; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_motion_blur = False

# ---------------------------------------------------------------- sky
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mp = nt.nodes.new('ShaderNodeMapRange'); ramp = nt.nodes.new('ShaderNodeValToRGB')
bg = nt.nodes.new('ShaderNodeBackground'); wo = nt.nodes.new('ShaderNodeOutputWorld')
mp.inputs[1].default_value = -0.15; mp.inputs[2].default_value = 0.85
nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wo.inputs[0])
SKY = {'day': ((0.80, 0.91, 1.0, 1), (0.30, 0.56, 0.98, 1)), 'night': ((0.10, 0.13, 0.30, 1), (0.025, 0.035, 0.12, 1))}
def sky(kind):
    e = ramp.color_ramp.elements; e[0].color = SKY[kind][0]; e[1].color = SKY[kind][1]

# ---------------------------------------------------------------- world layout
w = World(); rnd = random.Random(4)
for x in range(-30, 44):
    for y in range(-2, 2): w.blk(x, y, -1, 'path', 'T'); w.cells.add((x, y))
building(w, -12, 3, 6, 6, 3, 'N', -9, windows=((-11, 1), (-8, 1)))                       # A  (narrator)
building(w, -4, 3, 6, 6, 3, 'N', -2, windows=((-3, 1), (0, 1)))                            # B  (Marge)
building(w, 4, 3, 10, 9, 4, 'N', 8, wall='red', corner='white', roof='spruce')               # barn (Gus)
building(w, 16, -10, 8, 7, 3, 'S', 19, wall='sbricks', corner='slog', roof='spruce', windows=((17, 1), (22, 1)))   # mayor
building(w, -26, -8, 4, 5, 3, 'S', -24, wall='sbricks', corner='sbricks', roof='spruce')        # iron house
w.box((19, -3.06, 2), (20, -3.0, 3), 'gold_block')                                           # gold trim over mayor door
w.box((13, -7, 0), (15, -5, 0.5), 'stone_bricks', rect={'T': FULL, 'B': FULL, 'F': (0, 0, 1, .5), 'K': (0, 0, 1, .5), 'R': (0, 0, 1, .5), 'L': (0, 0, 1, .5)})   # podium
for ix in range(-18, -8):                                                                    # fence + gate row
    px = ix + 0.5; w.box((px - .125, -4.625, 0), (px + .125, -4.375, 1.5), 'oak_planks')
    if ix < -9 and ix != -15:
        for z0, z1 in ((.55, .75), (1.05, 1.25)): w.box((px, -4.56, z0), (px + 1, -4.44, z1), 'oak_planks')
for (x, y, z) in ((-11, 2, 0), (-10, 2, 0), (-11, 2, 1)): w.blk(x, y, z, 'craft'); w.cells.add((x, y))
for (x, y, z) in ((11, 2, 0), (12, 2, 0), (12, 2, 1), (13, 2, 0)): w.blk(x, y, z, 'hay'); w.cells.add((x, y))
# lunch tables
for yc in (-4.5, 4.5):
    w.box((27, yc - .5, .8), (30, yc + .5, .95), 'oak_planks')
    for lx in (27.05, 29.6):
        for ly in (yc - .45, yc + .2): w.box((lx, ly, 0), (lx + .3, ly + .25, .8), 'oak_planks')
    for by in (yc - 1.0, yc + .6): w.box((27, by, .4), (30, by + .4, .5), 'oak_planks')
# bedroom (night)
building(w, 99, -1, 8, 8, 4, 'N', 103, windows=((101, 1), (105, 1)), roof_steps=1)
w.box((101, 3.9, 0), (103, 6.1, .3), 'oak_planks'); w.box((101.05, 4, .3), (102.95, 6, .5), 'white_wool'); w.box((101.2, 5.4, .5), (102.8, 5.95, .62), 'blue_wool'); w.box((101.05, 4.0, .5), (102.95, 4.95, .58), 'red_wool')
w.box((104.2, 5.2, 0), (105.7, 5.9, .9), 'oak_planks')
w.box((20, -14.2, 0), (22, -12.2, .3), 'oak_planks'); w.box((20.05, -14.1, .3), (21.95, -12.3, .5), 'white_wool'); w.box((20.05, -14.1, .5), (21.95, -13.2, .58), 'red_wool'); w.box((20.2, -12.7, .5), (21.8, -12.3, .6), 'blue_wool')
def tree(x, y, h=4):
    for z in range(h): w.blk(x, y, z, 'log'); w.cells.add((x, y))
    for z in (h - 2, h - 1):
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2: continue
                if (dx, dy) != (0, 0): w.blk(x + dx, y + dy, z, 'leaves')
    for dx in range(-1, 2):
        for dy in range(-1, 2): w.blk(x + dx, y + dy, h, 'leaves')
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): w.blk(x + dx, y + dy, h + 1, 'leaves')
for (x, y) in ((-17, 14), (-9, 15), (-2, 14), (15, 15), (22, 12), (-21, 6), (34, 10), (-31, -12), (-15, -13), (10, -15), (26, -14), (-8, -16), (36, -9), (24, 6), (12, -12)): tree(x, y, rnd.choice((4, 5)))
for x in range(-34, 46):
    for y in range(-34, 34):
        if (x, y) not in w.cells: w.blk(x, y, -1, 'grass', 'T')
for x in range(88, 118):
    for y in range(-14, 16):
        if (x, y) not in w.cells: w.blk(x, y, -1, 'grass', 'T')
cl = rnd
for _ in range(16):
    cx, cy, cz = cl.uniform(-70, 70), cl.uniform(-60, 90), cl.uniform(24, 34); sx, sy = cl.uniform(8, 18), cl.uniform(5, 10)
    w.flat_box((cx, cy, cz), (cx + sx, cy + sy, cz + 1.8), (1, 1, 1), 1.0)
w.build()
# stars + moon (night only)
sm = MB()
for _ in range(170):
    th, ph = cl.uniform(0, 2 * math.pi), cl.uniform(math.radians(8), math.radians(80)); R = 140; s_ = cl.choice((.7, .7, 1.1))
    x, y, z = R * math.cos(ph) * math.cos(th), R * math.cos(ph) * math.sin(th), R * math.sin(ph); add_box(sm, (x, y, z), (x + s_, y + s_, z + s_), FULL)
stars = sm.build('stars', [flat_mat((1, 1, 1), 9.0)])
mm = MB(); add_box(mm, (-20, 110, 52), (-8, 111, 64), FULL); moon = mm.build('moon', [flat_mat((1, 1, .9), 7.0)])
clouds_mat_objs = [o for o in w.static if o.name.startswith('w_flat')]

# ---------------------------------------------------------------- doors etc.
DOORS = {'A': make_door('dA', -9, 3, -1), 'B': make_door('dB', -2, 3, -1), 'BARN': make_door('dBARN', 8, 3, -1),
         'MAY': make_door('dMAY', 19, -3, 1), 'IRON': make_door('dIRON', -24, -3, 1, iron=True), 'BED': make_door('dBED', 103, -1, -1)}
HATCH = make_hatch('hatch', -4.5, 4.0); GATE = make_gate('gate', -14.5, -4.5)

# ---------------------------------------------------------------- props
def prop_pool(name, n, boxes, rgb, strength=1.0):
    objs = []
    for i in range(n):
        mb = MB()
        for p0, p1 in boxes: add_box(mb, p0, p1, FULL)
        ob = mb.build(f'{name}{i}', [flat_mat(rgb, strength)]); ob.hide_render = True; objs.append(ob)
    return objs
HEARTS = prop_pool('heart', 4, [((-.07, -.07, -.07), (.07, .07, .07))], (1, .15, .3), 1.4)
EXCL = prop_pool('excl', 10, [((-.045, -.045, .2), (.045, .045, .55)), ((-.045, -.045, 0), (.045, .045, .12))], (1, .1, .1), 1.6)
TEARS = prop_pool('tear', 8, [((-.04, -.04, -.04), (.04, .04, .04))], (.35, .65, 1), 1.2)
LOCK = prop_pool('lock', 1, [((-.12, -.05, -.1), (.12, .05, .1)), ((-.07, -.05, .1), (-.04, .05, .22)), ((.04, -.05, .1), (.07, .05, .22)), ((-.07, -.05, .2), (.07, .05, .23))], (.95, .75, .1), 1.2)
PROPS = {'heart': HEARTS, 'excl': EXCL, 'tear': TEARS, 'lock': LOCK}

# ---------------------------------------------------------------- cast
ROSTER = {r['name'].lower(): r for r in json.load(open(os.path.join(HERE, 'roster.json')))}
CAST = {'milo': ('ashen', 1.0), 'nora': ('nora', 1.0), 'hank': ('hank', 1.0), 'gus': ('gus', 1.0), 'marge': ('marge', 1.0), 'dot': ('dot', 0.8), 'mayor': ('mayor pea', 1.0),
        'golem': ('iron golem', 1.45), 'zombie': ('zombie', 1.0), 'kofi': ('kofi', 1.0), 'piper': ('piper', 1.0), 'biff': ('biff', 1.0), 'juno': ('juno', 1.0), 'wren': ('wren', 1.0),
        'finn': ('finn', 1.0), 'otis': ('otis', 1.0), 'skye': ('skye', 1.0), 'ziggy': ('ziggy', 1.0), 'pip': ('pip', 0.8), 'dash': ('dash', 1.0), 'bo': ('bo', 0.85)}
chars = {k: Char(k, ROSTER[v[0]]['file'], ROSTER[v[0]]['slim'], v[1]) for k, v in CAST.items()}

cam_d = bpy.data.cameras.new('cam'); cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36; cam_d.clip_end = 600; cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam); sc.camera = cam

# ---------------------------------------------------------------- animation library
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(max(0.0, min(1.0, x)))
S = lambda lt, f, a=1.0, ph=0.0: a * math.sin(lt * f + ph)
def anim(kind, lt, p):
    P = {}; fwd = 0.0; dz = 0.0; sh = 0.0; ph = p.get('ph', 0.0)
    if kind == 'idle':
        P['upper'] = (S(lt, 2.2, 1.2, ph), 0, 0); P['armR'] = (S(lt, 2.2, 3, ph), 0, 0); P['armL'] = (-S(lt, 2.2, 3, ph), 0, 0); P['head'] = (0, 0, S(lt, 1.1, 4, ph))
    elif kind in ('walk', 'run'):
        sp = p.get('speed', 1.6 if kind == 'walk' else 4.2); f = sp * (3.2 if kind == 'walk' else 2.5); amp = 34 if kind == 'walk' else 55; s = math.sin(lt * f)
        P['legR'] = (amp * s, 0, 0); P['legL'] = (-amp * s, 0, 0); P['armR'] = (-amp * s * .9, 0, 0); P['armL'] = (amp * s * .9, 0, 0)
        if kind == 'run': P['upper'] = (8, 0, 0)
        fwd = sp * lt; dz = 0.03 * abs(s) * (2 if kind == 'run' else 1)
        if p.get('wave'): P['armR'] = (0, 155 + S(lt, 11, 22), 0)
        if p.get('zom'): P['armR'] = (-90, 0, 0); P['armL'] = (-90, 0, 0)
    elif kind == 'wave':
        P['armR'] = (0, 155 + S(lt, 11, 22, ph), 0); P['head'] = (0, 0, S(lt, 2, 5)); P['upper'] = (S(lt, 2.2, 1.2), 0, 0)
    elif kind == 'wave2':
        P['armR'] = (0, 155 + S(lt, 11, 22, ph), 0); P['armL'] = (0, -(155 + S(lt, 11, 22, ph + 1.4)), 0); P['head'] = (0, 0, S(lt, 3, 6))
    elif kind == 'tip':
        P['armR'] = (-155 + S(lt, 8, 8), 0, 0); P['upper'] = (18 * ease(lt / .3), 0, 0); P['head'] = (8, 0, 0)
    elif kind == 'bow':
        a = p.get('amt', 50) * (ease(lt / .4) - ease((lt - p.get('hold', 1.1)) / .5)); P['upper'] = (a, 0, 0); P['head'] = (a * .2, 0, 0)
    elif kind == 'faint':
        t0 = p.get('t0', .35); a = ease((lt - t0) / .45)
        P['rootrot'] = (-90 * a, 0, 0); dz = 0.12 * a; P['armR'] = (0, 60 * a, 0); P['armL'] = (0, -60 * a, 0); P['upper'] = (S(lt, 14, 5) * (1 - a) * (lt < t0), 0, 0)
    elif kind == 'gasp':
        k = ease(lt / .15); P['armR'] = (0, k * (125 + S(lt, 18, 6)), 0); P['armL'] = (0, -k * (125 + S(lt, 18, 6, 1)), 0); P['head'] = (-14 * k, 0, 0); dz = .06 * abs(math.sin(min(lt, .4) * 8))
    elif kind == 'point':
        P['armR'] = (-92, 0, 0); P['head'] = (0, 0, S(lt, 6, 4)); P['upper'] = (S(lt, 2.2, 1.2), 0, 0)
    elif kind == 'panic':
        P['armR'] = (0, 150 + S(lt, 22, 12), 0); P['armL'] = (0, -(150 + S(lt, 22, 12, 1)), 0); P['head'] = (0, 0, S(lt, 25, 8)); sh = 0.02 * math.sin(lt * 40)
    elif kind == 'cry':
        P['armR'] = (-125 + S(lt, 9, 6), 0, 0); P['armL'] = (-125 + S(lt, 9, 6, 1), 0, 0); P['head'] = (22, 0, S(lt, 14, 4)); P['upper'] = (8, 0, 0); sh = 0.012 * math.sin(lt * 30)
    elif kind == 'sit':
        P['legR'] = (-90, 0, 0); P['legL'] = (-90, 0, 0); P['armR'] = (-35 + S(lt, 2, 2), 0, 0); P['armL'] = (-35, 0, 0); dz = -0.20
        if p.get('point'): P['armR'] = (-95 + S(lt, 9, 6), 0, 0)
        if p.get('laugh'): P['upper'] = (S(lt, 16, 5), 0, 0); P['head'] = (-10, 0, 0)
        if p.get('sad'): P['head'] = (24, 0, 0); P['upper'] = (8, 0, 0)
    elif kind == 'lie':
        P['rootrot'] = (-90, 0, 0); dz = p.get('dz', .12); P['upper'] = (S(lt, 2, 1.5), 0, 0)
    elif kind == 'kiss':
        k = ease(lt / .5); P['upper'] = (22 * k, 0, 0); P['head'] = (14 * k, 0, 0); P['armR'] = (-10 * k, 0, 0)
    elif kind == 'bang':
        P['armR'] = (-80 + S(lt, 15, 25), 0, 0); P['armL'] = (-80 + S(lt, 15, 25, 1.6), 0, 0); P['head'] = (0, 0, S(lt, 15, 4))
    elif kind == 'zombie':
        P['armR'] = (-90, 0, 0); P['armL'] = (-90, 0, 0); P['head'] = (0, 0, S(lt, 2, 6))
    elif kind == 'shake':
        P['head'] = (0, S(lt, 14, 5), S(lt, 12, 25)); P['armR'] = (3, 0, 0); P['armL'] = (-3, 0, 0)
    return P, fwd, dz, sh

# ---------------------------------------------------------------- shot table
def cyc(lt, a, per=2.0, ph=0.0): return a * (0.5 - 0.5 * math.cos(2 * math.pi * (lt - ph) / per)) if lt >= ph else 0.0
def pulse(lt, t0, t1, t2, t3, a): return a * (ease((lt - t0) / max(1e-3, t1 - t0)) - ease((lt - t2) / max(1e-3, t3 - t2)))
def rat(lt, amp, f=16): return amp * math.sin(lt * f)
NIGHT_FACES = lambda k: {n: k for n in ('A', 'B', 'BARN', 'MAY', 'IRON')}
LINES = {}
SHOTS = []
def shot(line, cams, actors, doors=None, faces=None, fx=None, night=False):
    SHOTS.append(dict(line=line, cams=cams, actors=actors, doors=doors or {}, faces=faces or {}, fx=fx, night=night))
C = lambda p, l, f=28, push=(0, 0, 0), lpush=(0, 0, 0): dict(p=p, l=l, f=f, push=push, lpush=lpush)
KIDS = ['kofi', 'piper', 'biff', 'juno', 'wren', 'finn', 'otis', 'skye']

shot('hook', [C((-8.5, -.6, 1.6), (-8.5, 3, 1.3), 34, (0, .3, 0)), C((5.2, -.8, 1.7), (8.5, 3, 1.3), 32, (.4, .2, 0))],
     [('dot', (-8.5, 2.1, 0), 180, 'wave', {}), ('marge', (-4.5, 4.9, 0), 0, 'tip', {}), ('gus', (8.5, 2.1, 0), -150, 'wave', {'ph': 1})],
     doors={'A': lambda lt: cyc(lt, 60, 1.6), 'BARN': lambda lt: cyc(lt, 60, 1.6, .3), 'hatch': lambda lt: cyc(lt, 80, 1.6, .2)})
shot('joke', [C((0, -3.3, 1.62), (0, 0, 1.55), 45)], [('milo', (0, 0, 0), 0, 'shake', {})])
shot('g1', [C((5.5, -0.4, 1.5), (8.5, 2.6, 1.2), 30, (.5, 0, 0))], [('gus', (8.5, 2.0, 0), -150, 'wave', {})], doors={'BARN': lambda lt: pulse(lt, .1, .5, 1.2, 1.7, 60)})
shot('g2', [C((-4.5, -.6, 1.5), (-4.5, 3.6, .9), 34, (0, .4, 0))], [('marge', (-4.5, 4.9, 0), 0, 'tip', {})], doors={'hatch': lambda lt: pulse(lt, .2, .6, 1.2, 1.7, 90)})
shot('g3', [C((-12.6, -.9, 1.7), (-14, -4.4, .9), 30, (-.3, -.3, 0))], [('dot', (-14, -3.2, 0), 0, 'bow', {'amt': 55})], doors={'gate': lambda lt: pulse(lt, .3, .8, 1.4, 1.9, 70)})
shot('g4', [C((-27.4, -0.8, 1.9), (-23.5, -2.4, 1.5), 30, (.4, 0, 0))], [('golem', (-23.5, -1.9, 0), -55, 'wave', {})], doors={'IRON': lambda lt: pulse(lt, .2, .6, 1.5, 2.0, 70)})
shot('g5', [C((22.9, -.2, 1.8), (19.5, -3, 1.4), 30, (-.3, 0, 0))], [('mayor', (19.5, -2.1, 0), 35, 'kiss', {})],
     doors={'MAY': lambda lt: 12 * ease(lt / .6)},
     fx=lambda lt, dur: [('heart', i, (19.8 + .15 * math.sin(lt * 5 + i), -2.6 + .15 * i, 1.9 + ((lt * .8 + i * .25) % 1.0)), .5 + .5 * ease(lt - .4 - i * .1), 1) for i in range(4)] if lt > .4 else [])
shot('they', [C((-8.5, -.5, 1.55), (-8.5, 3, 1.3), 34, (0, 1.2, 0))], [], doors={'A': lambda lt: 22 * ease(lt / 1.2)})
shot('moved', [C((-7.5, -0.6, 1.6), (-8.6, 2.8, 1.0), 30, (-.3, 0, 0))],
     [('milo', (-8.0, 1.6, 0), 25, 'idle', {}), ('nora', (-6.6, 1.7, 0), 0, 'idle', {'ph': 1}), ('hank', (-10.5, 1.5, 0), -20, 'idle', {'ph': 2})])
shot('broke', [C((-8.5, -3.6, 1.5), (-8.5, 2.5, 1.3), 30, (0, .4, 0))], [('milo', (-8.5, 4.6, 0), 0, 'walk', {'speed': 2.0})],
     doors={'A': lambda lt: pulse(lt, 0, .35, 1.7, 2.3, 85)})
shot('crowd', [C((0, -6, 3.0), (0, 1.5, 1.4), 22, (0, .5, 0)), C((0, -3.2, .9), (0, 0, 1.0), 34)],
     [(k, (x, y, 0), 0, 'gasp', {}) for k, x, y in (('gus', -3.4, 0), ('marge', -1.8, 1.0), ('mayor', 1.8, .8), ('kofi', 3.2, -.4), ('piper', -2.4, -1.2), ('zombie', 2.4, -1.5), ('biff', .6, 1.4))] + [('dot', (0, -.2, 0), 0, 'gasp', {'cam': 0}), ('dot', (0, -.5, 0), 0, 'faint', {'cam': 1})],
     fx=lambda lt, dur: [('excl', i, (x, y, 2.1), 1 if lt > .05 + .08 * i else 0, 1) for i, (x, y) in enumerate(((-3.4, 0), (-1.8, 1.0), (0, -.2), (1.8, .8), (3.2, -.4), (-2.4, -1.2), (2.4, -1.5), (.6, 1.4))) if not (i == 2 and lt > dur / 2)])
shot('school', [C((24.5, -1.4, 1.9), (28.3, -4.2, 1.0), 30, (.8, 0, 0)), C((28.5, .4, 1.8), (28.5, 5.6, 1.2), 32)],
     [('milo', (28.5, -3.3, 0), 0, 'sit', {'sad': 1})] + [(k, (27.9 + .9 * i, 5.6, 0), 0, 'sit', {'point': i % 2 == 0, 'laugh': i % 2 == 1}) for i, k in enumerate(('kofi', 'piper', 'biff'))] + [('juno', (28.5, 3.3, 0), 180, 'sit', {'laugh': 1})])
shot('night', [C((103.0, 1.6, 1.7), (102.2, 5.2, .6), 28), C((103.5, 1.8, 1.4), (103.5, -1, 1.3), 30)], [('milo', (102, 4.2, .62), 0, 'lie', {'dz': 0})],
     doors={'BED': lambda lt: rat(lt, 3.5, 30) * (1 if int(lt * 5) % 2 == 0 else .3)}, night=True)
shot('thu', [C((6.3, -1.6, 1.6), (8.5, 2.5, 1.3), 28, (.3, 0, 0))], [('gus', (8.5, -.6, 0), 180, 'run', {'speed': 3.6})],
     doors={'BARN': lambda lt: pulse(lt, .4, .8, 2.6, 3.0, 85)})
shot('lock', [C((8.5, .4, 1.6), (8.5, 3, 1.3), 32, (0, .2, 0))], [], doors={'BARN': lambda lt: 85 * (1 - ease(lt / .15)) + rat(lt, 1.5, 40) * ease(lt - .6)},
     fx=lambda lt, dur: [('lock', 0, (8.5, 2.9, 1.0), 1 if lt > .3 else 0, 1)])
shot('ult', [C((14, 0, 2.4), (14, -6, 1.7), 26, (0, -.4, 0)), C((14, -3.4, 2.2), (14, -6, 2.1), 36)],
     [('mayor', (14, -6, .5), 180, 'point', {})] + [(k, (11.5 + 1.2 * i, -3.2 + (.5 if i % 2 else 0), 0), 0, 'idle', {'ph': i}) for i, k in enumerate(('gus', 'marge', 'dot', 'kofi', 'piper', 'zombie', 'biff'))])
shot('mid', [C((-11.5, -.6, 1.8), (-8.5, 3, 1.4), 28, (.5, 0, 0)), C((-8.5, 1.2, 1.5), (-8.5, 3.1, 1.5), 40)], [('milo', (-9.6, 1.5, 0), 160, 'shake', {})],
     doors={'A': lambda lt: rat(lt, 4, 30)}, faces={'A': 'scared'}, night=True)
shot('real', [C((-8.5, 1.0, 1.55), (-8.5, 3.1, 1.5), 40), C((0, -9, 3.6), (0, 3, 1.5), 22, (0, 1.5, 0))], [('milo', (-9.7, 1.4, 0), 160, 'idle', {})], faces=NIGHT_FACES('sad'), night=True)
shot('hello', [C((0, -6, 2.6), (0, 2, 1.4), 24), C((-8.5, 1.0, 1.55), (-8.5, 3.1, 1.5), 40)],
     [(k, (x, 2.1, 0), 180, 'wave', {'ph': i}) for i, (k, x) in enumerate((('dot', -8.5), ('marge', -1.5), ('gus', 8.5)))], faces=NIGHT_FACES('sad'), night=True)
shot('do', [C((-6, -5, 1.9), (-3, 1, 1.4), 28, (9, 0, 0), (9, 0, 0)), C((-8.5, .5, 1.6), (-8.5, 3.1, 1.5), 36)],
     [('milo', (-12, .8, 0), 90, 'run', {'speed': 5.0, 'wave': 1, 'cam': 0}), ('milo', (-9.0, 1.5, 0), 180, 'wave', {'cam': 1})],
     faces=NIGHT_FACES('happy'), night=True)
shot('open', [C((0, -8, 1.8), (0, 3, 1.8), 20, (0, 2.0, 0)), C((8.5, -.5, 1.8), (8.5, 3, 1.3), 30)],
     [('gus', (8.5, 4.4, 0), 0, 'walk', {'speed': 1.4, 'cam': 0}), ('gus', (8.5, 1.4, 0), 0, 'cry', {'cam': 1})],
     doors={'A': lambda lt: 85 * ease(lt / .3), 'B': lambda lt: 85 * ease(lt / .3), 'BARN': lambda lt: 85 * ease(lt / .3)},
     faces=NIGHT_FACES('happy'),
     fx=lambda lt, dur: [('tear', i, (8.35 + .3 * (i % 2), 3.4 - .35 * lt, 1.55 - ((lt * 1.4 + i * .17) % .8)), 1, 1) for i in range(6)] if lt > .5 else [])
shot('end1', [C((0, -6.5, 1.5), (0, 3, 1.9), 20, (0, 2.5, .1))],
     [('dot', (-8.5, 2.1, 0), 180, 'wave', {}), ('marge', (-1.5, 2.1, 0), 180, 'wave', {'ph': 1}), ('gus', (8.5, 2.1, 0), 180, 'wave', {'ph': 2}), ('milo', (0, -.4, 0), 0, 'wave2', {}), ('piper', (3, 0, 0), 0, 'wave', {}), ('pip', (-5, .3, 0), 0, 'wave', {'ph': 2})],
     doors={'A': lambda lt: cyc(lt, 60, 1.6), 'B': lambda lt: cyc(lt, 60, 1.6, .2), 'BARN': lambda lt: cyc(lt, 60, 1.6, .4)}, faces=NIGHT_FACES('happy'))
shot('mayor', [C((19.5, -16.5, 2.4), (19.5, -11, 1.3), 28, (0, .8, 0)), C((19.5, 2.0, 1.8), (19.5, -3, 1.4), 30)],
     [('mayor', (19.5, -12.5, 0), 0, 'idle', {})], faces=NIGHT_FACES('sad'))
shot('cta', [C((0, -3.3, 1.65), (0, 0, 1.6), 38, (0, .3, 0))], [('milo', (0, 0, 0), 0, 'point', {})], faces=NIGHT_FACES('sad'))
SHOTS_BY_LINE = {}
for i, s_ in enumerate(SHOTS): SHOTS_BY_LINE[s_['line']] = i

# ---------------------------------------------------------------- timings
lines = json.load(open(os.path.join(VO, 'lines.json')))
tp = os.path.join(VO, 'timings.json')
if os.path.exists(tp):
    tm = {t['id']: t for t in json.load(open(tp))}
else:
    tm = {}; t = 0.2
    for L in lines:
        d = len(L['text'].split()) / 3.6; tm[L['id']] = {'start': t, 'end': t + d}; t += d + .38
order = [L['id'] for L in lines]
for s_ in SHOTS:
    i = order.index(s_['line']); s_['t0'] = 0.0 if i == 0 else tm[s_['line']]['start'] - 0.06
for i, s_ in enumerate(SHOTS): s_['t1'] = SHOTS[i + 1]['t0'] if i + 1 < len(SHOTS) else tm[order[-1]]['end'] + 0.9
TOTAL = SHOTS[-1]['t1']; NF = int(math.ceil(TOTAL * FPS))

# ---------------------------------------------------------------- per-frame apply
def apply(f):
    t = f / FPS; si = next((i for i, s_ in enumerate(SHOTS) if s_['t0'] <= t < s_['t1']), len(SHOTS) - 1); S_ = SHOTS[si]; lt = t - S_['t0']; dur = S_['t1'] - S_['t0']
    for c in chars.values(): c.show(False)
    n = len(S_['cams']); k = min(int(lt / (dur / n)), n - 1)
    HATCH.piv.rotation_euler = (0, 0, 0); GATE.piv.rotation_euler = (0, 0, 0)
    for name, d in DOORS.items():
        set_face(d, S_['faces'].get(name))
        if name in S_['doors']: d.piv.rotation_euler = (0, 0, D(d.sign_open * S_['doors'][name](lt)))
    if 'hatch' in S_['doors']: HATCH.piv.rotation_euler = (D(-S_['doors']['hatch'](lt)), 0, 0)
    if 'gate' in S_['doors']: GATE.piv.rotation_euler = (0, 0, D(S_['doors']['gate'](lt)))
    for (key, pos, yaw, kind, prm) in S_['actors']:
        if prm.get('cam') is not None and prm['cam'] != k: continue
        ch = chars[key]
        P, fwd, dz, sh = anim(kind, lt, prm)
        fx_, fy_ = math.sin(D(yaw)), -math.cos(D(yaw))
        ch.pose((pos[0] + fx_ * fwd + sh, pos[1] + fy_ * fwd, pos[2] + dz), yaw, P); ch.show(True)
    for ob in sum(PROPS.values(), []): ob.hide_render = True
    if S_['fx']:
        for (pn, idx, loc, vis, sc_) in S_['fx'](lt, dur):
            ob = PROPS[pn][idx]; ob.location = loc; ob.scale = (sc_, sc_, sc_); ob.hide_render = not vis
    # camera
    u = (lt - k * dur / n) / (dur / n); c = S_['cams'][k]
    p = Vector(c['p']) + Vector(c['push']) * u; l = Vector(c['l']) + Vector(c['lpush']) * u
    cam.location = p; cam.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = c['f']
    night = S_['night']; sky('night' if night else 'day'); sc.view_settings.exposure = -1.45 if night else 0.0
    stars.hide_render = not night; moon.hide_render = not night
    for o in clouds_mat_objs: o.hide_render = night

def shot_frame(tok):
    if tok.startswith('s'):
        a = tok[1:].split(':'); i = int(a[0]) - 1; fr = float(a[1]) if len(a) > 1 else .5; s_ = SHOTS[i]
        return int((s_['t0'] + fr * (s_['t1'] - s_['t0'])) * FPS)
    return int(tok)

if mode == 'plan':
    json.dump([dict(line=x['line'], t0=x['t0'], t1=x['t1'], ncam=len(x['cams'])) for x in SHOTS], open(os.path.join(HERE, 'shots.json'), 'w'))
    print(f'total {TOTAL:.1f}s  {NF} frames @ {FPS}')
    for i, s_ in enumerate(SHOTS): print(f"{i + 1:2d} {s_['line']:7s} {s_['t0']:6.2f}-{s_['t1']:6.2f} ({s_['t1'] - s_['t0']:.1f}s) cams={len(s_['cams'])}")
elif mode == 'stills':
    for tok in sys.argv[3:]:
        f = shot_frame(tok); apply(f); sc.render.filepath = os.path.join(out, f"s_{tok.replace(':', '_')}.png"); bpy.ops.render.render(write_still=True)
else:
    a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, NF - 1)
    for f in range(a, b + 1):
        p_ = os.path.join(out, f"f_{f:05d}.png")
        if os.path.exists(p_) or os.path.exists(p_[:-4] + '.jpg'): continue
        apply(f); sc.render.filepath = p_; bpy.ops.render.render(write_still=True)
    print('DONE', a, b, flush=True)
