"""Short: Marie Curie's notebooks are still radioactive (radium-226, half-life about 1,600 years; lead-lined boxes, waiver, coat-pocket bottles). usage: short_curie.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
People lane (group B), look L5-overcast-cool (dimmed so the radium glow reads). Calm camera, no shake. Demo shot S3: sixteen radium specks above the notebook halve over sixteen hundred years. Hero: Poly Haven binder_notebook (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo16"); LOOK_ID = "L5-overcast-cool"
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
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["half"]["start"] - 0.10, "S4": T["cook"]["start"] - 0.10,
       "S5": T["lead"]["start"] - 0.10, "S6": T["waiver"]["start"] - 0.10, "S7": T["pocket"]["start"] - 0.10, "S8": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_radio = W_("hook", "radioactive", 1.9)
t_radium = W_("answer", "radium", 1.0); t_slow = W_("answer", "slowly", 3.0)
t_16 = W_("half", "sixteen", 2.0); t_years = W_("half", "years", 3.0)
t_furn = W_("cook", "furniture", 0.8); t_cook = W_("cook", "cookbooks", 1.8)
t_lead = W_("lead", ("leadlined", "lead"), 0.9); t_paris = W_("lead", "paris", 3.8)
t_waiver = W_("waiver", "waiver", 2.2)
t_bottles = W_("pocket", "bottles", 1.6); t_pocket = W_("pocket", "pocket", 2.7)
t_still = W_("twist", "still", 3.0)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_radio, t_radium, t_16, t_cook, t_lead, t_waiver, t_pocket]; NU = [t_radio, t_radium, t_16, t_cook, t_lead, t_waiver, t_pocket, t_still]
    ZM = [[t_radio, 0.18, 1.20], [t_radium, 0.16, 1.12], [t_16, 0.16, 1.12], [t_cook, 0.16, 1.12], [t_lead, 0.16, 1.12], [t_waiver, 0.16, 1.12], [t_still, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_curie.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"] * float(os.environ.get("AMB", 0.7)), rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; SUNO = z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"] * float(os.environ.get("SUNK", 0.5)), color=tuple(SUN["color"]), angle=2.5)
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
TEAL = (0.12, 0.95, 0.55); RADM = lambda n, k=1.1: mat(n, TEAL, 0.3, emit=(TEAL, k))
LEAD = mat("lead", (0.30, 0.31, 0.35), 0.42, 0.9); DARKM = mat("dark", (0.07, 0.07, 0.09), 0.6, 0.2)
def lamp_key(lo, pairs):
    for f, e in pairs: lo.data.energy = e; lo.data.keyframe_insert("energy", frame=f)
def emis(m, color, pairs):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in pairs: b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def model(slug, k, loc, name, rz=0.0, drop=None):
    h = z.prop(z.ph_model(slug))
    for o_ in list(z._descendants(h)):
        if drop and o_.type == "MESH" and drop in o_.name: bpy.data.objects.remove(o_, do_unlink=True)
    h.rotation_euler = (0, 0, math.radians(rz)); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    kk = k / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z); h.scale = (kk,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); h.parent = pv; h.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)); pv.location = loc
    return pv, (hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
def specks(cx, cy, z0, f0, f1, n, spread, rise, seed, peak=1.1, r=0.011, period=44):
    rr = random.Random(seed); m_ = mat(f"spk{seed}", TEAL, 0.3, emit=(TEAL, peak))
    for i in range(n):
        x0 = cx + rr.uniform(-spread, spread); y0 = cy + rr.uniform(-spread * 0.6, spread * 0.6); o = sph((x0, y0, z0), r * rr.uniform(0.7, 1.3), m_, seg=10, rings=8); ph = rr.randint(0, period - 1); f = f0 - ph
        while f < f1:
            a = f; b = f + period
            for ff, zz, sc in ((a, z0, 0.001), (a + 4, z0 + rise * 0.08, 1.0), (b - 5, z0 + rise * 0.9, 1.0), (b, z0 + rise, 0.001)):
                if f0 - 2 <= ff <= f1 + 2:
                    o.location = (x0 + 0.02 * math.sin(ff * 0.11 + i), y0, zz); o.scale = (sc,) * 3; o.keyframe_insert("location", frame=ff); o.keyframe_insert("scale", frame=ff)
            f += period
TK = 0.17
def tealglow(loc, pairs, size=0.6): lo = lamp(loc, 0, TEAL, size); lamp_key(lo, [(f, e * TK) for f, e in pairs]); return lo
# =============================================================== S1 (x=0): the notebook, radioactive
S1X = 0.0; E1 = SHOT["S1"][1] + 1
nb1, dim = model("binder_notebook", 0.50, (S1X, 0.0, 0.0), "nb1", rz=-18, drop="closed")
tealglow((S1X, -0.25, 0.30), [(1, 20), (fr(t_radio) - 1, 60), (fr(t_radio) + 6, 200), (E1, 200)], 0.5)
specks(S1X, 0.0, 0.05, fr(t_radio) - 3, E1, 20, 0.16, 0.38, 3)
lamp((S1X - 0.9, -1.3, 1.1), 40, (0.7, 0.8, 1.0), 1.0)
num("RADIOACTIVE", "S1", t_radio - 0.05, hold=9.0, wf=0.60, color=(0.55, 1.0, 0.25))
# =============================================================== S2 (x=20): radium vial next to the notebook
S2X = 20.0; E2 = SHOT["S2"][1] + 1
nb2, _ = model("binder_notebook", 0.40, (S2X - 0.14, 0.02, 0.0), "nb2", rz=-14, drop="closed")
vm = RADM("vial", 0.0); cork = mat("cork", (0.25, 0.15, 0.08), 0.8)
vial = cyl((S2X + 0.20, 0.0, 0.08), 0.032, 0.16, vm, verts=32); cyl((S2X + 0.20, 0.0, 0.175), 0.036, 0.03, cork, verts=24)
emis(vm, TEAL, [(SHOT["S2"][0], 0.0), (fr(t_radium) - 1, 0.0), (fr(t_radium) + 6, 0.7), (E2, 0.7)])
tealglow((S2X + 0.20, -0.25, 0.14), [(SHOT["S2"][0], 0), (fr(t_radium) - 1, 0), (fr(t_radium) + 6, 150), (E2, 150)], 0.4)
specks(S2X + 0.20, 0.0, 0.17, fr(t_radium) + 4, E2, 12, 0.03, 0.34, 5)
lamp((S2X - 0.8, -1.2, 1.0), 40, (0.7, 0.8, 1.0), 1.0)
num("RADIUM", "S2", t_radium - 0.05, hold=max(0.6, t_slow - t_radium - 0.30), wf=0.58, color=TEAL); num("SLOWLY", "S2", t_slow - 0.05, hold=9.0, wf=0.58, color=(1.0, 0.3, 0.15))
# =============================================================== S3 (x=40): DEMO. sixteen radium specks above the notebook; half fade over sixteen hundred years
S3X = 40.0; E3 = SHOT["S3"][1] + 1
nb3, _ = model("binder_notebook", 0.50, (S3X, 0.0, 0.0), "nb3", rz=-10, drop="closed")
tealglow((S3X, -0.30, 0.34), [(SHOT["S3"][0], 120), (E3, 120)], 0.6)
sm = RADM("s3spk", 0.8); rr3 = random.Random(9); order = list(range(16)); rr3.shuffle(order); tf = fr(t_years)
for i in range(16):
    r_, c_ = divmod(i, 4); x_ = S3X + (c_ - 1.5) * 0.085; z_ = 0.20 + (3 - r_) * 0.085
    o = sph((x_, 0.0, z_), 0.026, sm, seg=18, rings=12); pop(o, 0.0 if False else (SHOT["S3"][0] - 1) / FPS + 0.10 + 0.03 * i, 1.0, 1.1)
    if order[i] < 8:
        ff = tf - 14 + order[i] * 3; o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=ff); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=ff + 5)
lamp((S3X - 0.8, -1.2, 1.0), 40, (0.7, 0.8, 1.0), 1.0)
num("1,600 YEARS", "S3", t_16 - 0.05, hold=9.0, wf=0.62, color=(1.0, 0.3, 0.15))
# =============================================================== S4 (x=60): furniture and cookbooks glow too
S4X = 60.0; E4 = SHOT["S4"][1] + 1
ch4, chd = model("WoodenChair_01", 0.62, (S4X + 0.22, 0.12, 0.0), "ch4", rz=-28)
bk4, bkd = model("book_encyclopedia_set_01", 0.30, (S4X - 0.14, -0.04, 0.0), "bk4", rz=12)
tealglow((S4X, -0.40, 0.32), [(SHOT["S4"][0], 50), (fr(t_furn) - 1, 50), (fr(t_furn) + 6, 150), (E4, 150)], 0.8)
specks(S4X - 0.14, -0.04, 0.12, fr(t_furn), E4, 12, 0.10, 0.30, 11); specks(S4X + 0.22, 0.12, 0.30, fr(t_furn), E4, 12, 0.13, 0.36, 12)
lamp((S4X - 0.8, -1.2, 1.0), 40, (0.7, 0.8, 1.0), 1.0)
num("COOKBOOKS", "S4", t_cook - 0.05, hold=9.0, wf=0.58, color=(0.55, 1.0, 0.25))
# =============================================================== S5 (x=80): lead-lined box closes over the notebook
S5X = 80.0; E5 = SHOT["S5"][1] + 1; BW, BD, BH = 0.50, 0.36, 0.14
box((S5X, 0.0, 0.01), (BW, BD, 0.02), LEAD, bevel=0.004)
for sx in (-1, 1): box((S5X + sx * (BW / 2 - 0.01), 0.0, BH / 2), (0.02, BD, BH), LEAD, bevel=0.004)
for sy in (-1, 1): box((S5X, sy * (BD / 2 - 0.01), BH / 2), (BW, 0.02, BH), LEAD, bevel=0.004)
nb5, _ = model("binder_notebook", 0.30, (S5X, 0.0, 0.02), "nb5", rz=-6, drop="closed")
hinge = bpy.data.objects.new("hinge", None); s.collection.objects.link(hinge); hinge.location = (S5X, BD / 2, BH)
box((0, -BD / 2, 0.01), (BW, BD, 0.02), LEAD, bevel=0.004, parent=hinge)
fc = fr(t_lead); hinge.rotation_euler = (math.radians(-115), 0, 0); hinge.keyframe_insert("rotation_euler", frame=fc - 4); hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert("rotation_euler", frame=fc + 14)
hinge.rotation_euler = (math.radians(-115), 0, 0); hinge.keyframe_insert("rotation_euler", frame=SHOT["S5"][0])
tealglow((S5X, 0.0, 0.14), [(SHOT["S5"][0], 90), (fc + 8, 90), (fc + 14, 0), (E5, 0)], 0.3)
specks(S5X, 0.0, 0.08, SHOT["S5"][0], fc + 8, 14, 0.09, 0.26, 13)
lamp((S5X - 0.7, -1.0, 1.0), 40, (0.7, 0.8, 1.0), 1.0); lamp((S5X + 0.6, -0.8, 0.9), 30, (1.0, 0.95, 0.9), 0.8)
num("LEAD-LINED", "S5", t_lead - 0.05, hold=9.0, wf=0.60, color=(0.65, 0.75, 1.0))
# =============================================================== S6 (x=100): a waiver being signed
S6X = 100.0; E6 = SHOT["S6"][1] + 1
paper = mat("paper", (0.92, 0.9, 0.84), 0.9); ink = mat("ink", (0.04, 0.04, 0.08), 0.5)
box((S6X, 0.0, 0.004), (0.34, 0.46, 0.008), paper, bevel=0.002)
for i in range(7): box((S6X, 0.17 - 0.045 * i, 0.0095), (0.26 if i < 6 else 0.14, 0.008, 0.003), ink)
box((S6X - 0.07, -0.145, 0.0095), (0.10, 0.012, 0.003), mat("tealink", (0.8, 0.1, 0.1), 0.6))
sig = box((S6X - 0.07, -0.20, 0.011), (0.16, 0.010, 0.004), ink); sig.scale = (0.001, 1, 1)
tw = fr(t_waiver)
for f, k in ((tw - 1, 0.001), (tw + 24, 1.0), (E6, 1.0)): sig.scale = (k, 1, 1); sig.keyframe_insert("scale", frame=f)
sig.location = (S6X - 0.07, -0.20, 0.011)
pen = bpy.data.objects.new("penpv", None); s.collection.objects.link(pen)
cyl((0, 0, 0.0), 0.007, 0.17, mat("pen", (0.05, 0.1, 0.5), 0.3, 0.6), rot=(math.radians(60), 0, 0), verts=16, parent=pen); box((0, 0.0, 0.0), (0.001, 0.001, 0.001), ink, parent=pen)
for f, x in ((tw - 1, -0.15), (tw + 24, 0.01), (E6, 0.01)): pen.location = (S6X + x, -0.20, 0.07 if f == tw - 1 else 0.05); pen.keyframe_insert("location", frame=f)
lamp((S6X - 0.5, -0.9, 1.1), 90, (1.0, 0.97, 0.92), 1.0); lamp((S6X + 0.6, -0.6, 0.8), 30, (0.7, 0.8, 1.0), 1.0)
num("WAIVER", "S6", t_waiver - 0.05, hold=9.0, wf=0.58, color=(1.0, 0.3, 0.15))
# =============================================================== S7 (x=120): radium bottles in a coat pocket
S7X = 120.0; E7 = SHOT["S7"][1] + 1
wool = mat("wool", (0.10, 0.09, 0.11), 0.9); wool2 = mat("wool2", (0.14, 0.13, 0.15), 0.9)
box((S7X, 0.10, 0.28), (0.52, 0.05, 0.56), wool, bevel=0.01)
vials = []
for i, dx in enumerate((-0.07, 0.0, 0.07)):
    vm_ = RADM(f"pv{i}", 0.0); emis(vm_, TEAL, [(SHOT["S7"][0], 0.0), (fr(t_bottles) - 1, 0.0), (fr(t_bottles) + 6 + 2 * i, 0.7), (E7, 0.7)]); cyl((S7X + dx, 0.05, 0.19 + 0.01 * i), 0.024, 0.15, vm_, verts=24)
box((S7X, 0.03, 0.10), (0.26, 0.03, 0.15), wool2, bevel=0.008); box((S7X, 0.03, 0.17), (0.28, 0.035, 0.02), wool2, bevel=0.006)
tealglow((S7X, -0.25, 0.26), [(SHOT["S7"][0], 0), (fr(t_bottles) - 1, 0), (fr(t_bottles) + 8, 130), (E7, 130)], 0.4)
specks(S7X, 0.05, 0.28, fr(t_bottles) + 6, E7, 10, 0.07, 0.25, 15)
lamp((S7X - 0.8, -1.1, 1.0), 40, (0.7, 0.8, 1.0), 1.0); lamp((S7X + 0.7, -0.8, 0.9), 30, (1.0, 0.95, 0.9), 0.8)
num("COAT POCKET", "S7", t_pocket - 0.05, hold=9.0, wf=0.62, color=TEAL)
# =============================================================== S8 (x=140): the notebook, still radioactive
S8X = 140.0; E8 = SHOT["S8"][1] + 1
nb8, _ = model("binder_notebook", 0.52, (S8X, 0.0, 0.0), "nb8", rz=-20, drop="closed")
tealglow((S8X, -0.25, 0.32), [(SHOT["S8"][0], 100), (fr(t_still), 240), (E8, 240)], 0.5)
specks(S8X, 0.0, 0.05, SHOT["S8"][0], E8, 28, 0.20, 0.45, 17)
lamp((S8X - 0.9, -1.3, 1.1), 40, (0.7, 0.8, 1.0), 1.0)
num("STILL DOING IT", "S8", t_still - 0.05, hold=9.0, wf=0.62, color=(0.55, 1.0, 0.25))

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
cam_shot("S1", mv((S1X + 0.26, -0.92, 0.52), (S1X + 0.10, -0.70, 0.46)), mv((S1X, 0.0, 0.10), (S1X, 0.0, 0.12)), lens=30, fstop=8.0)
cam_shot("S2", mv((S2X - 0.05, -0.95, 0.50), (S2X + 0.02, -0.74, 0.44)), mv((S2X + 0.03, 0.0, 0.09), (S2X + 0.03, 0.0, 0.10)), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X, -1.00, 0.46), (S3X, -0.80, 0.40)), mv((S3X, 0.0, 0.20), (S3X, 0.0, 0.20)), lens=30, fstop=9.0)
cam_shot("S4", mv((S4X, -1.30, 0.38), (S4X, -1.00, 0.34)), mv((S4X, 0.0, 0.24), (S4X, 0.0, 0.24)), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X, -1.10, 0.55), (S5X, -0.85, 0.50)), mv((S5X, 0.0, 0.06), (S5X, 0.0, 0.06)), lens=30, fstop=9.0)
cam_shot("S6", mv((S6X, -0.75, 0.72), (S6X, -0.55, 0.64)), mv((S6X, -0.02, 0.0), (S6X, -0.02, 0.0)), lens=30, fstop=9.0)
cam_shot("S7", mv((S7X, -1.10, 0.30), (S7X, -0.85, 0.28)), mv((S7X, 0.0, 0.24), (S7X, 0.0, 0.24)), lens=30, fstop=9.0)
cam_shot("S8", mv((S8X + 0.20, -1.00, 0.18), (S8X + 0.05, -0.62, 0.24)), mv((S8X, 0.0, 0.12), (S8X, 0.0, 0.16)), lens=30, fstop=8.0)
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


