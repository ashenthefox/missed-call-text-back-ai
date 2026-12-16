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
if LIT:
    sc.cycles.max_bounces = int(os.environ.get('BOUNCES', 1)); sc.cycles.diffuse_bounces = int(os.environ.get('BOUNCES', 1)); sc.cycles.use_denoising = os.environ.get('DENOISE', '1') == '1'; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    try: sc.cycles.denoising_quality = 'FAST'
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'
    sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = float(os.environ.get('SUN', 3.0)); sun_d.angle = math.radians(0.6); sun = bpy.data.objects.new('sun', sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-35))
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
if LIT:
    lp = nt.nodes.new('ShaderNodeLightPath'); nt.links.new(lp.outputs['Is Camera Ray'], bg.inputs[1])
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
# --- sitting story props: bench, standing desk, art chair, recliner
def bench(x0, x1, y):
    w.box((x0, y - .22, .4), (x1, y + .22, .5), 'oak_planks'); w.box((x0, y + .18, .5), (x1, y + .26, .95), 'oak_planks')
    for lx in (x0 + .08, x1 - .28):
        w.box((lx, y - .2, 0), (lx + .2, y - .02, .4), 'oak_planks'); w.box((lx, y + .02, 0), (lx + .2, y + .2, .4), 'oak_planks')
bench(-3.5, .5, -3.1)
w.box((13.2, -5.9, .5), (14.8, -5.4, 1.15), 'oak_planks')                                        # standing desk on podium
w.box((4.4, -8.5, 0), (5.6, -7.5, .9), 'stone_bricks'); w.box((4.65, -8.25, 1.2 - .05 + .05), (5.35, -7.75, 1.25 + .05), 'oak_planks')   # art chair
for cx_, cy_ in ((4.65, -8.25), (5.2, -8.25), (4.65, -7.9), (5.2, -7.9)): w.box((cx_, cy_, .9), (cx_ + .15, cy_ + .15, 1.2), 'oak_planks')
w.box((4.65, -8.25, 1.3), (5.35, -8.15, 1.95), 'oak_planks')
w.box((16.9, -13.8, 0), (18.1, -12.7, .35), 'red_wool'); w.box((16.9, -12.9, .35), (18.1, -12.7, 1.3), 'red_wool')   # recliner
w.box((16.9, -13.8, .35), (17.1, -12.9, .8), 'red_wool'); w.box((17.9, -13.8, .35), (18.1, -12.9, .8), 'red_wool')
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
        P['legR'] = (-90, 0, 0); P['legL'] = (-90, 0, 0); P['armR'] = (-35 + S(lt, 2, 2), 0, 0); P['armL'] = (-35, 0, 0); dz = p.get('sdz', -0.20)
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
    elif kind == 'knit':
        P['legR'] = (-75 + S(lt, 3, 6), 0, 0); P['armR'] = (-60 + S(lt, 12, 15), 0, 0); P['armL'] = (-60 + S(lt, 12, 15, 1.6), 0, 0); P['upper'] = (S(lt, 2, 3), 0, 0); P['head'] = (14, 0, S(lt, 2, 3))
    return P, fwd, dz, sh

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
shot('they', [K((-1.5, -6.4, 1.0), (-1.5, -3, .7), 32), K((-24, 5.2, 2.0), (-24, -3, 1.6), 26)], [], doors={'IRON': lambda lt, k, ct: 22 * ease(ct / 1.0) if k == 1 else 0})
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
shot('mid', [K((-1.5, -5.2, 1.3), (-1.5, -3, 1.1), 30, 'st', shake=.06), K((-24, 5.0, 1.8), (-24, -3, 1.6), 28)],
     [A('milo', BX[0], BX[1], 0, 'sit', sad=1)], doors={'IRON': lambda lt, k, ct: 85 * ease(ct / .8) if k == 1 else 0}, night=True)
shot('real', [K((-24, 5.8, 1.6), (-24, -1.6, 2.0), 28), K((-24, 2.4, .35), (-24, -1.6, 2.5), 26), K((-24, 1.4, 2.4), (-24, -1.6, 2.5), 40), K((-3, -7.5, 1.2), (-3.5, -3.1, 1.5), 30)],
     [A('golem', -24, -1.8, 180, 'idle', cam=0), A('golem', -24, -1.8, 180, 'idle', cam=1), A('golem', -24, -1.8, 180, 'idle', cam=2), A('milo', BX[0], BX[1], 0, 'sit', sad=1), A('golem', -6.8, -3.2, 90, 'point', cam=3)],
     doors={'IRON': lambda lt, k, ct: 85}, night=True)
shot('reveal', [K((-1.5, -5.3, 1.2), (-1.5, -3.8, 1.2), 48), K((-9.5, -9, 1.9), (-4.5, -3.5, 1.6), 26, 'pan'), K((-3.2, -8.6, 1.9), (-3.2, -3.3, 1.5), 28)],
     [A('milo', -1.5, -4.0, 0, 'gasp', cam=0), A('milo', BX[0], BX[1], 0, 'sit', cam=1), A('milo', BX[0], BX[1], 0, 'sit', cam=2), A('golem', -4.8, -3.4, 90, 'idle', cam=1), A('golem', -4.8, -3.4, 90, 'idle', cam=2)], night=True)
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
