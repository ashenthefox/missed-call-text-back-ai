"""Short: why some streetlights are orange (sodium-vapor lamps; low-pressure sodium is nearly one colour, astronomers like it, Flagstaff). usage: short_streetlight.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Object lane (group A), look L6-night-neon. Calm camera, no shake. Demo shot S4: the lamp flips from white to orange and red/green/blue balls lose their colours. Hero: Poly Haven street_lamp_02 (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo15"); LOOK_ID = "L6-night-neon"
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
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["one"]["start"] - 0.10, "S4": T["vanish"]["start"] - 0.10,
       "S5": T["eff"]["start"] - 0.10, "S6": T["astro"]["start"] - 0.10, "S7": T["flag"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_orange = W_("hook", "orange", 2.0)
t_burn = W_("answer", "burn", 0.4); t_sodium = W_("answer", "sodium", 0.8); t_glows = W_("answer", "glows", 2.4)
t_one = W_("one", "one", 3.0); t_lp = W_("one", ("lowpressure", "low"), 0.6)
t_van = W_("vanish", ("vanishes", "vanish"), 2.2)
t_eff = W_("eff", "efficient", 2.6)
t_astro = W_("astro", "astronomers", 0.2); t_filter = W_("astro", "filter", 3.0)
t_flag = W_("flag", "flagstaff", 0.2); t_dark = W_("flag", "dark", 2.6)
t_erase = W_("twist", ("erases", "erase"), 1.2); t_stars = W_("twist", "stars", 2.6)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_orange, t_sodium, t_one, t_van, t_eff, t_filter, t_stars]; NU = [t_orange, t_sodium, t_one, t_van, t_eff, t_filter, t_flag]
    ZM = [[t_orange, 0.18, 1.20], [t_sodium, 0.16, 1.12], [t_van, 0.16, 1.14], [t_eff, 0.16, 1.12], [t_filter, 0.16, 1.12], [t_stars, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_streetlight.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; SUNO = z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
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
LK = float(os.environ.get("LAMP_K", 1.0))
def lamp(loc, energy, color=(1, 1, 1), size=0.6): return _lamp(loc, energy * LK, color, size)
ORANGE = (1.0, 0.40, 0.02); DARKM = mat("dark", (0.10, 0.10, 0.12), 0.5, 0.6); GREYM = lambda n: mat(n, (0.45, 0.47, 0.52), 0.5, 0.2, emit=((0.45, 0.47, 0.52), 0.25))
def lamp_key(lo, pairs):
    for f, e in pairs: lo.data.energy = e * LK; lo.data.keyframe_insert("energy", frame=f)
def emis(m, color, pairs):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in pairs: b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def lantern(loc, k=1.0, name="l"):
    h = z.prop(z.ph_model("street_lamp_02")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    kk = k / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z); h.scale = (kk,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); h.parent = pv; h.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)); pv.location = loc
    ms = own_mats(h); bulb = next(m for m in ms if "bulb" in m.name.lower()); glass = next(m for m in ms if "glass" in m.name.lower())
    return pv, bulb, glass, (loc[0], loc[1], loc[2] + 0.64 * k)
def lit(bulb, glass, pairs, peak):
    emis(bulb, ORANGE, [(f, v * peak) for f, v in pairs]); emis(glass, ORANGE, [(f, v * peak * 0.18) for f, v in pairs])
# =============================================================== S1 (x=0): the hero lantern glows orange
S1X = 0.0
p1, b1, g1, hd1 = lantern((S1X, 0.0, 0.0), 1.0, "s1")
E1 = SHOT["S1"][1] + 1
lit(b1, g1, [(1, 0.05), (18, 0.7), (fr(t_orange) - 2, 0.7), (fr(t_orange) + 5, 1.0), (fr(t_orange) + 30, 0.7), (E1, 0.7)], 1.2)
lo1 = lamp((hd1[0], hd1[1] - 0.12, hd1[2]), 0, ORANGE, 0.3); lamp_key(lo1, [(1, 10), (18, 140), (fr(t_orange) + 5, 260), (fr(t_orange) + 30, 140), (E1, 140)])
lamp((S1X - 0.9, -1.3, 1.1), 90, (0.5, 0.6, 1.0), 1.0)
num("ORANGE", "S1", t_orange - 0.05, hold=9.0, wf=0.58, color=ORANGE)
# =============================================================== S2 (x=20): sodium glows in a lamp tube
S2X = 20.0; TZ = 0.45
tube_m = mat("tube", (0.25, 0.12, 0.02), 0.4, emit=(ORANGE, 0.0))
cyl((S2X, 0.0, TZ), 0.055, 0.62, tube_m, rot=(0, math.radians(90), 0), verts=40)
for sx in (-1, 1):
    cyl((S2X + sx * 0.335, 0.0, TZ), 0.064, 0.06, DARKM, rot=(0, math.radians(90), 0), verts=32); box((S2X + sx * 0.335, 0.0, TZ / 2 - 0.02), (0.05, 0.05, TZ - 0.06), DARKM)
box((S2X, 0.0, 0.01), (0.9, 0.22, 0.02), DARKM)
E2 = SHOT["S2"][1] + 1
emis(tube_m, ORANGE, [(SHOT["S2"][0], 0.0), (fr(t_sodium) - 1, 0.0), (fr(t_sodium) + 6, 1.3), (E2, 1.3)])
lo2 = lamp((S2X, -0.45, TZ + 0.1), 0, ORANGE, 0.5); lamp_key(lo2, [(SHOT["S2"][0], 0), (fr(t_sodium) - 1, 0), (fr(t_sodium) + 6, 220), (E2, 220)])
lamp((S2X - 0.8, -1.2, 1.0), 90, (0.5, 0.6, 1.0), 1.0)
num("SODIUM", "S2", t_sodium - 0.05, hold=max(0.6, t_glows - t_sodium - 0.30), wf=0.56, color=(1.0, 0.85, 0.30)); num("ORANGE", "S2", t_glows - 0.05, hold=9.0, wf=0.56, color=ORANGE)
# =============================================================== S3 (x=40): the spectrum, one line stays lit
S3X = 40.0
cols = [(0.45, 0.05, 0.85), (0.10, 0.25, 1.0), (0.05, 0.85, 0.35), (0.85, 0.85, 0.05), (1.0, 0.58, 0.0), (1.0, 0.22, 0.02), (0.95, 0.03, 0.03)]
S3E = SHOT["S3"][1] + 1
for i, c in enumerate(cols):
    m_ = mat(f"spec{i}", c, 0.4, emit=(c, 1.0)); xx = S3X + (i - 3) * 0.118
    pv_ = bpy.data.objects.new(f"specpv{i}", None); s.collection.objects.link(pv_); pv_.location = (xx, 0.0, 0.45)
    b_ = box((0, 0, 0), (0.105, 0.04, 0.46), m_, bevel=0.006, parent=pv_)
    if i == 4:
        emis(m_, c, [(SHOT["S3"][0], 1.0), (fr(t_one) - 2, 1.0), (fr(t_one) + 6, 1.4), (S3E, 1.4)]); key_scale(pv_, [(fr(t_one) - 2, 1.0), (fr(t_one) + 6, 1.18), (fr(t_one) + 12, 1.10)])
    else:
        emis(m_, c, [(SHOT["S3"][0], 1.0), (fr(t_one) - 2, 1.0), (fr(t_one) + 8, 0.04), (S3E, 0.04)])
box((S3X, 0.04, 0.45), (1.1, 0.02, 0.62), mat("specback", (0.02, 0.02, 0.03), 0.8), bevel=0.01)
lamp((S3X, -1.1, 1.2), 60, (0.6, 0.7, 1.0), 1.2)
num("ONE COLOR", "S3", t_one - 0.05, hold=9.0, wf=0.58, color=ORANGE)
# =============================================================== S4 (x=60): DEMO. white light -> orange light, red/green/blue balls lose colour
S4X = 60.0
p4, b4, g4, hd4 = lantern((S4X, 0.38, 0.0), 0.9, "s4")
t_flip = W_("vanish", "light", 0.8); fF = fr(t_flip); S4E = SHOT["S4"][1] + 1
lit(b4, g4, [(1, 0.0), (fF - 1, 0.0), (fF + 6, 1.0), (S4E, 1.0)], 1.2)
for nm, c, dx in (("red", (0.85, 0.05, 0.05), -0.30), ("green", (0.05, 0.65, 0.10), 0.0), ("blue", (0.06, 0.18, 0.90), 0.30)):
    sph((S4X + dx, -0.05, 0.12), 0.115, mat("ball_" + nm, c, 0.35), seg=32, rings=20)
wl = lamp((S4X, -1.1, 1.3), 0, (1, 1, 1), 0.9); lamp_key(wl, [(1, 220), (fF - 1, 220), (fF + 7, 0), (S4E, 0)])
ol = lamp((S4X, -1.0, 1.0), 0, (1.0, 0.10, 0.0), 0.9); lamp_key(ol, [(1, 0), (fF - 1, 0), (fF + 7, 140), (S4E, 140)])
_fl = lamp((S4X - 0.9, -0.8, 1.0), 0, (0.5, 0.6, 1.0), 1.0); lamp_key(_fl, [(1, 30), (fF - 1, 30), (fF + 7, 0), (S4E, 0)])
_bg = bpy.data.worlds["sky"].node_tree.nodes["Background"].inputs["Strength"]; _hs = LOOK["hdri_strength"]
for f_, k_ in ((1, 1.0), (SHOT["S4"][0] - 1, 1.0), (SHOT["S4"][0], 1.0), (fF - 1, 1.0), (fF + 7, 0.015), (S4E, 0.015), (S4E + 1, 1.0)): _bg.default_value = _hs * k_; _bg.keyframe_insert("default_value", frame=f_)
for f_, k_ in ((1, 1.0), (fF - 1, 1.0), (fF + 7, 0.0), (S4E, 0.0), (S4E + 1, 1.0)): SUNO.data.energy = SUN["strength"] * k_; SUNO.data.keyframe_insert("energy", frame=f_)
num("VANISHES", "S4", t_van - 0.05, hold=9.0, wf=0.58, color=ORANGE)
# =============================================================== S5 (x=80): efficient, one tall bar
S5X = 80.0
S5E = SHOT["S5"][1] + 1; t_bad = W_("eff", "bad", 0.9)
for i, (hh, c, tt) in enumerate(((0.26, None, t_bad - 0.6), (0.34, None, t_bad - 0.3), (0.42, None, t_bad), (0.80, ORANGE, t_eff - 0.35))):
    xx = S5X + (i - 1.5) * 0.23; pv_ = bpy.data.objects.new(f"barpv{i}", None); s.collection.objects.link(pv_); pv_.location = (xx, 0.0, 0.0)
    m_ = mat(f"bar{i}", c or (0.45, 0.47, 0.52), 0.45, 0.2, emit=((c or (0.45, 0.47, 0.52)), 1.0 if c else 0.3)); box((0, 0, hh / 2), (0.17, 0.13, hh), m_, bevel=0.01, parent=pv_)
    f_ = fr(tt); key_scale(pv_, [(f_ - 1, (1, 1, 0.001)), (f_ + 8, (1, 1, 1.08)), (f_ + 13, (1, 1, 1.0))]); pv_.scale = (1, 1, 0.001)
lamp((S5X, -1.2, 1.2), 140, (0.9, 0.95, 1.0), 1.0); lamp((S5X + 0.5, -1.0, 0.9), 110, ORANGE, 0.8)
num("EFFICIENT", "S5", t_eff - 0.05, hold=9.0, wf=0.58, color=ORANGE)
# =============================================================== S6 (x=100): the filter removes the one colour, the stars pass
S6X = 100.0; S6E = SHOT["S6"][1] + 1
box((S6X, 0.0, 0.45), (0.035, 0.45, 0.72), mat("plate", (0.03, 0.05, 0.14), 0.1, 0.6, emit=((0.1, 0.2, 0.6), 0.6)), bevel=0.004)
torus((S6X, 0.0, 0.45), 0.30, 0.012, mat("plater", (0.3, 0.4, 0.9), 0.3, 0.8, emit=((0.3, 0.5, 1.0), 1.2)), rot=(0, math.radians(90), 0))
rr6 = random.Random(11); orm = mat("odot", ORANGE, 0.3, emit=(ORANGE, 2.4)); wsm = mat("wdot", (1, 1, 1), 0.3, emit=((1, 1, 1), 3.0))
t0 = fr(t_astro + 0.9)
for i in range(14):
    zz = 0.30 + rr6.uniform(0, 0.30); yy = rr6.uniform(-0.05, 0.05); f0 = t0 + i * 6; d = sph((S6X - 0.85, yy, zz), 0.03, orm, seg=14, rings=10)
    for f, xx, sc in ((f0 - 1, S6X - 0.85, 0.001), (f0, S6X - 0.85, 1.0), (f0 + 30, S6X - 0.04, 1.0), (f0 + 32, S6X - 0.03, 0.001)):
        d.location = (xx, yy, zz); d.scale = (sc,) * 3; d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
for i in range(5):
    zz = 0.28 + 0.09 * i; f0 = t0 + 4 + i * 14; d = sph((S6X - 0.85, 0.0, zz), 0.022, wsm, seg=14, rings=10)
    for f, xx, sc in ((f0 - 1, S6X - 0.85, 0.001), (f0, S6X - 0.85, 1.0), (f0 + 66, S6X + 0.85, 1.0), (f0 + 67, S6X + 0.85, 0.001)):
        d.location = (xx, 0.0, zz); d.scale = (sc,) * 3; d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
lamp((S6X, -1.3, 1.2), 80, (0.5, 0.6, 1.0), 1.2)
num("FILTERED", "S6", t_filter - 0.05, hold=9.0, wf=0.58, color=(0.55, 0.75, 1.0))
# =============================================================== S7 (x=120): Flagstaff keeps its stars
S7X = 120.0; S7E = SHOT["S7"][1] + 1
for i in range(9):
    bw = 0.34 + 0.05 * (i % 3); bh = 0.16 + 0.07 * ((i * 5) % 4); bx = S7X + (i - 4) * 0.5; box((bx, 2.4, bh / 2), (bw, 0.3, bh), mat(f"bld{i}", (0.03, 0.03, 0.06), 0.7), bevel=0.01)
    for j in range(3):
        wm = mat(f"win{i}_{j}", ORANGE, 0.4, emit=(ORANGE, 5.0)); box((bx - bw / 2 + 0.07 + 0.09 * j, 2.24, 0.06 + 0.05 * (j % 2)), (0.035, 0.01, 0.045), wm)
p7, b7, g7, hd7 = lantern((S7X - 0.35, -0.35, 0.0), 0.85, "s7")
lit(b7, g7, [(1, 1.0), (S7E, 1.0)], 1.2); lo7 = lamp((hd7[0], hd7[1] - 0.12, hd7[2]), 150, ORANGE, 0.3)
rs7 = random.Random(21); stm = mat("star7", (1, 1, 1), 0.5, emit=((1, 1, 1), 5.0))
for i in range(110):
    tt = (t_erase - 0.15 + 0.012 * i) if i < 100 else t_stars; st = sph((S7X + rs7.uniform(-3.2, 3.2), 5.0, rs7.uniform(0.9, 3.4)), rs7.uniform(0.012, 0.03), stm, seg=8, rings=6); pop(st, tt, 1.0, 1.0)
lamp((S7X + 0.4, -1.3, 1.0), 50, (0.5, 0.6, 1.0), 1.0)
num("FLAGSTAFF", "S7", t_flag - 0.05, hold=max(0.6, t_erase - t_flag - 0.35), wf=0.58, color=ORANGE); num("STARS", "S7", t_stars - 0.05, hold=9.0, wf=0.48, color=(1.0, 1.0, 1.0))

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
cam_shot("S1", mv((S1X + 0.35, -1.75, 0.24), (S1X + 0.15, -1.40, 0.30)), mv((S1X, 0.0, 0.60), (S1X, 0.0, 0.64)), lens=30, fstop=8.0)
cam_shot("S2", mv((S2X - 0.05, -1.55, 0.58), (S2X + 0.03, -1.25, 0.52)), mv((S2X, 0.0, 0.45), (S2X, 0.0, 0.45)), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X, -1.50, 0.55), (S3X, -1.22, 0.50)), mv((S3X, 0.0, 0.45), (S3X, 0.0, 0.45)), lens=30, fstop=9.0)
cam_shot("S4", mv((S4X, -1.70, 0.62), (S4X, -1.40, 0.52)), mv((S4X, 0.0, 0.33), (S4X, 0.0, 0.33)), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X, -1.95, 0.58), (S5X, -1.62, 0.52)), mv((S5X, 0.0, 0.38), (S5X, 0.0, 0.38)), lens=30, fstop=9.0)
cam_shot("S6", mv((S6X, -1.75, 0.58), (S6X, -1.45, 0.52)), mv((S6X, 0.0, 0.42), (S6X, 0.0, 0.42)), lens=30, fstop=9.0)
cam_shot("S7", mv((S7X, -2.20, 0.40), (S7X, -1.85, 0.46)), mv((S7X, 2.5, 0.95), (S7X, 2.5, 1.30)), lens=30, fstop=10.0)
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

