"""Short (ShoeBilly 12:30 ET slot, 2026-12-22): why do jeans have a tiny pocket? Everyday Object Secrets #3. Bet SB-1.
Fully procedural. Hero = a gold pocket watch with a face. Sets: coral wall + jeans front (dive into the tiny pocket), 1870s desert, big pocket tumble and
cracked watch, green sewing bench, yellow full jeans front/back, purple lonely-coin gag, back to the coral set (same objects = exact loop).
Plates are parented to the cameras, so they can never be cropped or hidden behind the hero. No camera shake, no orbit, no cut before 2.4 s.
usage: short_jeanspocket.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random, time
_T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "jeanspocket_vo")
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3):
    a = T[line]["start"] - 0.05
    for x in WD:
        if norm(x["w"]) == c and a - 1e-6 <= x["s"] <= T[line]["end"] + 0.3: return x["s"]
    print("word fallback", line, c); return T[line]["start"] + dflt
END_T = T["end"]["end"] + 1.1; N = fr(END_T)
t_protect = W_("hook", "protect", 1.9); t_workers = W_("b1", "workers", 2.0); t_1870 = W_("b1", "eighteen", 0.8)
t_could = W_("b2", "could", 1.6); t_break = W_("b2", "break", 2.4)
t_snug = W_("b3", "snug", 1.2); t_second = W_("b4", "second", 1.4); t_coin = W_("b5", "coin", 2.0)
t_left = W_("end", "left", 0.8); t_stayed = W_("end", "stayed", 2.0)
RAW = [("S1", 0.0), ("S1b", min(t_protect + 0.05, T["b1"]["start"] - 0.9)),
       ("S2", T["b1"]["start"] - 0.05), ("S2b", t_workers - 0.14),
       ("S3", T["b2"]["start"] - 0.10), ("S3b", t_could - 0.10),
       ("S4", T["b3"]["start"] - 0.10), ("S4b", t_snug - 0.14),
       ("S5", T["b4"]["start"] - 0.10), ("S5b", t_second - 0.20),
       ("S6", T["b5"]["start"] - 0.10), ("S7", T["end"]["start"] - 0.10)]
CUTS = []; _prev = -1.0
for n, t in RAW:
    t = t if _prev < 0 else max(t, _prev + 0.8); CUTS.append((n, t)); _prev = t
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}
for i, n in enumerate(ORDER):
    SHOT[n] = (fr(CUT[n]), (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N)
t_in = t_protect - 0.25          # answer plate
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": [t_in, CUT["S4b"] + 0.5, t_second + 0.15],
               "nums": [CUT["S2"] + 0.1, t_break - 0.05, CUT["S6"] + 0.4],
               "zoom": [[t_in, 0.16, 1.08], [t_break, 0.16, 1.14], [CUT["S4b"] + 0.45, 0.16, 1.09], [t_coin, 0.16, 1.14]], "shake": [], "whip": ORDER[1:],
               "boom": T["end"]["end"] - 0.15, "cuts": [SHOT[n][0] for n in ORDER], "demo": [0.1, 2.3]}, open("out/sjeanspocket_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 3; s.cycles.max_bounces = 4
try: z.sky(z.ph_hdri("studio_small_03"), float(os.environ.get("SKY_K", 0.85)))
except Exception as _e:
    print("HDRI fallback", _e); z.sky(z.ph_hdri("kiara_7_late-afternoon"), 0.6)
D2R = math.radians
bpy.context.preferences.edit.use_global_undo = False
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / max(b - a, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def track(t, pts):
    """piecewise eased value: pts = [(time, value), ...]"""
    if t <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b:
            u = seg(t, a, b)
            return [va[i] + (vb[i] - va[i]) * u for i in range(len(va))] if isinstance(va, (list, tuple)) else va + (vb - va) * u
    return pts[-1][1]
# ------------------------------------------------ materials
def pbr(name, col, rough=0.4, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit; return m
def emat(col, strength=1.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m
def denim(name, c1, c2):
    m = pbr(name, c1, 0.85); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, D2R(45), 0)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 14.0; wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 2.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"]); nt.links.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.05; return m
DENIM = denim("denim", (0.008, 0.07, 0.40), (0.035, 0.18, 0.68))
DENIM_P = denim("denimP", (0.012, 0.10, 0.52), (0.055, 0.26, 0.85))
DENIM_D = denim("denimD", (0.015, 0.07, 0.30), (0.04, 0.14, 0.45))
STITCH = pbr("stitch", (1.0, 0.42, 0.02), 0.5, 0.0, 0.55)
COPPER = pbr("copper", (0.95, 0.42, 0.18), 0.22, 1.0, 0.08)
GOLD = pbr("gold", (1.0, 0.66, 0.10), 0.22, 1.0, 0.10)
SILVER = pbr("silver", (0.82, 0.84, 0.90), 0.25, 1.0, 0.05)
DIAL = pbr("dial", (1.0, 0.93, 0.76), 0.35, 0.0, 0.30)
EYEW = pbr("eyew", (1.0, 1.0, 1.0), 0.2, 0.0, 0.55)
INK = pbr("ink", (0.008, 0.006, 0.012), 0.35)
CHEEK = pbr("cheek", (1.0, 0.18, 0.20), 0.5, 0.0, 0.25)
TONGUE = pbr("tongue", (0.95, 0.10, 0.14), 0.4, 0.0, 0.25)
BROWN = pbr("brown", (0.20, 0.07, 0.015), 0.65)
BAND = pbr("band", (0.75, 0.05, 0.03), 0.5, 0.0, 0.2)
YELLOWH = pbr("yellowh", (1.0, 0.72, 0.02), 0.3, 0.0, 0.25)
CACT = pbr("cactus", (0.03, 0.42, 0.10), 0.7, 0.0, 0.12)
SAND = pbr("sand", (1.0, 0.34, 0.015), 0.9, 0.0, 0.10)
WOOD = pbr("wood", (0.55, 0.20, 0.04), 0.55, 0.0, 0.06)
WEED = pbr("weed", (0.60, 0.36, 0.10), 0.8, 0.0, 0.2)
WHITE_E = emat((1, 1, 1), 1.2, "whiteE")
PLATE = emat((0.012, 0.012, 0.02), 1.0, "plate")
YTXT = emat((1.0, 0.72, 0.0), 1.6, "ytxt"); WTXT = emat((1, 1, 1), 1.35, "wtxt"); RTXT = emat((1.0, 0.04, 0.02), 1.5, "rtxt"); GTXT = emat((0.15, 1.0, 0.3), 1.3, "gtxt")
# ------------------------------------------------ geometry helpers
def link(o): s.collection.objects.link(o); return o
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc; return e
def child(o, p): o.parent = p; return o          # children are authored in the parent's LOCAL coordinates
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
_MESH = {}
def _obj(key, mat, build, smooth_=False):
    """object from a cached mesh (no bpy.ops: operators get very slow with many objects)"""
    k = (key, mat.name)
    me = _MESH.get(k)
    if me is None:
        bm = bmesh.new(); build(bm); me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        if smooth_:
            for p in me.polygons: p.use_smooth = True
        _MESH[k] = me
    o = bpy.data.objects.new("o", me); link(o); return o
def box(c, sz, mat, rot=(0, 0, 0), bev=0.0):
    def build(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts: v.co.x *= sz[0]; v.co.y *= sz[1]; v.co.z *= sz[2]
    o = _obj(("box",) + tuple(round(x, 5) for x in sz), mat, build); o.location = c; o.rotation_euler = rot
    if bev > 0:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bev; md.segments = 3
    return o
def cyl(c, r, d, mat, v=40, rot=(0, 0, 0)):
    build = lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=r, depth=d)
    o = _obj(("cyl", round(r, 5), round(d, 5), v), mat, build, True); o.location = c; o.rotation_euler = rot
    md = o.modifiers.new("es", "EDGE_SPLIT"); md.split_angle = D2R(40); return o
def sph(c, r, mat, scale=(1, 1, 1), seg_=20, rings=10):
    build = lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg_, v_segments=rings, radius=r)
    o = _obj(("sph", round(r, 5), seg_, rings), mat, build, True); o.location = c; o.scale = scale; return o
def torus(c, R, r, mat, rot=(0, 0, 0)):
    def build(bm, na=48, nb=10):
        vs = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / nb)) * math.cos(2 * math.pi * i / na), (R + r * math.cos(2 * math.pi * j / nb)) * math.sin(2 * math.pi * i / na), r * math.sin(2 * math.pi * j / nb))) for j in range(nb)] for i in range(na)]
        for i in range(na):
            for j in range(nb): bm.faces.new((vs[i][j], vs[(i + 1) % na][j], vs[(i + 1) % na][(j + 1) % nb], vs[i][(j + 1) % nb]))
    o = _obj(("torus", round(R, 5), round(r, 5)), mat, build, True); o.location = c; o.rotation_euler = rot; return o
def slab(name, pts, y0, y1, mat, loc=(0, 0, 0), bev=0.012):
    """extrude an (x, z) outline along y; pts counter-clockwise seen from the camera (-y)"""
    bm = bmesh.new(); f = [bm.verts.new((x, y0, zz)) for x, zz in pts]; b = [bm.verts.new((x, y1, zz)) for x, zz in pts]; n = len(pts)
    bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); o.location = loc; me.materials.append(mat)
    if bev > 0:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bev; md.segments = 2
    return o
def stitches(path, y, parent=None, dash=0.055, gap=0.030, thick=0.016, mat=STITCH):
    """dashed stitching along a polyline of (x, z) points; returns the dash objects in path order"""
    objs = []; acc = 0.0
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, z1 - z0); ang = math.atan2(z1 - z0, x1 - x0)
        while acc + dash <= L:
            u = (acc + dash / 2) / L; o = box((x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u), (dash, 0.008, thick), mat, (0, -ang, 0))
            if parent: child(o, parent)
            objs.append(o); acc += dash + gap
        acc = max(0.0, acc - L)
    return objs
def bez(p0, p1, p2, n=24):
    return [(((1 - t) ** 2) * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], ((1 - t) ** 2) * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]
def key_scale(o, pts):
    base = o.scale.copy()
    for f, k in pts: o.scale = (base[0] * k, base[1] * k, base[2] * k); o.keyframe_insert("scale", frame=f)
    o.scale = base
def key(ob, f, loc=None, rot=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
def hide_show(o, t_hide=None, t_show=None):
    if t_show is not None:
        f = fr(t_show); key_scale(o, [(1, 0.001), (f - 1, 0.001), (f, 1.0)])
    if t_hide is not None:
        f = fr(t_hide); key_scale(o, [(1, 1.0), (f - 1, 1.0), (f, 0.001)])
def vis_window(o, t0, t1):
    a, b = fr(t0), fr(t1); key_scale(o, [(1, 0.001), (max(1, a - 1), 0.001), (a, 1.0), (b, 1.0), (b + 1, 0.001)])
def pop_in(o, t, over=1.3):
    f = fr(t); key_scale(o, [(1, 0.001), (max(1, f - 1), 0.001), (f + 3, over), (f + 6, 1.0)])
def lamp(loc, energy, color, size, rot):
    ld = bpy.data.lights.new("a", "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    ob = bpy.data.objects.new("a", ld); link(ob); ob.location = loc; ob.rotation_euler = rot; return ob
XA, XB, XC, XD, XE, XF = 0.0, 40.0, 80.0, 120.0, 160.0, 200.0
def plane(size, loc, mat):
    build = lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2.0)
    o = _obj(("plane", size), mat, build); o.location = loc; o.rotation_euler = (D2R(90), 0, 0); return o
def backdrop(x0, col, strength=1.0):
    return plane(36, (x0, 3.0, 1.0), emat(col, strength, "bd%d" % int(x0)))
for x0 in (XA, XB, XC, XD, XE, XF):
    lamp((x0 - 1.6, -2.2, 2.8), 70, (1.0, 0.93, 0.82), 2.2, (D2R(50), 0, D2R(-35))); lamp((x0 + 1.8, -1.6, 1.4), 35, (0.82, 0.9, 1.0), 2.2, (D2R(75), 0, D2R(48)))
    lamp((x0 + 0.2, 1.6, 3.0), 45, (1.0, 0.85, 0.7), 1.6, (D2R(-45), 0, 0))
backdrop(XA, (1.0, 0.13, 0.008), 1.7); backdrop(XC, (0.0, 0.66, 0.56), 1.15); backdrop(XD, (0.10, 0.85, 0.0), 1.2); backdrop(XE, (1.0, 0.50, 0.0), 1.25); backdrop(XF, (0.22, 0.015, 0.85), 1.6)
# ------------------------------------------------ the hero: a pocket watch with a face (local: faces -y, centre at origin, radius 0.40)
def make_watch(name, chain=True):
    root = empty(name); P = lambda o: child(o, root); parts = {}
    P(cyl((0, 0, 0), 0.40, 0.13, GOLD, 56, (D2R(90), 0, 0))); P(torus((0, -0.066, 0), 0.372, 0.040, GOLD, (D2R(90), 0, 0)))
    P(cyl((0, -0.068, 0), 0.352, 0.012, DIAL, 56, (D2R(90), 0, 0)))
    for i in range(12):
        a = D2R(30 * i); big = i % 3 == 0
        P(box((0.305 * math.sin(a), -0.077, 0.305 * math.cos(a)), (0.022 if big else 0.012, 0.006, 0.060 if big else 0.036), INK, (0, a, 0)))
    P(cyl((0, 0, 0.445), 0.055, 0.09, GOLD, 24)); P(cyl((0, 0, 0.495), 0.085, 0.045, GOLD, 24)); P(torus((0, 0, 0.585), 0.085, 0.022, GOLD, (D2R(90), 0, 0)))
    if chain:
        for i in range(9):
            u = (i + 1) / 9.0; x = 0.06 + 0.42 * u; zz = 0.66 + 0.10 * math.sin(u * math.pi) - 0.55 * u * u
            P(torus((x, 0.03, zz), 0.040, 0.011, GOLD, (D2R(90) if i % 2 else D2R(20), D2R(-50 * u), 0)))
    y = -0.083
    eyes_open, eyes_happy, eyes_x = empty(name + "_eo"), empty(name + "_eh"), empty(name + "_ex")
    for e in (eyes_open, eyes_happy, eyes_x): child(e, root)
    for sx in (-1, 1):
        child(sph((sx * 0.125, y, 0.085), 0.095, EYEW, (1, 0.45, 1.12)), eyes_open)
        child(sph((sx * 0.112, y - 0.046, 0.078), 0.052, INK, (1, 0.45, 1.1)), eyes_open)
        child(sph((sx * 0.112 + 0.020, y - 0.070, 0.105), 0.016, EYEW), eyes_open)
        for k in range(7):
            a = D2R(20 + k * 23.3)
            child(sph((sx * 0.125 - 0.075 * math.cos(a), y - 0.012, 0.045 + 0.065 * math.sin(a)), 0.019, INK), eyes_happy)
        for sg in (-1, 1): child(box((sx * 0.125, y - 0.012, 0.085), (0.15, 0.012, 0.032), INK, (0, D2R(38 * sg), 0)), eyes_x)
        P(box((sx * 0.135, y - 0.004, 0.215), (0.12, 0.012, 0.028), INK, (0, D2R(14 * sx), 0), 0.006))
        P(sph((sx * 0.235, y + 0.004, -0.055), 0.045, CHEEK, (1, 0.3, 0.7)))
    m_smile, m_open, m_ouch = empty(name + "_ms"), empty(name + "_mo"), empty(name + "_mx")
    for e in (m_smile, m_open, m_ouch): child(e, root)
    for k in range(11):
        a = D2R(200 + k * 14); child(sph((0.105 * math.cos(a), y - 0.004, -0.055 + 0.085 * math.sin(a)), 0.021, INK), m_smile)
    child(sph((0, y, -0.125), 0.090, INK, (1.05, 0.3, 0.85)), m_open); child(sph((0, y - 0.022, -0.168), 0.048, TONGUE, (1.1, 0.3, 0.55)), m_open)
    for k in range(6):
        child(box((-0.11 + k * 0.044, y - 0.006, -0.125 + (0.018 if k % 2 else -0.018)), (0.062, 0.012, 0.024), INK, (0, D2R(-38 if k % 2 == 0 else 38), 0)), m_ouch)
    parts["eyes"] = {"open": eyes_open, "happy": eyes_happy, "x": eyes_x}; parts["mouth"] = {"smile": m_smile, "open": m_open, "ouch": m_ouch}
    return root, parts
def face_track(parts, kind, pts):
    """pts = [(time, state)], switches the visible eyes/mouth variant at each time"""
    for name, o in parts[kind].items():
        keys = []
        for t, st in pts:
            f = max(1, fr(t)); k = 1.0 if st == name else 0.001
            if keys: keys.append((f - 1, keys[-1][1]))
            keys.append((f, k))
        key_scale(o, keys)
def cowboy_hat(parent):
    child(cyl((0, 0, 0.47), 0.36, 0.035, BROWN, 40), parent); child(cyl((0, 0, 0.58), 0.185, 0.20, BROWN, 32), parent)
    child(sph((0, 0, 0.675), 0.185, BROWN, (1, 1, 0.45)), parent); child(cyl((0, 0, 0.505), 0.195, 0.055, BAND, 32), parent)
def miner_hat(parent):
    child(sph((0, 0, 0.43), 0.27, YELLOWH, (1, 1, 0.75)), parent); child(cyl((0, 0, 0.43), 0.33, 0.035, YELLOWH, 40), parent)
    child(cyl((0, -0.27, 0.53), 0.065, 0.05, SILVER, 24, (D2R(90), 0, 0)), parent); child(sph((0, -0.30, 0.53), 0.045, WHITE_E, (1, 0.5, 1)), parent)
def cap_hat(parent):
    child(sph((0, 0, 0.44), 0.24, DENIM_D, (1.05, 1, 0.65)), parent); child(box((0.12, -0.16, 0.45), (0.28, 0.22, 0.03), DENIM_D, (0, 0, 0), 0.01), parent)
# ------------------------------------------------ jeans front with the tiny pocket (local: pocket mouth at z=0.85, spans x -0.49..0.49, z -0.22..0.85)
POCKET = [(-0.49, 0.85), (-0.49, 0.05), (-0.44, -0.08), (0.0, -0.24), (0.44, -0.08), (0.49, 0.05), (0.49, 0.85)]
def jeans_front(x0, name):
    g = empty(name, (x0, 0, 0)); P = lambda o: child(o, g)
    P(slab(name + "_legs", [(-0.70, 1.52), (-0.80, 0.2), (-0.83, -1.8), (0.83, -1.8), (0.80, 0.2), (0.70, 1.52)], 0.08, 0.20, DENIM))
    P(slab(name + "_waist", [(-0.71, 1.66), (-0.71, 1.45), (0.71, 1.45), (0.71, 1.66)], 0.04, 0.16, DENIM_P))
    stitches([(-0.69, 1.625), (0.69, 1.625)], 0.03, g); stitches([(-0.69, 1.485), (0.69, 1.485)], 0.03, g)
    for bx in (-0.52, 0.45):
        P(box((bx, 0.01, 1.55), (0.085, 0.05, 0.29), DENIM_P, (0, 0, 0), 0.015)); stitches([(bx - 0.022, 1.43), (bx - 0.022, 1.69)], -0.02, g, 0.04, 0.02, 0.008)
    P(cyl((-0.14, 0.02, 1.555), 0.062, 0.04, COPPER, 32, (D2R(90), 0, 0)))
    arc = bez((-0.80, -0.55), (0.66, -0.50), (0.70, 1.44)); stitches(arc, 0.07, g); stitches([(x - 0.045, zz + 0.045) for x, zz in arc], 0.07, g)
    stitches([(0.0, 1.43), (0.0, 1.18), (-0.14, 1.0)], 0.07, g)
    return g
def watch_pocket(parent, name):
    g = empty(name); child(g, parent); P = lambda o: child(o, g)
    P(slab(name + "_p", POCKET, -0.15, -0.10, DENIM_P))
    st = []
    st += stitches([(-0.49, 0.80), (0.49, 0.80)], -0.158, g)
    st += stitches([(-0.425, 0.74), (-0.425, 0.07), (-0.385, -0.035), (0.0, -0.175), (0.385, -0.035), (0.425, 0.07), (0.425, 0.74)], -0.158, g)
    riv = []
    for sx in (-1, 1):
        r = sph((sx * 0.425, -0.160, 0.80), 0.040, COPPER, (1, 0.45, 1)); P(r); riv.append(r)
    for sx in (-1, 1): P(box((sx * 0.487, -0.02, 0.33), (0.018, 0.16, 1.00), DENIM_D))
    return g, st, riv
# ---------------- set A (frame 0, S1, S1b and the final loop use the SAME objects)
ja = jeans_front(XA, "ja"); watch_pocket(ja, "pa")
wa, wap = make_watch("wa")
def watch_a_pose(t):
    """(x, y, z, roll) of the hero in set A"""
    te = CUT["S7"]; tb = CUT["S1b"]
    if t < tb:
        x, zz = 0.0, track(t, [(0.0, 1.22), (0.28, 0.90), (0.60, 1.27), (0.95, 0.97), (1.25, 1.05), (1.55, 0.99), (tb, 1.02)])
        roll = track(t, [(0.0, D2R(-9)), (0.28, D2R(2)), (0.60, D2R(12)), (0.95, D2R(-4)), (1.55, 0.0)])
    elif t < te:
        u = t - tb; x, roll = 0.0, D2R(5) * math.sin(u * 5.0)
        zz = track(u, [(0.0, 1.02), (0.20, 0.83), (0.90, 0.82), (1.12, 1.07), (1.38, 1.00)])
    else:
        d = END_T - te; u = t - te; x = track(u, [(0.0, 0.0), (0.35, 0.0), (0.90, -1.5), (d * 0.62, -1.5), (d, 0.0)])
        zz = track(u, [(0.0, 1.0), (0.35, 1.55), (0.90, 2.9), (d * 0.62, 2.9), (d * 0.86, 1.62), (d, 1.22)])
        roll = track(u, [(0.0, 0.0), (0.35, D2R(8)), (0.90, D2R(-60)), (d * 0.62, D2R(-60)), (d, D2R(-9))])
    return x, 0.035, zz, roll
for f in range(1, N + 1):
    x, y, zz, roll = watch_a_pose((f - 1) / FPS); key(wa, f, (XA + x, y, zz), (0, roll, 0))
face_track(wap, "mouth", [(0.0, "open"), (0.95, "smile"), (CUT["S1b"] + 0.1, "open"), (CUT["S1b"] + 1.15, "smile"), (CUT["S7"], "smile"), (END_T - 1.2, "open")])
face_track(wap, "eyes", [(0.0, "open"), (CUT["S1b"] + 1.15, "happy"), (CUT["S7"], "open")])
speed = empty("speed", (XA, -0.05, 0.0))
for sx, zz, ln in ((-0.53, 1.62, 0.34), (-0.60, 1.30, 0.24), (0.55, 1.20, 0.28), (-0.30, 1.86, 0.18)):
    child(box((sx, 0, zz), (0.028, 0.01, ln), WHITE_E), speed)
key_scale(speed, [(1, 1.0), (6, 1.0), (7, 0.001), (N - 6, 0.001), (N - 5, 1.0)])
# protection demo (S1b): a ring of keys swings in, the watch ducks, the keys bonk off the pocket
def make_key(name):
    g = empty(name); P = lambda o: child(o, g)
    P(torus((0, 0, 0.17), 0.095, 0.028, SILVER, (D2R(90), 0, 0))); P(box((0, 0, -0.07), (0.055, 0.035, 0.32), SILVER, (0, 0, 0), 0.008))
    for k, zz in enumerate((-0.11, -0.19)): P(box((0.055, 0, zz), (0.08, 0.035, 0.045), SILVER))
    return g
keys = [make_key("kA%d" % i) for i in range(3)]
th = CUT["S1b"] + 0.42
for i, k in enumerate(keys):
    for f in range(1, N + 1):
        t = (f - 1) / FPS; u = t - (th + i * 0.07)
        if u < 0: p = (0.20 + i * 0.10 - u * 1.9, -0.32, 0.62 + i * 0.12 - u * 0.5)
        else: p = (0.20 + i * 0.10 + u * 1.3, -0.32, 0.62 + i * 0.12 + u * 1.2 - u * u * 3.2)
        key(k, f, (XA + p[0], p[1], p[2]), (0, D2R(40 * i + 230 * t), 0))
    vis_window(k, CUT["S1b"] + 0.05, CUT["S2"] - 0.03)
spark = empty("sparkA", (XA + 0.22, -0.36, 0.66))
for i in range(8):
    a = D2R(45 * i); child(box((0.17 * math.cos(a), 0, 0.17 * math.sin(a)), (0.13, 0.01, 0.028), WHITE_E, (0, -a, 0)), spark)
vis_window(spark, th, th + 0.28)
# ---------------- set B: 1870s desert
m = bpy.data.materials.new("sunset"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 3.0
rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position = 0.0; el[0].color = (1.0, 0.42, 0.0, 1); el[1].position = 1.0; el[1].color = (0.45, 0.0, 0.28, 1)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.1; om = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tc.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], om.inputs[0])
plane(36, (XB, 3.0, 1.0), m)
cyl((XB + 0.75, 2.8, 1.75), 0.55, 0.02, emat((1.0, 0.85, 0.25), 2.0, "sun"), 48, (D2R(90), 0, 0))
slab("sand", [(-12, 0.02), (-12, -3.0), (12, -3.0), (12, 0.02)], -3.0, 3.0, SAND, (XB, 0, 0), 0.0)
def cactus(x, y, h):
    cyl((XB + x, y, h / 2), 0.11, h, CACT, 20); sph((XB + x, y, h), 0.11, CACT)
    for sx, zz in ((-1, h * 0.45), (1, h * 0.62)):
        cyl((XB + x + sx * 0.16, y, zz), 0.065, 0.22, CACT, 16, (0, D2R(90), 0)); cyl((XB + x + sx * 0.27, y, zz + 0.18), 0.065, 0.36, CACT, 16)
        sph((XB + x + sx * 0.27, y, zz), 0.065, CACT); sph((XB + x + sx * 0.27, y, zz + 0.36), 0.065, CACT)
cactus(-0.95, 1.3, 1.5); cactus(1.05, 1.9, 1.15)
crew = []
for i, (hat, sc) in enumerate(((cowboy_hat, 1.0), (miner_hat, 0.72), (cap_hat, 0.72))):
    w, p = make_watch("wb%d" % i, chain=False); hat(w); w.scale = (sc,) * 3; crew.append((w, p))
    face_track(p, "eyes", [(0.0, "open")]); face_track(p, "mouth", [(0.0, "smile")])
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S2"]; v = t - CUT["S2b"]
    hop = abs(math.sin(u * 6.5)) * 0.17
    x0 = track(t, [(CUT["S2"], -0.22), (CUT["S2b"], 0.06), (CUT["S2b"] + 0.01, 0.0), (CUT["S3"], 0.04)])
    key(crew[0][0], f, (XB + x0, -0.2 if t < CUT["S2b"] else -0.35, 0.46 + hop), (0, D2R(9) * math.sin(u * 6.5), 0))
    for j, sx in ((1, -1), (2, 1)):
        h2 = abs(math.sin(v * 6.5 + j * 1.3)) * 0.14
        key(crew[j][0], f, (XB + sx * track(v, [(0.0, 1.45), (0.45, 0.66)]), 0.28, 0.36 + h2), (0, D2R(-9 * sx) * math.sin(v * 6.5), 0))
for j in (1, 2): hide_show(crew[j][0], t_show=CUT["S2b"])
# pickaxe stuck in the sand
pk = empty("pick", (XB + 0.72, -0.05, 0.0)); pk.rotation_euler = (0, D2R(18), 0)
child(box((0, 0, 0.36), (0.055, 0.055, 0.72), WOOD), pk); child(box((0, 0, 0.72), (0.46, 0.06, 0.055), SILVER, (0, D2R(6), 0), 0.02), pk)
hide_show(pk, t_show=CUT["S2b"])
# ---------------- set C: loose in a big pocket (S3), cracked (S3b)
BIG = [(-0.72, 1.75), (-0.72, 0.45), (-0.55, 0.16), (0.0, -0.02), (0.55, 0.16), (0.72, 0.45), (0.72, 1.75)]
slab("big", BIG, 0.14, 0.24, DENIM_D, (XC, 0, 0))
gc = empty("gc", (XC, 0, 0)); stitches([(-0.66, 1.72), (-0.66, 0.47), (-0.50, 0.215), (0.0, 0.05), (0.50, 0.215), (0.66, 0.47), (0.66, 1.72)], 0.13, gc)
stitches([(-0.72, 1.69), (0.72, 1.69)], 0.13, gc)
wc, wcp = make_watch("wc"); wc.scale = (0.95,) * 3
face_track(wcp, "eyes", [(0.0, "open"), (t_break - 0.05, "x")]); face_track(wcp, "mouth", [(0.0, "open"), (t_break - 0.05, "ouch")])
rng = random.Random(5); junk = []
for i in range(7):
    if i < 3: o = make_key("kC%d" % i)
    else:
        o = empty("cC%d" % i); child(cyl((0, 0, 0), 0.13, 0.035, SILVER if i % 2 else COPPER, 32, (D2R(90), 0, 0)), o); child(torus((0, -0.02, 0), 0.095, 0.010, SILVER if i % 2 else COPPER, (D2R(90), 0, 0)), o)
    junk.append((o, rng.uniform(-0.45, 0.45), rng.uniform(0.35, 1.45), rng.uniform(0, 6.3), rng.uniform(3.5, 6.0), rng.uniform(-4, 4)))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    if t < CUT["S3b"]:
        u = t - CUT["S3"]; key(wc, f, (XC + 0.22 * math.sin(u * 4.6), -0.12, 0.92 + 0.34 * math.sin(u * 7.0)), (0, D2R(150) * math.sin(u * 3.4), 0))
    else:
        u = t - CUT["S3b"]; key(wc, f, (XC, -0.45, 0.98 + 0.02 * math.sin(u * 3.0)), (0, track(u, [(0.0, D2R(-25)), (max(t_break - CUT["S3b"], 0.2), D2R(6))]), 0))
    for o, x, zz, ph, sp, rs in junk:
        u = t - CUT["S3"]; dz = 0.26 * math.sin(u * sp + ph); dx = 0.13 * math.sin(u * sp * 0.7 + ph)
        if t >= CUT["S3b"]: x2 = x + (0.55 if x >= 0 else -0.55); key(o, f, (XC + x2 * 0.85 + dx, 0.02, zz + dz), (0, u * rs, 0))
        else: key(o, f, (XC + x + dx, -0.05 - 0.1 * math.sin(ph), zz + dz), (0, u * rs, 0))
CRACK = emat((0.02, 0.02, 0.03), 1.0, "crack")
def crack_line(pts, t):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        o = box(((x0 + x1) / 2, -0.20, (z0 + z1) / 2), (math.hypot(x1 - x0, z1 - z0) + 0.01, 0.006, 0.018), CRACK, (0, -math.atan2(z1 - z0, x1 - x0), 0)); child(o, wc); hide_show(o, t_show=t)
crack_line([(0.02, 0.0), (0.10, 0.13), (0.07, 0.20), (0.19, 0.26), (0.24, 0.36)], t_break - 0.05)
crack_line([(0.02, 0.0), (0.17, -0.05), (0.21, -0.16), (0.34, -0.20)], t_break)
crack_line([(0.02, 0.0), (-0.09, -0.09), (-0.20, -0.07), (-0.28, -0.22)], t_break + 0.05)
crack_line([(0.02, 0.0), (-0.06, 0.16), (-0.22, 0.24), (-0.25, 0.30)], t_break + 0.1)
# ---------------- set D: Levi's sews a snug pocket (S4), the watch slides in (S4b)
jd = jeans_front(XD, "jd"); pd, pdst, pdriv = watch_pocket(jd, "pd")
ts = CUT["S4"]
for f in range(1, N + 1):
    t = (f - 1) / FPS; key(pd, f, (track(t, [(ts, -1.7), (ts + 0.45, 0.0)]), track(t, [(ts, -0.35), (ts + 0.45, 0.0)]), 0.0), (0, track(t, [(ts, D2R(-30)), (ts + 0.45, 0.0)]), 0))
span = max(CUT["S4b"] - ts - 0.55, 0.45)
for i, o in enumerate(pdst): o.scale = (1.15, 1.0, 2.1); hide_show(o, t_show=ts + 0.45 + span * i / len(pdst))
for i, r in enumerate(pdriv): pop_in(r, ts + 0.55 + 0.25 * i, 2.2)
needle = empty("needle"); child(cyl((0, 0, 0.17), 0.016, 0.34, SILVER, 12), needle); child(torus((0, 0, 0.34), 0.028, 0.009, SILVER, (D2R(90), 0, 0)), needle)
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = max(0.0, min(1.0, (t - ts - 0.45) / span)); i = min(int(u * len(pdst)), len(pdst) - 1); p = pdst[i].location
    key(needle, f, (XD + p.x, p.y - 0.06, p.z + 0.02 + 0.07 * abs(math.sin(t * 17))), (0, D2R(35), 0))
needle.scale = (2.3,) * 3; vis_window(needle, ts + 0.45, CUT["S4b"] - 0.03)
wd, wdp = make_watch("wd")
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S4b"]
    key(wd, f, (XD, 0.035, track(u, [(0.0, 2.15), (0.45, 0.90), (0.65, 1.07), (0.85, 0.99)])), (0, track(u, [(0.0, D2R(25)), (0.45, D2R(-6)), (0.85, 0.0)]), 0))
hide_show(wd, t_show=CUT["S4b"])
face_track(wdp, "eyes", [(0.0, "open"), (CUT["S4b"] + 0.55, "happy")]); face_track(wdp, "mouth", [(0.0, "open"), (CUT["S4b"] + 0.55, "smile")])
wp, wpp = make_watch("wp", chain=False); wp.scale = (0.50,) * 3
face_track(wpp, "eyes", [(0.0, "open")]); face_track(wpp, "mouth", [(0.0, "open"), (CUT["S4"] + 0.9, "smile")])
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - ts
    key(wp, f, (XD + 0.02, -0.30, track(u, [(0.0, 2.0), (0.35, 1.12)]) + 0.04 * abs(math.sin(u * 7.0))), (0, D2R(-14) + D2R(5) * math.sin(u * 6.0), 0))
vis_window(wp, ts, CUT["S4b"] - 0.03)
# ---------------- set E: whole jeans, front (S5) and back (S5b)
def full_jeans(x0, name, back):
    g = empty(name, (x0, 0, 0)); P = lambda o: child(o, g)
    P(slab(name, [(-0.58, 2.05), (-0.70, 1.25), (-0.66, -0.3), (-0.12, -0.3), (0.0, 0.95), (0.12, -0.3), (0.66, -0.3), (0.70, 1.25), (0.58, 2.05)], 0.08, 0.20, DENIM, (0, 0, 0), 0.03))
    P(slab(name + "w", [(-0.59, 2.18), (-0.59, 2.0), (0.59, 2.0), (0.59, 2.18)], 0.04, 0.16, DENIM_P))
    stitches([(-0.56, 2.09), (0.56, 2.09)], 0.03, g)
    for bx in (-0.44, -0.15, 0.15, 0.44): P(box((bx, 0.01, 2.09), (0.055, 0.05, 0.22), DENIM_P, (0, 0, 0), 0.01))
    for sx in (-1, 1): stitches([(sx * 0.155, -0.24), (sx * 0.06, 0.55), (sx * 0.02, 0.95)], 0.07, g); stitches([(sx * 0.625, -0.24), (sx * 0.665, 1.25), (sx * 0.56, 1.98)], 0.07, g)
    if not back:
        stitches([(0.0, 2.0), (0.0, 1.45), (-0.06, 1.22)], 0.07, g)
        for sx in (-1, 1): stitches(bez((sx * 0.10, 1.98), (sx * 0.14, 1.52), (sx * 0.64, 1.56)), 0.07, g)
        P(cyl((0.0, 0.02, 2.09), 0.05, 0.04, COPPER, 24, (D2R(90), 0, 0)))
    return g
ef = full_jeans(XE, "ef", False)
tiny = empty("tiny"); child(tiny, ef); tiny.location = (-0.36, 0.0, 1.62)
child(slab("tp", [(-0.14, 0.14), (-0.14, -0.10), (0.0, -0.17), (0.14, -0.10), (0.14, 0.14)], 0.0, 0.05, DENIM_P), tiny)
stitches([(-0.13, 0.12), (-0.13, -0.09), (0.0, -0.15), (0.13, -0.09), (0.13, 0.12), (-0.13, 0.12)], -0.008, tiny, 0.035, 0.018, 0.012)
we, wep = make_watch("we", chain=False); we.scale = (0.34,) * 3; face_track(wep, "eyes", [(0.0, "open")]); face_track(wep, "mouth", [(0.0, "smile")])
ringm = emat((1.0, 0.95, 0.85), 1.7, "halo"); halo = torus((XE - 0.36, -0.03, 1.70), 0.31, 0.022, ringm, (D2R(90), 0, 0))
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S5"]
    key(we, f, (XE - 0.36, 0.02, 1.70 + 0.05 * math.sin(u * 6.0)), (0, D2R(8) * math.sin(u * 5.0), 0))
    k = 1.0 + 0.16 * math.sin(u * 8.0); halo.scale = (k, k, k); halo.keyframe_insert("scale", frame=f)
XB2 = XE + 6.0
plane(5.0, (XB2, 2.5, 1.0), emat((1.0, 0.035, 0.30), 1.6, "pink"))
eb = full_jeans(XB2, "eb", True)
stitches([(-0.62, 1.78), (0.0, 1.62), (0.62, 1.78)], 0.07, eb)
def back_pocket(sx):
    g = empty("bp%d" % sx); child(g, eb); g.location = (sx * 0.30, 0.0, 1.22)
    pts = [(-0.21, 0.25), (-0.21, -0.14), (0.0, -0.30), (0.21, -0.14), (0.21, 0.25)]
    child(slab("bps%d" % sx, pts, 0.0, 0.06, DENIM_P), g); stitches(pts + [pts[0]], -0.008, g, 0.045, 0.022, 0.014)
    for px in (-0.18, 0.18): child(sph((px, -0.012, 0.22), 0.028, COPPER, (1, 0.5, 1)), g)
    return g
back_pocket(-1); bp2 = back_pocket(1); pop_in(bp2, t_second + 0.15, 1.45)
ghost = empty("ghost"); child(ghost, eb); ghost.location = (0.30, -0.01, 1.22)
stitches([(-0.21, 0.25), (-0.21, -0.14), (0.0, -0.30), (0.21, -0.14), (0.21, 0.25), (-0.21, 0.25)], 0.0, ghost, 0.05, 0.05, 0.016, WHITE_E)
hide_show(ghost, t_hide=t_second + 0.15)
wk, wkp = make_watch("wk", chain=False); wk.scale = (0.36,) * 3
face_track(wkp, "eyes", [(0.0, "open")]); face_track(wkp, "mouth", [(0.0, "smile"), (t_second + 0.15, "open")])
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S5b"]
    key(wk, f, (XB2, -0.12, 0.99 + 0.07 * abs(math.sin(u * 6.0))), (0, D2R(10) * math.sin(u * 5.0), 0))
vis_window(wk, CUT["S5b"], CUT["S6"] - 0.03)
dj = full_jeans(XB + 0.66, "dj", False); dj.scale = (0.30,) * 3; dj.location = (XB + 0.66, 0.75, 0.62)
box((XB + 0.66, 0.82, 0.60), (0.05, 0.05, 1.45), WOOD); box((XB + 0.66, 0.80, 1.30), (0.52, 0.04, 0.04), WOOD)
for f in range(1, N + 1):
    t = (f - 1) / FPS; key(dj, f, (XB + 0.66, 0.75, 0.62), (0, D2R(5) * math.sin(t * 3.2), 0))
# ---------------- set F: the lonely coin (gag)
jf = jeans_front(XF, "jf"); watch_pocket(jf, "pf")
coin = empty("coin"); P = lambda o: child(o, coin)
P(cyl((0, 0, 0), 0.34, 0.09, SILVER, 56, (D2R(90), 0, 0))); P(torus((0, -0.047, 0), 0.30, 0.024, SILVER, (D2R(90), 0, 0)))
for sx in (-1, 1):
    P(sph((sx * 0.11, -0.055, 0.08), 0.085, EYEW, (1, 0.4, 1.15))); P(sph((sx * 0.10, -0.095, 0.052), 0.047, INK, (1, 0.4, 1.0)))
    P(sph((sx * 0.085, -0.115, 0.072), 0.013, EYEW)); P(box((sx * 0.12, -0.062, 0.205), (0.12, 0.012, 0.026), INK, (0, D2R(-20 * sx), 0)))
for k in range(9):
    a = D2R(40 + k * 12.5); P(sph((0.09 * math.cos(a), -0.052, -0.17 + 0.075 * math.sin(a)), 0.017, INK))
P(sph((0.16, -0.075, -0.04), 0.030, emat((0.35, 0.75, 1.0), 1.4, "tear"), (0.8, 0.5, 1.3)))
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S6"]; key(coin, f, (XF, 0.035, 1.07 + 0.02 * math.sin(u * 3.0)), (0, D2R(7) * math.sin(u * 2.2), 0))
weed = empty("weed"); rng = random.Random(9)
for i in range(16):
    child(torus((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)), rng.uniform(0.11, 0.19), 0.008, WEED, (rng.uniform(0, 3.1), rng.uniform(0, 3.1), rng.uniform(0, 3.1))), weed)
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - CUT["S6"]; key(weed, f, (XF - 0.95 + u * 0.80, -0.35, 1.48 + 0.11 * abs(math.sin(u * 6.0))), (0, u * 5.5, 0))
# ------------------------------------------------ cameras
def cam_a0(): return (0.0, -2.62, 1.14), (0.0, 0.0, 1.08)
def camA(t, u):
    p, a = cam_a0(); return tuple(lerp(p, (0.0, -2.45, 1.14), u)), a
def camAb(t, u): return tuple(lerp((0.75, -2.40, 1.38), (0.50, -2.22, 1.28), u)), tuple(lerp((0.08, 0, 0.95), (0.03, 0, 0.98), u))
def camB(t, u):  return tuple(lerp((XB - 0.25, -2.55, 0.72), (XB - 0.05, -2.25, 0.70), u)), (XB, 0, 0.53)
def camBb(t, u): return tuple(lerp((XB + 0.35, -3.45, 1.05), (XB + 0.1, -3.15, 0.92), u)), (XB, 0, 0.40)
def camC(t, u):  return tuple(lerp((XC + 0.25, -3.0, 0.86), (XC, -2.75, 0.86), u)), (XC, 0, 0.74)
def camCb(t, u): return tuple(lerp((XC - 0.12, -2.25, 0.98), (XC, -1.90, 1.0), u)), (XC, -0.45, 0.98)
def camD(t, u):  return tuple(lerp((XD - 0.75, -2.15, 1.05), (XD - 0.45, -1.90, 0.90), u)), (XD - 0.04, 0, 0.52)
def camDb(t, u): return tuple(lerp((XD + 0.35, -2.65, 1.12), (XD + 0.1, -2.30, 1.08), u)), (XD, 0, 1.0)
def camE(t, u):  return tuple(lerp((XE - 0.20, -2.9, 1.55), (XE - 0.34, -1.95, 1.68), u)), tuple(lerp((XE - 0.18, 0, 1.45), (XE - 0.33, 0, 1.60), u))
def camEb(t, u): return tuple(lerp((XB2 + 0.15, -3.45, 1.35), (XB2, -3.05, 1.30), u)), (XB2, 0, 1.24)
def camF(t, u):  return tuple(lerp((XF + 0.2, -2.7, 1.10), (XF, -2.15, 1.02), u)), (XF, 0, 0.96)
def camG(t, u):
    p0, a0 = cam_a0(); p1 = tuple(a0[i] + (p0[i] - a0[i]) * 1.035 for i in range(3))      # cancels the assembler's 1.035 drift zoom: last frame = frame 0
    return tuple(lerp((0.30, -3.15, 1.20), p1, u)), a0
SH = {"S1": (camA, 35), "S1b": (camAb, 35), "S2": (camB, 35), "S2b": (camBb, 35), "S3": (camC, 35), "S3b": (camCb, 35), "S4": (camD, 35), "S4b": (camDb, 35),
      "S5": (camE, 35), "S5b": (camEb, 35), "S6": (camF, 35), "S7": (camG, 35)}
def cam_shot(name):
    fn, ln = SH[name]; a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = ln
    cam = bpy.data.objects.new(name, cd); link(cam); aim = empty(name + "_aim")
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        t = (f - 1) / FPS; u = ease((f - a) / max(b - a, 1)); p, ai = fn(t, u); cam.location = Vector(p); cam.keyframe_insert("location", frame=f); aim.location = Vector(ai); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
    return cam
CAMS = {n: cam_shot(n) for n in ORDER}
# ------------------------------------------------ plates (camera space: always on screen, never behind the hero)
PD = 0.9                                                                  # distance in front of the lens
def plate(shot, lines, t0, t1, y_frac, mats, max_w=0.74, line_h=0.052, pop=True):
    """lines = list of strings; y_frac = screen height of the block centre measured from the top"""
    cam = CAMS[shot]; lens = SH[shot][1]; hh = PD * 18.0 / lens; hw = PD * 10.125 / lens
    a, b = SHOT[shot]; f0 = max(a, fr(t0)); f1 = min(b, fr(t1))
    if f1 <= f0: return
    g = empty("pl_%s_%d" % (shot, f0)); g.parent = cam; g.location = (0, (0.5 - y_frac) * 2 * hh, -PD)
    lh = line_h * 2 * hh; objs = []; widest = 0.0
    for i, txt in enumerate(lines):
        cu = bpy.data.curves.new("q", "FONT"); cu.body = txt; cu.size = lh; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.offset = lh * 0.018
        ob = bpy.data.objects.new("q", cu); link(ob); cu.materials.append(mats[i]); objs.append(ob)
    bpy.context.view_layer.update(); widest = max(o.dimensions.x for o in objs)
    k = min(1.0, max_w * 2 * hw / max(widest, 1e-6)); step = lh * 1.12 * k
    for i, ob in enumerate(objs):
        ob.data.size = lh * k; ob.data.offset = lh * k * 0.018; ob.parent = g; ob.location = (0, step * ((len(lines) - 1) / 2 - i), 0.001)
    bw = min(widest * k + 0.09 * hw * 2, 0.90 * 2 * hw); bh = step * len(lines) + lh * 0.45 * k
    bg = box((0, 0, -0.004), (bw, bh, 0.002), PLATE, (0, 0, 0), 0.0); bg.parent = g
    md = bg.modifiers.new("bev", "BEVEL"); md.width = bh * 0.22; md.segments = 4; md.affect = "VERTICES" if False else "EDGES"
    keys = [(1, 0.001), (max(1, f0 - 1), 0.001)] + ([(f0, 0.6), (f0 + 3, 1.12), (f0 + 6, 1.0)] if pop and f0 > 1 else [(f0, 1.0)]) + [(f1, 1.0), (f1 + 1, 0.001)]
    seen = {}
    for f, v in keys: seen[f] = v
    for f in sorted(seen): g.scale = (seen[f],) * 3; g.keyframe_insert("scale", frame=f)
Q = ["WHY DO JEANS HAVE", "A TINY POCKET?"]
plate("S1", Q, 0.0, END_T, 0.135, [WTXT, YTXT], 0.80, 0.050, pop=False)
plate("S1b", Q, 0.0, END_T, 0.135, [WTXT, YTXT], 0.80, 0.050, pop=False)
plate("S1", ["FOR A WATCH!"], t_in, END_T, 0.218, [GTXT], 0.66, 0.052)
plate("S1b", ["FOR A WATCH!"], 0.0, END_T, 0.218, [GTXT], 0.66, 0.052, pop=False)
plate("S2", ["1870s"], CUT["S2"] + 0.1, END_T, 0.10, [YTXT], 0.55, 0.075)
plate("S3b", ["CRACK!"], t_break - 0.05, END_T, 0.17, [RTXT], 0.62, 0.075)
plate("S4b", ["SNUG FIT"], CUT["S4b"] + 0.5, END_T, 0.17, [GTXT], 0.6, 0.062)
plate("S5b", ["DECADES LATER"], t_second + 0.15, END_T, 0.17, [YTXT], 0.74, 0.060)
plate("S7", Q, 0.0, END_T, 0.135, [WTXT, YTXT], 0.80, 0.050, pop=False)
s.frame_start, s.frame_end = 1, N
print("BUILD_DONE", round(time.time() - _T0, 1), "objects", len(bpy.data.objects), flush=True)
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        _a = time.time(); s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True); print("STILL", f, round(time.time() - _a, 1), flush=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
