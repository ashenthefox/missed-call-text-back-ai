"""Short: why it is called a jerrycan (Jerry = British slang for Germans; German Wehrmacht-Einheitskanister 1937; Allies copied it). usage: short_jerrycan.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Object lane (group A), look L1-dusk-lot. Calm camera, no shake. Demo shot S5: the thin tin 'flimsy' leaks, the jerrycan stays dry. Hero: Poly Haven metal_jerrycan_green (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo14"); LOOK_ID = "L1-dusk-lot"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 1.7; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["design"]["start"] - 0.10, "S4": T["stock"]["start"] - 0.10,
       "S5": T["flimsy"]["start"] - 0.10, "S6": T["norway"]["start"] - 0.10, "S7": T["copy"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_jc = W_("hook", ("jerrycan", "jerrican"), 1.5)
t_jerry = W_("answer", "jerry", 0.1); t_ger = W_("answer", "germans", 2.0); t_inv = W_("answer", "invented", 3.0)
t_37 = W_("design", ("thirtyseven", "seven", "1937"), 2.2); t_firm = W_("design", "firm", 0.7)
t_k = W_("stock", ("thousands",), 2.2); t_39 = W_("stock", ("thirtynine", "nine", "1939"), 0.9)
t_thin = W_("flimsy", "thin", 2.2); t_leak = W_("flimsy", ("leaked", "leak"), 3.0)
t_nor = W_("norway", "norway", 3.0); t_40 = W_("norway", ("forty", "1940"), 0.9)
t_copy = W_("copy", "copied", 0.4); t_nick = W_("copy", "nickname", 2.4); t_still = W_("twist", "still", 0.7); t_enemy = W_("twist", ("enemys", "enemy", "enemies"), 2.0)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_jc, t_ger, t_37, t_k, t_leak, t_nor, t_enemy]; NU = [t_jc, t_jerry, t_37, t_k, t_thin, t_nor, t_still]
    ZM = [[t_jc, 0.18, 1.20], [t_ger, 0.16, 1.12], [t_37, 0.16, 1.14], [t_leak, 0.16, 1.12], [t_nor, 0.16, 1.12], [t_enemy, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_jerrycan.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"] * float(os.environ.get("SUN_K", 0.60)), color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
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
TBL = mat("steelbench", (0.30, 0.32, 0.36), 0.4, 0.8)
WOOD = mat("wood", (0.42, 0.28, 0.15), 0.75); SNOW = mat("snow", (0.92, 0.95, 1.0), 0.9); TIN = mat("tin", (0.42, 0.44, 0.48), 0.42, 0.9); DARKM = mat("seam", (0.12, 0.12, 0.13), 0.6, 0.6)
FUELM = mat("fuel", (0.75, 0.45, 0.05), 0.1, emit=((0.9, 0.5, 0.05), 0.35)); GREEN = (0.35, 1.0, 0.45); WARN = (1.0, 0.18, 0.08)
JC_CAN = {"n": 0}
def can(loc, yaw=0.0, k=1.0, name="c", glow_mats=False):
    """real Poly Haven jerrycan, base-centred on a pivot empty at loc (pivot is what we animate)."""
    h = z.prop(z.ph_model("metal_jerrycan_green")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    kk = 0.5 * k / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z); h.scale = (kk,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv)
    h.parent = pv; h.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)); pv.location = loc; pv.rotation_euler.z = yaw
    ms = own_mats(h) if glow_mats else []
    return pv, ms
def cone(loc, r, hgt, material, verts=24):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=hgt, vertices=verts, location=loc); o = bpy.context.object; o.data.materials.append(material); return o
def klook(ob, frames_vals, attr="location"):
    for f, v in frames_vals:
        setattr(ob, attr, v); ob.keyframe_insert(attr, frame=f)
# =============================================================== S1 (x=0): the hero on the lot
S1X = 0.0
h1, m1 = can((S1X, 0.0, 0.0), yaw=math.radians(-18), name="s1", glow_mats=True)
for m in m1: glow(m, (fr(t_jc), fr(t_jc) + 8, fr(t_jc) + 46), (0.10, 0.60, 0.16), peak=0.45)
klook(h1, [(1, (S1X, 0.0, 0.0)), (fr(t_jc), (S1X, 0.0, 0.0)), (fr(t_jc) + 6, (S1X, 0.0, 0.05)), (fr(t_jc) + 12, (S1X, 0.0, 0.0))])
h1.rotation_euler.z = math.radians(-18); h1.keyframe_insert("rotation_euler", frame=1); h1.rotation_euler.z = math.radians(10); h1.keyframe_insert("rotation_euler", frame=SHOT["S1"][1] + 1)
lamp((S1X + 0.7, -1.2, 1.5), 420, (1.0, 0.92, 0.82), 0.9); lamp((S1X - 0.9, 0.6, 0.9), 160, tuple(ACC), 0.5)
num("JERRYCAN", "S1", t_jc - 0.05, hold=9.0, wf=0.62)
# =============================================================== S2 (x=20): Jerry = Germans, can on a crate
S2X = 20.0
box((S2X, 0.0, 0.11), (0.62, 0.42, 0.22), WOOD, bevel=0.01)
for dx in (-0.2, 0.0, 0.2): box((S2X + dx, -0.212, 0.11), (0.03, 0.006, 0.20), DARKM)
h2, _ = can((S2X, 0.0, 0.22), yaw=math.radians(25), name="s2")
h2.rotation_euler.z = math.radians(25); h2.keyframe_insert("rotation_euler", frame=SHOT["S2"][0]); h2.rotation_euler.z = math.radians(-12); h2.keyframe_insert("rotation_euler", frame=SHOT["S2"][1] + 1)
lamp((S2X + 0.6, -1.3, 1.5), 420, (1.0, 0.95, 0.85), 0.9); lamp((S2X - 0.8, 0.5, 1.0), 170, tuple(ACC), 0.5)
num("JERRY", "S2", t_jerry - 0.05, hold=max(0.6, t_ger - t_jerry - 0.30), wf=0.46, color=NUMC); num("GERMANS", "S2", t_ger - 0.05, hold=9.0, wf=0.58, color=(1.0, 0.85, 0.10))
# =============================================================== S3 (x=40): the design, blueprint on a bench, 1937
S3X = 40.0
box((S3X, 0.0, 0.14), (1.10, 0.70, 0.28), TBL, bevel=0.012)
BP = mat("blueprint", (0.04, 0.16, 0.48), 0.8); LINE = mat("bpline", (0.85, 0.92, 1.0), 0.5, emit=((0.8, 0.9, 1.0), 0.35))
box((S3X - 0.12, 0.0, 0.282), (0.62, 0.46, 0.006), BP, bevel=0.002)
for i, y_ in enumerate((-0.15, -0.08, -0.01, 0.06)): box((S3X - 0.28 + 0.01 * i, y_, 0.287), (0.26 - 0.03 * i, 0.008, 0.003), LINE)
box((S3X - 0.12, 0.0, 0.287), (0.2, 0.14, 0.003), LINE); box((S3X - 0.12, 0.0, 0.288), (0.18, 0.12, 0.003), BP)
torus((S3X + 0.0, 0.12, 0.287), 0.04, 0.004, LINE)
h3, _ = can((S3X + 0.24, 0.0, 0.28), yaw=math.radians(-20), name="s3")
pop(h3, T["design"]["start"] + 0.35, 1.0, 1.12)
lamp((S3X + 0.6, -1.3, 1.5), 420, (1.0, 0.95, 0.85), 0.9); lamp((S3X - 0.8, 0.3, 1.1), 160, tuple(ACC), 0.5)
num("1937", "S3", t_37 - 0.05, hold=9.0, wf=0.44, color=NUMC)
# =============================================================== S4 (x=60): thousands, rows of cans
S4X = 60.0
k4 = 0
for r_, (yy, xo) in enumerate(((0.0, 0.0), (0.30, 0.20), (0.60, 0.0))):
    for c_ in range(4):
        h, _ = can((S4X - 0.57 + c_ * 0.38 + xo * 0.0, yy, 0.0), yaw=math.radians(((k4 * 37) % 13) - 6), name=f"s4_{k4}"); k4 += 1
        pop(h, T["stock"]["start"] + 0.55 + 0.17 * (k4 - 1), 1.0, 1.10)
lamp((S4X, -1.8, 2.0), 650, (1.0, 0.95, 0.88), 1.4); lamp((S4X - 1.1, 0.4, 1.2), 220, tuple(ACC), 0.7)
num("1939", "S4", t_39 - 0.05, hold=max(0.6, t_k - t_39 - 0.30), wf=0.44, color=NUMC); num("THOUSANDS", "S4", t_k - 0.05, hold=9.0, wf=0.62, color=(1.0, 0.85, 0.10))
# =============================================================== S5 (x=80): DEMO. flimsy tin leaks, the jerrycan stays dry
S5X = 80.0
fl = bpy.data.objects.new("flimsy", None); s.collection.objects.link(fl); fl.location = (S5X - 0.30, 0.0, 0.0); fl.rotation_euler.z = math.radians(8)
box((0, 0, 0.17), (0.30, 0.12, 0.34), TIN, bevel=0.012, parent=fl); cyl((0.06, 0, 0.355), 0.035, 0.05, TIN, verts=24, parent=fl)
for dx in (-0.15, 0.15): box((dx, 0, 0.17), (0.012, 0.126, 0.346), DARKM, parent=fl)
box((0, -0.061, 0.17), (0.26, 0.004, 0.012), DARKM, parent=fl); box((0, -0.061, 0.26), (0.26, 0.004, 0.012), DARKM, parent=fl)
fl.rotation_euler.x = 0.0
f_l = fr(t_leak); T0 = fr(T["flimsy"]["start"])
for i in range(14):
    f0 = fr(t_thin) + 3 + i * 5; gx = S5X - 0.30 + (-0.14 if i % 2 else 0.14)
    d = sph((gx, -0.07, 0.04), 0.016, FUELM, (1, 1, 1.5), seg=12, rings=8)
    for f, zz, sc in ((f0 - 1, 0.17, 0.001), (f0, 0.16, 1.0), (f0 + 9, 0.015, 1.0), (f0 + 10, 0.015, 0.001)):
        d.location = (gx, -0.07, zz); d.scale = (sc,) * 3; d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
pud = cyl((S5X - 0.30, -0.07, 0.004), 0.5, 0.008, mat("puddle", (0.30, 0.17, 0.02), 0.05, 0.2), verts=48)
key_scale(pud, [(fr(t_thin) + 2, (0.001, 0.001, 1.0)), (fr(t_thin) + 3, (0.001, 0.001, 1.0)), (SHOT["S5"][1] + 1, (0.46, 0.46, 1.0))]); pud.scale = (0.001, 0.001, 1.0)
h5, m5 = can((S5X + 0.30, 0.0, 0.0), yaw=math.radians(-14), name="s5", glow_mats=True)
klook(h5, [(1, (S5X + 0.62, 0.0, 0.0)), (T0 + 10, (S5X + 0.30, 0.0, 0.0)), (SHOT["S5"][1] + 1, (S5X + 0.30, 0.0, 0.0))])
for m in m5: glow(m, (fr(t_leak) + 4, fr(t_leak) + 14, SHOT["S5"][1] + 1), (0.10, 0.60, 0.16), peak=0.45)
lamp((S5X + 0.1, -1.4, 1.5), 520, (1.0, 0.95, 0.88), 1.0); lamp((S5X - 0.9, 0.4, 1.0), 160, tuple(ACC), 0.5)
num("THIN TIN", "S5", t_thin - 0.05, hold=max(0.6, t_leak - t_thin - 0.30), wf=0.56, color=(0.85, 0.88, 0.95)); num("LEAKED", "S5", t_leak - 0.05, hold=9.0, wf=0.56, color=WARN)
# =============================================================== S6 (x=100): Norway 1940, snow
S6X = 100.0
box((S6X, 1.0, 0.012), (9.0, 8.0, 0.04), SNOW)
mm = mat("mount", (0.30, 0.36, 0.48), 0.8, emit=((0.25, 0.32, 0.5), 0.25))
for i, (dx, hh, rr) in enumerate(((-2.4, 3.6, 2.0), (0.4, 4.6, 2.6), (2.6, 3.2, 1.8))): cone((S6X + dx, 6.5, hh / 2), rr, hh, mm, 20)
for i, (dx, hh, rr) in enumerate(((-2.4, 0.9, 0.55), (0.4, 1.2, 0.7), (2.6, 0.8, 0.5))): cone((S6X + dx, 6.5 - 0.0, (3.6, 4.6, 3.2)[i] - hh / 2 + 0.0), rr, hh, SNOW, 20)
box((S6X - 0.28, 0.10, 0.10), (0.50, 0.34, 0.20), WOOD, bevel=0.01)
h6a, _ = can((S6X - 0.28, 0.10, 0.20), yaw=math.radians(20), name="s6a"); h6b, _ = can((S6X + 0.30, -0.06, 0.03), yaw=math.radians(-24), name="s6b")
rf = random.Random(3)
for i in range(46):
    x0 = S6X + rf.uniform(-1.0, 1.0); y0 = rf.uniform(-1.2, 0.8); zt = rf.uniform(1.4, 2.0)
    fl_ = sph((x0, y0, zt), 0.012, mat("flake", (1, 1, 1), 0.5, emit=((1, 1, 1), 1.6)), seg=8, rings=6); fa, fb = SHOT["S6"]
    for f, zz in ((fa, zt), (fa + (fb - fa) // 2, zt * 0.5 - 0.05), (fb + 1, -0.1)): fl_.location = (x0 + 0.1 * (f - fa) / max(fb - fa, 1), y0, zz); fl_.keyframe_insert("location", frame=f)
lamp((S6X + 0.4, -1.3, 1.6), 380, (0.85, 0.92, 1.0), 1.0); lamp((S6X - 0.8, 0.3, 1.0), 180, tuple(ACC), 0.6)
num("1940", "S6", t_40 - 0.05, hold=max(0.6, t_nor - t_40 - 0.30), wf=0.44, color=NUMC); num("NORWAY", "S6", t_nor - 0.05, hold=9.0, wf=0.58, color=(1.0, 0.85, 0.10))
# =============================================================== S7 (x=120): copied, kept the nickname
S7X = 120.0
h7o, _ = can((S7X, 0.18, 0.0), yaw=math.radians(8), name="s7o")
hc1, _ = can((S7X - 0.40, -0.12, 0.0), yaw=math.radians(-10), name="s7a"); hc2, _ = can((S7X + 0.40, -0.12, 0.0), yaw=math.radians(14), name="s7b")
pop(hc1, t_copy + 0.05, 1.0, 1.14); pop(hc2, t_copy + 0.42, 1.0, 1.14)
lamp((S7X + 0.5, -1.4, 1.6), 520, (1.0, 0.95, 0.88), 1.1); lamp((S7X - 0.9, 0.4, 1.0), 190, tuple(ACC), 0.6)
num("COPIED", "S7", t_copy - 0.05, hold=max(0.6, t_still - t_copy - 0.35), wf=0.52, color=NUMC); num("STILL JERRY", "S7", t_still - 0.05, hold=9.0, wf=0.60, color=(0.35, 1.0, 0.45))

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
cam_shot("S1", mv((S1X + 0.32, -1.60, 0.58), (S1X + 0.12, -1.28, 0.46)), mv((S1X, 0.0, 0.30), (S1X, 0.0, 0.30)), lens=30, fstop=8.0)
cam_shot("S2", mv((S2X - 0.22, -1.60, 0.80), (S2X + 0.02, -1.32, 0.70)), mv((S2X, 0.0, 0.50), (S2X, 0.0, 0.50)), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X + 0.10, -1.62, 0.92), (S3X + 0.12, -1.34, 0.82)), mv((S3X + 0.05, 0.0, 0.42), (S3X + 0.12, 0.0, 0.42)), lens=30, fstop=8.0)
cam_shot("S4", mv((S4X, -2.55, 1.10), (S4X, -2.20, 0.95)), mv((S4X, 0.2, 0.24), (S4X, 0.2, 0.24)), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X, -1.95, 0.70), (S5X, -1.62, 0.60)), mv((S5X, 0.0, 0.22), (S5X, 0.0, 0.22)), lens=30, fstop=9.0)
cam_shot("S6", mv((S6X - 0.12, -1.80, 0.62), (S6X, -1.50, 0.52)), mv((S6X, 0.0, 0.30), (S6X, 0.0, 0.30)), lens=30, fstop=8.0)
cam_shot("S7", mv((S7X, -2.10, 0.78), (S7X, -1.78, 0.66)), mv((S7X, 0.0, 0.28), (S7X, 0.0, 0.28)), lens=30, fstop=9.0)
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

