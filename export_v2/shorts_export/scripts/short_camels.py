"""Ashen A-1 n=1 (2026-12-20): 'The US Army Imported Camels To Texas'. Pack L1 CAMELS.
ORIGINAL ash-grey fox mascot with orange scarf + blue cavalry cap (built from primitives, reused from short_goldfish.py) plays the army man;
original cartoon dromedaries; game HUD counter parented to each camera.
usage: short_camels.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=camels_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "camels_vo")
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    for x in WD:
        if norm(x["w"]) == c and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3, after=None):
    a = T[line]["start"] - 0.05 if after is None else after
    return word(c, a, T[line]["end"] + 0.3, T[line]["start"] + dflt)
END_T = T["end"]["end"] + 1.2; N = fr(END_T)
HS, B1S, B2S, B3S, B4S, B5S, ES = (T[k]["start"] for k in ("hook", "b1", "b2", "b3", "b4", "b5", "end"))
t_army = W_("hook", "army", 0.5); t_33 = W_("hook", "thirtythree", 1.3); t_camels = W_("hook", "camels", 1.9)
t_cong = W_("b1", "congress", 0.2); t_thirty = W_("b1", "thirty", 0.9); t_thou = W_("b1", "thousand", 1.2); t_1855 = W_("b1", "eighteen", 2.0)
t_sea = W_("b2", "sea", 0.3); t_died = W_("b2", "died", 1.3); t_calves = W_("b2", "calves", 2.4)
t_may = W_("b3", "may", 0.0); t_1856 = W_("b3", "eighteen", 0.6); t_34 = W_("b3", "thirtyfour", 1.8); t_landed = W_("b3", "landed", 2.4)
t_sold = W_("b4", "sold", 0.8); t_1860 = W_("b4", "eighteen", 1.8)
t_sal = W_("b5", "saluted", 0.6); t_spat = W_("b5", "spat", 2.3); t_hat = W_("b5", "hat", 3.0)
t_true = W_("end", "true", 1.0)
CUTS = [("S1", 0.0), ("S1b", max(t_33 - 0.12, 1.0)),
        ("S2", B1S - 0.10), ("S2b", t_thirty - 0.14), ("S2c", t_1855 - 0.10),
        ("S3", B2S - 0.10), ("S3b", t_died - 0.45), ("S3c", t_calves - 0.12),
        ("S4", B3S - 0.10), ("S4b", t_34 - 0.12),
        ("S5", B4S - 0.10),
        ("S6", B5S - 0.10), ("S6b", t_spat - 0.72), ("S6c", t_spat + 0.30),
        ("S7", ES - 0.10)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
MILE = [(0.0, "33", (1.0, 0.8, 0.1)), (t_died, "32", (1.0, 0.2, 0.15)), (t_calves, "34", (0.3, 1.0, 0.45)), (B4S - 0.10, None, None)]
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2))
    [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_thirty, t_died, t_calves, t_sold, t_spat]; NU = [t_33, t_thou, t_1855, t_died, t_calves, t_34, t_sold, t_true]
    ZM = [[t_33, 0.16, 1.12], [t_thou, 0.16, 1.12], [t_34, 0.2, 1.16], [t_spat, 0.16, 1.12]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_34 + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_33 - 0.2, 2.6]}, open("out/scamels_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
s.view_settings.exposure = float(os.environ.get('EXPO', -1.1))
wd = bpy.data.worlds.new("sky"); s.world = wd; wd.use_nodes = True; bgn = wd.node_tree.nodes["Background"]
bgn.inputs["Color"].default_value = (0.12, 0.48, 1.0, 1); bgn.inputs["Strength"].default_value = float(os.environ.get("SKY_K", 2.0))
D2R = math.radians
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def pbr(name, col, rough=0.35, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha; return m, b
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def box(c, sz, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat)
    if parent is not None: o.parent = parent; o.location = c; o.rotation_euler = rot
    return o
def sph(c, r, sc, mat, parent=None, seg_=24, ring=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=ring, radius=r, location=c); o = bpy.context.object; o.scale = sc; o.data.materials.append(mat); smooth(o)
    if parent is not None: o.parent = parent; o.location = c
    return o
def cone(c, r1, r2, d, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r1, radius2=r2, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat); smooth(o)
    if parent is not None: o.parent = parent; o.location = c; o.rotation_euler = rot
    return o
def cyl(c, r, d, mat, v=32, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat); smooth(o)
    if parent is not None: o.parent = parent; o.location = c; o.rotation_euler = rot
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e); e.location = loc
    if parent is not None: e.parent = parent
    return e
def txt3d(body, size, mat, extrude=0.06):
    cu = bpy.data.curves.new("tx_" + body, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.015 * size
    ob = bpy.data.objects.new("tx_" + body, cu); s.collection.objects.link(ob); cu.materials.append(mat); return ob
# ---------------- colours / materials
ASH = (0.50, 0.52, 0.58); LIGHT = (0.93, 0.92, 0.90); DARK = (0.10, 0.10, 0.13); ORANGE = (1.0, 0.42, 0.04)
M_ASH, _ = pbr("ash", ASH, 0.8); M_LIGHT, _ = pbr("light", LIGHT, 0.8); M_DARK, _ = pbr("dark", DARK, 0.6); M_ORG, _ = pbr("scarf", ORANGE, 0.7)
M_EYE, _ = pbr("eye", (0.98, 0.98, 1.0), 0.15); M_PUP, _ = pbr("pup", (0.02, 0.02, 0.03), 0.1); M_HI, _ = emat((1, 1, 1), 4.0, "hi")
M_MOUTH, _ = pbr("mouth", (0.25, 0.04, 0.06), 0.8); M_EARIN, _ = pbr("earin", (0.22, 0.17, 0.20), 0.8)
RED = (0.90, 0.06, 0.08); BLUE = (0.10, 0.30, 0.95); GOLD = (1.0, 0.8, 0.1); CYAN = (0.2, 0.9, 1.0); GREEN = (0.3, 1.0, 0.45)
M_NAVY, _ = pbr("navy", (0.06, 0.12, 0.40), 0.55); M_GOLDM, _ = pbr("goldm", (0.95, 0.72, 0.12), 0.25, 0.6)
M_CAMEL, _ = pbr("camel", (0.66, 0.36, 0.13), 0.85); M_CAMEL2, _ = pbr("camel2", (0.86, 0.62, 0.38), 0.85); M_CDARK, _ = pbr("camdark", (0.22, 0.12, 0.06), 0.7)
M_SAND, _ = pbr("sand", (0.95, 0.66, 0.28), 0.95); M_RUST, _ = pbr("rust", (0.74, 0.38, 0.22), 0.9); M_RUST2, _ = pbr("rust2", (0.82, 0.50, 0.30), 0.9)
M_CACT, _ = pbr("cactus", (0.22, 0.58, 0.28), 0.7); M_WOOD, _ = pbr("wood", (0.55, 0.33, 0.16), 0.6); M_WOOD2, _ = pbr("wood2", (0.78, 0.55, 0.30), 0.6)
M_WATER, _ = pbr("water", (0.03, 0.30, 0.75), 0.12); M_FOAM, _ = pbr("foam", (0.97, 0.98, 1.0), 0.5); M_WHITE, _ = pbr("white", (0.96, 0.96, 0.94), 0.8)
M_CRATE, _ = pbr("crate", (0.62, 0.40, 0.20), 0.6); M_BAG, _ = pbr("bag", (0.70, 0.55, 0.30), 0.85); M_COIN, _ = pbr("coin", (1.0, 0.78, 0.12), 0.25, 0.8)
M_SPIT, _ = emat((0.75, 1.0, 0.45), 1.6, "spit"); M_HALO, _ = emat((1.0, 0.9, 0.4), 2.4, "halo"); M_PALE, _ = pbr("pale", (0.75, 0.75, 0.80), 0.9)
OX = dict(A=0.0, B=40.0, C=80.0, D=120.0)
def lights_at(ox):
    light("AREA", (ox - 2.6, -3.6, 3.6), 520, (1.0, 0.95, 0.88), 3.0, (D2R(55), 0, D2R(-30))); light("AREA", (ox + 3.2, -3.2, 2.2), 260, (0.85, 0.9, 1.0), 3.0, (D2R(70), 0, D2R(35)))
    light("AREA", (ox + 0.2, 0.2, 4.2), 220, (1.0, 1.0, 1.0), 3.0, (0, 0, 0)); light("AREA", (ox - 0.8, -1.8, 1.4), 90, (1.0, 0.98, 0.95), 1.5, (D2R(85), 0, D2R(-20)))
def big_lights_at(ox, oy=-5.0):
    light("AREA", (ox - 5.0, oy - 3.0, 7.0), 2600, (1.0, 0.95, 0.88), 6.0, (D2R(45), 0, D2R(-30))); light("AREA", (ox + 6.0, oy - 3.0, 5.0), 1300, (0.85, 0.9, 1.0), 6.0, (D2R(60), 0, D2R(35)))
    light("AREA", (ox, oy + 4.0, 9.0), 1400, (1.0, 1.0, 1.0), 8.0, (0, 0, 0))
def mesas(ox, y=13.0):
    for (dx, w, h, m) in ((-9, 5, 4.5, M_RUST), (-3.5, 4, 3, M_RUST2), (2.5, 6, 5.5, M_RUST), (9, 4.5, 3.6, M_RUST2)):
        box((ox + dx, y + (dx % 3), h / 2 - 0.1), (w, 3.5, h), m)
def cactus(ox, x, y, h=1.2):
    cyl((ox + x, y, h / 2), 0.11, h, M_CACT, 16); sph((ox + x, y, h), 0.11, (1, 1, 1), M_CACT, None, 16, 10)
    for sx_, hz in ((-1, 0.62), (1, 0.8)):
        cyl((ox + x + sx_ * 0.2, y, h * hz), 0.07, 0.3, M_CACT, 12, (0, D2R(90), 0)); cyl((ox + x + sx_ * 0.3, y, h * hz + 0.14), 0.07, 0.3, M_CACT, 12)
# ---------------- camel (original cartoon dromedary; local front = -y)
def build_camel(name, loc, sc=1.0, yaw=0.0, parent=None):
    root = empty(name, loc, parent); root.scale = (sc, sc, sc); root.rotation_euler = (0, 0, yaw)
    sph((0, 0, 1.0), 0.5, (0.65, 1.35, 0.72), M_CAMEL, root); sph((0, -0.42, 1.05), 0.34, (1.0, 1.0, 1.05), M_CAMEL, root, 20, 12); sph((0, 0.10, 1.42), 0.30, (1.0, 1.15, 1.05), M_CAMEL, root, 20, 12)
    sph((0, 0.38, 0.98), 0.34, (1.0, 1.0, 0.95), M_CAMEL, root, 20, 12)
    NP = empty(name + "_neck", (0, -0.52, 1.15), root)
    cyl((0, -0.14, 0.35), 0.15, 0.75, M_CAMEL, 20, (D2R(22), 0, 0), NP); sph((0, -0.37, 0.78), 0.21, (1.0, 1.15, 0.95), M_CAMEL, NP, 24, 16)
    MUZ = sph((0, -0.56, 0.70), 0.14, (1.05, 1.05, 0.8), M_CAMEL2, NP, 20, 12)
    for sx in (-1, 1):
        sph((sx * 0.12, -0.50, 0.86), 0.08, (1, 1, 1.1), M_EYE, NP, 14, 10); sph((sx * 0.12, -0.575, 0.86), 0.045, (1, 1, 1.1), M_PUP, NP, 10, 8)
        cone((sx * 0.14, -0.30, 0.98), 0.06, 0.0, 0.16, M_CAMEL, (0, 0, 0), NP); sph((sx * 0.05, -0.68, 0.72), 0.02, (1, 1, 1), M_CDARK, NP, 8, 6)
    sph((0, -0.66, 0.65), 0.06, (1.6, 0.7, 0.4), M_CDARK, NP, 10, 6)
    cyl((0, 0.74, 1.06), 0.035, 0.45, M_CAMEL, 10, (D2R(-18), 0, 0), root); sph((0, 0.80, 0.85), 0.06, (1, 1, 1.3), M_CDARK, root, 10, 6)
    legs = []
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        hip = empty(name + "_hip", (sx * 0.2, sy * 0.42, 0.84), root); legs.append(hip)
        cyl((0, 0, -0.39), 0.08, 0.78, M_CAMEL, 14, (0, 0, 0), hip); sph((0, -0.02, -0.80), 0.10, (1, 1.3, 0.6), M_CDARK, hip, 12, 8)
    return dict(root=root, NP=NP, MUZ=MUZ, legs=legs)
def camel_walk(c, t, phase=0.0, amp=24):
    for i, hip in enumerate(c["legs"]):
        sgn = 1 if i in (0, 3) else -1
        hip.rotation_euler = (D2R(amp * sgn * math.sin(t * 6.0 + phase)), 0, 0)
def kfs(o, f, *props):
    for p in props: o.keyframe_insert(p, frame=f)
# ======================= SET A: desert + fox + hero camel
lights_at(OX["A"])
box((0, 0, -0.1), (40, 40, 0.2), M_SAND); mesas(0, 12.0); cactus(0, 3.2, 3.5, 1.5); cactus(0, -3.4, 5.0, 1.1); cactus(0, 5.2, 7.0, 1.3); cactus(0, -1.6, 7.5, 0.9)
FX, FY = -0.58, -0.30
CX, CY, CS = FX + 0.40, FY + 1.8, 1.0
HERO = build_camel("hero", (CX, CY, 0.0), CS, 0.0)
# crate + money bag (S2)
CRX, CRY = FX - 0.95, FY + 0.05
box((CRX, CRY, 0.22), (0.6, 0.6, 0.44), M_CRATE); box((CRX, CRY - 0.31, 0.22), (0.62, 0.02, 0.06), M_WOOD); box((CRX, CRY, 0.452), (0.64, 0.64, 0.03), M_WOOD2)
BAG = empty("bag", (CRX, CRY, 0.47)); sph((0, 0, 0.20), 0.22, (1.0, 1.0, 0.92), M_BAG, BAG, 28, 18); cyl((0, 0, 0.42), 0.07, 0.12, M_BAG, 16, (0, 0, 0), BAG); cone((0, 0, 0.52), 0.12, 0.04, 0.12, M_BAG, (0, 0, 0), BAG)
cyl((0, 0, 0.40), 0.085, 0.03, M_CDARK, 16, (0, 0, 0), BAG)
mdol = emat((0.1, 0.35, 0.12), 0.0, "dol")[0]; dol = txt3d("$", 0.30, M_DARK, 0.1); dol.parent = BAG; dol.location = (0, -0.215, 0.19); dol.rotation_euler = (D2R(90), 0, 0)
# coins (keyed rain at "thirty thousand")
COINS = []
rnd = random.Random(7)
for i in range(26):
    o = cyl((CRX + rnd.uniform(-0.28, 0.28), CRY + rnd.uniform(-0.28, 0.28), 3.0), 0.05, 0.012, M_COIN, 20, (D2R(rnd.uniform(0, 90)), D2R(rnd.uniform(0, 90)), 0)); COINS.append((o, rnd.uniform(0, 0.55), o.location.x, o.location.y))
# ---------------- fox (original design, reused from goldfish)
ROOT = empty("fox", (FX, FY, 0.0)); BODY = empty("body", (0, 0, 0), ROOT)
sph((0, 0.0, 0.50), 0.25, (1.0, 0.88, 1.42), M_ASH, BODY); sph((0, -0.15, 0.48), 0.2, (0.72, 0.45, 1.15), M_LIGHT, BODY)
for sx in (-1, 1):
    cyl((sx * 0.13, 0, 0.14), 0.065, 0.30, M_DARK, 20, (0, 0, 0), BODY); sph((sx * 0.13, -0.06, 0.03), 0.075, (1.0, 1.35, 0.6), M_DARK, BODY, 16, 10)
TAILF = empty("foxtail", (0.12, 0.2, 0.28), BODY)
sph((0.12, 0.30, 0.0), 0.17, (0.9, 1.8, 0.9), M_ASH, TAILF); sph((0.12, 0.62, 0.0), 0.14, (0.85, 1.2, 0.85), M_LIGHT, TAILF); TAILF.location = (0.12, 0.2, 0.28); TAILF.rotation_euler = (0, 0, D2R(-25))
ARM = {}
for sx in (-1, 1):
    a = empty("arm%d" % sx, (sx * 0.27, 0, 0.74), BODY); ARM[sx] = a
    cyl((sx * 0.03, 0, -0.16), 0.055, 0.34, M_ASH, 16, (0, 0, 0), a); sph((sx * 0.03, 0, -0.34), 0.07, (1, 1, 1), M_DARK, a, 16, 10)
    a.rotation_euler = (0, D2R(sx * -10), 0)
NECK = empty("neck", (0, 0, 0.90), ROOT); HEAD = NECK
sph((0, 0, 0.25), 0.30, (1.18, 1.0, 0.92), M_ASH, HEAD, 32, 20)
for sx in (-1, 1):
    sph((sx * 0.25, -0.10, 0.13), 0.13, (1.0, 0.9, 0.8), M_LIGHT, HEAD, 16, 10)
sph((0, -0.29, 0.15), 0.12, (0.85, 1.35, 0.78), M_LIGHT, HEAD, 24, 16); sph((0, -0.435, 0.185), 0.045, (1.1, 0.9, 0.8), M_DARK, HEAD, 16, 10)
MOUTH = sph((0, -0.31, 0.075), 0.10, (1.0, 0.85, 1.0), M_MOUTH, HEAD, 20, 12); CHIN = sph((0, -0.27, -0.01), 0.085, (1.0, 1.0, 0.6), M_LIGHT, HEAD, 16, 10)
EYES = {}; PUPS = {}
for sx in (-1, 1):
    e = empty("eye%d" % sx, (sx * 0.125, -0.255, 0.29), HEAD); EYES[sx] = e
    sph((0, 0, 0), 0.085, (1.0, 0.7, 1.15), M_EYE, e, 20, 12)
    p = empty("pup%d" % sx, (0, -0.05, 0), e); PUPS[sx] = p
    sph((0, 0, 0), 0.05, (1.0, 0.5, 1.0), M_PUP, p, 16, 10); sph((-sx * 0.02, -0.02, 0.025), 0.015, (1, 1, 1), M_HI, p, 8, 6)
EARS = {}
for sx in (-1, 1):
    e = empty("ear%d" % sx, (sx * 0.20, 0.02, 0.50), HEAD); EARS[sx] = e
    cone((0, 0, 0.16), 0.14, 0.0, 0.34, M_ASH, (0, 0, 0), e); cone((0, -0.035, 0.14), 0.085, 0.0, 0.24, M_EARIN, (0, 0, 0), e); cone((0, 0.0, 0.27), 0.05, 0.0, 0.13, M_DARK, (0, 0, 0), e)
def build_cap(parent, loc, name):
    h = empty(name, loc, parent); cyl((0, 0, 0.0), 0.15, 0.09, M_NAVY, 28, (0, 0, 0), h); cyl((0, 0, -0.03), 0.158, 0.03, M_GOLDM, 28, (0, 0, 0), h)
    box((0, -0.14, -0.04), (0.20, 0.13, 0.016), M_NAVY, (D2R(-8), 0, 0), h); sph((0, -0.145, 0.02), 0.028, (1, 0.5, 1), M_GOLDM, h, 12, 8); return h
CAP_ON = build_cap(HEAD, (0, 0.0, 0.55), "cap_on"); CAP_FLY = build_cap(None, (FX, FY, 1.46), "cap_fly")
SC = empty("scarf", (0, 0, 0.0), ROOT)
bpy.ops.mesh.primitive_torus_add(major_radius=0.20, minor_radius=0.065, location=(0, 0, 0.88), major_segments=32, minor_segments=14); sc_ = bpy.context.object; sc_.scale = (1.1, 1.0, 1.0); sc_.data.materials.append(M_ORG); smooth(sc_); sc_.parent = SC
SCT = empty("scarftail", (0.10, -0.2, 0.82), ROOT); box((0.0, 0.0, -0.15), (0.085, 0.025, 0.30), M_ORG, parent=SCT); box((0.0, 0.0, -0.315), (0.085, 0.027, 0.035), M_LIGHT, parent=SCT)
# ======================= SET B: herd of 33 (+ gavel in front for S5)
bx = OX["B"]; lights_at(bx); big_lights_at(bx, -5.0)
box((bx, 0, -0.1), (60, 60, 0.2), M_SAND); mesas(bx, 15.0)
for (cx_, cy_, ch) in ((-7, 6, 1.5), (7.5, 5, 1.2), (-5, 9, 1.0), (4, 9.5, 1.4)): cactus(bx, cx_, cy_, ch)
HERD = []
for i in range(33):
    r, c = divmod(i, 6); hc = build_camel("h%d" % i, (bx - 2.1 + c * 0.84 + 0.4 * (r % 2) - 0.2, 0.8 + r * 1.35, 0.0), 0.8, D2R(random.Random(i).uniform(-8, 8))); HERD.append(hc)
GAV = empty("gavel", (bx - 0.30, -2.1, 0.1)); box((0, 0, 0.25), (0.06, 0.06, 0.5), M_WOOD, (0, 0, 0), GAV); cyl((0, 0, 0.52), 0.07, 0.26, M_WOOD2, 20, (0, D2R(90), 0), GAV)
BLK = cyl((bx - 0.30, -2.1, 0.03), 0.22, 0.07, M_WOOD, 28)
# ======================= SET C: ship at sea
cx0 = OX["C"]; lights_at(cx0); big_lights_at(cx0, -3.0)
box((cx0, 0, -0.4), (60, 60, 0.8), M_WATER)
SHIP = empty("ship", (cx0, 0.0, 0.0))
box((0, 0, 0.18), (5.2, 1.9, 0.62), M_WOOD, (0, 0, 0), SHIP); box((2.6, 0, 0.18), (1.34, 1.34, 0.62), M_WOOD, (0, 0, D2R(45)), SHIP); box((0, 0, 0.51), (5.2, 1.9, 0.06), M_WOOD2, (0, 0, 0), SHIP)
box((2.6, 0, 0.51), (1.3, 1.3, 0.06), M_WOOD2, (0, 0, D2R(45)), SHIP); box((0, -0.95, 0.60), (5.2, 0.10, 0.18), M_WOOD, (0, 0, 0), SHIP)
for xi in (-2.4, -1.2, 0.0, 1.2, 2.4): box((xi, -0.95, 0.72), (0.07, 0.07, 0.2), M_WOOD, (0, 0, 0), SHIP)
cyl((0.8, 0, 2.2), 0.06, 3.4, M_WOOD, 12, (0, 0, 0), SHIP); box((0.8, -0.03, 2.35), (1.9, 0.03, 1.9), M_WHITE, (0, 0, 0), SHIP); box((0.8, -0.04, 3.4), (1.9, 0.04, 0.08), M_WOOD, (0, 0, 0), SHIP)
SHIPC = []
for i, xi in enumerate((-2.0, -1.2, -0.4)): SHIPC.append(build_camel("sc%d" % i, (xi, 0.0, 0.54), 0.50, 0.0, SHIP))
SHIPC.append(build_camel("sc3", (0.9 + 0.3, 0.1, 0.54), 0.50, 0.0, SHIP))
DIED = SHIPC[1]
CALF = [build_camel("calf%d" % i, (xi, -0.2, 0.54), 0.24, 0.0, SHIP) for i, xi in enumerate((-1.55, -0.75))]
HALO = bpy.data.objects.new("halo", None); s.collection.objects.link(HALO)
bpy.ops.mesh.primitive_torus_add(major_radius=0.20, minor_radius=0.025, location=(0, 0, 0), major_segments=28, minor_segments=8); HAL = bpy.context.object; HAL.data.materials.append(M_HALO); HAL.parent = SHIP
# ======================= SET D: Texas shore
dx_ = OX["D"]; lights_at(dx_); big_lights_at(dx_, -4.0)
box((dx_, 12.0, -0.1), (60, 25.4, 0.2), M_SAND); box((dx_, -17.0, -0.4), (60, 32, 0.8), M_WATER); box((dx_, -1.1, 0.012), (60, 0.35, 0.03), M_FOAM)
mesas(dx_, 15.0)
for (cx_, cy_, ch) in ((-4, 3, 1.3), (5, 4, 1.0), (-7, 6, 1.5)): cactus(dx_, cx_, cy_, ch)
SX, SY = dx_ + 0.45, 0.45
cyl((SX, SY, 0.55), 0.045, 1.1, M_WOOD, 12); cyl((SX + 0.9, SY, 0.55), 0.045, 1.1, M_WOOD, 12); box((SX + 0.45, SY - 0.04, 0.86), (1.15, 0.06, 0.40), M_WOOD2)
tx = txt3d("TEXAS", 0.20, M_DARK, 0.2); tx.location = (SX + 0.45, SY - 0.085, 0.86); tx.rotation_euler = (D2R(90), 0, 0)
WALKERS = [build_camel("w%d" % i, (dx_ - 1.5 - 1.05 * i, 0.0, 0.0), 0.72, D2R(90)) for i in range(5)]
# ---- expression timeline: (t, eye, lid, pupil, mouth, ears, yaw_deg, pitch_deg)
SCREAM = (1.5, 1.0, 0.7, 1.0, 1.0, 0.0, 0.0); SMUG = (0.95, 0.55, 1.0, 0.18, 0.0, 22.0, 0.0)
EX = [(0.0, *SCREAM), (0.85, *SCREAM), (1.6, 1.25, 1.0, 0.8, 0.5, 0.5, -12.0, 0.0), (t_33 + 0.2, 1.5, 1.0, 0.7, 0.8, 0.8, 0.0, 0.0), (B1S, *SMUG), (t_thirty, 1.4, 1.0, 0.8, 0.5, 0.6, 12.0, 0.0),
      (t_thou + 0.3, 1.5, 1.0, 0.7, 0.9, 1.0, 0.0, 0.0), (B2S, 1.15, 1.0, 1.0, 0.1, 0.0, 0.0, 0.0), (t_died, 1.4, 1.0, 0.9, 0.7, 0.0, 0.0, 0.0), (t_calves, 1.3, 1.0, 0.8, 0.6, 1.0, 0.0, 0.0),
      (B3S, 1.2, 1.0, 0.9, 0.4, 0.8, 0.0, 0.0), (B4S, *SMUG), (B5S, 1.0, 0.85, 0.5, 0.0, 0.0, 0.0, 0.0), (t_spat - 0.15, 1.0, 0.85, 0.5, 0.0, 0.0, 0.0, 0.0),
      (t_spat + 0.2, *SCREAM), (ES - 0.1, *SCREAM), (t_true, *SCREAM)]
EX.sort(key=lambda r: r[0]); EX.append((END_T, *EX[-1][1:]))
def expr(t):
    for i in range(len(EX) - 1):
        if t <= EX[i + 1][0] or i == len(EX) - 2:
            a, b = EX[i], EX[i + 1]; u = seg(t, a[0], b[0]); return [a[k] + (b[k] - a[k]) * u for k in range(1, 8)]
# camel pitch (head lean) and spit
def hero_pitch(t):
    p = 8.0 + 4.0 * math.sin(t * 1.6)
    p += 40.0 * seg(t, t_spat - 0.55, t_spat - 0.05) * (1 - seg(t, t_spat + 0.05, t_spat + 0.6))
    return p
def _head(p_deg, vy, vz):
    c, sn = math.cos(D2R(p_deg)), math.sin(D2R(p_deg)); yy = vy * c - vz * sn; zz = vy * sn + vz * c
    return (CX, CY + (-0.52 + yy) * CS, (1.15 + zz) * CS)
def muz_world(p_deg): return _head(p_deg, -0.56, 0.70)
def head_world(p_deg): return _head(p_deg, -0.37, 0.78)
from mathutils import Euler
ARM[-1].rotation_mode = "QUATERNION"; Q_REST = Euler((0, D2R(10), 0)).to_quaternion()
Q_SAL = Vector((0, 0, -1)).rotation_difference(Vector((0.17, -0.40, 0.68)).normalized())
bpy.context.view_layer.update()
t_fly0 = t_spat + 0.30; FLY = 0.95
for f in range(1, N + 1):
    t = (f - 1) / FPS; eye, lid, pup, mo, ear, yaw, pit = expr(t)
    shake = (1.0 if (t < 0.9 or t > t_true) else 0.0) * mo
    yw = yaw + 3.0 * shake * math.sin(t * 38.0)
    HEAD.rotation_euler = (D2R(pit), 0, D2R(yw)); HEAD.keyframe_insert("rotation_euler", frame=f)
    for sx in (-1, 1):
        EYES[sx].scale = (eye, eye, eye * lid); EYES[sx].keyframe_insert("scale", frame=f)
        PUPS[sx].scale = (pup, 1.0, pup); PUPS[sx].keyframe_insert("scale", frame=f)
        look = max(-1.0, min(1.0, (yw - 10) / 30.0)); PUPS[sx].location = (0.018 * look, -0.05, 0.0); PUPS[sx].keyframe_insert("location", frame=f)
        EARS[sx].rotation_euler = (D2R(-34 * ear), D2R(sx * (14 + 20 * ear)), 0); EARS[sx].keyframe_insert("rotation_euler", frame=f)
    k = max(0.001, mo); MOUTH.scale = (1.05 * k, 0.9 * k, 1.05 * k); MOUTH.keyframe_insert("scale", frame=f)
    CHIN.location = (0, -0.27, -0.01 - 0.075 * mo); CHIN.keyframe_insert("location", frame=f)
    sal = seg(t, t_sal - 0.15, t_sal + 0.25) * (1 - seg(t, t_spat - 0.05, t_spat + 0.12))
    ARM[-1].rotation_quaternion = Q_REST.slerp(Q_SAL, sal); ARM[-1].scale = (1, 1, 1 + 0.97 * sal); kfs(ARM[-1], f, "rotation_quaternion", "scale")
    ARM[1].rotation_euler = (0, D2R(-10), 0); ARM[1].keyframe_insert("rotation_euler", frame=f)
    ROOT.location = (FX, FY, 0.012 * math.sin(t * 3.0)); ROOT.keyframe_insert("location", frame=f)
    TAILF.rotation_euler = (0, 0, D2R(-25 + 14 * math.sin(t * 2.4))); TAILF.keyframe_insert("rotation_euler", frame=f)
    SCT.rotation_euler = (D2R(8 * math.sin(t * 3.3)), 0, D2R(6 * math.sin(t * 2.1))); SCT.keyframe_insert("rotation_euler", frame=f)
    # cap: on head except while flying
    on = 1.0 if (t < t_fly0 or t >= ES - 0.12) else 0.001; CAP_ON.scale = (on,) * 3; CAP_ON.keyframe_insert("scale", frame=f)
    u = (t - t_fly0) / FLY
    if 0 <= u <= 1:
        CAP_FLY.scale = (1, 1, 1); CAP_FLY.location = (FX - 1.9 * u, FY - 1.2 * u, 1.46 + 2.7 * u - 3.2 * u * u + 0.4 * u); CAP_FLY.rotation_euler = (D2R(380 * u), D2R(220 * u), D2R(90 * u))
    else:
        CAP_FLY.scale = (0.001,) * 3; CAP_FLY.location = (FX, FY, 1.46); CAP_FLY.rotation_euler = (0, 0, 0)
    kfs(CAP_FLY, f, "scale", "location", "rotation_euler")
    # hero camel: head bob/lean, tiny sway, cheek puff before the spit
    p = hero_pitch(t); HERO["NP"].rotation_euler = (D2R(p), 0, D2R(3.0 * math.sin(t * 1.1))); HERO["NP"].keyframe_insert("rotation_euler", frame=f)
    puff = 1.0 + 0.55 * seg(t, t_spat - 0.5, t_spat - 0.06) * (1 - seg(t, t_spat, t_spat + 0.12)); HERO["MUZ"].scale = (1.05 * puff, 1.05 * puff, 0.8 * puff); HERO["MUZ"].keyframe_insert("scale", frame=f)
    HERO["root"].location = (CX, CY, 0.012 * math.sin(t * 2.0)); HERO["root"].keyframe_insert("location", frame=f)
    # coins
    for (o, dly, x0, y0) in COINS:
        tt = t - (t_thirty + dly); o.scale = (1, 1, 1) if 0 <= tt <= 1.5 else (0.001,) * 3
        zc = max(0.50 + 0.05 * (hash(o.name) % 5), 3.0 - 6.2 * tt * tt) if tt >= 0 else 3.0; o.location = (x0, y0, zc); kfs(o, f, "location", "scale")
    # bag squash on coins landing
    BAG.scale = (1 + 0.1 * math.exp(-((t - t_thou) / 0.15) ** 2), 1 + 0.1 * math.exp(-((t - t_thou) / 0.15) ** 2), 1 - 0.12 * math.exp(-((t - t_thou) / 0.15) ** 2)); BAG.keyframe_insert("scale", frame=f)
    # herd: bob + heads
    for i, hc in enumerate(HERD):
        if f % 3 == 1 or f == N:
            hc["root"].location = (hc["root"].location.x, hc["root"].location.y, 0.03 * abs(math.sin(t * 2.2 + i * 0.7))); hc["root"].keyframe_insert("location", frame=f)
            hc["NP"].rotation_euler = (D2R(5 + 8 * math.sin(t * 1.8 + i)), 0, D2R(4 * math.sin(t * 1.2 + i * 1.3))); hc["NP"].keyframe_insert("rotation_euler", frame=f)
    # gavel slam
    GAV.rotation_euler = (D2R(-55 + 55 * seg(t, t_sold - 0.25, t_sold) + 6 * math.exp(-((t - t_sold - 0.1) / 0.06) ** 2)), 0, 0) if t < t_sold + 0.45 else (D2R(-55), 0, 0); GAV.keyframe_insert("rotation_euler", frame=f); gs = 1.0 if t >= B4S - 0.3 else 0.001; GAV.scale = (gs,) * 3; GAV.keyframe_insert("scale", frame=f); BLK.scale = (gs,) * 3; BLK.keyframe_insert("scale", frame=f)
    # ship + sea
    SHIP.location = (cx0, 0.0, 0.05 * math.sin(t * 1.7)); SHIP.rotation_euler = (D2R(2.0 * math.sin(t * 1.3)), D2R(2.5 * math.sin(t * 0.9)), 0); kfs(SHIP, f, "location", "rotation_euler")
    # the camel that dies: tips over, grey, halo rises
    tip = seg(t, t_died, t_died + 0.35)
    DIED["root"].rotation_euler = (0, D2R(-90 * tip), 0); DIED["root"].location = (-1.2 + 0.0, 0.0, 0.54 + 0.14 * tip); kfs(DIED["root"], f, "rotation_euler", "location")
    hs = seg(t, t_died + 0.15, t_died + 0.4) * (1 - seg(t, t_died + 1.1, t_died + 1.4)); HAL.scale = (max(hs, 0.001),) * 3
    HAL.location = (-1.2, 0.0, 1.0 + 0.35 * seg(t, t_died + 0.2, t_died + 1.3)); HAL.rotation_euler = (D2R(90), 0, 0); kfs(HAL, f, "scale", "location", "rotation_euler")
    for i, cf in enumerate(CALF):
        ks = seg(t, t_calves + 0.05 + 0.25 * i, t_calves + 0.22 + 0.25 * i); bounce = 1.0 + 0.25 * math.exp(-((t - t_calves - 0.3 - 0.25 * i) / 0.12) ** 2)
        cf["root"].scale = (0.24 * max(ks, 0.001) * bounce,) * 3; kfs(cf["root"], f, "scale")
    # walkers along the shore (leader first)
    for i, wk in enumerate(WALKERS):
        x = dx_ - 1.5 - 1.05 * i + 0.55 * (t - B3S + 0.3); wk["root"].location = (x, 0.0 if i % 2 == 0 else 0.35, 0.02 * abs(math.sin(t * 6.0 + i))); camel_walk(wk, t, i * 0.9)
        kfs(wk["root"], f, "location")
        for hip in wk["legs"]: hip.keyframe_insert("rotation_euler", frame=f)
        wk["NP"].rotation_euler = (D2R(8 + 6 * math.sin(t * 3.0 + i)), 0, 0); wk["NP"].keyframe_insert("rotation_euler", frame=f)
# ---- spit blob (hero muzzle -> cap) fired at t_spat
SP = sph((0, 0, 0), 0.085, (1.0, 1.0, 1.5), M_SPIT, None, 12, 8)
pm = muz_world(hero_pitch(t_spat)); tgt = (FX, FY - 0.04, 1.40)
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = (t - t_spat) / 0.26
    if 0 <= u <= 1: SP.scale = (1, 1, 1); SP.location = tuple(lerp(pm, tgt, u))
    else: SP.scale = (0.001,) * 3; SP.location = pm
    kfs(SP, f, "scale", "location")
# ---------------- cameras + camera-parented HUD
def mk_cam(name, lens):
    cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = False; cd_.clip_start = 0.05
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); return cam, cd_
def hud(cam, lens, body, t_in, t_out, x, y, size, color, pop=True, plate=True, d=0.45, name=None):
    """screen-space label: x,y in -1..1 (y up), size = fraction of frame height; parented to the shot camera; pops at t_in, gone at t_out"""
    tv, th = 18.0 / lens, 10.125 / lens
    m, _ = emat(color, 2.8, "h_" + body); ob = txt3d(body, size * 2 * tv * d * 0.8, m, 0.04); ob.parent = cam
    ob.location = (x * th * d, y * tv * d, -d)
    if plate:
        pm_, _ = emat((0.015, 0.02, 0.07), 0.7, "hp_" + body); sz = size * 2 * tv * d * 0.8; w = 0.62 * sz * max(len(body), 3) + 0.4 * sz; h = 1.5 * sz
        pl = box((0, 0, 0), (w, h, 0.004), pm_); pl.parent = ob; pl.location = (0, 0, -0.012 * sz / 0.1); pl.scale = (w, h, 0.004)
    f0, f1 = fr(t_in), fr(t_out)
    if pop: ks = [(f0 - 1, 0.001), (f0, 0.001), (f0 + 3, 1.3), (f0 + 5, 1.0), (f1, 1.0), (f1 + 1, 0.001)]
    else: ks = [(f0 - 1, 0.001), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.001)]
    for f, k in ks:
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def cam_shot(name, p0, p1, a0, a1, lens=28, hudf=None):
    a, b = SHOT[name]; cam, cd_ = mk_cam(name, lens); aim = empty(name + "_aim")
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(lerp(p0, p1, u)); cam.keyframe_insert("location", frame=f)
        tt = (f - 1) / FPS; A0 = a0(tt) if callable(a0) else a0; A1 = a1(tt) if callable(a1) else a1
        aim.location = Vector(lerp(A0, A1, u)); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
    ts, te = (a - 1) / FPS, (b) / FPS
    if hudf: hudf(cam, lens, ts, te)
    return cam
def counter(cam, lens, ts, te, label=True):
    for i, (tm, val, col) in enumerate(MILE):
        if val is None: continue
        t_end = MILE[i + 1][0] if i + 1 < len(MILE) else END_T + 1
        a, b = max(tm, ts), min(t_end, te)
        if b - a < 0.05: continue
        hud(cam, lens, val, a, b, 0.0, 0.76, 0.10, col, pop=(tm > ts + 0.05))
    if label: hud(cam, lens, "CAMELS", max(ts, 0.0), te, 0.0, 0.915, 0.04, CYAN, pop=False, plate=False)
def mk(extra=None, cnt=True):
    def f(cam, lens, ts, te):
        if cnt: counter(cam, lens, ts, te)
        if extra: extra(cam, lens, ts, te)
    return f
FOXH = (FX, FY, 1.14); A_ = OX["A"]
def h_s1(cam, lens, ts, te): hud(cam, lens, "ARMY BOUGHT CAMELS?!", 0.0, te, 0.0, 0.56, 0.05, (1.0, 1.0, 1.0), pop=False)
def h_s2b(cam, lens, ts, te): hud(cam, lens, "$30,000", t_thirty, te, 0.0, 0.52, 0.075, GREEN)
def h_s2c(cam, lens, ts, te): hud(cam, lens, "1855", t_1855, te, 0.0, 0.50, 0.085, GOLD)
def h_s3(cam, lens, ts, te): hud(cam, lens, "ACROSS THE SEA", t_sea, te, 0.0, 0.54, 0.06, CYAN)
def h_s3b(cam, lens, ts, te): hud(cam, lens, "-1", t_died, te, 0.0, 0.50, 0.09, (1.0, 0.2, 0.15))
def h_s3c(cam, lens, ts, te): hud(cam, lens, "+2 CALVES", t_calves, te, 0.0, 0.54, 0.07, GREEN)
def h_s4(cam, lens, ts, te): hud(cam, lens, "MAY 1856", t_may, te, 0.0, 0.54, 0.08, GOLD)
def h_s4b(cam, lens, ts, te): hud(cam, lens, "34 IN TEXAS", t_34, te, 0.0, 0.54, 0.06, GREEN)
def h_s5(cam, lens, ts, te): hud(cam, lens, "SOLD!", t_sold, te, 0.0, 0.52, 0.13, (1.0, 0.25, 0.1)); hud(cam, lens, "1860s", t_1860 - 0.1, te, 0.0, 0.34, 0.07, GOLD)
def h_s6b(cam, lens, ts, te): hud(cam, lens, "PTOO!", t_spat, te, 0.0, 0.54, 0.12, (0.6, 1.0, 0.4))
def h_s7(cam, lens, ts, te):
    hud(cam, lens, "33", ts, te, 0.0, 0.76, 0.10, GOLD, pop=False); hud(cam, lens, "CAMELS", ts, te, 0.0, 0.915, 0.04, CYAN, pop=False, plate=False)
    hud(cam, lens, "TRUE STORY!", t_true - 0.2, te, 0.0, 0.56, 0.06, (1.0, 0.2, 0.15))
SH = lambda x=0.0: x
# S1/S7 share the exact pose (loop)
P_CLOSE0 = (FX, FY - 1.18, 1.14); P_CLOSE1 = (FX, FY - 1.00, 1.14)
cam_shot("S1", P_CLOSE0, P_CLOSE1, (FX + 0.1, FY, 1.30), (FX + 0.1, FY, 1.30), 30, mk(h_s1, True))
cam_shot("S1b", (bx - 0.6, -5.4, 3.0), (bx - 0.1, -4.5, 2.6), (bx, 3.0, 0.9), (bx, 3.0, 0.9), 26, mk(None, True))
cam_shot("S2", (FX + 0.9, FY - 2.2, 1.25), (FX + 0.6, FY - 1.9, 1.20), (FX - 0.55, FY, 0.95), (FX - 0.5, FY, 1.0), 30, mk(None, True))
cam_shot("S2b", (CRX + 0.6, CRY - 1.15, 1.10), (CRX + 0.35, CRY - 0.95, 1.05), (CRX, CRY, 0.75), (CRX, CRY, 0.80), 34, mk(h_s2b, True))
cam_shot("S2c", (FX + 0.1, FY - 1.55, 1.30), (FX + 0.05, FY - 1.35, 1.28), (FX, FY, 1.20), (FX, FY, 1.22), 30, mk(h_s2c, True))
cam_shot("S3", (cx0 - 2.6, -4.6, 2.6), (cx0 - 1.8, -4.0, 2.3), (cx0 - 0.4, 0.0, 0.9), (cx0 - 0.4, 0.0, 0.9), 26, mk(h_s3, True))
cam_shot("S3b", (cx0 - 1.5, -2.1, 1.75), (cx0 - 1.3, -1.9, 1.65), (cx0 - 1.2, 0.0, 0.80), (cx0 - 1.2, 0.0, 0.85), 28, mk(h_s3b, True))
cam_shot("S3c", (cx0 - 1.2, -1.9, 1.55), (cx0 - 1.0, -1.7, 1.5), (cx0 - 1.2, 0.0, 0.70), (cx0 - 1.0, 0.0, 0.72), 26, mk(h_s3c, True))
cam_shot("S4", (dx_ - 0.3, -4.2, 1.0), (dx_ + 0.1, -3.8, 0.95), (dx_, 0.0, 0.8), (dx_ + 0.2, 0.0, 0.8), 26, mk(h_s4, True))
cam_shot("S4b", (dx_ + 0.2, -3.0, 0.9), (dx_ + 0.6, -2.7, 0.9), (dx_ + 0.5, 0.0, 0.8), (dx_ + 0.8, 0.0, 0.8), 28, mk(h_s4b, True))
cam_shot("S5", (bx + 0.4, -3.7, 1.25), (bx + 0.1, -3.2, 1.15), (bx - 0.1, 0.5, 0.9), (bx - 0.1, 0.5, 0.9), 28, mk(h_s5, False))
cam_shot("S6", (FX + 0.9, FY - 2.0, 1.30), (FX + 0.7, FY - 1.8, 1.30), (FX - 0.05, FY, 1.25), (FX - 0.05, FY, 1.28), 30, mk(None, False))
cam_shot("S6b", (CX + 0.35, FY - 1.25, 1.75), (CX + 0.25, FY - 0.95, 1.72), (FX + 0.32, FY + 0.45, 1.62), (FX + 0.28, FY + 0.35, 1.62), 28, mk(h_s6b, False))
cam_shot("S6c", (FX + 0.5, FY - 1.9, 1.45), (FX + 0.2, FY - 1.5, 1.40), (FX - 0.3, FY, 1.35), (FX - 0.3, FY, 1.35), 26, mk(None, False))
cam_shot("S7", P_CLOSE1, P_CLOSE0, (FX + 0.1, FY, 1.30), (FX + 0.1, FY, 1.30), 30, mk(h_s7, False))
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
