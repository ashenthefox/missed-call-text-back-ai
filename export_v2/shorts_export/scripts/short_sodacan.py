"""Short (ShoeBilly 12:30 ET slot, 2026-12-23): why do soda cans have a concave bottom? Everyday Object Secrets #4. Bet SB-1.
Fully procedural. Hero = a soda can with a face. Frame 0: the can WITHOUT the dent (bloated, rocking). usage: short_sodacan.py plan | stills <out> <w> <h> <spp> <frames..> | anim ..."""
import sys, os, json, math, re, random, time
_T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "sodacan_vo")
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3):
    a = T[line]["start"] - 0.05
    for x in WD:
        if norm(x["w"]) == c and a - 1e-6 <= x["s"] <= T[line]["end"] + 0.3: return x["s"]
    print("word fallback", line, c); return T[line]["start"] + dflt
END_T = T["end"]["end"] + 0.85; N = fr(END_T)
t_your = W_("hook", "your", 1.1); t_bulge = W_("hook", "bulge", 2.2)
t_snap = W_("b1", "snap", 0.3); t_stands = W_("b1", "stands", 1.8)
t_dam = W_("b2", "dam", 2.6); t_ninety = W_("b3", "ninety", 0.9); t_flat = W_("b4", "flat", 1.4)
t_shake = W_("b5", "shake", 0.6); t_or = W_("end", "or", 1.2)
RAW = [("S1", 0.0), ("S1b", max(t_your - 0.05, 1.45)), ("S2", T["b1"]["start"] - 0.08), ("S2b", t_stands - 0.12),
       ("S3", T["b2"]["start"] - 0.08), ("S3b", t_dam - 0.55), ("S4", T["b3"]["start"] - 0.08), ("S4b", t_ninety - 0.08),
       ("S5", T["b4"]["start"] - 0.08), ("S5b", t_flat - 0.45), ("S6", T["b5"]["start"] - 0.08), ("S6b", t_shake + 0.10),
       ("S7", T["end"]["start"] - 0.08), ("S7b", t_or - 0.08)]
CUTS = []; _prev = -1.0
for n, t in RAW:
    t = t if _prev < 0 else max(t, _prev + 0.75); CUTS.append((n, t)); _prev = t
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}
for i, n in enumerate(ORDER):
    SHOT[n] = (fr(CUT[n]), (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N)
t_ans = max(t_bulge - 0.1, CUT["S1b"] + 0.1)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    print("t_snap", round(t_snap, 2), "t_ans", round(t_ans, 2))
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": [t_snap + 0.5, t_flat + 0.1, CUT["S7"] + 0.15],
               "nums": [t_ans, t_snap + 0.12, CUT["S4"] + 0.42, t_ninety + 0.05],
               "zoom": [[t_snap + 0.12, 0.16, 1.05], [CUT["S4"] + 0.42, 0.16, 1.10], [t_shake + 0.15, 0.16, 1.07]], "shake": [], "whip": [n for n in ORDER[1:] if n not in ("S2b",)],
               "boom": T["end"]["end"] - 0.15, "cuts": [SHOT[n][0] for n in ORDER], "demo": [round(t_snap - 0.3, 2), 2.4]}, open("out/ssodacan_meta.json", "w")); sys.exit()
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
def plane(size, loc, mat):
    build = lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2.0)
    o = _obj(("plane", size), mat, build); o.location = loc; o.rotation_euler = (D2R(90), 0, 0); return o
def face_track(parts, kind, pts):
    """pts = [(time, state)], switches the visible eyes/mouth variant at each time"""
    for name, o in parts[kind].items():
        keys = []
        for t, st in pts:
            f = max(1, fr(t)); k = 1.0 if st == name else 0.001
            if keys: keys.append((f - 1, keys[-1][1]))
            keys.append((f, k))
        key_scale(o, keys)
# ------------------------------------------------ extra materials
ALU = pbr("alu", (0.78, 0.80, 0.86), 0.26, 1.0, 0.03)
ALU_D = pbr("aluD", (0.50, 0.53, 0.62), 0.34, 1.0, 0.03)
IRON = pbr("iron", (0.045, 0.05, 0.07), 0.42, 0.8)
CONC = pbr("conc", (0.55, 0.50, 0.42), 0.85, 0.0, 0.06)
WATER = pbr("water", (0.0, 0.25, 0.95), 0.12, 0.0, 0.35)
FOAM = pbr("foam", (0.85, 0.95, 1.0), 0.4, 0.0, 0.6)
SODA = pbr("soda", (1.0, 0.27, 0.0), 0.25, 0.0, 0.30)
GLOWG = emat((1.0, 0.62, 0.0), 2.2, "glowg")
ARROW = emat((1.0, 0.92, 0.05), 1.5, "arrow")
SICK = pbr("sick", (0.20, 0.85, 0.10), 0.5, 0.0, 0.35)
def noise_bump(m, scale=60.0, strength=0.15):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return m
noise_bump(CONC, 25.0, 0.6); noise_bump(IRON, 45.0, 0.4)
def brushed(m):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 40.0)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7; mr.inputs["To Min"].default_value = 0.15; mr.inputs["To Max"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
brushed(ALU); brushed(ALU_D)
ALU_B = pbr("aluB", (0.86, 0.88, 0.93), 0.42, 0.85, 0.07)
def label_mat():
    """invented label: electric blue, yellow bubbles low down, a wavy orange band. No brand."""
    m = pbr("label", (0.0, 0.11, 0.85), 0.28, 0.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sep.outputs["X"], at.inputs[0]); nt.links.new(sep.outputs["Y"], at.inputs[1])
    def M(op, a, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    wave = M("ADD", M("MULTIPLY", M("SINE", M("MULTIPLY", at.outputs[0], 5.0)), 0.045), 0.36)
    band = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", sep.outputs["Z"], wave)), 0.075)
    edge = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", sep.outputs["Z"], M("ADD", wave, 0.11))), 0.020)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    dots = M("MULTIPLY", M("LESS_THAN", vo.outputs["Distance"], 0.28), M("GREATER_THAN", sep.outputs["Z"], 9.0))
    def mix(fac, c1, c2):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(fac, mx.inputs[0])
        if isinstance(c1, tuple): mx.inputs[6].default_value = (*c1, 1)
        else: nt.links.new(c1, mx.inputs[6])
        mx.inputs[7].default_value = (*c2, 1); return mx.outputs[2]
    col = mix(band, (0.0, 0.11, 0.85), (1.0, 0.30, 0.0)); col = mix(edge, col, (1.0, 0.85, 0.0)); col = mix(dots, col, (1.0, 0.85, 0.05))
    nt.links.new(col, b.inputs["Base Color"]); nt.links.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.10; return m
LABEL = label_mat()
# ------------------------------------------------ lathe: the can
R = 0.50
RS = [0.0, 0.05, 0.10, 0.15, 0.20, 0.24, 0.28, 0.31, 0.34, 0.37, 0.40, 0.44, 0.48]
DOME_Z = [0.175, 0.172, 0.163, 0.147, 0.123, 0.100, 0.074, 0.050, 0.025, 0.0, 0.0, 0.028, 0.088]
def bulge_z(r): return 0.242 - math.sqrt(max(0.2520 - r * r, 0.0))
BULGE_Z = [bulge_z(r) for r in RS[:12]] + [0.085]
UPPER = [(0.50, 0.16), (0.50, 0.26), (0.50, 0.55), (0.50, 0.85), (0.50, 1.10), (0.50, 1.18), (0.485, 1.23), (0.45, 1.29), (0.41, 1.34), (0.40, 1.37), (0.425, 1.385), (0.425, 1.41), (0.39, 1.41), (0.37, 1.37), (0.20, 1.355), (0.0, 1.355)]
DOME = list(zip(RS, DOME_Z)) + UPPER
BULGE = list(zip(RS, BULGE_Z)) + UPPER
def lathe(name, prof, mats, matf, segs=64, a0=0.0, a1=2 * math.pi, skip=None):
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; na = segs if full else segs + 1
    bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / segs), r * math.sin(a0 + (a1 - a0) * i / segs), zz)) for i in range(na)] for r, zz in prof]
    for k in range(len(prof) - 1):
        for i in range(segs):
            j = (i + 1) % na
            if skip and skip((prof[k][1] + prof[k + 1][1]) / 2, a0 + (a1 - a0) * (i + 0.5) / segs): continue
            f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i])); f.material_index = matf(k); f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o); md = o.modifiers.new("es", "EDGE_SPLIT"); md.split_angle = D2R(48); return o
def can_mat_index(k):
    zz = (DOME[k][1] + DOME[k + 1][1]) / 2
    return 1 if (0.16 <= zz <= 1.18 and k >= len(RS)) else 0
GOLDD = pbr("goldd", (1.0, 0.58, 0.0), 0.30, 0.55, 0.40)
def _hollow(m):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.37
    rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position = 0.0; el[0].color = (0.05, 0.008, 0.0, 1); el[1].position = 1.0; el[1].color = (1.0, 0.70, 0.05, 1)
    mid = rp.color_ramp.elements.new(0.62); mid.color = (0.42, 0.13, 0.0, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["X"], cb.inputs["X"]); nt.links.new(sep.outputs["Y"], cb.inputs["Y"])
    nt.links.new(cb.outputs[0], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"]); nt.links.new(rp.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.35
GOLDH = pbr("goldh", (1.0, 0.6, 0.0), 0.45, 0.25, 0.3); _hollow(GOLDH)
def make_can(name, morph=False, tab=True, gold=False):
    """local: foot ring at z=0, top at 1.41, faces -y. returns (object, shape_key or None, tab empty)"""
    prof = [(r, zz * 1.7 if k < 9 else zz) for k, (r, zz) in enumerate(DOME)] if gold else DOME
    o = lathe(name, prof, [ALU, LABEL, GOLDH if gold else ALU_B], lambda k: 2 if k < (9 if gold else len(RS) - 1) else can_mat_index(k)); kb = None
    if gold: child(torus((0, 0, 0.004), 0.385, 0.030, ALU), o)
    if morph:
        o.shape_key_add(name="Basis"); kb = o.shape_key_add(name="bulge")
        nv = 64
        for k, (r, zz) in enumerate(BULGE):
            for i in range(nv):
                a = 2 * math.pi * i / nv; kb.data[k * nv + i].co = (r * math.cos(a), r * math.sin(a), zz)
        kb.value = 0.0
    tb = None
    if tab:
        tb = empty(name + "_tab", (0, -0.08, 1.375)); child(tb, o)
        child(torus((0, -0.08, 0), 0.085, 0.022, ALU_D), tb); child(box((0, 0.03, 0.0), (0.09, 0.14, 0.02), ALU_D, (0, 0, 0), 0.008), tb)
    return o, kb, tb
def morph_keys(kb, pts):
    for t, v in pts: kb.value = v; kb.keyframe_insert("value", frame=max(1, fr(t)))
# ------------------------------------------------ face (authored facing -y on a cylinder of radius rad)
def make_face(parent, name, zc=0.86, rad=R, k=1.0):
    g = empty(name, (0, 0, zc)); child(g, parent); parts = {"eyes": {}, "mouth": {}}
    def Y(x, off): return -math.sqrt(max(rad * rad - x * x, 0.01)) - off if rad < 5 else -off
    for n in ("open", "happy", "x", "smug"): parts["eyes"][n] = empty(name + "_e" + n); child(parts["eyes"][n], g)
    for n in ("smile", "open", "ouch", "grin", "sick"): parts["mouth"][n] = empty(name + "_m" + n); child(parts["mouth"][n], g)
    E, Mo = parts["eyes"], parts["mouth"]
    for sx in (-1, 1):
        ex = sx * 0.165 * k; ey = Y(ex, 0.0)
        for st in ("open", "smug"):
            child(sph((ex, ey, 0.06), 0.135 * k, EYEW, (1, 0.45, 1.12)), E[st])
            child(sph((ex - sx * 0.018 * k, ey - 0.062 * k, 0.045 if st == "open" else 0.02), 0.072 * k, INK, (1, 0.45, 1.1)), E[st])
            child(sph((ex - sx * 0.018 * k + 0.028 * k, ey - 0.098 * k, 0.085 if st == "open" else 0.05), 0.022 * k, EYEW), E[st])
        child(box((ex, ey - 0.085 * k, 0.135 * k), (0.29 * k, 0.04, 0.10 * k), LABEL, (0, D2R(-7 * sx), 0), 0.02), E["smug"])
        child(box((ex, ey - 0.108 * k, 0.082 * k), (0.29 * k, 0.012, 0.028 * k), INK, (0, D2R(-7 * sx), 0)), E["smug"])
        for i in range(9):
            a = D2R(15 + i * 18.75); child(sph((ex - 0.105 * k * math.cos(a), ey - 0.02, 0.02 + 0.09 * k * math.sin(a)), 0.028 * k, INK), E["happy"])
        for sg in (-1, 1): child(box((ex, ey - 0.02, 0.06), (0.22 * k, 0.016, 0.048 * k), INK, (0, D2R(40 * sg), 0)), E["x"])
        child(box((ex * 1.05, Y(ex, 0.03), 0.265 * k), (0.17 * k, 0.02, 0.042 * k), INK, (0, D2R(17 * sx), 0), 0.01), g)
        child(sph((sx * 0.30 * k, Y(sx * 0.30 * k, -0.005), -0.10 * k), 0.062 * k, CHEEK, (1, 0.3, 0.7)), g)
    for i in range(13):
        a = D2R(203 + i * 11.2); x = 0.15 * k * math.cos(a); child(sph((x, Y(x, 0.005), -0.09 * k + 0.12 * k * math.sin(a)), 0.028 * k, INK), Mo["smile"])
    child(sph((0, Y(0, -0.012), -0.19 * k), 0.125 * k, INK, (1.0, 0.3, 0.92)), Mo["open"]); child(sph((0, Y(0, 0.02), -0.25 * k), 0.066 * k, TONGUE, (1.15, 0.3, 0.55)), Mo["open"])
    child(sph((0, Y(0, -0.012), -0.17 * k), 0.15 * k, INK, (1.15, 0.28, 0.62)), Mo["grin"]); child(box((0, Y(0, 0.035), -0.12 * k), (0.25 * k, 0.015, 0.05 * k), EYEW, (0, 0, 0), 0.008), Mo["grin"])
    for i in range(6):
        x = (-0.15 + i * 0.06) * k; child(box((x, Y(x, 0.012), -0.18 * k + (0.024 if i % 2 else -0.024) * k), (0.085 * k, 0.015, 0.034 * k), INK, (0, D2R(-38 if i % 2 == 0 else 38), 0)), Mo["ouch"])
    for i in range(17):
        x = (-0.17 + i * 0.021) * k; child(sph((x, Y(x, 0.008), -0.18 * k + 0.033 * k * math.sin(i * 1.15)), 0.025 * k, INK), Mo["sick"])
    for sx in (-1, 1): child(sph((sx * 0.29 * k, Y(sx * 0.29 * k, 0.0), -0.09 * k), 0.085 * k, SICK, (1, 0.3, 0.75)), Mo["sick"])
    return g, parts
def face(parts, eyes, mouth): face_track(parts, "eyes", eyes); face_track(parts, "mouth", mouth)
def animate(o, fn, t0=0.0, t1=None):
    """fn(t) -> (loc, rot)"""
    a = max(1, fr(t0)); b = N if t1 is None else min(N, fr(t1))
    for f in range(a, b + 1):
        loc, rot = fn((f - 1) / FPS); key(o, f, loc, rot)
# ------------------------------------------------ sets
def gradient(x0, lo, hi, z1=2.6, strength=1.0):
    m = bpy.data.materials.new("g%d" % int(x0)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    ge = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.3; mr.inputs["From Max"].default_value = z1
    rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].color = (*lo, 1); el[1].color = (*hi, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength; om = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ge.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], om.inputs[0])
    return plane(36, (x0, 3.2, 1.0), m)
def checker_floor(x0, c1, c2, scale=2.6):
    m = pbr("fl%d" % int(x0), c1, 0.55, 0.0, 0.05); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.03, 0.03, 0.03)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"]); nt.links.new(ck.outputs["Color"], b.inputs["Emission Color"]); noise_bump(m, 30.0, 0.2)
    return box((x0, 0.0, -0.10), (30.0, 5.6, 0.2), m)
XA, XB, XC, XD, XE, XF, XG, XH = [40.0 * i for i in range(8)]
for x0 in (XA, XB, XC, XD, XE, XF, XG, XH):
    lamp((x0 - 1.7, -2.3, 2.9), 75, (1.0, 0.93, 0.82), 2.0, (D2R(50), 0, D2R(-35))); lamp((x0 + 1.9, -1.7, 1.5), 40, (0.80, 0.9, 1.0), 2.0, (D2R(75), 0, D2R(48)))
    lamp((x0 + 0.3, 1.6, 3.0), 65, (1.0, 0.85, 0.7), 1.4, (D2R(-45), 0, 0))
gradient(XA, (1.0, 0.36, 0.0), (0.62, 0.0, 0.16)); checker_floor(XA, (0.0, 0.42, 0.36), (0.55, 0.92, 0.75))
gradient(XB, (0.62, 0.05, 0.90), (0.07, 0.0, 0.40)); checker_floor(XB, (1.0, 0.52, 0.0), (1.0, 0.78, 0.18))
gradient(XC, (0.0, 0.62, 0.50), (0.0, 0.14, 0.24))
gradient(XD, (1.0, 0.55, 0.0), (0.85, 0.20, 0.0)); checker_floor(XD, (0.42, 0.18, 0.03), (0.55, 0.27, 0.05), 3.0)
gradient(XE, (1.0, 0.07, 0.04), (0.30, 0.0, 0.10)); checker_floor(XE, (0.04, 0.05, 0.30), (0.10, 0.14, 0.62))
gradient(XF, (0.30, 0.80, 0.02), (0.0, 0.25, 0.07)); checker_floor(XF, (0.40, 0.08, 0.40), (0.75, 0.22, 0.65))
gradient(XG, (0.55, 0.85, 0.0), (0.12, 0.30, 0.0)); checker_floor(XG, (0.30, 0.02, 0.55), (0.55, 0.16, 0.85))
gradient(XH, (0.0, 0.55, 1.0), (0.0, 0.08, 0.50)); checker_floor(XH, (1.0, 0.16, 0.05), (1.0, 0.55, 0.30))
def sparkle(x, y, z_, n, rad, length, mat=None, name="sp"):
    g = empty(name, (x, y, z_))
    for i in range(n):
        a = 2 * math.pi * i / n; child(box((rad * math.cos(a), 0, rad * math.sin(a)), (length, 0.01, 0.034), mat or WHITE_E, (0, -a, 0)), g)
    return g
def burst(g, t, dur=0.35):
    f = fr(t); key_scale(g, [(1, 0.001), (max(1, f - 1), 0.001), (f, 0.55), (f + 3, 1.15), (f + int(dur * FPS), 1.3), (f + int(dur * FPS) + 1, 0.001)])
# ---------------- set A: frame 0, S1, S1b and the final loop (same objects)
RB, PZ = 0.502, 0.242
def bloated(name, x0, gold=False):
    rock = empty(name + "_rock", (x0, 0, RB))
    can, kb, tb = make_can(name, morph=True, gold=gold); child(can, rock); can.location = (0, 0, -PZ); kb.value = 1.0
    fg, fp = make_face(can, name + "_face", 0.88)
    return rock, can, fp
F0 = os.environ.get("F0", "b")
rockA, canA, fpA = bloated("A", XA)
TH0 = D2R({"a": -24, "b": 30, "c": -15}[F0]); TX0 = D2R({"a": 0, "b": 0, "c": 22}[F0]); PER = 1.25
def th_a(t):
    if t < CUT["S2"]:
        return TH0 * (1.0 + 0.32 * seg(t, CUT["S1b"] - 0.05, CUT["S1b"] + 0.25)) * math.cos(2 * math.pi * t / PER), TX0 * max(0.0, math.cos(math.pi * min(t / 1.6, 0.5)))
    d = END_T - t; return TH0 * math.cos(2 * math.pi * d / PER), TX0 * ease(1.0 - min(d / 0.9, 1.0))
def pose_a(t):
    th, tx = th_a(t); return (XA + RB * th * 0.22, 0.0, RB), (tx, th, 0.0)
animate(rockA, pose_a)
_bd = gradient(XA, (0.0, 0.62, 1.0), (0.02, 0.02, 0.45)); _bd.location = (XA, 3.1, 1.0); vis_window(_bd, CUT["S1b"], CUT["S2"] - 0.02)
face(fpA, [(0.0, "open"), (CUT["S1b"] + 0.55, "x"), (CUT["S1b"] + 1.35, "open"), (CUT["S7b"], "open")], [(0.0, "open"), (CUT["S1b"] + 0.55, "ouch"), (CUT["S1b"] + 1.35, "open"), (CUT["S7b"], "open")])
speed = empty("speed", (XA, -0.3, 0.0))
for sx, zz, ln, ang in ((0.66, 1.62, 0.30, 35), (0.80, 1.33, 0.36, 22), (0.84, 1.02, 0.26, 8), (0.55, 1.88, 0.22, 50)):
    child(box((sx, 0, zz), (0.032, 0.01, ln), WHITE_E, (0, D2R(ang), 0)), speed)
def speed_pose(t):
    th, _ = th_a(t); sg = 1.0 if th < 0 else -1.0
    return (XA + RB * th * 0.22, -0.3, 0.0), (0, 0, 0 if sg > 0 else math.pi)
animate(speed, speed_pose)
# drops of fizz flicked off the top while it rocks
rng = random.Random(3); FLECK = []
for i in range(14):
    o = sph((XA, -0.2, 1.7), rng.uniform(0.018, 0.038), FOAM, (1, 1, 1), 10, 6); FLECK.append((o, rng.uniform(-1, 1), rng.uniform(0.2, 1.0), rng.uniform(0, 0.7)))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for o, vx, vz, ph in FLECK:
        u = ((t + ph) % 0.7) / 0.7; th, _ = th_a(t)
        key(o, f, (XA + RB * th * 0.22 + 1.5 * math.sin(th) + vx * u * 0.55, -0.25, 1.55 + vz * u * 0.5 - u * u * 0.45))
# ---------------- set B: the dent snaps back in (S2), stands firm (S2b)
rockB, canB, fpB = bloated("B", XB, True)
tpop = t_snap + 0.12
def pose_b(t):
    if t >= CUT["S2b"]:
        u = t - CUT["S2b"]; k = ease(u / 0.32)
        return (XB, 0.0, PZ + 0.98 * k + 0.05 * math.sin(u * 6.0)), (D2R(-31) * k, D2R(6) * math.sin(u * 5.0), 0)
    if t < tpop:
        u = t - CUT["S2"]; th = D2R(20) * math.cos(u * 6.0)
        return (XB + RB * th * 0.5, 0.0, RB), (0, th, 0)
    u = t - tpop; hop = max(0.0, math.sin(min(u / 0.42, 1.0) * math.pi)) * 0.28
    z_ = PZ + hop + (RB - PZ) * max(0.0, 1 - u / 0.14); tx = D2R(-30) * math.sin(min(u / 0.55, 1.0) * math.pi)
    th = D2R(7) * math.exp(-u * 3.0) * math.sin(u * 18.0)
    return (XB, 0.0, z_), (tx, th, 0)
animate(rockB, pose_b, CUT["S2"], CUT["S3"])
kbB = canB.data.shape_keys.key_blocks["bulge"]
morph_keys(kbB, [(0.0, 1.0), (tpop - 0.02, 1.0), (tpop + 0.07, -0.12), (tpop + 0.20, 0.0)])
face(fpB, [(0.0, "open"), (tpop, "happy"), (CUT["S2b"], "smug")], [(0.0, "ouch"), (tpop, "open"), (CUT["S2b"], "grin")])
def tube(pts, rad, mat, y=0.0, parent=None):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        o = cyl(((x0 + x1) / 2, y, (z0 + z1) / 2), rad, math.hypot(x1 - x0, z1 - z0) + rad * 0.6, mat, 16, (0, math.atan2(x1 - x0, z1 - z0), 0))
        if parent: child(o, parent)
def xray(name, prof, mat, t0, t1):
    g = empty(name, (0, -0.56, -PZ)); child(g, rockB)
    pts = [(-x, zz) for x, zz in prof[1:10][::-1]] + list(prof[:10])
    tube(pts, 0.034, mat, 0.0, g)
    for o in g.children: vis_window(o, t0, t1)
xray("xU", list(zip(RS, BULGE_Z)), RTXT, CUT["S2"] + 0.05, tpop)
xray("xA", list(zip(RS, DOME_Z)), WHITE_E, tpop + 0.05, CUT["S2b"] - 0.03)
ringB = torus((XB, 0.0, 0.04), 0.62, 0.035, GLOWG); burst(ringB, tpop + 0.38, 0.6)
popB = sparkle(XB, -0.55, 0.30, 12, 0.66, 0.24, ARROW, "popB"); burst(popB, tpop, 0.35)
shine = [sparkle(XB + sx, -0.3, zz, 8, 0.10, 0.09, WHITE_E, "sh%d" % i) for i, (sx, zz) in enumerate(((-0.78, 1.35), (0.80, 1.05), (0.66, 1.66)))]
for i, g in enumerate(shine): pop_in(g, CUT["S2b"] + 0.1 + i * 0.22, 1.5)
# ---------------- set C: cutaway, the fizz pushes on the curve (S3)
SC = 1.12
cc = empty("cc", (XC, 0, 0.02)); cc.scale = (SC,) * 3
back = lathe("cback", DOME, [ALU_D], lambda k: 0, 48, 0.0, math.pi); child(back, cc)
prof_in = [(r * 0.955, zz + 0.028) for r, zz in DOME[:len(RS) + 6]]
poly = [(x, zz) for x, zz in prof_in] + [(0.47, 1.14), (-0.47, 1.14)] + [(-x, zz) for x, zz in prof_in[::-1]][:-1]
liq = slab("liq", poly, 0.0, 0.05, SODA, (0, 0, 0), 0.0); child(liq, cc)
full_outline = DOME[len(RS) - 4:-2]
for sg in (1, -1): tube([(sg * x, zz) for x, zz in full_outline], 0.026, ALU, -0.02, cc)
tube([(-0.39, 1.41), (0.39, 1.41)], 0.028, ALU, -0.02, cc)
domepts = [(-x, zz) for x, zz in DOME[:11][::-1]] + [(x, zz) for x, zz in DOME[1:11]]
tube(domepts, 0.040, GLOWG, -0.05, cc)
fgc, fpc = make_face(cc, "facec", 1.00, 9.0, 0.85); fgc.location = (0, -0.05, 1.00)
face(fpc, [(0.0, "open"), (T["b2"]["start"] + 0.9, "smug")], [(0.0, "open"), (T["b2"]["start"] + 0.9, "grin")])
def arrow(name, mat=ARROW, s_=1.0):
    g = empty(name); child(box((0, 0, 0.14 * s_), (0.07 * s_, 0.05, 0.22 * s_), mat), g)
    child(slab(name + "h", [(-0.11 * s_, 0.04 * s_), (0.0, -0.11 * s_), (0.11 * s_, 0.04 * s_)], -0.03, 0.03, mat, (0, 0, 0), 0.0), g); return g
arrs = [arrow("ar%d" % i, WHITE_E, 1.15) for i in range(3)]
for i, a in enumerate(arrs):
    child(a, cc)
    animate(a, lambda t, i=i: (((i - 1) * 0.24, -0.09, 0.29 + [0.0, 0.07, 0.0][i] + 0.13 * abs(math.sin((t - CUT["S3"]) * 7.0 + i * 0.5))), (0, (i - 1) * D2R(-16), 0)), CUT["S3"], CUT["S3b"])
bub = []
for i in range(34):
    o = sph((0, -0.04, 0), rng.uniform(0.014, 0.034), FOAM, (1, 0.5, 1), 10, 6); child(o, cc)
    x = rng.uniform(-0.40, 0.40); bub.append((o, x, rng.uniform(0, 1), rng.uniform(0.35, 0.65)))
for f in range(max(1, fr(CUT["S3"])), min(N, fr(CUT["S3b"])) + 1):
    t = (f - 1) / FPS
    for o, x, ph, sp in bub:
        u = (ph + (t - CUT["S3"]) * sp) % 1.0; zz = 0.30 + u * 0.80
        if abs(x) < 0.27 and 0.55 < zz < 1.12: key(o, f, (x + (0.27 if x >= 0 else -0.27), -0.04, zz))
        else: key(o, f, (x + 0.015 * math.sin(u * 20), -0.04, zz))
# ---------------- set D: a curved dam (S3b)
RD, YD = 1.25, 0.80
def arc(a): return (RD * math.sin(a), YD - RD * (1 - math.cos(a)))
for i in range(13):
    a = D2R(-54 + i * 9); x, y = arc(a)
    for lvl in range(3): box((XD + x, y, 0.11 + lvl * 0.20), (0.185, 0.20 - lvl * 0.02, 0.19), CONC, (0, 0, -a), 0.022)
for i in range(24):
    a0, a1 = D2R(-58 + i * 4.83), D2R(-58 + (i + 1) * 4.83); (x0, y0), (x1, y1) = arc(a0), arc(a1)
    o = cyl((XD + (x0 + x1) / 2, (y0 + y1) / 2, 0.63), 0.033, math.hypot(x1 - x0, y1 - y0) + 0.03, GLOWG, 12, (D2R(90), 0, math.atan2(y1 - y0, x1 - x0) + D2R(90)))
wpts = [arc(D2R(-58 + i * 5.8)) for i in range(21)]
bm = bmesh.new()
poly_w = [(x, y + 0.11) for x, y in wpts] + [(1.7, wpts[-1][1] + 0.11), (1.7, 2.6), (-1.7, 2.6), (-1.7, wpts[0][1] + 0.11)]
vb = [bm.verts.new((XD + x, y, 0.0)) for x, y in poly_w]; vt = [bm.verts.new((XD + x, y, 0.44)) for x, y in poly_w]; nn = len(poly_w)
bm.faces.new(vt); bm.faces.new(vb[::-1])
for i in range(nn): bm.faces.new((vb[i], vb[(i + 1) % nn], vt[(i + 1) % nn], vt[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new("wat"); bm.to_mesh(me); bm.free(); me.materials.append(WATER); link(bpy.data.objects.new("wat", me))
STONE = noise_bump(pbr("stone", (0.20, 0.21, 0.27), 0.9), 9.0, 0.9)
for sx in (-1, 1):
    x, y = arc(D2R(sx * 62))
    for j, (dx, dz, w, h) in enumerate(((0.12, 0.20, 0.42, 0.40), (0.42, 0.28, 0.44, 0.56), (0.20, 0.52, 0.30, 0.26), (0.66, 0.16, 0.34, 0.32))):
        box((XD + x + sx * dx, y + 0.04 + 0.03 * j, dz), (w, 0.42, h), STONE, (0, 0, D2R(sx * (8 + 9 * j))), 0.05)
ripple = [torus((XD, 1.3, 0.445), 0.2, 0.012, FOAM) for i in range(5)]
for i, o in enumerate(ripple):
    for f in range(max(1, fr(CUT["S3b"])), min(N, fr(CUT["S4"])) + 1):
        t = (f - 1) / FPS; u = (t * 1.3 + i * 0.2) % 1.0; o.location = (XD + (i - 2) * 0.46, 1.45 - 0.45 * u - 0.12 * abs(i - 2), 0.445); o.scale = (0.3 + u, 0.3 + u, 1); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
for i, sx in enumerate((-0.55, 0.0, 0.55)):
    g = arrow("wa%d" % i, ARROW, 1.5); g.scale = (1, 1, 1)
    animate(g, lambda t, sx=sx, i=i: ((XD + sx, 1.12 - 0.16 * abs(math.sin((t - CUT["S3b"]) * 6.5 + i * 0.6)) - 0.35 * sx * sx, 0.80), (D2R(-90), 0, 0)), CUT["S3b"], CUT["S4"])
dcan, _, _ = make_can("dcan"); dcan.scale = (0.66,) * 3; fgd, fpd = make_face(dcan, "faced", 0.88)
face(fpd, [(0.0, "open"), (CUT["S3b"] + 0.55, "happy")], [(0.0, "open"), (CUT["S3b"] + 0.55, "smile")])
animate(dcan, lambda t: ((XD, -0.50, 0.02 + 0.10 * abs(math.sin((t - CUT["S3b"]) * 6.0))), (0, D2R(6) * math.sin((t - CUT["S3b"]) * 6.0), 0)), CUT["S3b"], CUT["S4"])
# ---------------- set E: a window into the can, ninety pounds pressing from inside on the dome (S4, S4b)
WZ0, WZ1, WH = 0.04, 0.72, 0.95
def win(zmid, a):
    d = (a - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi; return WZ0 < zmid < WZ1 and abs(d) < WH
ce = lathe("ce", [(r, zz) for r, zz in DOME[:11]] + [(0.46, 0.04), (0.50, 0.16), (0.50, 0.26), (0.50, 0.40), (0.50, 0.55), (0.50, 0.72)] + UPPER[3:], [ALU, LABEL, GOLDD],
           lambda k: 2 if k < len(RS) - 3 else (1 if 11 <= k <= 19 else 0), 96, 0.0, 2 * math.pi, win)
ce.location = (XE, 0, 0)
def rim(a, zz): return sph((XE + 0.502 * math.cos(a), 0.502 * math.sin(a), zz), 0.024, WHITE_E, (1, 1, 1), 10, 6)
for i in range(41):
    a = 1.5 * math.pi - WH + 2 * WH * i / 40; rim(a, 0.05); rim(a, 0.71)
for i in range(16):
    for sg in (-1, 1): rim(1.5 * math.pi + sg * WH, 0.05 + 0.66 * i / 15)
tb_ = empty("tbe", (XE, -0.08, 1.375)); child(torus((0, -0.08, 0), 0.085, 0.022, ALU_D), tb_)
fe = empty("fe", (XE, 0, 0)); fge, fpe = make_face(fe, "facee", 1.02, R, 0.80)
thit = CUT["S4"] + 0.42
weight = empty("weight")
child(cyl((0, 0, 0.19), 0.29, 0.36, IRON, 40), weight); child(torus((0, 0, 0.42), 0.09, 0.030, IRON, (D2R(90), 0, 0)), weight)
def text3d(body, size, mat, loc, parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.offset = size * 0.02; cu.extrude = 0.008
    o = bpy.data.objects.new("t", cu); link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = (D2R(90), 0, 0)
    if parent: child(o, parent)
    return o
text3d("90", 0.27, YTXT, (0, -0.305, 0.19), weight)
def wpose(t):
    u = t - (thit - 0.30)
    if u < 0.30: zz = 1.30 - (1.30 - 0.175) * (max(u, 0) / 0.30) ** 2
    else: zz = 0.175 + 0.09 * math.exp(-(u - 0.30) * 7) * abs(math.sin((u - 0.30) * 17))
    return (XE, -0.02, zz), (0, D2R(4) * math.exp(-max(u - 0.3, 0) * 4) * math.sin(u * 20), 0)
animate(weight, wpose, CUT["S4"], CUT["S5"])
face(fpe, [(0.0, "open"), (thit, "x"), (thit + 0.55, "open"), (CUT["S4b"] + 0.55, "smug")], [(0.0, "open"), (thit, "ouch"), (thit + 0.55, "ouch"), (CUT["S4b"] + 0.55, "grin")])
dustE = sparkle(XE, -0.56, 0.26, 10, 0.44, 0.18, ARROW, "dustE"); burst(dustE, thit, 0.35)
# ---------------- set F: less metal on a balance scale (S5, S5b)
box((XF, 0.15, 0.03), (0.60, 0.40, 0.08), IRON, (0, 0, 0), 0.03); cyl((XF, 0.15, 0.82), 0.045, 1.55, GOLD, 20); sph((XF, 0.15, 1.62), 0.09, GOLD)
beam = empty("beam", (XF, 0.08, 1.54)); child(box((0, 0, 0), (1.40, 0.07, 0.07), GOLD, (0, 0, 0), 0.02), beam)
def make_pan(name, kind):
    g = empty(name)
    for sx in (-1, 1): child(cyl((sx * 0.15, 0, -0.27), 0.010, 0.62, GOLD, 10, (0, D2R(-29 * sx) * -1, 0)), g)
    child(cyl((0, 0, -0.56), 0.33, 0.04, GOLD, 40), g)
    if kind == "flat":
        child(cyl((0, 0, -0.43), 0.29, 0.22, ALU, 48), g); child(torus((0, 0, -0.32), 0.27, 0.022, ALU_D), g)
        text3d("FLAT", 0.20, WTXT, (0, -0.345, -0.70), g)
    else:
        d = lathe(name + "d", [(0.0, 0.14), (0.08, 0.133), (0.16, 0.108), (0.23, 0.065), (0.28, 0.02), (0.30, 0.0), (0.32, 0.015)], [ALU], lambda k: 0, 48); child(d, g); d.location = (0, 0, -0.535)
        text3d("DOME", 0.20, WTXT, (0, -0.345, -0.70), g)
    return g
pl, pr_ = make_pan("panL", "flat"), make_pan("panR", "dome")
tdrop = CUT["S5"] + 0.45
def tilt(t):
    u = t - tdrop; return 0.0 if u < 0 else D2R(-19) * (1 - math.exp(-u * 5.0) * math.cos(u * 11.0))
animate(beam, lambda t: ((XF, 0.08, 1.54), (0, tilt(t), 0)), CUT["S5"], CUT["S6"])
for g, sx in ((pl, -1), (pr_, 1)):
    animate(g, lambda t, sx=sx: ((XF + sx * 0.68 * math.cos(tilt(t)), 0.0, 1.54 - sx * 0.68 * math.sin(tilt(t))), (0, 0, 0)), CUT["S5"], CUT["S6"])
fcan, _, _ = make_can("fcan"); fcan.scale = (0.56,) * 3; fgf, fpf = make_face(fcan, "facef", 0.88)
animate(fcan, lambda t: ((XF, -0.60, 0.02 + 0.07 * abs(math.sin((t - CUT["S5"]) * 6.0))), (0, D2R(8) * math.sin((t - CUT["S5"]) * 3.0), 0)), CUT["S5"], CUT["S6"])
face(fpf, [(0.0, "open"), (tdrop + 0.45, "happy")], [(0.0, "open"), (tdrop + 0.45, "grin")])
# ---------------- set G: never shake him (S6, S6b)
rockG = empty("rockG", (XG, 0, PZ)); cg, _, tabg = make_can("cg"); child(cg, rockG); cg.location = (0, 0, -PZ); fgg, fpg = make_face(cg, "faceg", 0.88)
tfizz = CUT["S6b"] + 0.05
def pose_g(t):
    u = t - CUT["S6"]; amp = 0.16 if t < tfizz else 0.05
    return (XG + amp * math.sin(u * 37.0), 0, PZ + amp * 0.8 * abs(math.sin(u * 23.0))), (0, D2R(70 * amp) * math.sin(u * 31.0), 0)
animate(rockG, pose_g, CUT["S6"], CUT["S7"])
face(fpg, [(0.0, "open"), (CUT["S6"] + 0.45, "x")], [(0.0, "open"), (CUT["S6"] + 0.2, "sick"), (tfizz, "open")])
shl = empty("shl", (XG, -0.3, 0))
for sx in (-1, 1):
    for j, zz in enumerate((0.45, 0.80, 1.15)): child(box((sx * (0.82 + 0.05 * (j % 2)), 0, zz), (0.22, 0.01, 0.034), WHITE_E), shl)
for f in range(max(1, fr(CUT["S6"])), min(N, fr(CUT["S7"])) + 1):
    k = 1.0 if (f // 3) % 2 else 1.12; shl.scale = (k, 1, 1); shl.keyframe_insert("scale", frame=f)
SPR = []
for i in range(150):
    o = sph((XG, -0.05, 1.40), rng.uniform(0.025, 0.065), FOAM if i % 3 else SODA, (1, 1, 1), 10, 6)
    SPR.append((o, rng.gauss(0, 0.55), rng.uniform(-0.4, 0.2), rng.uniform(1.4, 3.6), rng.uniform(0, 0.55))); vis_window(o, tfizz, CUT["S7"] - 0.03)
for f in range(max(1, fr(tfizz)), min(N, fr(CUT["S7"])) + 1):
    t = (f - 1) / FPS
    for o, vx, vy, vz, ph in SPR:
        u = max(0.0, t - tfizz - ph * 0.45); o.location = (XG + vx * u, -0.05 + vy * u, 1.40 + vz * u - 2.6 * u * u); o.keyframe_insert("location", frame=f)
# ---------------- set H: the dent stays (S7)
rockH = empty("rockH", (XH, 0, PZ)); ch_, _, _ = make_can("ch", gold=True); child(ch_, rockH); ch_.location = (0, 0, -PZ); fgh, fph = make_face(ch_, "faceh", 0.88)
animate(rockH, lambda t: ((XH, 0, PZ + 0.80 + 0.07 * math.sin((t - CUT["S7"]) * 6.0)), (D2R(-31), D2R(7) * math.sin((t - CUT["S7"]) * 5.2), 0)), CUT["S7"], CUT["S7b"])
face(fph, [(0.0, "happy")], [(0.0, "smile")])
ringH = torus((XH, 0, 0.035), 0.64, 0.035, GLOWG); pop_in(ringH, CUT["S7"] + 0.1, 1.3)
for i, (sx, zz) in enumerate(((-0.80, 1.20), (0.78, 1.45), (0.74, 0.55))): pop_in(sparkle(XH + sx, -0.3, zz, 8, 0.11, 0.10, WHITE_E, "hs%d" % i), CUT["S7"] + 0.15 + i * 0.16, 1.5)
# ------------------------------------------------ cameras
def C(x0, p0, p1, a0, a1):
    return lambda t, u: (tuple(lerp((x0 + p0[0], p0[1], p0[2]), (x0 + p1[0], p1[1], p1[2]), u)), tuple(lerp((x0 + a0[0], a0[1], a0[2]), (x0 + a1[0], a1[1], a1[2]), u)))
A0P = {"a": (0.0, -3.75, 1.20), "b": (0.0, -3.78, 0.55), "c": (0.0, -3.45, 0.55)}[F0]; A0A = {"a": (0.0, 0, 0.68), "b": (0.0, 0, 0.47), "c": (0.0, 0, 0.72)}[F0]
camA = C(XA, A0P, (A0P[0], A0P[1] + 0.18, A0P[2]), A0A, A0A)
camAb = C(XA, (0.95, -3.70, 0.45), (0.62, -3.45, 0.42), (0.0, 0, 0.46), (0.0, 0, 0.46))
camB = C(XB, (-0.55, -3.95, 0.48), (-0.35, -3.70, 0.44), (0.0, 0, 0.42), (0.0, 0, 0.44))
camBb = C(XB, (0.45, -3.85, 0.35), (0.15, -3.45, 0.30), (0.0, 0, 1.02), (0.0, 0, 1.06))
camC = C(XC, (0.25, -3.50, 0.75), (0.0, -3.15, 0.70), (0.0, 0, 0.42), (0.0, 0, 0.42))
camD = C(XD, (0.55, -3.55, 3.00), (0.15, -3.30, 2.75), (0.0, -0.10, 0.02), (0.0, -0.10, 0.04))
camE = C(XE, (-0.35, -4.05, 1.60), (-0.15, -3.80, 1.52), (0.0, 0, 0.40), (0.0, 0, 0.42))
camEb = C(XE, (0.45, -3.45, 1.32), (0.22, -3.15, 1.26), (0.0, 0, 0.42), (0.0, 0, 0.44))
camF = C(XF, (0.20, -4.65, 1.45), (0.0, -4.30, 1.35), (0.0, 0, 0.55), (0.0, 0, 0.56))
camFb = C(XF, (-0.25, -4.20, 1.30), (0.0, -3.95, 1.25), (0.0, 0, 0.66), (0.0, 0, 0.66))
camG = C(XG, (0.0, -3.9, 1.05), (0.0, -3.55, 1.00), (0.0, 0, 0.48), (0.0, 0, 0.50))
camGb = C(XG, (0.35, -4.9, 1.40), (0.15, -4.6, 1.45), (0.0, 0, 0.90), (0.0, 0, 0.96))
camH = C(XH, (-0.30, -3.75, 0.25), (-0.10, -3.35, 0.25), (0.0, 0, 0.92), (0.0, 0, 0.96))
P1 = tuple(A0A[i] + (A0P[i] - A0A[i]) * 1.035 for i in range(3))        # cancels the assembler's 1.035 drift zoom: last frame = frame 0
camZ = C(XA, (0.45, -4.3, 1.30), P1, A0A, A0A)
SH = {n: (f_, 35) for n, f_ in (("S1", camA), ("S1b", camAb), ("S2", camB), ("S2b", camBb), ("S3", camC), ("S3b", camD), ("S4", camE), ("S4b", camEb), ("S5", camF), ("S5b", camFb), ("S6", camG), ("S6b", camGb), ("S7", camH), ("S7b", camZ))}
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
Q = ["WHY DO SODA CANS HAVE", "A CONCAVE BOTTOM?"]
for _sh in ("S1", "S7b"): plate(_sh, Q, 0.0, END_T, 0.125, [WTXT, YTXT], 0.82, 0.046, pop=False)
plate("S1b", ["NO DENT = THIS!"], 0.0, END_T, 0.135, [RTXT], 0.80, 0.056)
plate("S2", ["POP!"], t_snap + 0.12, END_T, 0.155, [YTXT], 0.50, 0.070)
plate("S2b", ["DENT = STRONG"], 0.0, END_T, 0.118, [GTXT], 0.74, 0.060, pop=False)
plate("S3b", ["LIKE A DAM"], CUT["S3b"] + 0.15, END_T, 0.15, [WTXT], 0.68, 0.060)
plate("S4b", ["UP TO 90 PSI"], CUT["S4b"] + 0.1, END_T, 0.125, [YTXT], 0.74, 0.062)
plate("S5", ["LESS METAL"], CUT["S5"] + 0.5, END_T, 0.15, [GTXT], 0.66, 0.062)
plate("S5b", ["LESS METAL"], 0.0, END_T, 0.15, [GTXT], 0.66, 0.062, pop=False)
plate("S6b", ["NOPE!"], CUT["S6b"] + 0.1, END_T, 0.13, [RTXT], 0.55, 0.085)
s.frame_start, s.frame_end = 1, N
print("BUILD_DONE", round(time.time() - _T0, 1), "objects", len(bpy.data.objects), flush=True)
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        _a = time.time(); s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True); print("STILL", f, round(time.time() - _a, 1), flush=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")

