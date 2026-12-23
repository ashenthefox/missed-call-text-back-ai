"""The Fox That Stole 100 Shoes. usage: shoefox.py plan | stills W H SPP shot[:frac,frac..].. | anim OUT W H SPP shot.."""
import sys, json, time, os; sys.path.insert(0, "/home/claude/fox_kit")
FPS = 30; VO = "/home/claude/export_v2/shorts_export/SLUG_vo"; WD = json.load(open(VO + "/words.json")); END_T = 21.40
CUTS = [("S1", 0.), ("S1b", 1.18), ("S2a", 2.50), ("S2b", 3.17), ("S2c", 3.80), ("S2d", 4.45), ("S3", 5.27), ("S3b", 6.93), ("S4a", 8.10), ("S4b", 9.30), ("S4c", 10.37), ("S5", 11.40), ("S5b", 12.43), ("S6", 14.40), ("S6b", 15.70), ("S7", 16.83), ("S7b", 17.90), ("S8", 19.40)]
F0 = lambda t: int(round(t * FPS)) + 1; N = F0(END_T) - 1; SHOT = {}
for i, (n, t) in enumerate(CUTS): SHOT[n] = (F0(t), F0(CUTS[i + 1][1]) - 1 if i + 1 < len(CUTS) else N)
if sys.argv[1] == "plan": print(N, {k: (v, round((v[1] - v[0] + 1) / 30, 2)) for k, v in SHOT.items()}); json.dump(dict(order=[c[0] for c in CUTS], shots=SHOT, N=N), open("/home/claude/fox_kit/plan.json", "w")); sys.exit()
from world import *
from foxv4 import Fox, TOPZ, NECK
from manv4 import OldMan
V = Vector; sin, cos, pi = math.sin, math.cos, math.pi
def cam_track(name, fn, lens=35, dof=None, fstop=2.4):
    a, b = SHOT[name]; cam = camera((0, -3, 1), (0, 0, 1), lens, dof and 3., fstop); cam.rotation_mode = "QUATERNION"
    for f in range(a - 1, b + 2):
        t = (f - 1) / FPS; r = fn(t, (f - a) / max(1, b - a)); p, q = V(r[0]), V(r[1]); cam.location = p; Q = (q - p).to_track_quat("-Z", "Y"); cam.rotation_quaternion = Q @ Quaternion((0, 0, 1), D2R(r[2]) if len(r) > 2 else 0); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
        if dof and f == a: cam.data.dof.focus_distance = (V(dof(t)) - p).length
    S().camera = cam; return cam
def frames(name): a, b = SHOT[name]; return [(f, (f - 1) / FPS, (f - a) / max(1, b - a), (f - a) / FPS) for f in range(a - 1, b + 2)]
def vis(o, f, on, sc=None): o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
def key(o, f, *p): [o.keyframe_insert(x, frame=f) for x in p]
def rim(k=1.): light("AREA", (2.4, 2.6, 3.0), 260 * k, (.36, .50, 1.), 1.8, (0, 0, .9)); light("AREA", (-2.6, 2.2, 2.4), 150 * k, (.80, .30, 1.), 1.6, (0, 0, .9))
def street():
    ground(); hedge(-6, 6, 4.2, 1.0); house(-2.7, 9.5, (.10, .28, .62), (.42, .06, .16), 1.0, 1); house(2.3, 10.5, (.62, .22, .08), (.10, .09, .32), 1.05, 2); tree(-4.6, 6.2, 3.6, 1.2, seed=1); tree(4.8, 7, 4.2, 1.3, seed=2)
FRONT = -.655
MOUTH = dict(loc=(0, FRONT - .055, .012), rot=(0, D2R(4), D2R(90)))
def runfeet(ph, S_=.26, H_=.20): 
    o = {}
    for sx in (-1, 1): p = ph + (0 if sx > 0 else pi); o[sx] = (sx * .10, -S_ * cos(p), .06 + H_ * max(0, sin(p)), -30 * sin(p))
    return o
# =============================================================== shots
def ecu(name, rev=False):
    """frame 0 and the last frame are the same pose: caught in the torch light, giant red shoe in the mouth"""
    night_world(k=.95); ground(); sh = Shoes(); place(sh, mound(2.15, 2.5, 380, sh, 9, (0, 3.6))); fill(2.15, 2.5, (0, 3.6)); moon((1.5, 13, 5.0), 1.9, 1.7); light("AREA", (-1.6, .6, 3.8), 520, (1., .74, .44), 1.4, (0, 3.2, .8)); light("AREA", (2.4, .8, 1.8), 170, (.95, .30, .62), 1.2, (.6, 3.2, .8)); tree(-3.9, 6.6, 4.2, 1.4, (.03, .13, .24), 3); fx = Fox(); sn = sh.add("sneaker", RED, MOUTH["loc"], MOUTH["rot"], 1.22, fx.neck)
    light("AREA", (.35, -2.7, 1.5), 58, (1., .86, .62), .5, (0, 0, 1.05)); light("AREA", (-1.8, -1.4, 1.5), 18, (1., .42, .22), 1., (0, 0, 1.)); rim(1.15)
    for f, t, u, s_ in frames(name):
        w = (1 - u) if rev else u; w = ease(w); tt = (END_T - t) if rev else t                       # w=0 is the shared pose
        blink = 0. if not rev else .95 * math.exp(-((t - 20.35) / .055) ** 2)
        smug = seg(t, 19.40, 19.41) * (1 - seg(t, 20.30, 20.50)) if rev else 0.
        shiver = 1.0 * sin(tt * 44) * (1 - smug)
        fx.pose(f, head=(0 + 2 * smug, 3 * sin(tt * 5) * w - 5 * smug, shiver), eye=("blink" if blink > .3 else "smug" if smug > .5 else "open" if rev else ("right" if .42 < t < .74 else "left" if .74 <= t < 1.02 else "open")), ears=.06 + .10 * abs(sin(tt * 22)) * (1 - smug), tail=(48, 22 * sin(tt * 7), 14), sq=1 + .012 * sin(tt * 14), scarf=3 * sin(tt * 5))
        sn.rotation_euler = (D2R(7 * sin(tt * 8)), D2R(4), D2R(90)); key(sn, f, "rotation_euler")
    cam_track(name, lambda t, u: ((0, -2.34 + .22 * ease(1 - u if rev else u), 1.08), (0, 0, .985)), 34, lambda t: (0, -.3, 1.1), 2.6)
def S1(): ecu("S1")
def S8(): ecu("S8", True)
def pileset(H, R, n, seed=4, moonk=1.5, loc=(0, 0), treesx=1):
    night_world(k=.9); ground(); grass((-3.6, 3.6, -3.4, 1.6), h=.095, skip=lambda x, y: (x - loc[0]) ** 2 + (y - loc[1]) ** 2 < (R * .86) ** 2 or (abs(x) < 1.35 and y < -1.7)); sh = Shoes(); L = mound(H, R, n, sh, seed, loc); fl = fill(H, R, loc)
    if treesx: tree(-3.6, 4.6, 3.8, 1.3, (.03, .13, .24), 3); tree(3.9, 5.2, 4.2, 1.4, (.03, .13, .24), 4); tree(-6.0, 7, 4.6, 1.5, (.05, .10, .26), 5); tree(6.3, 7.5, 4.4, 1.5, (.05, .10, .26), 6)
    return sh, L, fl
def S1b():
    sh, L, fl = pileset(1.55, 1.75, 300); place(sh, L); moon((.35, 13, 6.1), 3.4, 1.7); fx = Fox((0, -.05, 1.50), dens=.6); rim(2.0); light("AREA", (-1.8, -4.2, 3.4), 520, (1., .74, .44), 1.4, (0, 0, 1.3)); light("AREA", (2.6, -3.6, 1.2), 150, (.95, .30, .62), 1.4, (0, 0, .8))
    a = sh.add("clog", (.03, .62, .22), (.02, -.06, TOPZ - .015), (D2R(4), D2R(6), D2R(24)), 1.75, fx.neck); b = sh.add("sneaker", RED, MOUTH["loc"], MOUTH["rot"], 1.22, fx.neck)
    for f, t, u, s_ in frames("S1b"):
        h = abs(sin(s_ * 8.5)); k = 1.0; fx.pose(f, hips=(0, 0, .15 * h), lean=(-4, 8 * sin(s_ * 8.5), 0), head=(-4, 7 * sin(s_ * 8.5), 8 * sin(s_ * 4)), jaw=27, gaze=(0, 2), big=1.10, lo=.30, tail=(52, 32 * sin(s_ * 9), 15), hands={-1: (-.36, -.16, 1.05 + .10 * h), 1: (.36, -.16, 1.15 - .08 * h)}, sq=.93 + .16 * h, scarf=0)
    cam_track("S1b", lambda t, u: ((.22 - .3 * u, -3.7 - 1.25 * ease(min(1, u * 1.6)), .78 + .1 * u), (.02, 0, 1.60 - .22 * u)), 30)
def grab(name, door, wall, matc, kind, col, d, seed, z=0.):
    """dash past the porch and snatch the shoe from the mat; d=+1 left to right"""
    night_world(k=.8); ground(); porch(door, wall, matc, 1.25, seed=seed); grass((-3, 3, -2.6, -.9)); sh = Shoes(); fx = Fox(); rim(.8); light("AREA", (-1.4, -3.4, 2.8), 230, (1., .80, .58), 1.3, (0, .2, .8))
    MAT = V((0, .60, .215)); o = sh.add(kind, col, MAT, (0, 0, D2R(18)), 1.3); o2 = sh.add(kind, col, MOUTH["loc"], MOUTH["rot"], 1.25, fx.neck); a, b = SHOT[name]; tm = (a - 1) / FPS + .30
    for f, t, u, s_ in frames(name):
        x = d * ((t - tm) * 7.4 + (.30 * sin(min(1, max(-1, (t - tm) / .16)) * pi / 2) * -1)); got = t >= tm; dip = math.exp(-((t - tm) / .085) ** 2); ph = t * 26
        fx.pose(f, loc=(x, .44, .18), yaw=d * (62 - 16 * got), hips=(0, 0, .16 * abs(sin(ph * .5)) * (1 - dip)), lean=(10 + 26 * dip, 0, 0), head=(-4 + 12 * dip, 5 * sin(ph * .5), -16 * d), eye="down" if not got else "open", sq=.92 + .16 * abs(sin(ph * .5)) - .10 * dip, ears=.55, tail=(28, 14 * sin(ph), -6), feet=runfeet(ph), hands={-1: (-.12, -.36, .60 - .28 * dip), 1: (.12, -.36, .60 - .28 * dip)}, scarf=40)
        vis(o, f, not got); vis(o2, f, got); o.location = MAT + V((0, 0, .02 * abs(sin(t * 60)) * (t > tm - .1))); key(o, f, "location")
    cam_track(name, lambda t, u: ((d * (-.35 + .9 * u), -2.75 + z, .95), (d * (-.05 + .35 * u), .7, .82)), 30)
def S2a(): grab("S2a", (.80, .03, .04), (.10, .36, .52), (.95, .62, .06), "slipper", (1., .30, .62), 1, 1)
def S2b(): grab("S2b", (.02, .46, .40), (.86, .52, .10), (.75, .10, .30), "clog", (.28, .80, .04), -1, 2)
def S2c():
    """close: the shoe is eaten by a giant fox head from the side"""
    night_world(k=.8); ground(); porch((.98, .55, .03), (.42, .10, .42), (.05, .42, .60), 1.4, seed=3); sh = Shoes(); fx = Fox(); rim(.6); light("AREA", (-1., -2.2, 1.9), 120, (1., .82, .60), 1., (0, .5, .4)); a, b = SHOT["S2c"]; tm = (a - 1) / FPS + .30
    MAT = V((0, .52, .215)); o = sh.add("boot", (1., .72, .02), MAT, (0, 0, D2R(60)), 1.3); o2 = sh.add("boot", (1., .72, .02), (0, FRONT - .05, -.17), (0, D2R(10), D2R(90)), 1.3, fx.neck)
    for f, t, u, s_ in frames("S2c"):
        got = t >= tm; k = seg(t, tm - .26, tm) * (1 - seg(t, tm + .07, tm + .34)); fx.pose(f, loc=(1.78 - .98 * k, .52, .10), yaw=-62, hips=(0, 0, -.10), lean=(20 * k, 0, 0), head=(-6 + 14 * k * (not got), 0, 20), eye="down" if not got else "left", sq=1 - .06 * k, ears=.35, tail=(30, 0, 0)); vis(o, f, not got); vis(o2, f, got); o.rotation_euler = (0, D2R(5 * sin(t * 60) * (t > tm - .16)), D2R(60)); key(o, f, "rotation_euler")
    cam_track("S2c", lambda t, u: ((.06, -1.75 + .08 * u, .72), (.20, .52, .66)), 30)
def S2d():
    """he runs at the camera with a swaying tower of shoes"""
    night_world(k=.9); ground(); hedge(-5, -1.7, 1.2, 1.1); hedge(1.8, 5, 1.2, 1.1, seed=5); house(-2.4, 7.5, (.10, .28, .62), (.42, .06, .16), 1.1, 1); house(2.9, 8.5, (.62, .22, .08), (.10, .09, .32), 1.1, 2); grass((-2.6, 2.6, -2.4, 2.4), skip=lambda x, y: abs(x) < .75); pv = mat("path", (.42, .33, .36), .9, bump=(14, .5, "noise")); box((0, 0, .004), (1.55, 14, .012), pv)
    sh = Shoes(); fx = Fox(); rim(1.5); light("AREA", (-1.2, -5.0, 2.6), 330, (1., .80, .55), 1.3, (0, -1, 1)); rnd = random.Random(8); T = []; ks = ["boot", "clog", "sneaker", "sandal", "slipper", "flipflop", "clog", "sneaker", "sandal", "slipper", "clog"]
    for i, k in enumerate(ks): T.append((sh.add(k, PAL[(i * 3 + 1) % 11], (0, 0, 0), (0, 0, 0), 1.18), rnd.uniform(-20, 20) + 90, i))
    fall = sh.add("flipflop", (.95, .10, .42), (0, 0, 0), (0, 0, 0), 1.2)
    for f, t, u, s_ in frames("S2d"):
        ph = s_ * 21; y = 1.7 - 3.1 * u; bob = .06 * abs(sin(ph)); sway = 9 * sin(s_ * 10); fx.pose(f, loc=(0, y, 0), hips=(0, 0, bob * 1.8), lean=(-3, sway * .4, 0), head=(-2, -sway * .4, 0), eye="shock", sq=.94 + 1.6 * bob, ears=.2 + .2 * abs(sin(ph)), tail=(50, 30 * sin(ph / 2), 12), feet=runfeet(ph, .24, .22), hands={-1: (.02, -.36, .50), 1: (.40, -.36, .52)}, scarf=30 + 14 * sin(ph))
        for o, r, i in T:
            zz = 1.43 + bob * 1.8 + .108 * i; dx = .013 * i * sin(s_ * 10 - i * .22) * 1.6; o.location = (dx, y - .02, zz + .02 * abs(sin(ph - i * .3))); o.rotation_euler = (D2R(4 * sin(s_ * 11 + i)), D2R(-sway * .16 * i), D2R(r)); key(o, f, "location", "rotation_euler")
        q = max(0, s_ - .28); fall.location = (.10 + 1.5 * q, y - .30 - .5 * q, max(.06, 2.45 + .5 * q - 5.0 * q * q)); fall.rotation_euler = (q * 9, q * 6, q * 4); key(fall, f, "location", "rotation_euler")
    cam_track("S2d", lambda t, u: ((-.12 + .18 * u, -1.75 - 2.85 * u, .95), (.02, 1.6 - 3.1 * u, 1.26)), 26)
def growth(name, H0, H1, t0, t1, camfn, heroes=(), n=300, lens=30):
    R = 1.85; sh, L, fl = pileset(H1, R, n, 4); moon((1.0, 13, 6.4), 3.2, 1.6); rim(1.9); light("AREA", (-2.0, -4.2, 3.4), 480, (1., .74, .44), 1.4, (0, 0, 1.)); light("AREA", (2.8, -3.4, 1.0), 140, (.95, .30, .62), 1.4, (0, 0, .6)); O = place(sh, L); fx = Fox(dens=.6); rnd = random.Random(2); fr_ = frames(name)
    Hf = lambda t: H0 + (H1 - H0) * max(0., min(1., (t - t0) / (t1 - t0)))
    for o, d in zip(O, L):
        zrel = d["p"].z; ta = t0 + (t1 - t0) * max(0, (zrel - H0) / max(H1 - H0, .01)) + rnd.uniform(-.10, .10); tl = (-9 if zrel < H0 else ta); sx = rnd.uniform(-.5, .5)
        if tl < 0: continue
        for f, t, u, s_ in fr_:
            q = t - tl
            if q < -.42: vis(o, f, False); continue
            vis(o, f, True); k = min(0, q); b_ = .07 * abs(sin(max(0, q) * 16)) * math.exp(-max(0, q) * 9); o.location = d["p"] + V((sx * k * 2, -.3 * k, 14 * k * k + 1.2 * -k * 0 + b_)); o.rotation_quaternion = Quaternion((1, .4, .2), k * 14) @ d["q"]; key(o, f, "location", "rotation_quaternion")
    HO = []
    for (k, c, p, rz, th) in heroes: HO.append((sh.add(k, c, p, (0, 0, D2R(rz)), 1.75), V(p), rz, th))
    for f, t, u, s_ in fr_:
        h = Hf(t); fl.scale = (.35 + .65 * h / H1, .35 + .65 * h / H1, max(.02, h / H1)); fl.location = (0, 0, H1 * .46 * h / H1); key(fl, f, "scale", "location")
        w = t * 11; sp_ = sin(w); fx.pose(f, loc=(0, -.05, h - .06 + .13 * abs(sin(w))), lean=(-3, 8 * sp_, 0), head=(-4, -6 * sp_, 16 * sin(t * 5)), eye="open", tail=(50, 30 * sin(t * 9), 14), hands={-1: (-.36, -.22, .78 + .30 * sp_), 1: (.36, -.22, .78 - .30 * sp_)}, sq=.93 + .15 * abs(sin(w)), scarf=0)
        for o, p, rz, th in HO:
            q = t - th; k = min(0, q); e = max(0, q); vis(o, f, q > -.40); o.location = p + V((0, 0, 15 * k * k + .16 * abs(sin(e * 13)) * math.exp(-e * 8))); o.rotation_euler = (k * 5, k * 3 + .25 * sin(e * 26) * math.exp(-e * 9), D2R(rz)); key(o, f, "location", "rotation_euler")
    cam_track(name, camfn, lens)
def S3(): growth("S3", .22, .95, 5.27, 6.93, lambda t, u: ((-.12 + .24 * u, -4.7, .62 + .10 * u), (0, 0, .90 + .22 * u)), [("slipper", (1., .30, .62), (-.56, -2.35, .02), 150, 5.46), ("sandal", (.02, .62, .72), (.02, -2.55, .02), 185, 6.0), ("sneaker", (.95, .90, .82), (.60, -2.35, .02), 215, 6.36)], 210)
def S3b(): growth("S3b", .85, 2.15, 6.93, 7.62, lambda t, u: ((.5 - .9 * u, -5.0 - 1.1 * ease(u), .55 + .25 * u), (0, 0, 1.30 + .42 * ease(u))), (), 430, 28)
def hollow():
    """a real doorway: cut the wall, the frame and the flat glow panel, put a warm hall behind them"""
    for o in list(bpy.data.objects):
        if o.type not in ("MESH", "CURVE") or not o.data.materials: continue
        n = o.data.materials[0].name; bpy.context.view_layer.update(); c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8; d = o.dimensions
        if n.startswith("inside"): o.location.y += 2.3; o.scale = [q * k for q, k in zip(o.scale, (3.2, 1, 1.5))]
        elif n.startswith("wall") and d.x > 5 and c.z - .1 < 2.15:
            m = o.data.materials[0]; bpy.data.objects.remove(o)
            for sx in (-1, 1): box((sx * 1.83, 1.30, c.z), (2.56, .06, .205), m, rot=(D2R(5), 0, 0))
        elif n.startswith(("plant", "pot")) and c.x < 0: o.location.x -= .34
        elif n.startswith("trim") and abs(c.x) < .01 and 1.1 < d.x < 1.3 and d.z > 2:
            m = o.data.materials[0]; bpy.data.objects.remove(o); box((0, 1.24, 2.225), (1.22, .10, .11), m, bev=.01)
            for sx in (-1, 1): box((sx * .555, 1.24, 1.18), (.11, .10, 2.04), m, bev=.01)
    H = mat("hall", (.85, .52, .24), .8); FL = mat("hallf", (.42, .20, .08), .6); box((0, 2.3, .15), (3.2, 2.2, .06), FL)
    for sx in (-1, 1): box((sx * 1.5, 2.4, 1.3), (.06, 2.2, 2.6), H)
    light("AREA", (0, 2.6, 2.3), 70, (1., .72, .40), .9, (0, 1.6, .9))
def S4a():
    """door swings open, warm light, the old man marches out and stops, squinting"""
    night_world(k=.8); ground(); dr = porch((.10, .20, .70), (.80, .30, .22), (.95, .62, .06), 1.1, True, 4); hollow(); sh = Shoes(); mn = OldMan((0, 2.2, .18), 0, sh); rim(.7); light("AREA", (-1.4, -3.2, 2.6), 210, (1., .80, .58), 1.2, (0, .5, 1.4)); light("AREA", (0, 1.05, 1.2), 60, (1., .55, .18), .8, (0, -2, .4)); grass((-3, 3, -2.6, -.9))
    for f, t, u, s_ in frames("S4a"):
        op = seg(s_, .0, .20); dr.rotation_euler = (0, 0, D2R(-116 * op + 6 * sin(s_ * 30) * math.exp(-s_ * 7) * (s_ > .2))); key(dr, f, "rotation_euler"); st = seg(s_, .06, .58); g = 1 - st; w = s_ * 17; mv = math.sin(pi * min(1, max(0, (s_ - .06) / .52))); lk = seg(s_, .68, .84); tw = 26 * mv
        mn.pose(f, loc=(.04 * mv, 2.15 - 1.61 * st, .18), yaw=tw, hips=(0, 0, .055 * abs(sin(w)) * min(1, mv * 2)), bend=(7 * lk + 5 * mv, 3 * sin(w) * mv, 0), head=(13 * lk, 0, -tw * .8 + 6 * sin(s_ * 9) * (1 - lk) * st), arm={-1: (-16, 6 - 12 * mv, 0), 1: (14 * sin(w) * mv, -5 + 10 * mv, 0)}, fore={-1: (-22, 0, 0)}, leg={-1: (22 * sin(w) * mv, 0, 0), 1: (-22 * sin(w) * mv, 0, 0)}, brow=-.35, sq=1 + .015 * sin(s_ * 14), torch=(35, -18))
    cam_track("S4a", lambda t, u: ((-.15 + .1 * u, -2.75 + .42 * ease(u), 1.30), (0, .6, 1.42 - .06 * seg(u, .5, 1))), 30)
def S4b():
    """one shoe, one sock, wiggling toes"""
    night_world(k=.8); ground(); porch((.10, .20, .70), (.80, .30, .22), (.95, .62, .06), 1.1, True, 4); sh = Shoes(); mn = OldMan((0, .40, .18), 0, sh); rim(.7); light("AREA", (-1.0, -2.2, 1.6), 130, (1., .82, .62), 1., (0, .3, .3)); light("AREA", (0, 1.0, .8), 40, (1., .55, .18), .8, (0, -2, .2))
    for f, t, u, s_ in frames("S4b"):
        w = seg(s_, .12, .3) * (1 - seg(s_, .9, 1.05)); mn.pose(f, leg={1: (-15 * w + 7 * w * sin(s_ * 24), 0, 5 * w)}, sq=1 + .008 * sin(s_ * 14))
    cam_track("S4b", lambda t, u: ((-.05 + .22 * u, -1.12 + .10 * u, .62), (.0 + .08 * u, .30, .20)), 34)
def walk(ph, A=.24, H_=.12): return {sx: (sx * .13, -A * cos(ph + (0 if sx > 0 else pi)), .12 + H_ * max(0, sin(ph + (0 if sx > 0 else pi))), -16 * sin(ph + (0 if sx > 0 else pi))) for sx in (-1, 1)}
def S4c():
    """stalking through the dark, the torch sweeps over the lens"""
    night_world(k=.62); ground(); grass((-2.6, 2.6, -3.0, 2.4)); hedge(-5, -1.5, 1.8, 1.4); hedge(1.6, 5, 1.8, 1.4, seed=5); tree(-3.2, 4.2, 4., 1.4, (.03, .13, .24), 3); tree(3.3, 4.8, 4.2, 1.4, (.03, .13, .24), 4); moon((-1.7, 13, 5.6), 1.9, 1.8); sh = Shoes(); mn = OldMan((0, 0, 0), 0, sh); rim(1.5); light("AREA", (1.6, -3.4, 1.6), 105, (.55, .65, 1.), 1.4, (0, 0, 1.2)); up = light("SPOT", (0, 0, 0), 0, (1, 1, 1), .05); bm = beam(mn.torch, 4.2, .80, .75); bm.location = (0, -.27, 0); bm.rotation_euler = (D2R(90), 0, 0); fl = light("POINT", (0, -.5, 0), 11, (1., .84, .55), .1); fl.parent = mn.torch
    for f, t, u, s_ in frames("S4c"):
        ph = s_ * 9.5; y = 1.1 - 1.35 * u; sw = 46 * cos(u * pi * 1.02); mn.pose(f, loc=(0, y, 0), hips=(0, 0, .04 * abs(sin(ph))), bend=(9, 3 * sin(ph), 0), head=(-6, 0, sw * .5), arm={-1: (-48, 0, sw * .35), 1: (22 * sin(ph), -5, 0)}, fore={-1: (-26, 0, 0), 1: (-18, 0, 0)}, leg={-1: (24 * sin(ph), 0, 0), 1: (-24 * sin(ph), 0, 0)}, brow=-.4, torch=(6, sw))
    cam_track("S4c", lambda t, u: ((.10, -3.05, 1.02), (0, 0, 1.24)), 31)
def night_pile(H=1.75, py=2.35, n=320, k=.55, clear=None):
    night_world(k=k); ground(); grass((-3, 3, -2.6, 3.0), skip=lambda x, y: x * x + (y - py) ** 2 < 2.6); sh = Shoes(); L = mound(H, 1.85, n, sh, 6, (0, py)); L = [d for d in L if not clear or abs(d["p"].x - clear[0]) > .50 or d["p"].y > clear[1]]; O = place(sh, L); fill(H, 1.42 if clear else 1.85, (0, py)); tree(-3.4, 5.4, 4., 1.4, (.03, .13, .24), 3); tree(3.6, 6., 4.2, 1.4, (.03, .13, .24), 4); return sh, O
def torchspot(name, frm, aimf, on, E=1500, ang=30):
    l = light("SPOT", frm, 0, (1., .88, .64), .07, None, None, ang); l.rotation_mode = "QUATERNION"
    for f, t, u, s_ in frames(name): l.data.energy = E * on(t); l.data.keyframe_insert("energy", frame=f); l.rotation_quaternion = (V(aimf(t)) - V(frm)).to_track_quat("-Z", "Y"); key(l, f, "rotation_quaternion")
    return l
def flips(sh, fx):
    return [sh.add("flipflop", BLUE, (sx * .092, FRONT - .025 + .03 * (sx > 0), .035), (D2R(97), D2R(sx * 14), D2R(sx * 10)), 1.12, fx.neck) for sx in (-1, 1)]
def S5():
    """tiptoe in the dark, then the torch hits him"""
    sh, O = night_pile(1.75, 3.4, 260, .62); fx = Fox(); flips(sh, fx); rim(2.4); light("AREA", (0, -3.4, 2.2), 85, (.42, .55, 1.), 1.6, (0, 0, .8)); tc = 11.72; on = lambda t: seg(t, tc - .03, tc + .02) * (1 - .8 * math.exp(-((t - tc - .07) / .02) ** 2)); torchspot("S5", (-1.9, -4.2, 1.6), lambda t: (.0, 0, .80), on, 1500, 26)
    for f, t, u, s_ in frames("S5"):
        c = seg(t, tc, tc + .10); q = min(t, tc) - 11.40; ph = q * 9.; j = math.exp(-((t - tc - .10) / .07) ** 2); x = -.62 + 1.9 * q
        fx.pose(f, loc=(x, 0, .16 * j), yaw=64 - 60 * seg(t, tc + .12, tc + .30), hips=(0, 0, .09 * abs(sin(ph)) * (1 - c)), lean=(6 * (1 - c), 0, 0), head=(-2, 4 * sin(ph) * (1 - c), -8 * (1 - c)), eye="smug" if c < .5 else "shock", ears=.45 * (1 - c) + .02, tail=(30 + 30 * c, 8 * sin(ph), 8), feet=runfeet(ph, .20, .20) if c < .5 else {-1: (-.12, .05, .06), 1: (.12, -.12, .22 - .16 * seg(t, tc + .25, tc + .4), -20)}, hands={-1: (-.18, -.34, .66), 1: (.18, -.34, .66)}, sq=1 + .14 * j)
    cam_track("S5", lambda t, u: ((0, -3.55 + .55 * seg(t, tc, tc + .22), .98), (.0, 0, .86)), 32)
def S5b():
    """close: two blue flip-flops, frozen, eyes dart, guilty smile"""
    sh, O = night_pile(1.75, 3.4, 260, .62); fx = Fox(); F_ = flips(sh, fx); rim(1.3); light("AREA", (-.5, -2.7, 1.5), 92, (1., .88, .64), .45, (0, 0, 1.0))
    for f, t, u, s_ in frames("S5b"):
        g = 0 if s_ < .35 else (-34 if s_ < .75 else (34 if s_ < 1.12 else 0)); g = g * 1.0; sm = seg(t, 13.62, 13.85); hop = math.exp(-((t - 12.80) / .05) ** 2) + math.exp(-((t - 13.20) / .05) ** 2)
        fx.pose(f, head=(5 * sm, 13 * sm, .8 * sin(t * 46) * (1 - sm)), eye=("shock" if s_ < .35 else "left" if g < 0 else "right" if g > 0 else "blink" if abs(t - 13.70) < .07 else "open"), ears=.10 + .55 * sm, tail=(48, 10 * sin(t * 6), 14), sq=1 + .03 * hop)
        for i, o in enumerate(F_): o.rotation_euler = (D2R(97 + 9 * sin(t * 7 + i)), D2R((14 + 5 * sin(t * 6)) * (1 if i else -1)), D2R(10 * (1 if i else -1))); key(o, f, "rotation_euler")
    cam_track("S5b", lambda t, u: ((.0, -2.30 + .34 * ease(u), 1.02), (0, 0, .92)), 34, lambda t: (0, -.3, 1.05), 2.6)
def S6():
    """the light climbs off the fox and finds the mountain"""
    sh, O = night_pile(2.35, 2.75, 460, .55); fx = Fox((0, .0, 0), dens=.7); flips(sh, fx); moon((-2.6, 13, 6.8), 1.6, 1.6); rim(1.4); light("AREA", (0, -3.8, 2.4), 40, (.42, .55, 1.), 1.6, (0, 0, .8)); z_ = lambda t: .9 + 1.05 * seg(t, 14.75, 15.45); torchspot("S6", (-.9, -4.6, 1.9), lambda t: (0, 1.4 * seg(t, 14.75, 15.3), z_(t) - .25), lambda t: 1., 1500, 40); big = light("AREA", (-1.4, -3.0, 3.6), 0, (1., .80, .52), 1.6, (0, 2.4, 1.2))
    for f, t, u, s_ in frames("S6"):
        big.data.energy = 430 * seg(t, 14.90, 15.35); big.data.keyframe_insert("energy", frame=f); lk = seg(t, 14.80, 15.0); fx.pose(f, head=(-10 * lk, 0, 30 * lk * sin(min(1, (t - 14.8) / .5) * pi * .8) if t > 14.8 else 0), eye="shock" if lk < .5 else "right", ears=.1 + .5 * lk, tail=(45, 6 * sin(t * 8), 12), hips=(0, 0, -.05 * lk), hands={-1: (-.26, -.18, .42), 1: (.26, -.18, .42)})
    cam_track("S6", lambda t, u: ((.25, -2.55 - 1.25 * seg(t, 14.62, 15.45), 1.0 + .20 * seg(t, 14.62, 15.45)), (0, .3, .95 + .50 * seg(t, 14.62, 15.45))), 27)
def S6b():
    """his jaw drops"""
    night_world(k=.8); ground(); hedge(-5, 5, 2.6, 1.5); tree(-2.8, 4.6, 4., 1.4, (.03, .13, .24), 3); tree(2.7, 5.2, 4.2, 1.4, (.03, .13, .24), 4); sh = Shoes(); mn = OldMan((0, 0, 0), 0, sh); rim(1.5); light("AREA", (.8, -2.4, 1.2), 90, (1., .72, .40), .8, (0, 0, 1.8)); light("AREA", (-1.6, -2.0, 2.4), 60, (1., .85, .70), 1., (0, 0, 1.8))
    for f, t, u, s_ in frames("S6b"):
        d = seg(s_, .10, .28); w = 1 + .10 * sin(s_ * 24) * math.exp(-max(0, s_ - .25) * 5); mn.pose(f, hips=(0, 0, .16 * math.exp(-((s_ - .2) / .06) ** 2)), bend=(-4 * d, 3 * sin(s_ * 22) * d * math.exp(-s_ * 2), 0), head=(-7 * d, 5 * d * sin(s_ * 5), 0), arm={-1: (-75 * d - 10, 8 * d, 0), 1: (-75 * d - 10, -8 * d, 0)}, fore={-1: (-62 * d, 0, 16 * d), 1: (-62 * d, 0, -16 * d)}, brow=-.3 + 1.3 * d * w, shock=1. if s_ > .14 else 0., sq=1 + .10 * math.exp(-((s_ - .2) / .07) ** 2) - .05 * math.exp(-((s_ - .08) / .04) ** 2)); mn.torch.scale = (.001,) * 3; key(mn.torch, f, "scale")
    cam_track("S6b", lambda t, u: ((.10, -2.55 + .34 * ease(u), 1.62), (0, 0, 1.62)), 32)
def digging(name, mx=0., K=1.):
    sh, O = night_pile(2.2, 2.35, 480, .8, (mx, .92)); mn = OldMan((mx, .42, .0), 180, sh); rim(1.5); light("AREA", (-1.8, -3.6, 3.2), 380 * K, (1., .78, .48), 1.4, (0, 1.2, 1.)); light("AREA", (2.4, -2.8, 1.2), 90, (.95, .30, .62), 1.4, (0, .6, .6)); moon((2.7, 13, 6.6), 1.5, 1.6); rnd = random.Random(5); FL = []; a, b = SHOT[name]; t0 = (a - 1) / FPS
    for i in range(26): FL.append((sh.add(rnd.choice(["clog", "sandal", "boot", "slipper", "flipflop"]), rnd.choice(PAL), (0, 0, 0), (0, 0, 0), 1.2), t0 - .5 + i * .085, rnd.uniform(.9, 2.7), rnd.uniform(-2.6, -.9), rnd.uniform(2.9, 4.3), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
    for f, t, u, s_ in frames(name):
        w = t * 15; mn.pose(f, hips=(0, 0, .03 * abs(sin(w))), bend=(54, 4 * sin(w), 0), head=(-14, 0, 10 * sin(w * .5)), arm={-1: (-44 + 30 * sin(w), 0, 0), 1: (-44 - 30 * sin(w), 0, 0)}, fore={-1: (-20, 0, 0), 1: (-20, 0, 0)}, leg={-1: (3 * sin(w), 4, 0), 1: (-3 * sin(w), -4, 0)}, shock=0.); mn.torch.scale = (.001,) * 3; key(mn.torch, f, "scale")
        for o, ta, vx, vy, vz, r1, r2 in FL: q = t - ta; ok = .05 < q < 1.1; vis(o, f, ok); q = max(0, q); o.location = (mx + math.copysign(.34, vx) + vx * q, 1.15 + vy * q, max(.06, .75 + vz * q - 4.9 * q * q)); o.rotation_euler = (r1 * q, r2 * q, r1 * q * .6); key(o, f, "location", "rotation_euler")
    return sh
def S7(): digging("S7"); cam_track("S7", lambda t, u: ((.75 - .35 * u, -3.5 + .25 * u, 1.05), (0, .9, .98)), 30)
def S7b():
    """behind him, the thief tiptoes past the lens with the missing red shoe"""
    sh = digging("S7b", .62, .62); fx = Fox(); sn = sh.add("sneaker", RED, MOUTH["loc"], MOUTH["rot"], 1.22, fx.neck); light("AREA", (-.5, -3.9, 1.7), 34, (1., .84, .62), .6, (-.3, -1.4, .9)); ts = 18.36
    for f, t, u, s_ in frames("S7b"):
        go = min(t, ts) - 17.90; x = -1.72 + 2.95 * go if t < ts else -1.72 + 2.95 * .46; back = seg(t, 19.12, 19.40); x = x + 2.4 * back; st = seg(t, ts, ts + .14) * (1 - seg(t, 19.08, 19.16)); ph = (go + 1.0 * back) * 13; wag = seg(t, 18.72, 18.80) * (1 - seg(t, 19.0, 19.08))
        fx.pose(f, loc=(x, -1.35, 0), yaw=60 - 50 * st, hips=(0, 0, .11 * abs(sin(ph * .7)) * (1 - st)), lean=(6 * (1 - st), 0, 0), head=(2 * st, -8 * st, 4 * st), eye=("open" if st < .5 else "blink" if wag > .5 else "smug"), ears=.35 * (1 - st) + .05, tail=(46, 12 * sin(ph) + 20 * sin(t * 9) * st, 12), feet=runfeet(ph, .20, .22) if st < .5 else {}, hands={-1: (-.18, -.34, .66 - .2 * st), 1: (.18 + .02 * st, -.36, .66 + .22 * st)}, scarf=8)
    cam_track("S7b", lambda t, u: ((.04, -4.0 + .30 * seg(t, 18.4, 19.1), 1.0), (.03, 0, .92)), 29, lambda t: (0, -1.0, 1.), 4.0)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        W, H, SP = map(int, sys.argv[2:5])
        for q in sys.argv[5:]:
            n, _, fr = q.partition(":"); s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); t0 = time.time(); globals()[n](); tb = time.time() - t0; a, b = SHOT[n]
            for u in ([float(x) for x in fr.split(",")] if fr else [.5]):
                f = int(round(a + u * (b - a))); s.frame_set(f); t0 = time.time(); s.render.filepath = f"/home/claude/fox_kit/st/{n}_{int(u*100):03d}.jpg"; bpy.ops.render.render(write_still=True); print("STILL", n, f, "build", round(tb, 1), "render", round(time.time() - t0, 1), flush=True)
    else:
        out = sys.argv[2]; W, H, SP = map(int, sys.argv[3:6]); os.makedirs(out, exist_ok=True)
        for n in sys.argv[6:]:
            a, b = SHOT[n]; hf = os.environ.get("HALF") == "1"; pre = "h" if hf else "f"; todo = [f for f in list(range(a, b + 1))[::int(os.environ.get("STEP", 1))] if not os.path.exists(f"{out}/{pre}_{f:04d}.jpg")]
            if not todo: continue
            s = setup(W, H, SP, exposure=float(os.environ.get("EXPO", .2))); t0 = time.time(); globals()[n]()
            for f in todo: s.frame_set(f, subframe=.5 if hf else 0.); s.render.filepath = f"{out}/tmp_{f:04d}.jpg"; bpy.ops.render.render(write_still=True); os.replace(f"{out}/tmp_{f:04d}.jpg", f"{out}/{pre}_{f:04d}.jpg")
            print("SHOT", n, len(todo), "frames", round(time.time() - t0, 1), "s", flush=True)
