"""Short: the skyscraper secretly fixed at night (v9.8, people lane, loopback treatment, 13 shots). usage: short_citicorp.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Look L6-night-neon. Procedural tower (stilts, slanted roof, window shader), steel joint, plates, sparks, wind arrows, hurricane map. Loop: last shot pushes back in to the frame-0 welding close-up. Engineer unnamed, no real faces."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo20"); LOOK_ID = "L6-night-neon"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
t_think = W_("hook", "think", 1.9); t_year = W_("flaw", ("seventyeight", "seventy"), 0.9); t_flaw = W_("flaw", "flaw", 3.0)
t_corner = W_("wind", "corner", 0.0); t_bolted = W_("wind", "bolted", 1.6); t_power = W_("power", "power", 0.2); t_sixteen = W_("power", ("sixteenyear", "sixteen"), 0.9)
t_two = W_("fix", "two", 1.0); t_steel = W_("fix", ("steel", "twoinch"), 2.4); t_all = W_("night", "all", 0.9); t_stop = W_("night", "stopping", 1.5)
t_hurr = W_("storm", "hurricane", 0.2); t_veer = W_("storm", "veered", 1.9); t_twenty = W_("secret", "twenty", 2.1); t_fixed = W_("twist", "fixed", 2.2)
CUT = {"S1": 0.0, "S1b": t_think - 0.10, "S2": T["flaw"]["start"] - 0.10, "S2b": t_flaw - 0.35, "S3": T["wind"]["start"] - 0.10, "S3b": t_bolted - 0.15, "S4": T["power"]["start"] - 0.10,
       "S5": T["fix"]["start"] - 0.10, "S5b": t_steel - 0.30, "S6": T["night"]["start"] - 0.10, "S7": T["storm"]["start"] - 0.10, "S8": T["secret"]["start"] - 0.10, "S9": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
_prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_flaw, t_sixteen, t_steel, t_twenty]; NU = [t_year, t_sixteen, t_two, t_twenty]
    ZM = [[t_flaw, 0.16, 1.12], [t_sixteen, 0.16, 1.12], [t_two, 0.18, 1.14], [t_twenty, 0.16, 1.12], [t_fixed, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_citicorp.json", "w")); sys.exit()


import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 250)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"] * float(os.environ.get("SUN_K", 0.85)), color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("asphalt_02"), size=700, tile=105)
_gm = floor.data.materials[0].node_tree; _gb = next(n for n in _gm.nodes if n.type == "BSDF_PRINCIPLED"); _gl = _gb.inputs["Base Color"].links
if _gl:
    _mul = _gm.nodes.new("ShaderNodeMixRGB"); _mul.blend_type = "MULTIPLY"; _mul.inputs[0].default_value = 1.0; _mul.inputs[2].default_value = (0.42, 0.42, 0.44, 1)
    _gm.links.new(_gl[0].from_socket, _mul.inputs[1]); _gm.links.new(_mul.outputs[0], _gb.inputs["Base Color"])

# ---------------- helpers
def mat(name, col, rough=0.35, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m
def own_mats(root):
    ms = []
    for o in z._descendants(root):
        if o.type == "MESH":
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials):
                nm = m.copy(); o.data.materials[i] = nm; ms.append(nm)
    return ms
def box(loc, size, material, rot=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def cyl(loc, r, h, material, rot=(0, 0, 0), verts=40, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def sph(loc, r, material, scale=(1, 1, 1), seg=24, rings=14, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc); o = bpy.context.object; o.scale = scale; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def torus(loc, R, r, material, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=10, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def lamp(loc, energy, color=(1, 1, 1), size=0.6):
    ld = bpy.data.lights.new("lamp", "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    lo = bpy.data.objects.new("lamp", ld); s.collection.objects.link(lo); lo.location = loc; return lo
def aim_at(ob, target):
    ob.rotation_euler = (Vector(target) - Vector(ob.location)).to_track_quat("-Z", "Y").to_euler()
PEND = []
def num(txt, shot, t_in, hold=1.6, wf=0.6, color=NUMC, screen_y=0.80):
    """3D text parented to the shot camera (cannot drift out of frame). Built after the cameras exist. wf = target width as a fraction of the frame (<= 0.62 so the 1.25x pop stays < 0.78)."""
    hold = min(hold, (SHOT[shot][1] - fr(t_in)) / FPS - 0.10); PEND.append((txt, shot, t_in, hold, wf, color, screen_y))
def key_scale(ob, pairs):
    for f, k in pairs:
        ob.scale = k if isinstance(k, tuple) else (k,) * 3; ob.keyframe_insert("scale", frame=f)
def key_loc(ob, pairs):
    for f, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=f)
def glow(m, frames, color, peak=0.9):
    f0, f1, f2 = frames; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
        b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def pop(ob, t, k=1.0, over=1.18):
    f = fr(t); key_scale(ob, [(f - 1, 0.001), (f + 3, k * over), (f + 6, k)]); ob.scale = (0.001,) * 3
def table(cx, cy, w=1.4, d=0.8, h=0.85, material=None):
    m = material or TBL
    box((cx, cy, h - 0.03), (w, d, 0.06), m, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1): box((cx + sx * (w / 2 - 0.05), cy + sy * (d / 2 - 0.05), (h - 0.06) / 2), (0.07, 0.07, h - 0.06), m)
_lamp = lamp
LK = float(os.environ.get("LAMP_K", 0.45))
def lamp(loc, energy, color=(1, 1, 1), size=0.6): return _lamp(loc, energy * LK, color, size)
# =============================================================== helpers for this short
import bmesh
STEELD = mat("steeld", (0.16, 0.17, 0.20), 0.45, metal=0.9); STEELL = mat("steell", (0.52, 0.54, 0.58), 0.32, metal=1.0); PLATE = mat("plate", (0.70, 0.72, 0.76), 0.25, metal=1.0)
BOLT = mat("bolt", (0.30, 0.31, 0.34), 0.30, metal=1.0); SPARKM = mat("spark", (1, 0.7, 0.2), 0.3, emit=((1.0, 0.65, 0.15), 14.0)); TIPM = mat("tip", (1, 1, 1), 0.3, emit=((1.0, 0.95, 0.85), 30.0))
WIND_M = mat("windm", (0.2, 0.9, 1.0), 0.3, emit=((0.2, 0.9, 1.0), 4.0)); REDM = mat("redm", (1.0, 0.1, 0.05), 0.3, emit=((1.0, 0.12, 0.05), 6.0)); SAND = mat("land", (0.20, 0.22, 0.18), 0.9, emit=((0.25, 0.3, 0.2), 0.35))
SEA = mat("sea", (0.03, 0.10, 0.22), 0.4, emit=((0.03, 0.14, 0.32), 0.7)); CLOUD = mat("cloud", (0.9, 0.95, 1.0), 0.8, emit=((0.75, 0.85, 1.0), 1.6)); LAMPM = mat("lampwin", (1, 0.85, 0.5), 0.4, emit=((1.0, 0.8, 0.45), 2.0))
def tsec(name): return (SHOT[name][0] - 1) / FPS, SHOT[name][1] / FPS
def vis(ob, spans, k=1.0):
    ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=1)
    for t0, t1 in spans:
        f0, f1 = fr(t0), fr(t1)
        for f, v in ((f0 - 1, 0.001), (f0, k), (f1, k), (f1 + 1, 0.001)): ob.scale = (v,) * 3; ob.keyframe_insert("scale", frame=f)
def kl(ob, pairs):
    for t, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=fr(t))
def ks(ob, pairs):
    for t, p in pairs: ob.scale = p if isinstance(p, tuple) else (p,) * 3; ob.keyframe_insert("scale", frame=fr(t))
def lights(X, key=520, rim=120, kz=1.6):
    lamp((X + 0.9, -1.8, kz), key, (1.0, 0.82, 0.62), 1.2); lamp((X - 1.3, 0.9, 1.9), rim, tuple(ACC), 0.7)
def sparks(P, t0, t1, rate=26, seed=1, spread=0.55, size=0.011, up=0.7):
    rr = random.Random(seed); n = int((t1 - t0) * rate)
    for i in range(n):
        ts = t0 + i / rate; life = rr.uniform(0.35, 0.6); v = (rr.uniform(-spread, spread), rr.uniform(-0.30, 0.05), rr.uniform(0.15, up))
        o = sph(P, size * rr.uniform(0.8, 1.5), SPARKM, seg=6, rings=4); o.scale = (0.001,) * 3
        for dt, sc in ((-0.034, 0.001), (0.0, 1.0), (life * 0.5, 0.9), (life, 0.4), (life + 0.034, 0.001)):
            tt = ts + dt; d = max(dt, 0.0)
            o.location = (P[0] + v[0] * d, P[1] + v[1] * d, P[2] + v[2] * d - 2.6 * d * d); o.scale = (sc,) * 3; o.keyframe_insert("location", frame=fr(tt)); o.keyframe_insert("scale", frame=fr(tt))
def joint(X, y=0.0, bolts=True):
    box((X, y + 0.21, 1.0), (0.34, 0.34, 2.4), STEELD, bevel=0.01); gus = box((X, y, 0.9), (0.62, 0.04, 0.62), STEELL, bevel=0.004); out_ = []
    for sx in (1, -1):
        box((X + 0.386 * sx, y + 0.02, 1.36), (0.12, 0.12, 1.2), STEELD, rot=(0, math.radians(40 * sx), 0), bevel=0.01)
        box((X - 0.386 * sx, y + 0.02, 0.44), (0.12, 0.12, 1.2), STEELD, rot=(0, math.radians(40 * sx), 0), bevel=0.01)
    if bolts:
        for dx in (-0.2, 0.0, 0.2):
            for dz in (-0.2, 0.0, 0.2): out_.append(cyl((X + dx, y - 0.035, 0.9 + dz), 0.034, 0.04, BOLT, rot=(math.radians(90), 0, 0), verts=12))
    return gus, out_
def plate_on(X, y, t, beadm, hold_end=None):
    pl = box((X, y - 0.035, 0.9), (0.72, 0.022, 0.72), PLATE, bevel=0.003); pl.scale = (0.001,) * 3
    for f, v in ((fr(t) - 1, 0.001), (fr(t), 1.12), (fr(t) + 3, 1.0)): pl.scale = (v,) * 3; pl.keyframe_insert("scale", frame=f)
    bs = [box((X, y - 0.052, 0.9 + sz * 0.36), (0.72, 0.014, 0.022), beadm) for sz in (1, -1)] + [box((X + sx * 0.36, y - 0.052, 0.9), (0.022, 0.014, 0.72), beadm) for sx in (1, -1)]
    for b_ in bs:
        b_.scale = (0.001,) * 3
        for f, v in ((fr(t) - 1, 0.001), (fr(t) + 1, 1.0)): b_.scale = (v,) * 3; b_.keyframe_insert("scale", frame=f)
    bsd = next(n for n in beadm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for f, v in ((fr(t) - 1, 0.0), (fr(t) + 1, 9.0), (fr(t) + 26, 0.4)): bsd.inputs["Emission Strength"].default_value = v; bsd.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    return pl
WIN = None
def window_mat():
    m = bpy.data.materials.new("windows"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.02, 0.03, 0.05, 1); b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    def mth(op, a_, b_=None, v=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        if isinstance(a_, tuple): nt.links.new(a_[0].outputs[a_[1]], n.inputs[0])
        if b_ is not None: n.inputs[1].default_value = b_
        if v is not None: nt.links.new(v[0].outputs[v[1]], n.inputs[1])
        return n
    zf = mth("MULTIPLY", (sp, "Z"), 10.2); zf = mth("FRACT", (zf, 0)); band = mth("GREATER_THAN", (zf, 0)); band.inputs[1].default_value = 0.38
    xy = nt.nodes.new("ShaderNodeMath"); xy.operation = "ADD"; nt.links.new(sp.outputs["X"], xy.inputs[0]); nt.links.new(sp.outputs["Y"], xy.inputs[1])
    mf = mth("MULTIPLY", (xy, 0), 13.0); mf = mth("FRACT", (mf, 0)); mu = mth("GREATER_THAN", (mf, 0)); mu.inputs[1].default_value = 0.28
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"; nt.links.new(band.outputs[0], both.inputs[0]); nt.links.new(mu.outputs[0], both.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 38.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; nt.links.new(nz.outputs["Fac"], gt.inputs[0]); gt.inputs[1].default_value = 0.50
    lit = nt.nodes.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; nt.links.new(both.outputs[0], lit.inputs[0]); nt.links.new(gt.outputs[0], lit.inputs[1])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; nt.links.new(lit.outputs[0], em.inputs[0]); em.inputs[1].default_value = 0.85
    b.inputs["Emission Color"].default_value = (1.0, 0.82, 0.55, 1); nt.links.new(em.outputs[0], b.inputs["Emission Strength"]); return m
WIN = window_mat()
TW, TH, ST = 1.0, 5.4, 0.70   # tower width, height of the box above the stilts, stilt height
def tower(X, Y=0.0, name="tw"):
    """returns a pivot at the base. 4 stilts at the middle of each side, box body, 45 degree slanted roof with a damper block."""
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); pv.location = (X, Y, 0)
    def pbox(loc, size, m, bevel=0.0):
        o = box(loc, size, m, bevel=bevel); o.parent = pv; o.location = (loc[0] - X, loc[1] - Y, loc[2]); return o
    pbox((X, Y, 0.03), (2.6, 2.6, 0.06), STEELD)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): pbox((X + sx * 0.36, Y + sy * 0.36, ST / 2), (0.16 if sx else 0.20, 0.16 if sy else 0.20, ST), STEELL, bevel=0.01)
    body = pbox((X, Y, ST + TH / 2), (TW, TW, TH), WIN)
    me = bpy.data.meshes.new("roof"); bm = bmesh.new(); h_ = 1.0
    A_ = bm.verts.new((-.5, -.5, 0)); B_ = bm.verts.new((.5, -.5, 0)); C_ = bm.verts.new((.5, .5, 0)); D_ = bm.verts.new((-.5, .5, 0)); E_ = bm.verts.new((-.5, .5, h_)); F_ = bm.verts.new((.5, .5, h_))
    for q in ((A_, D_, C_, B_), (D_, E_, F_, C_), (A_, B_, F_, E_), (A_, E_, D_), (B_, C_, F_)): bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); roof = bpy.data.objects.new("roof", me); s.collection.objects.link(roof); roof.data.materials.append(WIN); roof.parent = pv; roof.location = (0, 0, ST + TH)
    dmp = pbox((X, Y + 0.05, ST + TH + 0.12), (0.32, 0.32, 0.22), mat("damper", (0.1, 0.6, 0.2), 0.3, emit=((0.2, 1.0, 0.35), 3.0)), bevel=0.01)
    return pv, dmp
def spots(X, Y=0.0):
    for i in range(3): lamp((X + (i - 1) * 1.6, Y - 2.6, 0.4), 60, (1.0, 0.78, 0.5), 0.8)
# =============================================================== S1 (x=0): welding close-up on a bolted joint. frame 0 = sparks already flying. S9 pushes back in to this frame
S1X = 0.0; box((S1X, 0, -0.005), (4, 4, 0.01), STEELD); joint(S1X); tipP = (S1X + 0.02, -0.075, 0.9 + 0.20)
tip = sph(tipP, 0.026, TIPM, seg=12, rings=8); tor = cyl((S1X + 0.16, -0.30, 0.9 + 0.36), 0.022, 0.5, STEELD, rot=(math.radians(-35), math.radians(18), 0), verts=10)
for t, sc in ((0.0, 1.0), (0.2, 0.7), (0.4, 1.1), (0.6, 0.8), (END_T + 1, 1.0)): ks(tip, [(t, sc)])
sparks(tipP, -0.7, END_T + 0.5, rate=22, seed=1, spread=0.50, up=0.55)
lamp((S1X + 0.0, -0.45, 1.10), 90, (1.0, 0.6, 0.25), 0.3); lights(S1X + 0.3, key=240, rim=160)
num("SECRETLY FIXED AT NIGHT", "S1", 0.03, hold=1.5, wf=0.62, color=(1.0, 0.85, 0.10))
# =============================================================== S1b/S2/S2b/S4/S6/S8 (x=20): the tower at night
TX = 20.0; pv_t, damper = tower(TX); spots(TX); lamp((TX + 4, 3, 5.5), 900, (0.5, 0.6, 1.0), 4.0); lamp((TX - 3.5, -4, 6.5), 500, tuple(ACC), 4.0)
b1b, b2 = tsec("S1b"); a2b = tsec("S2b")[0]; a4, b4 = tsec("S4"); a6, b6 = tsec("S6")
for zz in (ST + 0.4, ST + 2.6, ST + 4.8):
    for sx, sy, w_, d_ in ((0, -0.51, 1.04, 0.02), (0, 0.51, 1.04, 0.02), (-0.51, 0, 0.02, 1.04), (0.51, 0, 0.02, 1.04)):
        rb = box((TX + sx, sy, zz), (w_, d_, 0.045), REDM)
        rb.scale = (0.001,) * 3
        for t, v in ((a2b - 0.02, 0.001), (a2b + 0.05, 1.0), (a2b + 0.35, 0.6), (a2b + 0.65, 1.0), (a2b + 1.1, 0.0), (a2b + 1.14, 0.001)): ks(rb, [(t, v)])
# sway (S4): the tower leans about the base, damper light goes out at "power"
bd = next(n for n in damper.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for t, v in ((0.0, 3.0), (t_power - 0.05, 3.0), (t_power + 0.25, 0.0), (END_T + 1, 0.0)): bd.inputs["Emission Strength"].default_value = v; bd.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr(t))
sw = [(0.0, 0.0), (a4, 0.0), (a4 + 0.5, 0.012), (a4 + 1.0, -0.02), (a4 + 1.5, 0.03), (a4 + 2.0, -0.045), (b4 - 0.2, 0.05), (b4, 0.0), (END_T + 1, 0.0)]
for t, a_ in sw: pv_t.rotation_euler = (0, a_, 0); pv_t.keyframe_insert("rotation_euler", frame=fr(t))
# S6 welds flashing up the tower (all night) + dawn light
rr = random.Random(7)
for i in range(16):
    zz = ST + 0.3 + rr.uniform(0, 4.8); side = rr.choice((0, 1, 2, 3)); px = (TX + (0.51 if side == 0 else -0.51 if side == 1 else rr.uniform(-.4, .4)), (0.51 if side == 2 else -0.51 if side == 3 else rr.uniform(-.4, .4)))
    if side in (2, 3): px = (TX + rr.uniform(-.4, .4), px[1])
    fl = sph((px[0], px[1], zz), 0.10, TIPM, seg=8, rings=6); fl.scale = (0.001,) * 3; t0 = a6 + 0.1 + i * 0.16
    for k in range(3): ks(fl, [(t0 + k * 0.9 - 0.06, 0.001), (t0 + k * 0.9, 1.0), (t0 + k * 0.9 + 0.3, 0.001)])
dawn = lamp((TX - 5.0, 2.5, 3.0), 0.0, (1.0, 0.55, 0.25), 6.0); dawn.data.energy = 0.0
for t, e in ((a6, 0.0), (t_stop - 0.2, 0.0), (b6 - 0.1, 700.0 * LK), (END_T + 1, 700.0 * LK)): dawn.data.energy = e; dawn.data.keyframe_insert("energy", frame=fr(t))
num("FLAW", "S2b", t_flaw - 0.05, hold=1.2, wf=0.40, color=(1.0, 0.2, 0.12)); num("1978", "S2", t_year - 0.05, hold=1.4, wf=0.42, color=(1.0, 0.85, 0.10))
num("16-YEAR STORM", "S4", t_sixteen - 0.05, hold=1.6, wf=0.62, color=(1.0, 0.3, 0.12), screen_y=0.86); num("ALL NIGHT", "S6", t_all - 0.05, hold=1.4, wf=0.50, color=(1.0, 0.62, 0.08), screen_y=0.88)
num("20 YEARS", "S8", t_twenty - 0.05, hold=1.6, wf=0.46, color=(0.35, 0.9, 1.0), screen_y=0.88)
# =============================================================== S3 (x=60): quartering wind hits the corner
S3X = 60.0; pv3, _ = tower(S3X); spots(S3X); lamp((S3X + 4, 3, 5.5), 700, (0.5, 0.6, 1.0), 4.0); a3, b3 = tsec("S3")
dirv = Vector((1, 1, 0)).normalized(); rr = random.Random(5)
for i in range(30):
    lat = rr.uniform(-1.1, 1.1); zz = ST + rr.uniform(0.3, 2.6); perp = Vector((-dirv.y, dirv.x, 0)); start = Vector((S3X, 0, 0)) + perp * lat - dirv * 2.6 + Vector((0, 0, zz)); end = start + dirv * 3.2
    pv = bpy.data.objects.new("wa", None); s.collection.objects.link(pv); pv.rotation_euler.z = math.atan2(dirv.y, dirv.x); pv.scale = (1.7,) * 3
    sh = cyl((0, 0, 0), 0.014, 0.34, WIND_M, rot=(0, math.radians(90), 0), verts=8, parent=pv); bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.12, vertices=10, location=(0.2, 0, 0)); hd = bpy.context.object; hd.rotation_euler = (0, math.radians(90), 0); hd.data.materials.append(WIND_M); hd.parent = pv
    for cyc in range(4):
        t0 = a3 + 0.05 + i * 0.045 + cyc * 1.15
        if t0 > b3 + 0.3: break
        for t, p, sc in ((t0 - 0.03, start, 0.001), (t0, start, 1.0), (t0 + 0.75, end, 1.0), (t0 + 0.78, end, 0.001)): pv.location = p; pv.scale = (sc * 1.7,) * 3; pv.keyframe_insert("location", frame=fr(t)); pv.keyframe_insert("scale", frame=fr(t))
num("CORNER WINDS", "S3", t_corner - 0.05, hold=1.5, wf=0.62, color=(0.35, 0.9, 1.0), screen_y=0.88)
# =============================================================== S3b (x=80): bolts strain and glow red under the wind
S3BX = 80.0; a3b, b3b = tsec("S3b"); box((S3BX, 0, -0.005), (4, 4, 0.01), STEELD); gus3, bolts3 = joint(S3BX); lights(S3BX + 0.3, key=300, rim=160)
for i, bt in enumerate(bolts3):
    mm = mat(f"bolthot{i}", (0.3, 0.31, 0.34), 0.3, metal=1.0); bt.data.materials[0] = mm; bsd = next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bsd.inputs["Emission Color"].default_value = (1.0, 0.12, 0.05, 1)
    for t, v in ((a3b, 0.0), (a3b + 0.3 + 0.05 * i, 0.0), (a3b + 0.8 + 0.05 * i, 6.0), (b3b, 6.0)): bsd.inputs["Emission Strength"].default_value = v; bsd.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr(t))
    for k in range(8):
        t_ = a3b + 0.2 + 0.18 * k; bt.location = (S3BX + (-0.2, 0.0, 0.2)[i // 3], -0.035 - (0.012 if k % 2 else 0.0), 0.9 + (-0.2, 0.0, 0.2)[i % 3] + (0.008 if k % 2 else -0.008)); bt.keyframe_insert("location", frame=fr(t_))
num("BOLTED", "S3b", t_bolted - 0.05, hold=1.1, wf=0.42, color=(1.0, 0.2, 0.12))
# =============================================================== S5 (x=100): a wall of joints, plates welded on one after another
S5X = 100.0; a5, b5 = tsec("S5"); box((S5X, 0, -0.005), (6, 4, 0.01), STEELD); lights(S5X, key=360, rim=160); rr = random.Random(3); k5 = 0
for col in range(3):
    x_ = S5X - 0.95 + 0.95 * col; gus, bs = joint(x_, y=0.0, bolts=True)
    bm_ = mat(f"bead5_{k5}", (1.0, 0.6, 0.2), 0.3, emit=((1.0, 0.55, 0.15), 0.0)); tt = t_two - 0.2 + 0.40 * k5; plate_on(x_, 0.0, tt, bm_)
    sparks((x_, -0.08, 1.10), tt, tt + 0.9, rate=30, seed=10 + k5, spread=0.4, up=0.5); k5 += 1
num("200 JOINTS", "S5", t_two - 0.05, hold=1.5, wf=0.58, color=(1.0, 0.62, 0.08))
# =============================================================== S5b (x=120): macro of one plate, weld bead glowing
S5BX = 120.0; a5b, b5b = tsec("S5b"); box((S5BX, 0, -0.005), (4, 4, 0.01), STEELD); gus5, bs5 = joint(S5BX); lights(S5BX + 0.3, key=300, rim=160)
bm5 = mat("bead5b", (1.0, 0.6, 0.2), 0.3, emit=((1.0, 0.55, 0.15), 0.0)); plate_on(S5BX, 0.0, a5b + 0.2, bm5); sparks((S5BX - 0.3, -0.08, 1.12), a5b + 0.2, a5b + 1.4, rate=26, seed=21, spread=0.35, up=0.5)
num("2-INCH STEEL", "S5b", t_steel - 0.05, hold=1.4, wf=0.62, color=(0.8, 0.9, 1.0))
# =============================================================== S7 (x=140): hurricane Ella approaches New York, then turns out to sea
S7X = 140.0; a7, b7 = tsec("S7"); sea = box((S7X, 0.0, -0.02), (9, 12, 0.04), SEA); land = box((S7X - 3.6, 0.0, 0.0), (3.2, 12, 0.08), SAND)
for yy in (-3, -1.6, 0.0, 1.4, 3.0): box((S7X - 2.0 + 0.4 * math.sin(yy), yy, 0.0), (0.7, 0.9, 0.08), SAND)
nyc = cyl((S7X - 2.05, 0.9, 0.2), 0.06, 0.4, REDM, verts=16); ks(nyc, [(a7, 1.0), (a7 + 0.5, 1.4), (a7 + 1.0, 1.0), (a7 + 1.5, 1.4), (b7, 1.0)])
hur = bpy.data.objects.new("hur", None); s.collection.objects.link(hur); hur.location = (S7X + 0.8, -4.2, 0.2)
for arm in range(3):
    for j in range(16):
        ang = arm * 2.094 + j * 0.34; rad = 0.10 + 0.045 * j * 1.0; o = sph((rad * math.cos(ang), rad * math.sin(ang), 0.0), 0.10 + 0.015 * j * 0.35, CLOUD, scale=(1, 1, 0.45), seg=10, rings=6); o.parent = hur
cir = sph((0, 0, 0.0), 0.10, TIPM, scale=(1, 1, 0.3)); cir.parent = hur
for t, p in ((a7, (S7X + 0.8, -4.2, 0.2)), (a7 + 1.0, (S7X - 0.3, -2.3, 0.2)), (t_veer - 0.05, (S7X - 1.2, 0.2, 0.2)), (t_veer + 0.4, (S7X - 0.9, 1.4, 0.2)), (b7, (S7X + 2.2, 3.5, 0.2))): kl(hur, [(t, p)])
for t, a_ in ((a7, 0.0), (b7 + 1, 12.0)): hur.rotation_euler = (0, 0, a_); hur.keyframe_insert("rotation_euler", frame=fr(t))
lights(S7X, key=240, rim=100, kz=3.0); lamp((S7X, 0, 3.0), 180, (0.7, 0.85, 1.0), 4.0); num("HURRICANE ELLA", "S7", t_hurr - 0.05, hold=1.6, wf=0.62, color=(0.35, 0.9, 1.0), screen_y=0.90)

# ================= cameras (one per shot, bound by markers). NO shake.
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
CAMS = {}; CAMD = {}
def cam_shot(name, posf, aimf, lens=30, fstop=3.2):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam; CAMS[name] = cam; CAMD[name] = (Vector(posf(0.5, 0)) - Vector(aimf(0.5, 0))).length
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))

A_ = (S1X + 0.30, -1.00, 1.12); AIM_ = (S1X, 0.0, 1.0)
cam_shot("S1", mv(A_, (S1X + 0.15, -0.90, 1.08)), mv(AIM_, (S1X, 0.0, 0.99)), lens=30, fstop=6.0)
cam_shot("S1b", mv((TX + 0.5, -6.5, 0.6), (TX + 0.2, -6.0, 2.4)), mv((TX, 0.0, 2.2), (TX, 0.0, 4.2)), lens=28, fstop=9.0)
cam_shot("S2", mv((TX - 2.0, -6.8, 1.2), (TX - 1.4, -6.6, 1.6)), mv((TX, 0.0, 3.3), (TX, 0.0, 3.2)), lens=28, fstop=9.0)
cam_shot("S2b", mv((TX + 2.8, -4.2, 3.4), (TX + 2.2, -3.6, 3.9)), mv((TX, 0.0, 3.8), (TX, 0.0, 3.8)), lens=30, fstop=9.0)
cam_shot("S3", mv((S3X + 4.0, -4.0, 2.4), (S3X + 3.6, -3.6, 2.6)), mv((S3X, 0.0, 2.4), (S3X, 0.0, 2.5)), lens=30, fstop=9.0)
cam_shot("S3b", mv((S3BX + 0.25, -0.95, 1.0), (S3BX + 0.10, -0.80, 0.97)), mv((S3BX, 0.0, 0.9), (S3BX, 0.0, 0.9)), lens=34, fstop=6.0)
cam_shot("S4", mv((TX + 3.4, -6.6, 2.6), (TX + 2.4, -6.4, 3.2)), mv((TX, 0.0, 4.4), (TX, 0.0, 4.4)), lens=40, fstop=9.0)
cam_shot("S5", mv((S5X + 0.3, -3.1, 1.05), (S5X - 0.1, -2.7, 1.0)), mv((S5X, 0.0, 0.95), (S5X, 0.0, 0.95)), lens=26, fstop=8.0)
cam_shot("S5b", mv((S5BX - 0.45, -0.9, 1.1), (S5BX - 0.20, -0.8, 1.0)), mv((S5BX, 0.0, 0.95), (S5BX, 0.0, 0.95)), lens=34, fstop=6.0)
cam_shot("S6", mv((TX - 3.0, -5.8, 3.0), (TX - 2.5, -5.4, 3.6)), mv((TX, 0.0, 4.0), (TX, 0.0, 4.0)), lens=36, fstop=9.0)
cam_shot("S7", mv((S7X - 0.5, -5.4, 7.0), (S7X - 0.3, -4.6, 6.6)), mv((S7X - 1.0, -0.8, 0.0), (S7X - 0.8, -0.4, 0.0)), lens=28, fstop=12.0)
cam_shot("S8", mv((TX + 3.4, -7.0, 1.2), (TX + 2.6, -6.2, 0.8)), mv((TX, 0.0, 2.8), (TX, 0.0, 3.4)), lens=34, fstop=9.0)
cam_shot("S9", mv((S1X + 1.2, -2.4, 1.5), A_), mv((S1X, 0.0, 1.1), AIM_), lens=30, fstop=6.0)

# ================= camera-parented 3D text (inside the frustum by construction)
from bpy_extras.object_utils import world_to_camera_view
def build_text(txt, shot, t_in, hold, wf, color, screen_y):
    cam = CAMS[shot]; depth = max(0.45, CAMD[shot] * 0.45); hold = max(hold, 0.5)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.bevel_depth = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]
    ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = wf / max(wid, 1e-6); ob["key_fit"] = fit
    m = bpy.data.materials.new("mt_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in); fh = f0 + int(hold * FPS)
    cu2 = bpy.data.curves.new("o_" + txt, "FONT"); cu2.body = txt; cu2.size = 0.2; cu2.extrude = 0.016; cu2.bevel_depth = 0.014; cu2.align_x = "CENTER"; cu2.align_y = "CENTER"
    ob2 = bpy.data.objects.new("o_" + txt, cu2); s.collection.objects.link(ob2); ob2.parent = cam; ob2.location = (ob.location.x, ob.location.y, ob.location.z - 0.03 * fit)
    m2 = bpy.data.materials.new("mo_" + txt); m2.use_nodes = True; nt2 = m2.node_tree; nt2.nodes.clear(); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (0.02, 0.02, 0.03, 1); e2.inputs["Strength"].default_value = 1.0
    o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); nt2.links.new(e2.outputs[0], o2.inputs[0]); cu2.materials.append(m2)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (fh, fit), (fh + 3, .001)):
        for t_ in (ob, ob2): t_.scale = (max(v, .001),) * 3; t_.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; ob2.scale = (.001,) * 3
for spec in PEND: build_text(*spec)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")

