"""Short: Apollo 13, the square peg in a round hole (the CO2 filter adapter, "the mailbox"). usage: short_apollo.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py). RULES v7: calm camera (no shake); demo shot S5 = the filter is wrapped in cardboard + tape and slides into the round socket.
People lane: Quaternius man = a Mission Control engineer (S2). Hero model: Poly Haven vintage_spacecraft_instrument (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo12"); LOOK_ID = "L6-night-neon"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 1.5; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["crisis"]["start"] - 0.10, "S4": T["fit"]["start"] - 0.10,
       "S5": T["build"]["start"] - 0.10, "S6": T["name"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_sq = W_("hook", "square", 0.3); t_rd = W_("hook", "round", 1.3)
t_bag = W_("answer", ("bags", "bag", "plastic"), 1.5); t_card = W_("answer", ("cardboard", "card"), 2.3); t_duct = W_("answer", ("duct",), 3.0)
t_expl = W_("crisis", "explosion", 0.7); t_three = W_("crisis", ("three", "3"), 1.6); t_co2 = W_("crisis", ("carbon", "co2"), 3.0); t_build_up = W_("crisis", "building", 4.6)
t_sq2 = W_("fit", "square", 2.2); t_rd2 = W_("fit", "round", 4.2)
t_adapt = W_("build", "adapter", 2.4); t_built = W_("build", "built", 4.3); t_aboard = W_("build", "aboard", 5.6)
t_mail = W_("name", "mailbox", 1.2)
t_3b = W_("twist", ("three", "3"), 0.9); t_breath = W_("twist", "breathing", 1.6); t_home = W_("twist", "home", 3.0)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_sq, t_duct, t_co2, t_rd2, t_adapt, t_mail, t_breath]; NU = [t_sq, t_duct, t_co2, t_sq2, t_adapt, t_mail, t_home]
    ZM = [[t_sq, 0.18, 1.20], [t_duct, 0.16, 1.12], [t_co2, 0.16, 1.14], [t_adapt, 0.16, 1.12], [t_mail, 0.16, 1.12], [t_home, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_apollo.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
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
def astro(loc, yaw=0.0, k=1.0, name="a", parent=None):
    r = bpy.data.objects.new("astro_" + name, None); s.collection.objects.link(r); r.location = loc; r.rotation_euler.z = yaw; r.scale = (k,) * 3
    wh = mat("suit", (0.93, 0.93, 0.95), 0.55); gold = mat("visor", (0.95, 0.70, 0.18), 0.12, 1.0); gr = mat("suitgrey", (0.55, 0.56, 0.60), 0.5)
    cyl((0, 0, 0.62), 0.15, 0.52, wh, parent=r); sph((0, 0, 0.90), 0.15, wh, (1, 1, 0.7), parent=r); sph((0, 0, 1.08), 0.145, wh, parent=r)
    sph((0, -0.085, 1.09), 0.11, gold, (1, 0.7, 0.9), parent=r); box((0, 0.17, 0.78), (0.26, 0.12, 0.34), gr, bevel=0.02, parent=r)
    for sx in (-1, 1):
        cyl((sx * 0.07, 0, 0.18), 0.06, 0.36, wh, parent=r); cyl((sx * 0.21, 0, 0.74), 0.05, 0.40, wh, parent=r)
    r.parent = parent; return r
def square_filter(parent, name, size=0.34, depth=0.34):
    """square CO2 canister: grey body + dark frame + 3 ribs on the face. its square face looks along local -x? no: axis = local +x (insertion direction)"""
    grey = mat("canister" + name, (0.60, 0.63, 0.68), 0.45, 0.6); dark = mat("cframe" + name, (0.08, 0.09, 0.10), 0.5, 0.2); lab = mat("clabel" + name, (0.95, 0.75, 0.10), 0.5)
    box((0, 0, 0), (depth, size, size), grey, bevel=0.012, parent=parent)
    box((-depth / 2 - 0.004, 0, 0), (0.016, size * 0.92, size * 0.92), dark, bevel=0.004, parent=parent)
    box((-depth / 2 - 0.012, 0, size * 0.28), (0.012, size * 0.9, size * 0.07), lab, parent=parent)
    box((0, -size / 2 - 0.004, 0.0), (depth * 0.86, 0.010, size * 0.30), lab, parent=parent); box((0, -size / 2 - 0.008, 0.0), (depth * 0.5, 0.008, size * 0.10), dark, parent=parent)
    for j in (-1, 0, 1): box((-depth / 2 - 0.012, 0, j * size * 0.12 - size * 0.02), (0.010, size * 0.78, 0.018), grey, parent=parent)
# =============================================================== materials / palette
TBL = mat("steeltable", (0.30, 0.32, 0.36), 0.35, 0.8)
PANEL = mat("panel", (0.20, 0.22, 0.26), 0.45, 0.7); HOLE = mat("hole", (0.01, 0.01, 0.015), 0.9); RIM = mat("rim", ACC, 0.3, emit=(ACC, 1.2))
CARD = mat("cardboard", (0.62, 0.45, 0.26), 0.8); TAPE = mat("ducttape", (0.55, 0.57, 0.60), 0.18, 0.9); BAG = mat("bag", (0.80, 0.90, 0.98), 0.12, emit=((0.6, 0.8, 1.0), 0.25))
# =============================================================== S1 (x=0): a square peg vs a round hole
S1X = 0.0
box((S1X, 0.40, 1.0), (1.7, 0.14, 1.5), PANEL, bevel=0.02)
cyl((S1X, 0.322, 1.0), 0.20, 0.03, HOLE, rot=(math.radians(90), 0, 0), verts=64); torus((S1X, 0.322, 1.0), 0.205, 0.016, RIM, rot=(math.radians(90), 0, 0))
peg_m = mat("peg", (0.92, 0.55, 0.12), 0.35); peg = box((S1X, -1.2, 1.0), (0.34, 0.50, 0.34), peg_m, bevel=0.012)
# approaches the hole, bumps twice and jams against the rim
seq = [(1, -1.20), (fr(t_sq) - 6, -1.00), (fr(t_sq) + 10, 0.02), (fr(t_sq) + 15, -0.10), (fr(t_rd) - 4, -0.06), (fr(t_rd) + 6, 0.04), (fr(t_rd) + 12, -0.06)]
for f, y in seq: peg.location = (S1X, y, 1.0); peg.keyframe_insert("location", frame=f)
peg.location = (S1X, 0.04, 1.0); peg.keyframe_insert("location", frame=SHOT["S1"][1] + 1)
glow(RIM, (fr(t_rd), fr(t_rd) + 6, fr(t_rd) + 40), ACC, peak=3.5)
lamp((S1X + 0.6, -1.4, 2.4), 260, (1.0, 0.95, 0.9), 1.0)
num("SQUARE PEG", "S1", t_sq - 0.05, hold=9.0, wf=0.62)
# =============================================================== S2 (x=20): Mission Control engineer + bags, cardboard, duct tape
S2X = 20.0
table(S2X, 0.0, 1.5, 0.7)
TZ = 0.85
bag_o = sph((S2X - 0.30, -0.05, TZ + 0.04), 0.13, BAG, (1.5, 1.0, 0.45), seg=20, rings=12); bag_o.rotation_euler.z = 0.3
card_o = box((S2X - 0.02, 0.05, TZ + 0.012), (0.42, 0.32, 0.020), CARD, rot=(0, 0, math.radians(-12)), bevel=0.003)
tape_o = torus((S2X + 0.30, -0.05, TZ + 0.035), 0.075, 0.034, TAPE, rot=(0, 0, 0))
cyl((S2X + 0.30, -0.05, TZ + 0.035), 0.050, 0.060, mat("tapecore", (0.8, 0.8, 0.82), 0.5), verts=24)
for o_, t_ in ((bag_o, t_bag), (card_o, t_card), (tape_o, t_duct)):
    pop(o_, t_, 1.5)
hero = z.character(f"{A}/q_animatedmen/FBX/Male_Suit.fbx", "Idle", 1.8, N + 30)
BASEZ = hero.location.z; YAW = math.pi - hero["facing"]
MANPOS = {"S2": (S2X + 0.05, 0.85, math.radians(float(os.environ.get("MAN_FACE2", 262))))}
def man_update(scene, *args):
    f = scene.frame_current
    for sh, (x, y, face) in MANPOS.items():
        a, b = SHOT[sh]
        if a <= f <= b: hero.location = (x, y, BASEZ); hero.rotation_euler.z = YAW + (face - math.pi); return
    hero.location = (0, 0, -60)
bpy.app.handlers.frame_change_pre.append(man_update)
lamp((S2X + 0.5, -1.6, 2.6), 380, (0.9, 0.95, 1.0), 1.2); lamp((S2X - 0.9, 0.9, 2.2), 120, tuple(ACC), 0.6)
num("DUCT TAPE", "S2", t_duct - 0.05, hold=2.4, wf=0.62, color=ACC)
# =============================================================== S3 (x=40): the lunar module cabin, three astronauts, CO2 rising
S3X = 40.0
wall = mat("cabinwall", (0.30, 0.28, 0.22), 0.6, 0.5)
box((S3X, 0.55, 1.1), (2.2, 0.10, 2.2), wall, bevel=0.02); box((S3X, 0.0, 0.02), (2.2, 1.2, 0.06), mat("cabinfloor", (0.30, 0.30, 0.33), 0.6, 0.4))
h3 = z.prop(z.ph_model("vintage_spacecraft_instrument")); bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(h3))
kk = 0.80 / max(hi_.x - lo_.x, 1e-6); h3.scale = (kk,) * 3; bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(h3))
HERO_ROT = float(os.environ.get("HERO_ROT", 0.0)); h3.rotation_euler.z = math.radians(HERO_ROT); bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(h3))
h3.location = Vector((S3X + 0.0 - (lo_.x + hi_.x) / 2, 0.45 - hi_.y, 1.85 - (lo_.z + hi_.z) / 2 + 0.0))
gl_mats = [m for m in own_mats(h3) if "glass" in m.name.lower()]
for m in gl_mats: glow(m, (fr(t_co2), fr(t_co2) + 14, SHOT["S3"][1] + 1), WARN, peak=1.3)
for i, (dx, dy, yw) in enumerate(((-0.40, -0.05, 0.25), (0.0, 0.15, 0.0), (0.40, -0.05, -0.25))):
    a_ = astro((S3X + dx, dy, 0.03), yaw=yw, k=1.0, name=f"s3_{i}")
    for f, zz in ((1, 0.03), (1 + 22, 0.045), (1 + 44, 0.03), (1 + 66, 0.045), (1 + 88, 0.03), (1 + 110, 0.045), (1 + 132, 0.03)): a_.location = (S3X + dx, dy, zz); a_.keyframe_insert("location", frame=f)
co_m = mat("co2", (0.10, 0.11, 0.10), 0.9, emit=((0.9, 0.25, 0.1), 0.0)); clouds = []
rr = random.Random(5)
for i in range(16):
    cx, cy, cz = S3X + rr.uniform(-0.8, 0.8), rr.uniform(-0.3, 0.3), rr.uniform(0.6, 1.9); c = sph((cx, cy, cz), 0.12, co_m, seg=16, rings=10)
    tt = t_co2 + 0.15 + i * (max(t_build_up + 0.6 - t_co2, 1.0)) / 16; f = fr(tt)
    key_scale(c, [(f - 1, 0.001), (f + 12, rr.uniform(1.3, 2.1)), (SHOT["S3"][1] + 1, rr.uniform(1.8, 2.6))]); c.scale = (0.001,) * 3
glow(co_m, (fr(t_co2), fr(t_co2) + 20, SHOT["S3"][1] + 1), WARN, peak=0.12)
lamp((S3X + 0.2, -1.6, 2.6), 110, (1.0, 0.95, 0.85), 1.2); lamp((S3X, -0.3, 2.3), 100, (1.0, 0.3, 0.2), 0.5)
num("CO2 RISING", "S3", t_co2 - 0.05, hold=2.6, wf=0.62, color=WARN)
# =============================================================== S4 (x=60): square filter vs the round socket
S4X = 60.0
table(S4X, 0.0, 2.0, 0.8)
box((S4X + 0.55, 0.0, TZ + 0.30), (0.50, 0.60, 0.60), PANEL, bevel=0.02)
cyl((S4X + 0.295, 0.0, TZ + 0.30), 0.20, 0.03, HOLE, rot=(0, math.radians(90), 0), verts=64); sock_rim = torus((S4X + 0.295, 0.0, TZ + 0.30), 0.205, 0.016, RIM, rot=(0, math.radians(90), 0))
f4 = bpy.data.objects.new("f4", None); s.collection.objects.link(f4); f4.location = (S4X - 0.50, 0.0, TZ + 0.30)
square_filter(f4, "4")
fkeys = [(1, S4X - 0.55), (fr(t_sq2) - 4, S4X - 0.48), (fr(t_sq2) + 12, S4X + 0.10), (fr(t_rd2) - 4, S4X + 0.02), (fr(t_rd2) + 6, S4X + 0.10), (fr(t_rd2) + 14, S4X + 0.02)]
for f, x in fkeys: f4.location = (x, 0.0, TZ + 0.30); f4.keyframe_insert("location", frame=f)
glow(RIM, (fr(t_rd2), fr(t_rd2) + 6, fr(t_rd2) + 40), ACC, peak=3.5)
lamp((S4X + 0.1, -1.5, 2.4), 260, (1.0, 0.95, 0.9), 1.0)
num("SQUARE", "S4", t_sq2 - 0.05, hold=1.9, wf=0.55, color=(1.0, 0.7, 0.12)); num("ROUND", "S4", t_rd2 - 0.05, hold=1.6, wf=0.55, color=ACC)
# =============================================================== S5 (x=80): DEMO. cardboard + tape wrap the square filter, it slides into the round socket
S5X = 80.0
table(S5X, 0.0, 2.2, 0.8)
box((S5X + 0.78, 0.0, TZ + 0.30), (0.55, 0.62, 0.62), PANEL, bevel=0.02)
cyl((S5X + 0.495, 0.0, TZ + 0.30), 0.255, 0.03, HOLE, rot=(0, math.radians(90), 0), verts=64); torus((S5X + 0.495, 0.0, TZ + 0.30), 0.26, 0.018, RIM, rot=(0, math.radians(90), 0))
asm = bpy.data.objects.new("asm", None); s.collection.objects.link(asm); asm.location = (S5X - 0.30, 0.0, TZ + 0.30)
square_filter(asm, "5")
sleeve = cyl((0.0, 0.0, 0.0), 0.245, 0.36, CARD, rot=(0, math.radians(90), 0), verts=40, parent=asm)
bands = [cyl((dx, 0.0, 0.0), 0.252, 0.05, TAPE, rot=(0, math.radians(90), 0), verts=40, parent=asm) for dx in (-0.14, 0.0, 0.14)]
bag5 = sph((0.0, 0.0, 0.0), 0.28, BAG, (0.55, 1.0, 1.0), parent=asm)
f_a, f_b = fr(t_adapt), fr(t_built)
key_scale(sleeve, [(f_a - 1, (0.001, 0.001, 0.001)), (f_a + 5, (1.0, 1.08, 1.08)), (f_a + 9, (1.0, 1.0, 1.0))]); sleeve.scale = (0.001,) * 3
for i, bd in enumerate(bands): key_scale(bd, [(f_b - 1 + 4 * i, (0.001, 0.001, 0.001)), (f_b + 3 + 4 * i, (1.2, 1.08, 1.08)), (f_b + 7 + 4 * i, (1.0, 1.0, 1.0))]); bd.scale = (0.001,) * 3
key_scale(bag5, [(f_a - 1, (0.001, 0.001, 0.001)), (f_a + 2, (0.001, 0.001, 0.001))]); bag5.scale = (0.001,) * 3
f_c = fr(t_aboard)
for f, x in ((1, S5X - 0.30), (f_c - 3, S5X - 0.30), (f_c + 14, S5X + 0.28), (f_c + 22, S5X + 0.40), (f_c + 40, S5X + 0.40)): asm.location = (x, 0.0, TZ + 0.30); asm.keyframe_insert("location", frame=f)
lamp((S5X + 0.1, -1.6, 2.5), 300, (1.0, 0.95, 0.9), 1.0)
num("ADAPTER", "S5", t_adapt - 0.05, hold=max(0.6, min(2.2, t_built - t_adapt - 0.2)), wf=0.60); num("TAPE + CARDBOARD", "S5", t_built + 0.05, hold=2.0, wf=0.62, color=ACC)
# =============================================================== S6 (x=100): the mailbox
S6X = 100.0
post_m = mat("post", (0.35, 0.22, 0.12), 0.8); mb_m = mat("mailbox", (0.15, 0.30, 0.65), 0.35, 0.4); flag_m = mat("flag", WARN, 0.4, emit=(WARN, 0.8))
box((S6X, 0.0, 0.55), (0.12, 0.12, 1.10), post_m, bevel=0.01)
mb = bpy.data.objects.new("mailbox", None); s.collection.objects.link(mb); mb.location = (S6X, 0.0, 1.10)
box((0, 0, 0.12), (0.56, 0.28, 0.24), mb_m, bevel=0.02, parent=mb); cyl((0, 0, 0.24), 0.14, 0.56, mb_m, rot=(0, math.radians(90), 0), verts=32, parent=mb)
box((-0.285, 0, 0.17), (0.012, 0.25, 0.30), mat("mbdoor", (0.10, 0.20, 0.50), 0.4, 0.4), parent=mb)
fp = bpy.data.objects.new("flagpivot", None); s.collection.objects.link(fp); fp.parent = mb; fp.location = (0.10, -0.15, 0.16)
box((0, 0, 0.09), (0.020, 0.012, 0.18), post_m, parent=fp); box((0.05, 0, 0.17), (0.10, 0.012, 0.07), flag_m, parent=fp)
for f, rx in ((1, 0), (fr(t_mail) - 2, 0), (fr(t_mail) + 8, -90)): fp.rotation_euler.x = math.radians(rx); fp.keyframe_insert("rotation_euler", frame=f)
fp.rotation_euler.x = 0; fp.keyframe_insert("rotation_euler", frame=1)
for f, k in ((fr(t_mail) - 2, 1.0),): pass
key_scale(mb, [(1, 1.0), (fr(t_mail) - 1, 1.0), (fr(t_mail) + 3, 1.10), (fr(t_mail) + 9, 1.0)])
lamp((S6X + 0.4, -1.5, 2.2), 240, (1.0, 0.95, 0.9), 1.0); lamp((S6X - 0.8, -0.4, 1.6), 100, tuple(ACC), 0.5)
num("THE MAILBOX", "S6", t_mail - 0.05, hold=9.0, wf=0.62, color=ACC)
# =============================================================== S7 (x=120): three astronauts breathing, Earth behind, instrument glows green
S7X = 120.0
earth_m = mat("earth", (0.08, 0.30, 0.78), 0.5, emit=((0.15, 0.45, 1.0), 0.55)); land_m = mat("land", (0.20, 0.60, 0.25), 0.8, emit=((0.2, 0.7, 0.3), 0.3))
earth = sph((S7X + 0.9, 14.0, 4.2), 3.6, earth_m, seg=48, rings=24)
for i, (a_, b_, sz) in enumerate(((0.3, 0.9, 0.9), (1.1, 0.2, 0.7), (-0.5, 0.6, 0.6), (0.7, -0.1, 0.5))):
    v = Vector((math.sin(a_ * 0.8) * math.cos(b_ * 0.5), -0.92, math.sin(b_ * 0.6))).normalized() * 3.58
    sph((earth.location.x + v.x, earth.location.y + v.y, earth.location.z + v.z), sz * 0.7, land_m, (1, 0.25, 1), seg=16, rings=10)
rs = random.Random(9)
for i in range(60):
    st_ = sph((S7X + rs.uniform(-9, 9), rs.uniform(22, 30), rs.uniform(0.5, 11)), rs.uniform(0.03, 0.08), mat("star", (1, 1, 1), 0.5, emit=((1, 1, 1), 3.0)))
box((S7X, 1.2, 0.01), (6.0, 6.0, 0.02), mat("deck", (0.12, 0.13, 0.16), 0.6, 0.6))
h7 = z.prop(z.ph_model("vintage_spacecraft_instrument")); bpy.context.view_layer.update(); lo7, hi7 = z._world_bounds(z._descendants(h7))
k7 = 0.75 / max(hi7.x - lo7.x, 1e-6); h7.scale = (k7,) * 3; h7.rotation_euler.z = math.radians(HERO_ROT); bpy.context.view_layer.update(); lo7, hi7 = z._world_bounds(z._descendants(h7))
h7.location = Vector((S7X - (lo7.x + hi7.x) / 2, 0.9 - (lo7.y + hi7.y) / 2, 1.62 - (lo7.z + hi7.z) / 2))
gl7 = [m for m in own_mats(h7) if "glass" in m.name.lower()]
for m in gl7: glow(m, (fr(t_breath), fr(t_breath) + 14, SHOT["S7"][1] + 1), (0.2, 1.0, 0.35), peak=1.3)
for i, (dx, dy, yw) in enumerate(((-0.55, 0.15, 0.3), (0.0, -0.20, 0.0), (0.55, 0.15, -0.3))):
    ao = astro((S7X + dx, dy, 0.03), yaw=yw, k=1.0, name=f"s7_{i}")
    for f, zz in ((1, 0.03), (1 + 24, 0.045), (1 + 48, 0.03), (1 + 72, 0.045), (1 + 96, 0.03), (1 + 120, 0.045), (1 + 144, 0.03)): ao.location = (S7X + dx, dy, zz); ao.keyframe_insert("location", frame=f)
lamp((S7X, -1.8, 2.6), 300, (1.0, 0.97, 0.92), 1.4); lamp((S7X + 1.5, 4.0, 3.0), 300, (0.4, 0.6, 1.0), 2.0)
num("ALL THREE HOME", "S7", t_home - 0.45, hold=9.0, wf=0.62, color=(0.3, 1.0, 0.4), screen_y=0.78)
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
cam_shot("S1", mv((S1X + 0.30, -2.10, 1.25), (S1X + 0.12, -1.75, 1.15)), mv((S1X, 0.1, 1.0), (S1X, 0.1, 1.0)), lens=32, fstop=7.0)
cam_shot("S2", mv((S2X - 0.10, -1.95, 1.35), (S2X + 0.0, -1.70, 1.30)), mv((S2X, 0.3, 1.05), (S2X + 0.02, 0.3, 1.02), 0.9), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X + 0.0, -3.4, 1.35), (S3X + 0.0, -2.95, 1.30)), mv((S3X, 0.2, 1.05), (S3X, 0.2, 1.05)), lens=30, fstop=9.0)
cam_shot("S4", mv((S4X - 0.20, -1.85, 1.50), (S4X - 0.05, -1.55, 1.42)), mv((S4X + 0.05, 0.0, 1.12), (S4X + 0.08, 0.0, 1.12)), lens=30, fstop=8.0)
cam_shot("S5", mv((S5X - 0.10, -2.95, 1.55), (S5X + 0.05, -2.65, 1.45)), mv((S5X + 0.05, 0.0, 1.13), (S5X + 0.10, 0.0, 1.13)), lens=30, fstop=8.0)
cam_shot("S6", mv((S6X + 0.10, -1.9, 1.45), (S6X + 0.0, -1.55, 1.40)), mv((S6X, 0.0, 1.22), (S6X, 0.0, 1.22)), lens=32, fstop=7.0)
cam_shot("S7", mv((S7X, -3.6, 1.30), (S7X, -3.1, 1.25)), mv((S7X, 0.5, 1.10), (S7X, 0.5, 1.10)), lens=30, fstop=9.0)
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
