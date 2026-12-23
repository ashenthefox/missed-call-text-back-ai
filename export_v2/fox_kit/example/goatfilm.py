"""Sweden's Christmas goat. usage: goatfilm.py plan | stills W H SPP shot[:frac,frac..].. | anim OUT W H SPP shot.."""
import sys, json, time, os; sys.path.insert(0, "/home/claude/fox_kit")
FPS = 30; END_T = 22.20
CUTS = [("S1", 0.), ("S1b", 1.07), ("S2", 2.60), ("S3", 4.40), ("S4", 6.07), ("S4b", 7.42), ("S5", 9.80), ("S5b", 11.60), ("S6", 12.63), ("S7", 14.17), ("S8", 16.57), ("S8b", 18.62), ("S9", 19.97)]
F0 = lambda t: int(round(t * FPS)) + 1; N = F0(END_T) - 1; SHOT = {}
for i, (n, t) in enumerate(CUTS): SHOT[n] = (F0(t), F0(CUTS[i + 1][1]) - 1 if i + 1 < len(CUTS) else N)
if sys.argv[1] == "plan": print(N, {k: (v, round((v[1] - v[0] + 1) / 30, 2)) for k, v in SHOT.items()}); json.dump(dict(order=[c[0] for c in CUTS], shots=SHOT, N=N), open("/home/claude/fox_kit/plan_goat.json", "w")); sys.exit()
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
# =============================================================== shots
def ecu(name, rev=False):
    """frame 0 = last frame: Ashen, marshmallow ready, the giant goat behind him"""
    sf = set_(.95, 110, 7.5); g = Goat(4.05, (-.62, 4.3, 0), 58, 5600); fx = Fox(); toast(fx, 0.); rim(1.2); light("AREA", (.35, -2.7, 1.5), 58, (1., .86, .62), .5, (0, 0, 1.05)); light("AREA", (-2.6, 1.0, 4.6), 620, (1., .76, .46), 1.6, (.1, 4.2, 2.8)); light("AREA", (2.9, 1.6, 3.4), 170, (.95, .34, .60), 1.4, (.1, 4.2, 2.6))
    for f, t, u, s_ in frames(name):
        w = ease((1 - u) if rev else u); tt = (END_T - t) if rev else t; smug = (1 - seg(t, 21.0, 21.12)) if rev else 0.; bl = rev and 20.93 < t < 21.06
        fx.pose(f, head=(2 * smug, 3 * sin(tt * 4.4) * w - 6 * smug, 1.2 * sin(tt * 3.1) * w), eye="blink" if bl else "smug" if smug > .5 else "open" if rev else ("right" if .50 < t < .92 else "open"), ears=.06, tail=(48, 22 * sin(tt * 6), 14), sq=1 + .012 * sin(tt * 10)); sf.pose(f, tt)
    cam_track(name, lambda t, u: ((.04, -2.42 + .24 * ease(1 - u if rev else u), 1.02), (.06, 0, 1.06)), 34, lambda t: (0, -.35, 1.1), 3.4)
def S1(): ecu("S1")
def S9(): ecu("S9", True)
def S1b():
    """low, pulling back: he is tiny, the goat is a tower"""
    sf = set_(1.0, 150, 8.5); g = Goat(6.2, (0, 2.6, 0), 24, 6500); fx = Fox((-.95, .15, 0), D2R(8)); toast(fx); rim(1.3); light("AREA", (-3.4, -4.4, 5.4), 1500, (1., .80, .52), 2.0, (0, 2.4, 3.2)); light("AREA", (3.6, -2.0, 3.0), 420, (.95, .34, .60), 1.6, (0, 2.4, 3.))
    for f, t, u, s_ in frames("S1b"): fx.pose(f, head=(-16 * seg(s_, .1, .5), 0, 18 * seg(s_, .1, .5)), eye="open", tail=(50, 20 * sin(t * 7), 12), sq=1 + .02 * sin(t * 9)); g.pose(f, sq=1 + .004 * sin(t * 6)); sf.pose(f, t)
    cam_track("S1b", lambda t, u: ((-.65 + .75 * ease(u), -3.2 - 4.4 * ease(min(1, u * 1.35)), .95 + .15 * u), (-.45 + .5 * ease(u), 1.2, 1.35 + 1.75 * ease(min(1, u * 1.35)))), 30)
def S2():
    """FWOOSH. It burns to the ground, the marshmallow is ready"""
    t0 = 3.10; sf = set_(.75, 90, 7.0); g = Goat(3.2, (.38, 1.7, 0), 26, 4200); fx = Fox((-.62, -.35, 0), D2R(20)); mm = toast(fx, .85); rim(1.1); light("AREA", (-2.6, -4.2, 3.6), 520, (1., .82, .58), 1.6, (.3, 1.2, 1.4)); fr = Fire(pick(g, 46, 2, .12, -.6), g.body, .95, 3); k_ = lambda t: seg(t, t0, t0 + .28) * (1 - .72 * seg(t, 3.95, 4.38)); firelight((.55, .9, 1.9), 900, "S2", k_); firelight((.2, 2.9, 2.6), 500, "S2", k_)
    for f, t, u, s_ in frames("S2"):
        c = seg(t, 3.62, 4.10); g.char(f, 1.25 * seg(t, t0 + .10, 3.80)); g.pose(f, rot=(0, 5 * c * sin(t * 30) * (1 - c), 0), sc=1 - .60 * c, sq=1 - .55 * c); fr.pose(f, t, k_(t)); hot = seg(t, t0, t0 + .12); fx.pose(f, hips=(0, 0, .16 * math.exp(-((t - t0 - .10) / .07) ** 2)), yaw=20 + 24 * hot * (1 - seg(t, 3.75, 3.95)) - 14 * seg(t, 3.75, 3.95), head=(-4, 5 * sin(t * 6) * hot, 0), eye="open" if t < t0 + .04 else "shock" if t < 3.78 else "smug", ears=.05 + .2 * hot, tail=(48, 14 * sin(t * 8), 12), sq=1 + .02 * sin(t * 13)); sf.pose(f, t)
    cam_track("S2", lambda t, u: ((-.02, -4.35 + .45 * seg(t, t0, t0 + .3), 1.35), (.08, .6, 1.34)), 30)
def S3():
    """a new goat pops up. Then a car"""
    th = 4.93; sf = set_(.95, 90, 6.5); g = Goat(2.7, (.12, .9, 0), 90, 3400); C = Prop("vintage-classic-car", 3.1, "max"); car = empty("car"); C.add((0, 0, 0), (0, 0, D2R(90)), 1., car); rim(1.2); light("AREA", (-2.4, -5.2, 4.0), 900, (1., .84, .60), 2., (0, .8, 1.1)); light("AREA", (3.2, -3.4, 2.2), 260, (.95, .36, .60), 1.4, (.4, .8, 1.)); rnd = random.Random(4); ST = []; m = g.mat; sk = cyl((0, 0, -9), .012, .30, mat("st", (.90, .56, .14), .8), v=5)
    for i in range(110): o = bpy.data.objects.new("s", sk.data); link(o); ST.append((o, rnd.uniform(-1.2, 3.6), rnd.uniform(-2.6, 1.4), rnd.uniform(1.6, 5.2), rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-.5, .5), rnd.uniform(.2, 1.9)))
    for f, t, u, s_ in frames("S3"):
        q = max(0, t - th); d = -5.2 + 5.2 * min(1, max(0, (t - 4.52) / (th - 4.52))) if t < th else 1.5 * (1 - math.exp(-q / .22)); car.location = (-2.28 + d, .9, .05 * abs(sin(t * 30)) * (t < th)); car.rotation_euler = (0, D2R(9 * math.exp(-q / .12) * (q > 0)), D2R(-10 * (1 - math.exp(-q / .3)))); key(car, f, "location", "rotation_euler")
        x = .12 + 3.4 * q; z = max(0., 4.6 * q - 3.6 * q * q); g.pose(f, loc=(x, .9 + .3 * q, z), rot=(230 * q, 0, 40 * q) if q else (0, 0, 0), sc=popk(t - 4.36, .11), sq=1.); sf.pose(f, t)
        for o, vx, vy, vz, a, b, y0, z0 in ST: vis(o, f, .02 < q < 1.2); o.location = (-.22 + vx * q, .9 + y0 + vy * q, max(.02, z0 + vz * q - 5 * q * q)); o.rotation_euler = (a * q, b * q, a); key(o, f, "location", "rotation_euler")
    cam_track("S3", lambda t, u: ((.15 + .12 * u, -4.75 + .45 * seg(t, th, th + .1), 1.45), (.12 + .55 * seg(t, th, th + .8), .9, 1.10 + .55 * seg(t, th, th + .45)), 1.6 * math.exp(-max(0, t - th) / .12) * sin(t * 60) * (t > th)), 32)
def arrow():
    p = Prop("archery-arrow", 1., "max"); n = len(p.me.vertices); v = np.empty(n * 3); p.me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); c = v.mean(0); U, D, W = np.linalg.svd((v - c)[::7], full_matrices=False); q = (v - c) @ W.T; r = np.hypot(q[:, 1], q[:, 2]); lo = r[q[:, 0] < np.percentile(q[:, 0], 12)].max(); hi = r[q[:, 0] > np.percentile(q[:, 0], 88)].max()
    if hi > lo: q[:, 0] *= -1; q[:, 1] *= -1
    if np.linalg.det(W) < 0: q[:, 2] *= -1
    q[:, 0] -= q[:, 0].max(); p.me.vertices.foreach_set("co", q.ravel()); return p                         # tip at the origin, pointing +x
def S4():
    """a burning arrow, straight into the straw"""
    th = 6.70; sf = set_(.72, 90, 6.5); g = Goat(2.7, (.24, 1.0, 0), 90, 3800); A = empty("arr"); arrow().add(parent=A, sc=1.75); af = Fire([(-.02, 0, 0), (-.12, .02, 0), (.05, 0, 0), (-.26, 0, 0), (-.42, .01, 0)], A, .62, 1); hit = V((-.73, .78, 1.42)); fr = Fire(pick(g, 40, 6, .25, -.5), g.body, .85, 5); rim(1.2); light("AREA", (-2.4, -5.2, 4.0), 560, (1., .84, .60), 2., (0, .8, 1.1)); k_ = lambda t: seg(t, th + .10, th + .62); firelight((.4, .2, 1.8), 700, "S4", k_); al = light("POINT", (0, 0, .1), 130, (1., .40, .08), .15); al.parent = A
    for f, t, u, s_ in frames("S4"):
        q = min(1, max(0, (t - 6.02) / (th - 6.02))); p = V((-2.6, -1.9, 2.7)).lerp(hit, q); p.z += 1.1 * 4 * q * (1 - q) * .55; d = (hit - V((-2.6, -1.9, 2.7))); d.z += 1.1 * 4 * (1 - 2 * q) * .55; A.location = p; A.rotation_mode = "QUATERNION"; A.rotation_quaternion = d.to_track_quat("X", "Z") @ Quaternion((0, 1, 0), D2R(9 * sin(t * 70) * math.exp(-max(0, t - th) / .10) * (t > th))); key(A, f, "location", "rotation_quaternion"); af.pose(f, t, 1.); j = math.exp(-((t - th - .05) / .05) ** 2); g.pose(f, loc=(.24 + .10 * seg(t, th, th + .04), 1.0, .22 * j), rot=(4 * j, 0, 0)); g.char(f, .8 * seg(t, th + .25, th + .9)); fr.pose(f, t, k_(t)); sf.pose(f, t)
    cam_track("S4", lambda t, u: ((-.02, -4.55 + .45 * ease(u), 1.45), (.04 + .10 * u, .9, 1.25)), 32)
def S4b():
    """the shooters: a fake Santa and a gingerbread man"""
    sf = set_(.72, 80, 5.2); SA = Toy("cartoon-santa-claus", 1.75, .665, .035); SA.root.location = (-.36, 0, 0); bw = Prop("wooden-longbow", 1.35).add((-.52, -.36, .04), (D2R(4), 0, D2R(20)), 1., SA.hips); GB = Toy("cartoon-gingerbread-man", 1.45, .60, .04, (.60, -.1, 0)); rim(1.4); light("AREA", (-1.6, -3.4, 2.4), 210, (1., .84, .62), 1., (0, 0, 1.)); firelight((.3, -3.0, 1.1), 260, "S4b", lambda t: 1., .6)
    for f, t, u, s_ in frames("S4b"):
        lk = seg(t, 8.72, 8.86) * (1 - seg(t, 9.32, 9.45)); p = popk(t - 8.38, .16); SA.pose(f, hips=(0, 0, .05 * abs(sin(t * 7)) * (1 - lk)), lean=(0, 3 * sin(t * 7), 0), head=(4, 5 * sin(t * 3.4), 24 * lk), sq=1 + .02 * sin(t * 14)); h = abs(sin((t - 8.4) * 8)) * (t > 8.6) * (1 - lk); GB.pose(f, loc=(.60, -.1, -1.7 * (1 - min(1, p))), hips=(0, 0, .10 * h + .25 * max(0, p - 1)), lean=(0, 6 * sin(t * 8) * (1 - lk), 0), head=(0, 0, -22 * lk), sq=.95 + .10 * h); sf.pose(f, t)
    cam_track("S4b", lambda t, u: ((.02, -3.95 + .45 * seg(t, 8.35, 8.6), 1.18), (.06, 0, .98)), 31)
def heli():
    """the ready-made helicopter with its rotor cut loose so it can spin"""
    p = Prop("sightseeing-tour-helicopter", 3.4, "max"); me = p.me; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); r = np.hypot(v[:, 0], v[:, 1]); far = (np.abs(v[:, 0]) > .55 * np.abs(v[:, 0]).max()) & (v[:, 2] > .5 * v[:, 2].max()); zb = np.median(v[far, 2]); sel = np.abs(v[:, 2] - zb) < .055; hub = v[far].mean(0); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); F = [q for q in bm.faces if all(sel[w.index] for w in q.verts)]; b2 = bmesh.new(); b2.from_mesh(me); b2.verts.ensure_lookup_table(); b2.faces.ensure_lookup_table(); keep = {q.index for q in F}; bmesh.ops.delete(b2, geom=[q for q in b2.faces if q.index not in keep], context="FACES"); bmesh.ops.delete(bm, geom=F, context="FACES"); rm = bpy.data.meshes.new("rotor"); b2.to_mesh(rm); bm.to_mesh(me); [rm.materials.append(q) for q in me.materials]; rm.transform(Matrix.Translation((-hub[0], -hub[1], -zb))); H = empty("heli"); p.add(parent=H); R = bpy.data.objects.new("rotor", rm); link(R, H); R.location = (hub[0], hub[1], zb); return H, R, float(v[:, 2].max())
def S5():
    """the hook comes down"""
    sf = set_(.9, 90, 6.5); g = Goat(2.7, (.1, 1.0, 0), 38, 3800); rope = cyl((0, 0, 3), .022, 6.0, mat("rope", (.10, .09, .10), .6)); hk = tube([(0, 0, .16), (0, 0, .02), (.07, 0, -.06), (.0, 0, -.13), (-.08, 0, -.05)], .024, mat("hook", (.75, .60, .10), .3, .8)); HK = empty("hk"); rope.parent = HK; hk.parent = HK; rim(1.3); light("AREA", (-2.4, -5.2, 4.0), 760, (1., .84, .60), 2., (0, .8, 1.1)); light("SPOT", (0, .7, 9), 2600, (.72, .86, 1.), .2, (0, .9, 0), None, 34); th = 10.78
    for f, t, u, s_ in frames("S5"):
        d = seg(t, 9.60, 10.42); up = seg(t, 10.78, 11.60); HK.location = (.1 + .16 * sin(t * 5) * (1 - d), .92, 5.4 - 3.02 * d + 2.1 * up); key(HK, f, "location"); g.pose(f, loc=(.1, 1.0, 2.1 * up), rot=(-7 * up, 5 * sin(t * 9) * up, 10 * sin(t * 3) * up), sq=1 + .06 * seg(t, 10.66, 10.78) * (1 - up)); sf.pose(f, t)
    cam_track("S5", lambda t, u: ((-.05, -4.75, 1.30), (.10, .9, 1.42 + .85 * seg(t, 10.78, 11.60))), 32)
def S5b():
    """there he goes, over the roofs"""
    sf = set_(1.0, 110, 6.); moon((.6, 24, 13.2), 5.0, 1.7); H, R, top = heli(); g = Goat(1.75, (0, 0, 0), 60, 2400, bow=False); g.root.parent = H; g.root.location = (0, 0, -3.35); cyl((0, 0, -1.17), .020, 2.34, mat("rope", (.03, .03, .04), .6), H); rim(1.6, (0, 4, 5)); light("AREA", (-3.4, -5.2, 5.2), 1500, (1., .84, .60), 2.4, (0, 3.6, 5.)); light("AREA", (3.4, -2., 3.4), 400, (.95, .36, .60), 1.6, (0, 3.6, 4.6)); fx = Fox((-.62, .1, 0), D2R(12)); toast(fx)
    for f, t, u, s_ in frames("S5b"):
        H.location = (-1.4 + 2.4 * u, 3.8, 5.95 + .12 * sin(t * 5)); H.rotation_euler = (D2R(4 * sin(t * 4)), D2R(9), D2R(62)); R.rotation_euler = (0, 0, t * 47); key(H, f, "location", "rotation_euler"); key(R, f, "rotation_euler"); g.body.rotation_euler = (D2R(12 * sin(t * 5)), D2R(9 * sin(t * 4 + 1)), D2R(14 * sin(t * 3))); key(g.body, f, "rotation_euler"); fx.pose(f, head=(-24, 0, -14 + 26 * u), eye="shock", tail=(50, 12 * sin(t * 7), 12)); sf.pose(f, t)
    cam_track("S5b", lambda t, u: ((0, -4.4, 1.25), (0, 1.2, 2.78)), 25)
def S6():
    """lunch"""
    te = 13.16; sf = set_(.95, 90, 6.5); g = Goat(2.5, (.12, 1.0, 0), 52, 4200); rim(1.3); light("AREA", (-2.4, -5.2, 4.0), 900, (1., .86, .64), 2., (0, .8, 1.1)); light("AREA", (3.2, -3.4, 2.2), 260, (.95, .36, .60), 1.4, (.2, .8, 1.)); C = Prop("black-crow", .40); rnd = random.Random(8); top = [i for i in range(len(g.pts)) if g.nor[i][2] > .60 and g.pts[i][2] > .45 * g.H]; P = []
    for i in rnd.sample(top, len(top)):
        p = V(g.pts[i])
        if all((p - q).length > .235 for q in P): P.append(p)
        if len(P) >= 17: break
    B = [(C.add(tuple(p), parent=g.body), p, rnd.uniform(0, 6.28), rnd.uniform(9, 15), rnd.uniform(0, .5)) for p in P]; G_ = [(C.add((x, y, 0), (0, 0, D2R(r)), 1.1), x, y, r, ph) for x, y, r, ph in ((-.95, -.35, 60, .3), (1.05, -.1, -70, 1.4), (-.55, -1.15, 24, 2.2), (.75, -1.0, -38, .9))]; sk = cyl((0, 0, -9), .009, .22, mat("st", (.90, .56, .14), .8), v=5); ST = []
    for i in range(120): o = bpy.data.objects.new("s", sk.data); link(o); p = V(g.pts[rnd.randrange(len(g.pts))]); ST.append((o, p, 12.70 + rnd.random() * 1.3, rnd.uniform(-1.3, 1.3), rnd.uniform(-1.6, .2), rnd.uniform(.6, 2.4), rnd.uniform(-8, 8)))
    ry = D2R(52)
    for f, t, u, s_ in frames("S6"):
        for o, p, a, w, d0 in B: q = seg(t, 12.60 + d0 * .4, 12.76 + d0 * .4); o.location = p + V((0, 0, 1.6 * (1 - q) - .02)); o.rotation_euler = (D2R(48 * max(0, sin(t * w + a)) * q), 0, a); key(o, f, "location", "rotation_euler")
        for o, x, y, r, ph in G_: o.rotation_euler = (D2R(42 * max(0, sin(t * 11 + ph))) * (0 if (x < -.5 and y < -1 and 13.2 < t < 13.9) else 1), 0, D2R(r)); key(o, f, "rotation_euler")
        for o, p, t0, vx, vy, vz, a in ST: q = t - t0; vis(o, f, 0 < q < 1.2); q = max(0, q); w = V((p.x * cos(ry) - p.y * sin(ry) + .12, p.x * sin(ry) + p.y * cos(ry) + 1., p.z)); o.location = (w.x + vx * q, w.y + vy * q, max(.02, w.z + vz * q - 4.2 * q * q)); o.rotation_euler = (a * q, a * q * .7, a); key(o, f, "location", "rotation_euler")
        g.pose(f, rot=(1.5 * sin(t * 25), 1.2 * sin(t * 31), 0), sq=1 - .07 * seg(t, 13.1, 13.9)); sf.pose(f, t)
    cam_track("S6", lambda t, u: ((-.20 + .3 * u, -3.75 + .4 * ease(u), 1.40), (.07, .7, 1.12)), 31)
T30 = [14.30 + 1.72 * (i / 29) ** .80 for i in range(30)]
def S7():
    """thirty of them light up, one after another"""
    night_world(k=.62); snowground(); g = Goat(1.55, (0, 0, 0), 0, 1500, bow=False); g.root.location = (0, 0, -50); sf = Snowfall(110, (-4, 4, -3, 14)); T = Prop("snow-covered-spruce-tree", 4.2); [T.add((x, y, 0), (0, 0, x), 1.) for x, y in ((-5.4, 15), (-2.6, 17), (.4, 16), (3.1, 17.4), (5.8, 15.4), (-7.2, 10), (7.2, 9.6))]; rim(1.5, (0, 5, .8)); light("AREA", (-3., -5., 6.5), 900, (.50, .62, 1.), 3., (0, 5, .6)); GR = []; fm = flame_me(); fm.materials.append(firemat()); pts = pick(g, 6, 3, .55, .1); P5 = [(-1.0, 1), (0., 1), (1.0, 1)]
    for i in range(30):
        r, c = divmod(i, 5); x = (c - 2) * 1.02 + (.26 if r % 2 else -.26); y = r * 1.75; e = empty("g%d" % i, (x, y, 0)); e.rotation_euler = (0, 0, D2R((x * -9) + (i * 37 % 17) - 8)); [link(bpy.data.objects.new("gi", q.data), e) for q in (g.obj, g.stk)]; fr = Fire(pts, e, .66, i); fr.o = fr.o; lp = light("POINT", (x, y - .5, 1.5), 0, (1., .36, .07), .3); GR.append((e, fr, lp, T30[i]))
    for f, t, u, s_ in frames("S7"):
        for e, fr, lp, t0 in GR: k = seg(t, t0, t0 + .12); fr.pose(f, t, k); lp.data.energy = 60 * k * (1 + .2 * sin(t * 29 + t0 * 50)); lp.data.keyframe_insert("energy", frame=f); e.location.z = .16 * math.exp(-((t - t0 - .05) / .045) ** 2); key(e, f, "location")
        sf.pose(f, t)
    cam_track("S7", lambda t, u: ((.0, -3.2 - 2.4 * ease(min(1, u * 1.25)), 1.35 + 3.6 * ease(min(1, u * 1.25))), (0, .4 + 3.3 * ease(min(1, u * 1.25)), .95)), 27)
def S8():
    """guards, two fences"""
    sf = set_(.95, 90, 7.0); g = Goat(2.8, (0, 1.6, 0), 22, 3800); K = Prop("cartoon-security-guard", 1.72); GU = [K.add((x, y, 0), (0, 0, D2R(r))) for x, y, r in ((-.92, .35, -8), (.94, .40, 10))]; F = Prop("white-picket-fence-section", 1.12, "max"); F1 = [(F.add((x, -.15, 0), (0, 0, 0)), i) for i, x in enumerate((-1.65, 0, 1.65))]; FR_ = Prop("white-picket-fence-section", 1.12, "max"); FR_.me.materials.clear(); FR_.me.materials.append(mat("redf", (.62, .012, .015), .5)); F2 = [(FR_.add((x, -.95, 0), (0, 0, 0)), i) for i, x in enumerate((-1.65, -.55, .55, 1.65))]; FS = {id(o): 1.5 for o, _ in F1}; rim(1.3); light("AREA", (-2.4, -5.2, 4.0), 900, (1., .84, .60), 2., (0, .8, 1.1)); light("AREA", (3.2, -3.4, 2.2), 240, (.95, .36, .60), 1.4, (.2, .8, 1.))
    for f, t, u, s_ in frames("S8"):
        for i, o in enumerate(GU): p = popk(t - 17.18 - .14 * i, .12); o.scale = (max(1e-3, p),) * 3; vis(o, f, p > .01); o.rotation_euler.y = D2R(3 * sin(t * 8 + i)); key(o, f, "scale", "rotation_euler")
        for L, t0 in ((F1, 17.96), (F2, 18.22)):
            for o, i in L: p = popk(t - t0 - .025 * i, .09); o.location.z = .9 * (1 - min(1, p)) if p > 0 else 0; o.scale = (max(1e-3, p) * FS.get(id(o), .98),) * 3; vis(o, f, p > .01); key(o, f, "location", "scale")
        g.pose(f, sc=popk(t - 16.60, .12)); sf.pose(f, t)
    cam_track("S8", lambda t, u: ((.0, -4.15 - .55 * ease(u), 1.50), (0, .8, 1.20)), 31)
def S8b():
    """a camera swings round and stares at us"""
    sf = set_(.85, 90, 7.5); g = Goat(2.8, (.55, 3.2, 0), 10, 3000); K = Prop("security-surveillance-camera", .95, "max"); C = empty("cam", (-.18, -.2, 1.28)); o = K.add((0, 0, -.36), (0, 0, 0), 1., C); cyl((-.18, .10, .5), .035, 1.3, mat("pole", (.10, .11, .14), .4, .7)); led = sph((.0, -.52, .0), .022, emat("led", (1., .02, .02), 30.), C, u=10, v=8); rim(1.4); light("AREA", (-1.4, -3.2, 2.6), 190, (1., .86, .64), 1., (0, 0, 1.2)); light("AREA", (-2.6, 0, 4.0), 420, (1., .80, .52), 1.6, (.5, 3.2, 1.6))
    for f, t, u, s_ in frames("S8b"): a = seg(t, 18.68, 19.02); C.rotation_euler = (D2R(-4 + 3 * sin(t * 3)), 0, D2R(-72 * (1 - a) + 5 * sin(t * 2.4) * a)); C.scale = (1 + .05 * math.exp(-((t - 19.05) / .06) ** 2),) * 3; key(C, f, "rotation_euler", "scale"); vis(led, f, int(t * 5) % 2 == 0); g.pose(f, sq=1.); sf.pose(f, t)
    cam_track("S8b", lambda t, u: ((.0, -2.35 + .25 * ease(u), 1.24), (.06, 0, 1.12)), 36, lambda t: (-.15, -.4, 1.25), 3.2)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        W, H, SP = map(int, sys.argv[2:5]); os.makedirs("/home/claude/fox_kit/st", exist_ok=True)
        for q in sys.argv[5:]:
            n, _, fr = q.partition(":"); s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); Goat.me = None; t0 = time.time(); globals()[n](); tb = time.time() - t0; a, b = SHOT[n]
            for u in ([float(x) for x in fr.split(",")] if fr else [.5]):
                f = int(round(a + u * (b - a))); s.frame_set(f); t0 = time.time(); s.render.filepath = f"/home/claude/fox_kit/st/{n}_{int(u*100):03d}.jpg"; bpy.ops.render.render(write_still=True); print("STILL", n, f, "build", round(tb, 1), "render", round(time.time() - t0, 1), flush=True)
    else:
        out = sys.argv[2]; W, H, SP = map(int, sys.argv[3:6]); os.makedirs(out, exist_ok=True)
        for n in sys.argv[6:]:
            s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); Goat.me = None; globals()[n](); a, b = SHOT[n]; half = os.environ.get("HALF") == "1"
            for f in range(a, b + 1, int(os.environ.get("STEP", 1))):
                p = f"{out}/{'h' if half else 'f'}_{f:04d}.jpg"
                if os.path.exists(p): continue
                s.frame_set(f, subframe=.5 if half else 0.); s.render.filepath = p + ".tmp.jpg"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.jpg", p)
