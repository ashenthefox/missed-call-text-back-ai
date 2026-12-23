"""12 grapes under the table. usage: grapefilm.py plan | stills W H SPP shot[:frac,frac..].. | anim OUT W H SPP shot.."""
import sys, json, time, os; sys.path.insert(0, "/home/claude/shoe")
FPS = 30; END_T = 22.50
CUTS = [("S1", 0.), ("S1b", 1.07), ("S2", 2.47), ("S2b", 3.73), ("S3", 5.57), ("S4", 7.63), ("S4b", 9.03), ("S5", 10.57), ("S6", 13.07), ("S7", 15.13), ("S8", 17.23), ("S9", 19.13), ("S10", 20.33)]
F0 = lambda t: int(round(t * FPS)) + 1; N = F0(END_T) - 1; SHOT = {}
for i, (n, t) in enumerate(CUTS): SHOT[n] = (F0(t), F0(CUTS[i + 1][1]) - 1 if i + 1 < len(CUTS) else N)
if sys.argv[1] == "plan": print(N, {k: (v, round((v[1] - v[0] + 1) / 30, 2)) for k, v in SHOT.items()}); json.dump(dict(order=[c[0] for c in CUTS], shots=SHOT, N=N), open("/home/claude/shoe/plan_grape.json", "w")); sys.exit()
from world import *
from foxv4 import Fox, TOPZ, NECK
from goatlib import *
V = Vector; sin, cos, pi = math.sin, math.cos, math.pi
def cam_track(name, fn, lens=35, dof=None, fstop=2.4):
    a, b = SHOT[name]; cam = camera((0, -3, 1), (0, 0, 1), lens, dof and 3., fstop); cam.rotation_mode = "QUATERNION"
    for f in range(a - 1, b + 2):
        t = (f - 1) / FPS; r = fn(t, (f - a) / max(1, b - a)); p, q = V(r[0]), V(r[1]); cam.location = p; Q = (q - p).to_track_quat("-Z", "Y"); cam.rotation_quaternion = Q @ Quaternion((0, 0, 1), D2R(r[2]) if len(r) > 2 else 0); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
        if dof and f == a: cam.data.dof.focus_distance = (V(dof(t)) - p).length
    S().camera = cam; return cam
def frames(name): a, b = SHOT[name]; return [(f, (f - 1) / FPS, (f - a) / max(1, b - a), (f - a) / FPS) for f in range(a - 1, b + 2)]
import goatlib as _g
def vis(o, f, on, sc=None): o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
def key(o, f, *p): [o.keyframe_insert(x, frame=f) for x in p]
_g.vis, _g.key, _g.sin = vis, key, sin
def rim(k=1., at=(0, 0, .9)): light("AREA", (2.4, 2.6, 3.0), 260 * k, (.36, .50, 1.), 1.8, at); light("AREA", (-2.6, 2.2, 2.4), 150 * k, (.80, .30, 1.), 1.6, at)
def firelight(loc, E, name, on, r=.5):
    l = light("POINT", loc, 0, (1., .34, .06), r)
    for f, t, u, s_ in frames(name): l.data.energy = E * on(t) * (1 + .22 * sin(t * 31) + .14 * sin(t * 53 + 1)); l.data.keyframe_insert("energy", frame=f)
    return l
def pick(g, n, seed=0, zmin=.30, up=-.2):
    rnd = random.Random(seed); I = [i for i in range(len(g.pts)) if g.pts[i][2] > zmin * g.H and g.nor[i][2] > up]; return [tuple(g.pts[i]) for i in rnd.sample(I, min(n, len(I)))]
def popk(q, d=.20): return 0. if q <= 0 else (1. if q > d * 2 else 1 + .22 * sin(min(1, q / d) * pi) * (1 - q / (2 * d)) - (1 - min(1, q / (d * .6))) ** 2)
STK = ((.02, -.70, .035), (.285, -.93, .165))
def toast(fx, tan=0.):
    """marshmallow on a stick, held in his mouth"""
    a, b = V(STK[0]), V(STK[1]); d = (b - a).normalized(); st = tube([tuple(a - d * .10), tuple(b + d * .03)], .0125, mat("stick", (.20, .085, .03), .7), fx.neck); M = Prop("marshmallow", .17); o = M.add(tuple(b - d * .02), (0, 0, 0), 1., fx.neck); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); m = bpy.data.materials.new("mm"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .7; bs.inputs["Subsurface Weight"].default_value = .0; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.; cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .38; e[0].color = (.93, .90, .86, 1); e[1].position = .62; e[1].color = tuple(np.array([.93, .90, .86]) * (1 - tan) + np.array([.50, .20, .05]) * tan) + (1,); nt.links.new(nz.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bs.inputs["Base Color"]); M.me.materials.clear(); M.me.materials.append(m); return o
def set_(k=1., snow=130, near=5.5): night_world(k=k); snowground(); town(1., near); return Snowfall(snow) if snow else None
# =============================================================== sets and props
def grapemat():
    m = bpy.data.materials.new("grape"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .30; b.inputs["Coat Weight"].default_value = .25; tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26.; nz.inputs["Detail"].default_value = 4.; L(tc.outputs["Object"], nz.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .30; e[0].color = (.21, .44, .03, 1); e[1].position = .72; e[1].color = (.33, .57, .06, 1); L(nz.outputs[0], cr.inputs[0]); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(lw.outputs["Facing"], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.12, .30, .015, 1); L(mx.outputs[2], b.inputs["Base Color"]); return m
class Grapes:
    """oval, darker at the rim, with a little brown stem scar on top"""
    def __init__(s, r=.075):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=16, radius=r)
        for q in bm.verts: q.co.z *= 1.28; q.co.z -= .16 * r * math.exp(-((q.co.x ** 2 + q.co.y ** 2) / (.30 * r) ** 2)) * (q.co.z > 0)
        n0 = len(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=.11 * r, radius2=.08 * r, depth=.42 * r, matrix=Matrix.Translation((0, 0, 1.28 * r)))
        for k, q in enumerate(bm.faces): q.smooth = True; q.material_index = 1 if k >= n0 else 0
        me = bpy.data.meshes.new("grape"); bm.to_mesh(me); me.materials.append(grapemat()); me.materials.append(mat("stem", (.20, .11, .03), .8)); s.me = me; s.n = 0
    def add(s, loc=(0, 0, 0), sc=1., parent=None): s.n += 1; o = bpy.data.objects.new("grape", s.me); link(o, parent); o.location = loc; o.scale = (sc,) * 3; h = s.n * 2.399; o.rotation_euler = (.5 * sin(h), .5 * cos(h * 1.7), h); return o
def hat(fx):
    """ready-made party hat, painted in stripes"""
    H = Prop("new-year-party-hat", .46); m = bpy.data.materials.new("hat"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .45; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.; L(sp.outputs[2], ad.inputs[0]); mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = .6; L(sp.outputs[0], mx.inputs[0]); L(mx.outputs[0], ad.inputs[2]); fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "PINGPONG"; fr.inputs[1].default_value = .06; L(ad.outputs[0], fr.inputs[0]); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; e = cr.color_ramp.elements; e[0].color = (.95, .10, .30, 1); e[1].position = .5; e[1].color = (1., .70, .06, 1); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 16.7; L(fr.outputs[0], mu.inputs[0]); L(mu.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"]); H.me.materials.clear(); H.me.materials.append(m); return H.add((.0, .03, TOPZ - .055), (D2R(-6), D2R(8), 0), 1., fx.neck)
MO = (0, -.700, .078)
class Burst:
    """one firework"""
    def __init__(s, c, col, t0, R=1.5, n=54, seed=0, r=.055): rnd = random.Random(seed); m = emat("fw%d" % seed, tuple(c * c for c in col), 2.4); a = sph((0, 0, -60), r, m, u=8, v=6); s.c, s.t0, s.R = V(c), t0, R; s.o = []; [s.o.append((lambda o: (link(o), (o, V((rnd.gauss(0, 1), rnd.gauss(0, 1) * .6, rnd.gauss(0, 1))).normalized() * rnd.uniform(.72, 1.)))[1])(bpy.data.objects.new("fw", a.data))) for _ in range(n)]
    def pose(s, f, t):
        q = t - s.t0; on = 0 < q < 1.25; k = 1 - math.exp(-max(0, q) / .22)
        for o, d in s.o: vis(o, f, on); o.location = s.c + d * s.R * k - V((0, 0, .55 * max(0, q) ** 2)); w = max(.02, 1 - max(0, q) / 1.2); o.scale = (w * 1.6,) * 3; key(o, f, "location", "scale")
class Confetti:
    def __init__(s, t0, n=150, area=(-2.4, 2.4, -2.2, 1.6), z=3.6, seed=3, up=False):
        rnd = random.Random(seed); C = [(.95, .10, .30), (1., .70, .06), (.10, .62, .95), (.35, .85, .20), (.75, .25, .95)]; P = [box((0, 0, -60), (.055, .012, .035), mat("cf%d" % i, c, .5)) for i, c in enumerate(C)]; s.o = []; s.t0 = t0; s.z = z
        for i in range(n): o = bpy.data.objects.new("cf", P[i % 5].data); link(o); s.o.append((o, rnd.uniform(*area[:2]), rnd.uniform(*area[2:]), rnd.uniform(0, 2.2), rnd.uniform(.9, 1.7), rnd.uniform(0, 6), rnd.uniform(4, 12)))
    def pose(s, f, t):
        for o, x, y, dz, v, ph, w in s.o: q = max(0, t - s.t0); vis(o, f, t >= s.t0); o.location = (x + .18 * sin(q * 3 + ph), y, max(.012, s.z + dz - v * q * 1.5)); o.rotation_euler = (q * w, q * w * .7 + ph, ph); key(o, f, "location", "rotation_euler")
def clockface(r=.55, parent=None):
    c = empty("clk", (0, 0, 0), parent); W = mat("cw", (.93, .91, .85), .5); K = mat("ck", (.03, .03, .05), .4); G = mat("cg", (.95, .62, .12), .25, .9); cyl((0, 0, 0), r * 1.10, .06, G, c, (D2R(90), 0, 0), v=48); cyl((0, -.035, 0), r, .02, W, c, (D2R(90), 0, 0), v=48)
    for i in range(12): a = i * pi / 6; box((r * .84 * sin(a), -.05, r * .84 * cos(a)), (r * (.07 if i % 3 else .12), .012, r * .16), K, c, (0, a, 0))
    H = empty("hh", (0, -.055, 0), c); M = empty("mh", (0, -.065, 0), c); box((0, 0, r * .25), (r * .10, .012, r * .52), K, H, bev=.004); box((0, 0, r * .36), (r * .065, .012, r * .76), K, M, bev=.004); cyl((0, -.075, 0), r * .07, .02, G, c, (D2R(90), 0, 0)); return c, H, M
def cloth(w, d, z, drop=.42, col=(.80, .03, .07)):
    """red checked cloth with a wavy hem, over the table"""
    m = bpy.data.materials.new("cloth"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; b.inputs["Sheen Weight"].default_value = .4; ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.; ck.inputs[1].default_value = (*col, 1); ck.inputs[2].default_value = (.93, .90, .84, 1); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "uvw"; nt.links.new(at.outputs["Vector"], ck.inputs["Vector"]); nt.links.new(ck.outputs[0], b.inputs["Base Color"]); P = []; c_ = .10; x, y = w / 2, d / 2
    for (x0, y0, x1, y1) in ((-x, -y, x, -y), (x, -y, x, y), (x, y, -x, y), (-x, y, -x, -y)): n = max(8, int(math.hypot(x1 - x0, y1 - y0) / .045)); P += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    n = len(P); R_ = 7; Vv, F, U = [], [], []; L_ = 0.
    for j in range(R_ + 1):
        k = j / R_
        for i, (px, py) in enumerate(P): nx, ny = (px / x if abs(abs(px) - x) < 1e-6 else 0), (py / y if abs(abs(py) - y) < 1e-6 else 0); wv = .045 * k * sin(i * .55) ; Vv.append((px + nx * (.02 + wv), py + ny * (.02 + wv), z - k * (drop + .035 * sin(i * .55 + 1)))); U.append((i * .045 / .16 + 50.01, k * drop / .16 + 50.01, .5))
    for j in range(R_):
        for i in range(n): a, b_ = j * n + i, j * n + (i + 1) % n; F.append((a, b_, b_ + n, a + n))
    me = bpy.data.meshes.new("cloth"); me.from_pydata(Vv, [], F); at_ = me.attributes.new("uvw", "FLOAT_VECTOR", "POINT"); at_.data.foreach_set("vector", np.array(U, np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(F)); o = bpy.data.objects.new("cloth", me); link(o); me.materials.append(m); t = box((0, 0, z + .004), (w, d, .012), m); a2 = t.data.attributes.new("uvw", "FLOAT_VECTOR", "POINT"); co = np.empty(len(t.data.vertices) * 3); t.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a2.data.foreach_set("vector", np.c_[co[:, 0] / .16 + 50.01, co[:, 1] / .16 + 50.01, np.full(len(co), .5)].astype(np.float32).ravel()); return o
def table(W_=3.5, D_=2.1, z=1.96, y=.35):
    M = mat("leg", (.36, .17, .06), .5, coat=.2); [box((sx * (W_ / 2 - .16), y + sy * (D_ / 2 - .16), z / 2), (.15, .15, z), M, bev=.02) for sx in (-1, 1) for sy in (-1, 1)]; o = cloth(W_, D_, z); 
    for q in list(bpy.data.objects):
        if q.data and q.type == "MESH" and q.data.materials and q.data.materials[0] and q.data.materials[0].name.startswith("cloth"): q.location.y += y
    return z
def room(y=3.4, wall=(.055, .10, .20), win=True):
    night_world(k=1.); F = mat("wood", (.42, .20, .08), .45, coat=.15, bump=(5, .3, "noise")); [box((0, -6 + .42 * i, -.03), (16, .405, .06), F, bev=.006) for i in range(26)]; W = mat("wallr", wall, .85); T = mat("trimr", (.90, .86, .78), .6)
    wx, wz, ww, wh = 0., 3.05, 2.5, 2.0; box((-5.2, y, 3), (10.4 - ww, .1, 7), W) if False else None
    for c, sz in (((-(8 + ww / 2) / 2 , y, 3.), (8 - ww / 2, .1, 12.)), (((8 + ww / 2) / 2, y, 3.), (8 - ww / 2, .1, 12.)), ((0, y, (wz - wh / 2) / 2 - .25), (ww, .1, wz - wh / 2 + .5)), ((0, y, wz + wh / 2 + 2.4), (ww, .1, 4.8))): box(c, sz, W)
    for c, sz in (((0, y - .06, wz + wh / 2), (ww + .24, .12, .12)), ((0, y - .10, wz - wh / 2), (ww + .36, .22, .12)), ((-ww / 2, y - .06, wz), (.12, .12, wh)), ((ww / 2, y - .06, wz), (.12, .12, wh)), ((0, y - .03, wz), (.06, .06, wh)), ((0, y - .03, wz), (ww, .06, .06)), ((0, y - .07, .14), (16, .05, .28))): box(c, sz, T, bev=.01)
    G = [emat("bulb%d" % i, c, 6.) for i, c in enumerate(((1., .25, .10), (1., .70, .12), (.15, .65, 1.), (.30, 1., .25)))]
    for i in range(30): x = -4.4 + .303 * i; sph((x, y - .12, 4.62 - .22 * abs(sin(x * 1.05))), .055, G[i % 4], u=10, v=7)
FRU = ("red-apple", "tangerine", "whole-watermelon", "cantaloupe-melon", "honeydew-melon", "brown-coconut", "orange-persimmon", "purple-mangosteen", "purple-plum", "pomelo", "fuzzy-kiwi-fruit", "pink-dragon-fruit"); FH = (.30, .27, .52, .44, .44, .38, .27, .27, .27, .42, .28, .40)
BL = [3.80 + .137 * i for i in range(12)]
# =============================================================== shots
def ecu(name, rev=False):
    """frame 0 = last frame: hiding under the table, party hat, grape in his mouth, everybody's luck piled around him"""
    room(); table(); fx = Fox((0, .15, 0)); hat(fx); G = Grapes(.095); G.add(MO, 1., fx.neck); GB = Prop("bunch-of-green-grapes", .62); GB.add((-.60, -.34, .10), (D2R(70), 0, D2R(20))); Prop("hard-shell-rolling-suitcase", 1.02).add((.92, .62, 0), (0, 0, D2R(-24)))
    for n, h, x, y in (("whole-watermelon", .44, .64, -.32), ("tangerine", .22, .40, -.72), ("red-apple", .23, -.38, -.76), ("brown-coconut", .32, -.98, .25)): Prop(n, h).add((x, y, 0), (0, 0, x * 3))
    rim(.8, (0, .2, .9)); light("AREA", (.25, -2.8, 1.35), 105, (1., .88, .68), .7, (0, 0, 1.0)); light("AREA", (-2.2, 2.2, 3.0), 240, (1., .55, .28), 1.4, (0, 3.2, 1.8)); light("AREA", (2.4, 1.8, 2.4), 170, (.35, .50, 1.), 1.2, (0, .4, 1.))
    for f, t, u, s_ in frames(name):
        w = ease((1 - u) if rev else u); tt = (END_T - t) if rev else t; sm = 0.; bl = rev and 21.28 < t < 21.41; ch = abs(sin(t * 13)) * (rev and t < 21.2)
        fx.pose(f, head=(1.5 * sin(tt * 3) * w + 3 * ch, 4 * sin(tt * 4.2) * w, 2.0 * sin(tt * 2.6) * w), eye="blink" if bl else "right" if (not rev and .34 < t < .62) else "left" if (not rev and .62 <= t < .90) else "open", ears=.05, tail=(46, 18 * sin(tt * 6), 14), sq=1 + .010 * sin(tt * 10) - .02 * ch)
    cam_track(name, lambda t, u: ((.03, -2.52 + .22 * ease(1 - u if rev else u), 1.00), (.03, 0, 1.12)), 33, lambda t: (0, -.3, 1.1), 3.4)
def S1(): ecu("S1")
def S10(): ecu("S10", True)
def S1b():
    """pull back: it is a table, and he is not alone"""
    room(); table(4.3, 2.1, 1.96, .35); FW = [Burst((-.7, 7.5, 4.3), (1., .25, .35), 1.20, 1.5, seed=1), Burst((.9, 8, 4.9), (1., .75, .15), 1.62, 1.6, seed=2), Burst((.0, 7.5, 4.0), (.25, .65, 1.), 2.05, 1.5, seed=3)]; fx = Fox((0, .15, 0)); hat(fx); G = Grapes(.095); G.add(MO, 1., fx.neck); K = Toy("orange-tabby-cat", 1.02, .42, .06, (-1.18, .05, 0), D2R(12)); M = Toy("cute-kitten", .95, .42, .06, (1.16, .05, 0), D2R(-12)); c, H, Mh = clockface(.52); c.location = (-2.35, 3.28, 3.35); H.rotation_euler = (0, D2R(-.5), 0); Mh.rotation_euler = (0, D2R(-6), 0)
    [Prop("bunch-of-green-grapes", .55).add((x, -.25, 1.97), (D2R(82), 0, D2R(r))) for x, r in ((-.9, 30), (.75, -50))]; Prop("new-year-champagne-bottle", .85).add((.05, .15, 1.97)); rim(.9, (0, .2, 1.)); light("AREA", (-1.6, -4.8, 3.6), 430, (1., .84, .62), 2., (0, .2, 1.2)); light("AREA", (2.6, 1.8, 3.6), 220, (1., .50, .30), 1.4, (0, 3.2, 2.6)); light("AREA", (0, -2.6, .8), 60, (1., .8, .6), 1., (0, 0, .8))
    for f, t, u, s_ in frames("S1b"):
        fx.pose(f, head=(0, 5 * sin(t * 5), 0), eye="open" if t < 1.75 else "left" if t < 2.1 else "right", tail=(46, 14 * sin(t * 6), 12), sq=1 + .015 * sin(t * 9))
        for q, a in ((K, 0), (M, 2)): q.pose(f, head=(0, 7 * sin(t * 5 + a), 10 * sin(t * 3 + a)), sq=1 + .02 * sin(t * 9 + a), hips=(0, 0, 0))
        [b.pose(f, t) for b in FW]
    cam_track("S1b", lambda t, u: ((0, -2.9 - 2.75 * ease(min(1, u * 1.35)), 1.05 + .55 * ease(min(1, u * 1.35))), (0, .3, 1.10 + .72 * ease(min(1, u * 1.35)))), 29)
def S2():
    """twelve of them, dropping in"""
    room(); table(4.3, 2.1, 1.0, .35); G = Grapes(.155); fx = Fox((0, 1.25, .34)); hat(fx); rim(1., (0, .5, 1.4)); light("AREA", (-1.4, -3.4, 3.4), 330, (1., .86, .62), 1.2, (0, .2, 1.2)); light("AREA", (2.4, 1.8, 3.0), 160, (1., .50, .30), 1.4, (0, 2.8, 2.)); O = []
    for i in range(12): r, c = divmod(i, 6); O.append((G.add(), -.80 + .32 * c, -.42 + .40 * r, 2.56 + .062 * i))
    for f, t, u, s_ in frames("S2"):
        for o, x, y, t0 in O: q = t - t0; b = abs(math.cos(min(3, q / .13) * pi / 2)) * math.exp(-max(0, q) / .12) if q > 0 else 1.; z = 1.02 + .17 + (.9 * b if q > 0 else 3.); vis(o, f, q > -.12); s2 = 1 + .16 * math.exp(-max(0, q) / .07) * sin(q * 60) * (q > 0); o.location = (x, y, z); o.scale = (1 / math.sqrt(s2), 1 / math.sqrt(s2), s2); key(o, f, "location", "scale")
        fx.pose(f, head=(12 + 3 * sin(t * 11), 5 * sin(t * 4), 0), eye="down" if t < 3.2 else "open", tail=(46, 16 * sin(t * 7), 12), sq=1 + .02 * sin(t * 12))
    cam_track("S2", lambda t, u: ((.0, -3.0 + .35 * ease(u), 2.12), (0, .35, 1.42)), 30)
def S2b():
    """BONG x 12: one grape per bell"""
    room(); fx = Fox((0, .3, 0)); hat(fx); G = Grapes(.11); c, H, Mh = clockface(.92); c.location = (0, 1.9, 2.62); rim(1.); light("AREA", (-1.4, -3.6, 2.6), 230, (1., .86, .62), 1., (0, .2, 1.2)); light("AREA", (.8, -.6, 4.6), 260, (1., .78, .46), 1.2, (0, 1.9, 2.6)); O = [(G.add(), pi * (.5 + .92 * (i / 11 - .5) * 2)) for i in range(12)]; mo = V((0, .3 - .72, NECK.z + .06))
    for f, t, u, s_ in frames("S2b"):
        hit = max([math.exp(-(t - b) / .045) for b in BL if t >= b] or [0]); n = sum(t >= b for b in BL)
        for i, (o, a) in enumerate(O): q = (t - BL[i] + .10) / .10; p = V((.84 * cos(a), -.55, 1.20 + .95 * sin(a) * .86 + .02 * sin(t * 9 + i))); k = min(1, max(0, q)) ** 2; o.location = p.lerp(mo, k); w = popk(t - 3.60 - .015 * i, .08) * (1 - .75 * k); o.scale = (max(1e-3, w), max(1e-3, w), max(1e-3, w)); vis(o, f, q < 1 and w > .01); key(o, f, "location", "scale")
        H.rotation_euler = (0, 0, 0); Mh.rotation_euler = (0, 0, 0); c.scale = (1 + .06 * hit,) * 3; c.rotation_euler = (0, D2R(3.5 * hit * (1 if n % 2 else -1)), 0); key(c, f, "scale", "rotation_euler"); fx.pose(f, head=(-7 * hit, 5 * (1 if n % 2 else -1) * hit, 0), eye="shock" if n >= 9 else ("open" if n < 5 else "down" if n < 7 else "open"), tail=(46, 14 * sin(t * 9), 12), sq=1 - .07 * hit)
    cam_track("S2b", lambda t, u: ((0, -3.75 + .30 * u, 1.45), (0, .3, 1.52)), 31)
def plaza():
    night_world(k=1.); [box((-6 + .8 * i, -5 + .8 * j, -.04), (.785, .785, .08), mat("st%d" % ((i * 7 + j * 3) % 3), ((.30, .22, .17), (.36, .27, .20), (.25, .19, .16))[(i * 7 + j * 3) % 3], .7), bev=.01) for i in range(16) for j in range(17)]
def S3():
    """midnight in Spain"""
    plaza(); T = Prop("town-clock-tower", 7.6); tw = empty("tw", (0, 3.6, 0)); T.add(parent=tw); bb = T.me; v = np.empty(len(bb.vertices) * 3); bb.vertices.foreach_get("co", v); v = v.reshape(-1, 3); yf = v[(v[:, 2] > 3.) & (v[:, 2] < 4.)][:, 1].min(); FZ = (.4895 * 7.6 * .985, )
    for z in (4.62, 3.02): c, H, Mh = clockface(.50, tw); c.location = (0, yf - .10, z)
    for sx in (-1, 1): house(sx * 3.9, 6.6, ((.70, .34, .12), (.62, .16, .12))[sx > 0], (.30, .10, .08), 1.35, 1 + (sx > 0)); house(sx * 6.4, 8.4, ((.76, .60, .30), (.30, .36, .62))[sx > 0], (.30, .10, .08), 1.4, 3 + (sx > 0))
    FW = [Burst((-1.9, 11, 7.6), (1., .22, .30), 5.62, 2.3, 60, 1, .09), Burst((2.1, 12, 8.6), (1., .72, .12), 5.98, 2.5, 60, 2, .09), Burst((-2.3, 12, 9.2), (.30, .70, 1.), 6.42, 2.4, 60, 3, .09), Burst((2.2, 11, 6.8), (.45, 1., .30), 6.84, 2.2, 60, 4, .09)]; fx = Fox((0, .2, 0)); hat(fx); G = Grapes(.095); G.add(MO, 1., fx.neck); A = [Toy(n, h, .42, .06, (x, y, 0), D2R(r)) for n, h, x, y, r in (("orange-tabby-cat", 1.0, -1.12, .1, 14), ("cute-kitten", .92, 1.10, .1, -14))]; g = [(G.add((0, 0, -60)), x) for x in (-1.12, 1.10)]; rim(1.2, (0, 2, 1.6)); light("AREA", (-2.4, -4.6, 4.6), 700, (1., .82, .56), 1.8, (0, .6, 1.4)); light("AREA", (1.5, .4, 6.4), 620, (1., .72, .40), 1.4, (0, 5, 4.2))
    for f, t, u, s_ in frames("S3"):
        h = abs(sin(t * 8)); fx.pose(f, hips=(0, 0, .13 * h), head=(-6, 5 * sin(t * 8), 0), eye="open" if t < 6.7 else "smug", tail=(50, 20 * sin(t * 8), 12), sq=.94 + .11 * h)
        for i, q in enumerate(A): h2 = abs(sin(t * 8 + 1.2 + i)); q.pose(f, hips=(0, 0, .16 * h2), head=(-8 * h2, 6 * sin(t * 6 + i), 0), sq=.94 + .11 * h2)
        for o, x in g: p = (t * 1.3 + x) % 1.; o.location = (x, -.42, 1.05 + 2.2 * p * (1 - p) * 1.6); key(o, f, "location")
        [b.pose(f, t) for b in FW]
    cam_track("S3", lambda t, u: ((-.05 + .1 * u, -4.5 - .5 * ease(u), .95), (0, 1.2, 2.22 + .25 * ease(u))), 25)
def pile(n, H, R, c, seed=2, r=.10):
    rnd = random.Random(seed); P = []
    for i in range(n): q = math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * pi); P.append((c[0] + R * q * cos(a), c[1] + R * q * sin(a), max(r, H * (1 - q ** 1.4) * rnd.uniform(.82, 1.) + r)))
    return sorted(P, key=lambda p: p[2])
def farm():
    night_world(k=1.); ground((.16, .24, .06)); grass((-3.4, 3.4, -3.2, 5.), n=60, col=((.10, .30, .05), (.14, .36, .06), (.08, .24, .05)), h=.10); [tree(x, y, h, r_, (.05, .22, .08), sd) for x, y, h, r_, sd in ((-4.2, 7, 3.6, 1.4, 1), (3.9, 7.6, 4., 1.5, 2), (-1.5, 9, 3.4, 1.3, 3), (1.6, 9.5, 3.6, 1.4, 4))]; moon((-1.8, 14, 7.), 1.5, 1.8)
def S4():
    """way too many grapes"""
    farm(); T = Prop("low-poly-dump-truck", 3.3); T.add((-.95, 2.7, 0), (0, 0, D2R(152))); fa = Toy("cartoon-farmer-character", 1.75, .60, .04, (.95, -.2, 0), D2R(-16)); G = Grapes(.115); P = pile(230, 1.05, 1.35, (-.55, .55), 3); src = V((-.35, 1.65, 1.75)); rnd = random.Random(1); O = [(G.add(), V(p), 7.42 + 1.55 * (i / len(P)) ** .9, V((rnd.uniform(-.45, .45), rnd.uniform(-.2, .2), rnd.uniform(-.1, .25)))) for i, p in enumerate(P)]; rim(1.3); light("AREA", (-2.4, -5.2, 4.2), 800, (1., .84, .60), 2., (0, .8, 1.)); light("AREA", (3.2, -3.4, 2.2), 220, (.95, .46, .50), 1.4, (.4, .8, 1.))
    for f, t, u, s_ in frames("S4"):
        for o, p, t0, d in O: q = (t - t0) / .42; k = min(1, max(0, q)); vis(o, f, q > 0); w = (src + d).lerp(p, k); w.z = (src + d).z * (1 - k * k) + p.z * k * k; o.location = w; key(o, f, "location")
        h = abs(sin(t * 7)); fa.pose(f, hips=(0, 0, .08 * h), head=(0, 6 * sin(t * 7), 18 * sin(t * 3)), lean=(0, 3 * sin(t * 7), 0), sq=.96 + .08 * h)
    cam_track("S4", lambda t, u: ((.10, -4.25 + .3 * ease(u), 1.40), (.08, .7, 1.20)), 30)
def S4b():
    """...and more. Ashen comes up for air"""
    farm(); G = Grapes(.13); fa = Toy("cartoon-farmer-character", 1.75, .60, .04, (.62, .55, 0), D2R(-12)); fx = Fox((-.42, .15, 0)); hat(fx); G.add(MO, .95, fx.neck); rnd = random.Random(5); P = [(rnd.uniform(-2.2, 2.2), rnd.uniform(-2.62, 2.6), rnd.random()) for _ in range(1150)]; O = [(G.add((x, y, -9), rnd.uniform(.9, 1.1)), x, y, z) for x, y, z in P]; R_ = [(G.add(), rnd.uniform(-1.9, 1.9), rnd.uniform(-1.4, 1.8), rnd.uniform(9.0, 10.3)) for _ in range(90)]; rim(1.3); light("AREA", (-2.4, -5.2, 4.2), 800, (1., .84, .60), 2., (0, .8, 1.)); light("AREA", (3.2, -3.4, 2.2), 220, (.95, .46, .50), 1.4, (.4, .8, 1.))
    for f, t, u, s_ in frames("S4b"):
        L_ = .42 + .52 * ease(min(1, s_ / 1.0))
        for o, x, y, z in O: b = L_ * (1 + .10 * sin(x * 2.1 + 1) + .10 * cos(y * 2.4)) + .10 * y * (y > 0); o.location = (x, y, b - z * .16 + .008 * sin(t * 9 + x * 7)); key(o, f, "location")
        for o, x, y, t0 in R_: q = t - t0; vis(o, f, 0 < q < .7); o.location = (x, y, max(L_, 4.4 - 6.5 * max(0, q))); key(o, f, "location")
        p = popk(t - 9.52, .16); fa.pose(f, loc=(.62, .55, .20 * ease(s_)), head=(0, 7 * sin(t * 8), 12 * sin(t * 4)), hips=(0, 0, .04 * sin(t * 12))); fx.pose(f, loc=(-.42, .15, -1.55 + 1.95 * min(1.12, p)), head=(-4, 6 * sin(t * 7), 0), eye="shock" if t < 9.92 else "smug", sq=1 + .05 * sin(t * 20) * math.exp(-max(0, t - 9.6) * 5))
    cam_track("S4b", lambda t, u: ((.0, -4.0 + .25 * ease(u), 1.75), (.08, .5, 1.42)), 31)
def S5():
    """under the table, somebody else had the same idea"""
    room(); table(4.3, 2.1, 1.96, .35); fx = Fox((-.50, .15, 0), D2R(10)); hat(fx); K = Toy("cute-kitten", 1.22, .42, .06, (.66, .1, 0), D2R(-10)); G = Grapes(.095); g1 = G.add(MO, 1., fx.neck); HP = Prop("red-heart-shape", .30); HP.me.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1., .03, .08, 1); HP.me.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .5; rnd = random.Random(2); HS = [(HP.add(), (rnd.uniform(-.02, .20) if i % 3 == 0 else rnd.choice((-1, 1)) * rnd.uniform(.98, 1.25)), rnd.uniform(-.45, .1), 12.16 + .06 * i, rnd.uniform(.55, 1.25), rnd.uniform(0, 6)) for i in range(16)]; rim(.9, (0, .2, .9)); light("AREA", (.2, -3.4, 1.5), 135, (1., .84, .62), .9, (0, 0, .9)); pk = light("AREA", (0, -1.6, 2.6), 0, (1., .16, .34), 1.2, (0, .1, .8)); light("AREA", (-2.2, 2.2, 3.0), 240, (1., .55, .28), 1.4, (0, 3.2, 1.8))
    for f, t, u, s_ in frames("S5"):
        p = seg(t, 11.42, 11.70); lk = seg(t, 11.76, 11.90); lv = seg(t, 12.14, 12.30); K.pose(f, loc=(.66 + 1.55 * (1 - p), .1, .22 * sin(p * pi)), head=(0, 6 * sin(t * 5) * p, -30 * lk), sq=1 + .06 * sin(t * 18) * math.exp(-max(0, t - 11.7) * 5) * (t > 11.7)); j = math.exp(-((t - 11.84) / .06) ** 2); fx.pose(f, hips=(0, 0, .14 * j), head=(0, 4 * sin(t * 4) + 7 * lv, 26 * lk), eye=("right" if 10.9 < t < 11.35 else "open") if t < 11.76 else ("shock" if t < 12.18 else "smug" if t > 12.72 else "open"), ears=.05 + .2 * j, tail=(46, (14 + 16 * lv) * sin(t * (6 + 6 * lv)), 12), sq=1 + .02 * sin(t * 10)); pk.data.energy = 150 * lv; pk.data.keyframe_insert("energy", frame=f)
        for o, x, y, t0, v, ph in HS: q = t - t0; vis(o, f, q > 0); w = popk(q, .10) * .9; o.location = (x + .07 * sin(q * 6 + ph), y, .55 + v * 1.05 * max(0, q)); o.scale = (max(1e-3, w),) * 3; o.rotation_euler = (0, D2R(14 * sin(q * 5 + ph)), D2R(18 * sin(q * 3 + ph))); key(o, f, "location", "scale", "rotation_euler")
    cam_track("S5", lambda t, u: ((.04, -3.35 - .35 * seg(t, 11.3, 11.7), 1.02), (.07, 0, 1.04)), 31)
def S6():
    """twelve round fruits, polka dots and all"""
    night_world(k=1.); box((0, -1, -.05), (16, 14, .1), mat("pfl", (.86, .30, .10), .6)); box((0, 2.2, 3), (16, .1, 8), mat("pwl", (.95, .60, .10), .8)); rnd = random.Random(4); C = [(.92, .10, .22), (.10, .45, .85), (.95, .92, .84), (.12, .62, .32)]
    for i in range(12):
        for j in range(9): cyl((-3.3 + .62 * i + (.31 if j % 2 else 0), 2.13, .55 + .56 * j), .15, .02, mat("pd%d" % ((i + j * 2) % 4), C[(i + j * 2) % 4], .7), rot=(D2R(90), 0, 0), v=28)
    fx = Fox((0, .55, 0)); hat(fx); light("AREA", (-2.4, -4.6, 4.2), 760, (1., .90, .74), 2.2, (0, .6, 1.)); light("AREA", (2.8, -3.2, 2.4), 260, (1., .62, .52), 1.4, (0, .6, 1.)); rim(.8); O = []; X = ((-.98, -.05, 0), (.98, -.05, 0), (-.52, -.55, 0), (.52, -.55, 0), (0, -.72, 0), (-1.22, -.62, 0), (1.22, -.62, 0), (-.86, -1.10, 0), (.86, -1.10, 0), (-.30, -1.18, 0), (.30, -1.18, 0), (0, -.10, 0)); OR = (2, 5, 0, 1, 3, 4, 6, 7, 8, 9, 10, 11)
    S_ = {"whole-watermelon": (-.98, .02), "brown-coconut": (.55, -.42), "cantaloupe-melon": (.98, .02), "honeydew-melon": (-.50, -.42), "pomelo": (0, -.52), "pink-dragon-fruit": (1.30, -.52), "red-apple": (-1.28, -.62), "tangerine": (-.86, -.92), "orange-persimmon": (.88, -.92), "purple-mangosteen": (-.42, -1.05), "purple-plum": (0, -1.12), "fuzzy-kiwi-fruit": (.44, -1.05)}
    S_ = {k: (a * .74, b) for k, (a, b) in S_.items()}
    for i, n in enumerate(S_): O.append((Prop(n, FH[FRU.index(n)] * 1.05).add((*S_[n], 0), (0, 0, i)), S_[n], 13.26 + .118 * i, i))
    for f, t, u, s_ in frames("S6"):
        for o, (x, y), t0, i in O: q = t - t0; k = min(1, max(0, q / .13)); b = abs(sin(min(pi * 2, max(0, q - .13) / .10 * pi / 2 * 2))) * math.exp(-max(0, q - .13) / .10) * .16; vis(o, f, q > 0); o.location = (x, y, 2.6 * (1 - k) ** 2 + b); o.rotation_euler = (0, 0, i + 2.2 * (1 - k) + .06 * sin(t * 6 + i)); key(o, f, "location", "rotation_euler")
        h = max([math.exp(-(t - t0 - .13) / .05) for _, _, t0, _ in O if t >= t0 + .13] or [0]); fx.pose(f, hips=(0, 0, .10 * abs(sin(t * 8)) * (t > 14.65)), head=(6 - 5 * h, 6 * sin(t * 6), 0), eye="down" if t < 13.9 else "open" if t < 14.7 else "smug", tail=(50, 20 * sin(t * 8), 12), sq=1 - .05 * h)
    cam_track("S6", lambda t, u: ((0, -4.05 + .3 * ease(u), 1.80), (0, .1, .98)), 31)
def S7():
    """Colombia: round the block with the suitcase"""
    night_world(k=1.); box((0, 0, -.05), (60, 60, .1), mat("road", (.13, .11, .15), .8, bump=(12, .4, "noise"))); box((0, 2.6, .04), (60, 1.6, .16), mat("kerb", (.52, .44, .38), .8)); C = [(.95, .55, .08), (.10, .50, .72), (.86, .18, .22), (.22, .60, .30), (.62, .26, .66), (.95, .42, .30)]; L_ = Prop("victorian-street-lamp", 2.6); GL = emat("glow", (1., .62, .22), 14.); W = mat("ww", (.94, .92, .86), .6); GW = emat("gw", (1., .62, .20), 3.)
    for i in range(12):
        x = -9 + 2.05 * i; c = C[i % 6]; box((x, 4.4, 1.7), (2.0, 2., 3.4), mat("hs%d" % (i % 6), c, .75)); box((x, 3.36, .85), (.62, .06, 1.5), W, bev=.02); box((x, 3.32, .82), (.50, .06, 1.38), mat("dr%d" % (i % 6), C[(i + 2) % 6], .5), bev=.02); box((x, 4.4, 3.46), (2.1, 2.2, .14), W); box((x, 3.10, 2.08), (1.35, .56, .07), W)
        for sx in (-1, 1): box((x + sx * .62, 3.36, 2.60), (.46, .06, .74), W); box((x + sx * .62, 3.32, 2.60), (.36, .05, .64), GW)
        for k in range(9): box((x - .62 + .155 * k, 2.85, 2.28), (.03, .03, .36), W)
        if i % 2: L_.add((x + 1.0, 2.35, .1)); sph((x + 1.0, 2.35, 2.27), .10, GL, u=12, v=8); light("POINT", (x + 1.0, 2.2, 2.27), 50, (1., .62, .26), .12)
    fx = Fox((0, 0, 0)); hat(fx); CS = empty("cs"); Prop("hard-shell-rolling-suitcase", 1.22).add((0, 0, 0), (0, 0, D2R(-30)), 1., CS); key_l = empty("kl"); light("AREA", (1.2, -4.4, 3.0), 760, (1., .84, .62), 1.8, (0, 0, .9)).parent = key_l; light("AREA", (2.6, 1.8, 2.8), 300, (.40, .52, 1.), 1.6, (0, 0, .9)).parent = key_l; rp = tube([(0, 0, 0), (0, 0, 1)], .016, mat("rope", (.75, .55, .30), .8)); FW = [Burst((x, 12, 7.2), c, t0, 2.0, 50, 7 + i, .085) for i, (x, c, t0) in enumerate(((-1.5, (1., .30, .35), 15.3), (2.4, (1., .75, .15), 15.9), (5.0, (.35, .75, 1.), 16.5)))]
    for f, t, u, s_ in frames("S7"):
        x = -2.6 + 3.5 * s_; h = abs(sin(t * 10.5)); fx.pose(f, loc=(x, 0, 0), yaw=48, hips=(0, 0, .22 * h), lean=(7, 5 * sin(t * 10.5), 0), head=(-3, 0, -20), eye="open" if t < 16.4 else "smug", tail=(58, 22 * sin(t * 10.5), 8), ears=.15, sq=.92 + .14 * h); h2 = abs(sin(t * 10.5 - .9)); CS.location = (x - 1.18, .35, .12 * h2); CS.rotation_euler = (0, D2R(16 + 7 * sin(t * 10.5)), D2R(6 * sin(t * 5))); key(CS, f, "location", "rotation_euler"); key_l.location = (x, 0, 0); key(key_l, f, "location"); a = V((x + .42, -.42, .82 + .22 * h)); b = V((x - 1.0, .32, 1.18 + .12 * h2)); d = b - a; rp.location = a; rp.rotation_mode = "QUATERNION"; rp.rotation_quaternion = d.to_track_quat("Z", "Y"); rp.scale = (1, 1, d.length); key(rp, f, "location", "rotation_quaternion", "scale"); [q.pose(f, t) for q in FW]
    cam_track("S7", lambda t, u: ((-2.85 + 3.5 * (t - (SHOT["S7"][0] - 1) / FPS), -4.15, 1.25), (-2.85 + 3.5 * (t - (SHOT["S7"][0] - 1) / FPS), .4, 1.30)), 30)
def S8():
    """Denmark: everybody off the chairs"""
    room(3.2, (.36, .05, .07)); CH = Prop("low-poly-wooden-chair", 1.); v = np.empty(len(CH.me.vertices) * 3); CH.me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); sz = float(np.median(v[(v[:, 2] > .40) & (v[:, 2] < .60) & (np.abs(v[:, 0]) < .12) & (np.abs(v[:, 1]) < .12)][:, 2])) if len(v) else .5; J = 18.02; FW = [Burst((-.7, 8, 4.4), (1., .25, .35), 18.05, 1.6, seed=1), Burst((.8, 8, 4.9), (1., .75, .15), 18.45, 1.7, seed=2)]; CF = Confetti(18.05, 170, (-2.2, 2.2, -2.2, 1.6), 3.3); A = []
    for n, h, x, y, k in (("orange-tabby-cat", .92, -1.18, .55, 1.25), ("pet-ferret", .88, 1.16, .55, 1.25), ("cartoon-squirrel", .84, -.66, 1.55, 1.25), ("cute-kitten", .84, .70, 1.55, 1.25)): CH.add((x, y, 0), (0, 0, D2R(-x * 6)), k); A.append((Toy(n, h, .44, .06, (x, y - .02, sz * k), D2R(-x * 6)), x, y - .02, sz * k, .035 * len(A)))
    CH.add((0, .55, 0), (0, 0, 0), 1.75); fx = Fox((0, .45, sz * 1.75)); hat(fx); rim(1., (0, .5, 1.2)); light("AREA", (-2., -4.8, 3.8), 620, (1., .86, .64), 2., (0, .4, 1.2)); light("AREA", (2.6, 1.8, 3.6), 220, (1., .60, .36), 1.4, (0, 3., 2.6))
    def arc(q, z0, up): T_ = .46; k = min(1, max(0, q / T_)); return k, z0 * (1 - k) + 4 * up * k * (1 - k), k >= 1
    for f, t, u, s_ in frames("S8"):
        c = seg(t, 17.70, 17.98) * (t < J)
        for a, x, y, z0, dl in A: k, z, d = arc(t - J - dl, z0, .62); lq = max(0, t - J - dl - .46); a.pose(f, loc=(x * (1 + .10 * k), y - 1.05 * k, z), head=(-14 * (0 < k < 1), 5 * sin(t * 6 + x), 0), sq=1 - .20 * c + .14 * (0 < k < 1) - (.26 * math.exp(-lq / .07) if d else 0)); 
        k, z, d = arc(t - J, sz * 1.75, .72); lq = max(0, t - J - .46); fx.pose(f, loc=(0, .45 - 1.05 * k, z), head=(-10 * (0 < k < 1), 0, 0), eye="open" if t < J else "shock" if k < 1 else "smug" if t > 18.80 else "open", ears=.25 * (0 < k < 1), tail=(46 + 26 * (0 < k < 1), 10 * sin(t * 8), 12), sq=1 - .16 * c + .10 * (0 < k < 1) - (.20 * math.exp(-lq / .07) if d else 0)); [b.pose(f, t) for b in FW]; CF.pose(f, t)
    cam_track("S8", lambda t, u: ((0, -4.9 + .25 * u, 1.50), (0, .3, 1.42 - .12 * seg(t, J, J + .5)), 1.4 * math.exp(-max(0, t - J - .46) / .10) * sin(t * 60) * (t > J + .46)), 30)
def S9():
    """all of it at once, straight under the table"""
    room(); table(4.3, 2.1, 1.96, .35); fx = Fox((0, 0, 0)); hat(fx); CS = empty("cs"); Prop("hard-shell-rolling-suitcase", 1.12).add(parent=CS); G = Grapes(.10); G.add(MO, 1., fx.neck); K = Toy("cute-kitten", .95, .42, .06); FT = [(Prop(n, FH[FRU.index(n)]).add(), x, y, t0) for n, x, y, t0 in (("whole-watermelon", -.95, -.72, 19.42), ("tangerine", .55, -.92, 19.55), ("red-apple", -.45, -1.0, 19.66), ("brown-coconut", .98, -.62, 19.78), ("orange-persimmon", .1, -1.12, 19.88))]; g = [(G.add(), x, y, 19.36 + .05 * i) for i, (x, y) in enumerate(((-1.3, -1.0), (-.8, -1.2), (.8, -1.25), (1.35, -1.), (.3, -1.35), (-.2, -1.4), (1.1, -1.3), (-1.1, -1.4)))]; CF = Confetti(18.6, 130, (-2.2, 2.2, -2.2, 1.2), 3.0, 8); rim(1., (0, .3, 1.)); light("AREA", (-1.6, -4.8, 3.6), 460, (1., .84, .62), 2., (0, .2, 1.1)); light("AREA", (0, -2.8, .9), 70, (1., .8, .6), 1., (0, 0, .8)); light("AREA", (2.6, 1.8, 3.6), 220, (1., .50, .30), 1.4, (0, 3.2, 2.6)); FW = [Burst((-.6, 8, 4.5), (.3, .7, 1.), 19.2, 1.6, seed=4), Burst((.8, 8, 4.7), (1., .3, .4), 19.7, 1.6, seed=5)]
    for f, t, u, s_ in frames("S9"):
        k = seg(t, 19.13, 19.58); h = abs(sin(t * 11)) * (k < 1); fx.pose(f, loc=(-2.6 * (1 - k), .15 - .9 * sin(k * pi) * .4, 0), yaw=62 * (1 - k), hips=(0, 0, .20 * h), head=(0, 4 * sin(t * 6), 0), eye="shock" if t < 19.62 else "open", tail=(54, 20 * sin(t * 9), 10), sq=.94 + .12 * h if k < 1 else 1 - .12 * math.exp(-(t - 19.58) / .08)); k2 = seg(t, 19.25, 19.70); CS.location = (-3.6 + 4.62 * k2, .72, .15 * abs(sin(t * 12)) * (k2 < 1)); CS.rotation_euler = (0, D2R(18 * (1 - k2)), D2R(-20)); key(CS, f, "location", "rotation_euler"); k3 = seg(t, 19.35, 19.72); K.pose(f, loc=(2.9 - 1.80 * k3, -.25, .28 * abs(sin(k3 * pi * 2))), yaw=-60 * (1 - k3) - 10, head=(0, 5 * sin(t * 6), 0))
        for o, x, y, t0 in FT + g: q = (t - t0) / .16; w = min(1, max(0, q)); vis(o, f, q > 0); lq = max(0, t - t0 - .16); o.location = (x, y, 2.8 * (1 - w * w) + .09 * abs(sin(lq * 16)) * math.exp(-lq / .10) + (.1 if (o, x, y, t0) in g else 0)); key(o, f, "location")
        CF.pose(f, t); [b.pose(f, t) for b in FW]
    cam_track("S9", lambda t, u: ((0, -5.1 + .9 * ease(u), 1.45 - .2 * u), (0, .2, 1.36 - .18 * u)), 29)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        W, H, SP = map(int, sys.argv[2:5]); os.makedirs("/home/claude/shoe/st", exist_ok=True)
        for q in sys.argv[5:]:
            n, _, fr = q.partition(":"); s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); Goat.me = None; t0 = time.time(); globals()[n](); tb = time.time() - t0; a, b = SHOT[n]
            for u in ([float(x) for x in fr.split(",")] if fr else [.5]):
                f = int(round(a + u * (b - a))); s.frame_set(f); t0 = time.time(); s.render.filepath = f"/home/claude/shoe/st/{n}_{int(u*100):03d}.jpg"; bpy.ops.render.render(write_still=True); print("STILL", n, f, "build", round(tb, 1), "render", round(time.time() - t0, 1), flush=True)
    else:
        out = sys.argv[2]; W, H, SP = map(int, sys.argv[3:6]); os.makedirs(out, exist_ok=True)
        for n in sys.argv[6:]:
            s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); Goat.me = None; globals()[n](); a, b = SHOT[n]; half = os.environ.get("HALF") == "1"
            for f in range(a, b + 1, int(os.environ.get("STEP", 1))):
                p = f"{out}/{'h' if half else 'f'}_{f:04d}.jpg"
                if os.path.exists(p): continue
                s.frame_set(f, subframe=.5 if half else 0.); s.render.filepath = p + ".tmp.jpg"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.jpg", p)
