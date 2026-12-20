"""Ashen flagship #1 (2026-12-20): 'Ashen Thought Goldfish Forget In 3 Seconds. He Was Wrong'.
ORIGINAL ash-grey fox mascot with orange scarf (built here from primitives), goldfish tank with a red and a blue paddle, game HUD counter parented to each camera.
usage: short_goldfish.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=goldfish_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "goldfish_vo")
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
HS, B1S, B2S, B3S, ES = (T[k]["start"] for k in ("hook", "b1", "b2", "b3", "end"))
t_gf = W_("hook", "goldfish", 0.7); t_forget = W_("hook", "forget", 1.3); t_three = W_("hook", "three", 1.8); t_sec = W_("hook", "seconds", 2.2)
t_well = W_("b1", "well", 0.0); t_wrong = W_("b1", "wrong", 0.4); t_learned = W_("b1", "learned", 1.2); t_red = W_("b1", "red", 2.3); t_food = W_("b1", "food", 3.2)
t_not = W_("b1", "not", 3.6); t_blue = W_("b1", "blue", 3.9)
t_rem = W_("b2", "remember", 0.5); t_least = W_("b2", "least", 1.4); t_three2 = W_("b2", "three", 1.9); t_months = W_("b2", "months", 2.3)
t_gr = W_("b3", "goldfish", 0.5); t_rems = W_("b3", "remembers", 1.0); t_forgot = W_("b3", "forgot", 2.3); t_put = W_("b3", "put", 3.4); t_it = W_("b3", "it", 3.7)
t_ew = W_("end", "wrong", 0.6)
CUTS = [("S1", 0.0), ("S1b", max(t_gf - 0.12, 0.85)), ("S1c", t_three - 0.10),
        ("S2", B1S - 0.10), ("S2a", t_learned - 0.05), ("S2b", max(t_red - 0.12, t_learned + 0.72)), ("S2c", t_not - 0.12),
        ("S3", B2S - 0.10), ("S3b", t_least - 0.40), ("S3c", t_months - 0.05),
        ("S4", B3S - 0.10), ("S4b", t_forgot - 0.12), ("S4c", t_put - 0.05), ("S5", ES - 0.10)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
# ---- press schedule (fish pushes the RED paddle); none while it visits the blue one
P1 = min(t_sec + 0.05, 2.75); BLUE0, BLUE1 = t_not - 0.10, B2S - 0.05
PRESS = []; tp = P1
while tp < B3S - 0.1:
    PRESS.append(tp)
    iv = 0.85 if tp < t_red - 0.6 else (0.55 if tp < B2S else (0.30 if tp < t_three2 else 0.16))
    tp += iv
    if BLUE0 <= tp < BLUE1: tp = BLUE1
PRESS.append(t_rems + 0.1)
MILE = [(P1 + 0.12, "1"), (t_red + 0.9, "3"), (B2S + 0.15, "10"), (t_three2 + 0.05, "100"), (t_months, "9999")]
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2), "presses", len(PRESS), "P1", round(P1, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_wrong, t_months, t_put]; NU = [P1 + 0.12, t_red + 0.9, B2S + 0.15, t_three2, t_months, t_ew]
    ZM = [[t_wrong, 0.16, 1.12], [t_three2, 0.16, 1.12], [t_months, 0.2, 1.16], [t_put, 0.16, 1.12]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_months + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_red - 0.2, 2.6]}, open("out/sgoldfish_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
s.view_settings.exposure = float(os.environ.get('EXPO', -0.6))
wd = bpy.data.worlds.new("sky"); s.world = wd; wd.use_nodes = True; bgn = wd.node_tree.nodes["Background"]
bgn.inputs["Color"].default_value = (0.82, 0.90, 1.0, 1); bgn.inputs["Strength"].default_value = float(os.environ.get("SKY_K", 0.55))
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
# ---------------- set: mint wall, warm wood floor, daylight window
WALL, _ = pbr("wall", (0.25, 0.72, 0.52), 0.7); FLOOR, _ = pbr("floor", (0.72, 0.50, 0.30), 0.45); STRIPE, _ = pbr("stripe", (0.98, 0.80, 0.35), 0.7)
box((0, 2.3, 2.5), (14, 0.2, 8), WALL); box((0, 0, -0.1), (30, 30, 0.2), FLOOR); box((0, 2.18, 1.0), (14, 0.05, 0.12), STRIPE)
WIN, _ = emat((1.0, 0.97, 0.85), 1.6, "window"); box((-1.6, 2.17, 1.9), (0.9, 0.04, 1.2), WIN); box((1.9, 2.17, 2.0), (0.9, 0.04, 1.2), WIN)
light("AREA", (-2.6, -3.6, 3.6), 520, (1.0, 0.95, 0.88), 3.0, (D2R(55), 0, D2R(-30))); light("AREA", (3.2, -3.2, 2.2), 260, (0.85, 0.9, 1.0), 3.0, (D2R(70), 0, D2R(35)))
light("AREA", (0.2, 0.2, 4.2), 220, (1.0, 1.0, 1.0), 3.0, (0, 0, 0)); light("AREA", (-0.8, -1.8, 1.4), 90, (1.0, 0.98, 0.95), 1.5, (D2R(85), 0, D2R(-20)))
# ---------------- table + tank
TABLE, _ = pbr("table", (0.80, 0.62, 0.40), 0.5)
box((0.55, 0.1, 0.72), (1.5, 0.9, 0.06), TABLE)
for lx in (-0.12, 1.22):
    for ly in (-0.28, 0.48): box((lx, ly, 0.36), (0.07, 0.07, 0.72), TABLE)
RAIL, _ = pbr("rail", (0.95, 0.97, 0.98), 0.3); BASE, _ = pbr("base", (0.15, 0.45, 0.50), 0.4)
WATER, _ = pbr("water", (0.30, 0.70, 0.98), 0.08, 0.0, 0.14); SAND, _ = pbr("sand", (0.93, 0.82, 0.58), 0.9); BACK, _ = pbr("back", (0.60, 0.85, 0.90), 0.6)
TX, TY, TZ = 0.55, 0.10, 1.04; TW, TD, TH = 1.10, 0.58, 0.50
box((TX, TY, 0.77), (TW + 0.08, TD + 0.08, 0.04), BASE); box((TX, TY, TZ), (TW, TD, TH), WATER); box((TX, TY, 0.81), (TW - 0.02, TD - 0.02, 0.04), SAND)
box((TX, TY + TD / 2 + 0.01, TZ), (TW, 0.012, TH), BACK)
for sx in (-1, 1):
    for sy in (-1, 1):
        box((TX + sx * (TW / 2 + 0.01), TY + sy * (TD / 2 + 0.01), TZ), (0.026, 0.026, TH + 0.03), RAIL)
for sz in (-1, 1):
    zz = TZ + sz * (TH / 2 + 0.01)
    for sy in (-1, 1): box((TX, TY + sy * (TD / 2 + 0.01), zz), (TW + 0.05, 0.026, 0.026), RAIL)
    for sx in (-1, 1): box((TX + sx * (TW / 2 + 0.01), TY, zz), (0.026, TD + 0.05, 0.026), RAIL)
GRN, _ = pbr("plant", (0.20, 0.65, 0.30), 0.6)
for px, py, hh in ((0.12, 0.30, 0.34), (0.20, 0.33, 0.26), (0.98, 0.31, 0.30)):
    sph((px, py, 0.83 + hh / 2), 0.05, (1.0, 1.0, hh / 0.05 / 2), GRN, seg_=12, ring=8)
FEED, _ = pbr("feed", (0.95, 0.95, 0.95), 0.3); box((0.93, 0.10, 1.37), (0.07, 0.07, 0.12), FEED)
# ---------------- levers (red = food, blue = nothing)
def lever(z0, col, name):
    root = empty("lv_" + name, (TX + TW / 2 - 0.01, TY, z0)); m, _ = pbr(name, col, 0.3)
    box((-0.08, 0, 0), (0.16, 0.03, 0.025), RAIL, parent=root); box((-0.19, -0.005, 0), (0.075, 0.016, 0.14), m, parent=root)
    return root, m
LV_R, M_RED = lever(1.18, RED, "red"); LV_B, M_BLU = lever(0.93, BLUE, "blue")
# ---------------- goldfish
ORG, _ = pbr("fish", (1.0, 0.30, 0.02), 0.25); ORG2, _ = pbr("fish2", (1.0, 0.55, 0.12), 0.35, 0.0, 0.85)
FISH = empty("fish"); sph((0, 0, 0), 0.10, (1.25, 0.62, 0.78), ORG, FISH)
sph((0.045, 0, 0.045), 0.05, (1.0, 0.5, 0.8), ORG, FISH, 12, 8)
TAIL = empty("tail", (-0.12, 0, 0), FISH)
for ang in (-22, 0, 22):
    c_ = sph((-0.06, 0, 0), 0.07, (1.0, 0.12, 0.9), ORG2, TAIL, 16, 10); c_.parent = TAIL; c_.location = (-0.05, 0, 0); c_.rotation_euler = (0, D2R(ang), 0)
sph((-0.01, 0, 0.085), 0.05, (1.4, 0.15, 0.9), ORG2, FISH, 12, 8)
for sy in (-1, 1):
    sph((0.01, sy * 0.06, -0.02), 0.035, (1.0, 0.2, 0.6), ORG2, FISH, 12, 8)
    sph((0.075, sy * 0.045, 0.025), 0.026, (1.0, 1.0, 1.0), M_EYE, FISH, 12, 8); sph((0.088, sy * 0.054, 0.027), 0.014, (1, 1, 1), M_PUP, FISH, 10, 6)
def fish_pos(t):
    wob = 0.012 * math.sin(t * 2.3); x = 0.66 + wob; y = TY; zz = 1.17 + 0.010 * math.sin(t * 3.1)
    env = max([math.exp(-((t - tp_) / 0.07) ** 2) for tp_ in PRESS if abs(t - tp_) < 0.5] or [0.0])
    x += 0.09 * env
    wb = seg(t, BLUE0, BLUE0 + 0.4) * (1 - seg(t, BLUE1 - 0.35, BLUE1)); zz -= 0.22 * wb; x -= 0.04 * wb * math.sin((t - BLUE0) * 1.6)
    if t < P1 - 0.9: x -= 0.05 * seg(t, 0.0, 1.0)
    return (x, y, zz), env
# ---------------- fox (original design)
FX, FY = -0.58, -0.30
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
DISC = cyl((0, 0.0, 0.57), 0.11, 0.025, M_RED, 32, (0, 0, 0), HEAD)
SC = empty("scarf", (0, 0, 0.0), ROOT)
bpy.ops.mesh.primitive_torus_add(major_radius=0.20, minor_radius=0.065, location=(0, 0, 0.88), major_segments=32, minor_segments=14); sc_ = bpy.context.object; sc_.scale = (1.1, 1.0, 1.0); sc_.data.materials.append(M_ORG); smooth(sc_); sc_.parent = SC
SCT = empty("scarftail", (0.10, -0.2, 0.82), ROOT); box((0.0, 0.0, -0.15), (0.085, 0.025, 0.30), M_ORG, parent=SCT); box((0.0, 0.0, -0.315), (0.085, 0.027, 0.035), M_LIGHT, parent=SCT)
# ---- expression timeline: (t, eye, lid, pupil, mouth, ears, yaw_deg, pitch_deg)
SCREAM = (1.5, 1.0, 0.7, 1.0, 1.0, 0.0, 0.0); SMUG = (0.95, 0.55, 1.0, 0.18, 0.0, 22.0, 0.0)
EX = [(0.0, *SCREAM), (0.85, *SCREAM), (1.7, *SMUG), (t_sec + 0.1, *SMUG), (t_wrong - 0.05, *SMUG), (t_wrong + 0.30, 1.45, 1.0, 0.7, 0.65, 0.7, 20.0, 0.0),
      (t_red, 1.3, 1.0, 0.8, 0.2, 0.3, 30.0, 0.0), (B2S, 1.35, 1.0, 0.75, 0.4, 0.5, 30.0, 0.0), (t_three2, 1.55, 1.0, 0.65, 0.9, 1.0, 22.0, 0.0),
      (t_months + 0.15, 1.7, 1.0, 0.6, 1.0, 1.0, 0.0, 0.0), (B3S + 0.2, 1.0, 1.0, 1.0, 0.0, 0.0, 12.0, 0.0), (t_forgot, 1.05, 1.0, 1.0, 0.05, 0.0, -10.0, 0.0),
      (t_put - 0.1, 1.1, 1.0, 1.0, 0.1, 0.0, 0.0, 4.0), (t_put + 0.35, 1.25, 1.0, 0.9, 0.3, 0.2, 0.0, 22.0), (ES, 1.25, 1.0, 0.9, 0.3, 0.2, 0.0, 14.0), (t_ew - 0.2, 1.5, 0.7, 1.0, 1.0, 0.0, 0.0, 0.0)]
EX.sort(key=lambda r: r[0]); EX.append((END_T, *EX[-1][1:]))
def expr(t):
    for i in range(len(EX) - 1):
        if t <= EX[i + 1][0] or i == len(EX) - 2:
            a, b = EX[i], EX[i + 1]; u = seg(t, a[0], b[0]); return [a[k] + (b[k] - a[k]) * u for k in range(1, 8)]
bpy.context.view_layer.update()
for f in range(1, N + 1):
    t = (f - 1) / FPS; eye, lid, pup, mo, ear, yaw, pit = expr(t)
    shake = (1.0 if (t < 0.9 or t > t_ew) else 0.0) * mo
    yw = yaw + 3.0 * shake * math.sin(t * 38.0)
    if t_forgot <= t <= t_put + 0.1: yw += 38 * math.sin((t - t_forgot) * 6.5) * min(1.0, (t - t_forgot) / 0.3)
    HEAD.rotation_euler = (D2R(pit), 0, D2R(yw)); HEAD.keyframe_insert("rotation_euler", frame=f)
    for sx in (-1, 1):
        EYES[sx].scale = (eye, eye, eye * lid); EYES[sx].keyframe_insert("scale", frame=f)
        PUPS[sx].scale = (pup, 1.0, pup); PUPS[sx].keyframe_insert("scale", frame=f)
        look = max(-1.0, min(1.0, (yw - 10) / 30.0)); PUPS[sx].location = (0.018 * look * (1 if True else 0) + 0.0, -0.05, 0.0); PUPS[sx].keyframe_insert("location", frame=f)
        EARS[sx].rotation_euler = (D2R(-34 * ear), D2R(sx * (14 + 20 * ear)), 0); EARS[sx].keyframe_insert("rotation_euler", frame=f)
    k = max(0.001, mo); MOUTH.scale = (1.05 * k, 0.9 * k, 1.05 * k); MOUTH.keyframe_insert("scale", frame=f)
    CHIN.location = (0, -0.27, -0.01 - 0.075 * mo); CHIN.keyframe_insert("location", frame=f)
    dscale = 0.001 if t < t_put - 0.05 else (1.0 + 0.5 * math.exp(-((t - t_put - 0.05) / 0.1) ** 2)); DISC.scale = (dscale,) * 3; DISC.keyframe_insert("scale", frame=f)
    pat = (math.sin((t - t_forgot) * 9.0) * 0.5 + 0.5) if t_forgot <= t <= t_put else 0.0
    for sx in (-1, 1):
        base = D2R(sx * -10)
        ARM[sx].rotation_euler = (D2R(-55 * pat * (1 if sx == 1 else 0.7)) + (D2R(-50) * seg(t, t_wrong, t_wrong + 0.3) * (1 - seg(t, t_red, t_red + 0.4)) if sx == -1 else 0), base, 0); ARM[sx].keyframe_insert("rotation_euler", frame=f)
    ROOT.location = (FX, FY, 0.012 * math.sin(t * 3.0)); ROOT.keyframe_insert("location", frame=f)
    TAILF.rotation_euler = (0, 0, D2R(-25 + 14 * math.sin(t * 2.4))); TAILF.keyframe_insert("rotation_euler", frame=f)
    SCT.rotation_euler = (D2R(8 * math.sin(t * 3.3)), 0, D2R(6 * math.sin(t * 2.1))); SCT.keyframe_insert("rotation_euler", frame=f)
    fp, env = fish_pos(t); FISH.location = fp; FISH.rotation_euler = (D2R(4 * math.sin(t * 2.0)), D2R(-6 * env), D2R(3 * math.sin(t * 1.7))); FISH.keyframe_insert("location", frame=f); FISH.keyframe_insert("rotation_euler", frame=f)
    TAIL.rotation_euler = (0, 0, D2R(28 * math.sin(t * 15.0))); TAIL.keyframe_insert("rotation_euler", frame=f)
    envr = max([math.exp(-((t - tp_) / 0.07) ** 2) for tp_ in PRESS if abs(t - tp_) < 0.5] or [0.0])
    LV_R.rotation_euler = (0, D2R(22 * envr), 0); LV_R.keyframe_insert("rotation_euler", frame=f)
# ---- pellets from the feeder to the fish after each clearly separated red press
PEL, _ = pbr("pellet", (0.85, 0.58, 0.20), 0.5)
for i, tp_ in enumerate(PRESS):
    if tp_ > t_three2: continue
    o = sph((0.93, 0.10, 1.33), 0.02, (1, 1, 1), PEL, None, 10, 6); fa, fb = fr(tp_ + 0.05), fr(tp_ + 0.42)
    for f, k_, loc in ((fa - 1, 0.001, (0.93, 0.10, 1.33)), (fa, 1.0, (0.93, 0.10, 1.33)), (fb, 1.0, (0.78, 0.10, 1.16)), (fb + 1, 0.001, (0.78, 0.10, 1.16))):
        o.scale = (k_,) * 3; o.location = loc; o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
    o.scale = (0.001,) * 3
# ---------------- cameras + camera-parented HUD
def mk_cam(name, lens):
    cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = False; cd_.clip_start = 0.05
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); return cam, cd_
HUDLIST = []
def hud(cam, lens, body, t_in, t_out, x, y, size, color, pop=True, plate=True, d=0.45, name=None):
    """screen-space label: x,y in -1..1 (y up), size = fraction of frame height; parented to the shot camera; pops at t_in, gone at t_out"""
    tv, th = 18.0 / lens, 10.125 / lens
    m, _ = emat(color, 1.6, "h_" + body); ob = txt3d(body, size * 2 * tv * d * 0.8, m, 0.04); ob.parent = cam
    ob.location = (x * th * d, y * tv * d, -d)
    if plate:
        pm, _ = pbr("hp_" + body, (0.03, 0.02, 0.08), 0.6); sz = size * 2 * tv * d * 0.8; w = 0.62 * sz * max(len(body), 3) + 0.4 * sz; h = 1.5 * sz
        pl = box((0, 0, 0), (w, h, 0.004), pm); pl.parent = ob; pl.location = (0, 0, -0.012 * sz / 0.1); pl.scale = (w, h, 0.004)
    f0, f1 = fr(t_in), fr(t_out)
    if pop:
        ks = [(f0 - 1, 0.001), (f0, 0.001), (f0 + 3, 1.3), (f0 + 5, 1.0), (f1, 1.0), (f1 + 1, 0.001)]
    else:
        ks = [(f0 - 1, 0.001), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.001)]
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
    """game HUD: PRESSES label + the milestone number (1, 3, 10, 100, 9999), top centre"""
    for i, (tm, val) in enumerate(MILE):
        t_end = MILE[i + 1][0] if i + 1 < len(MILE) else END_T + 1
        a, b = max(tm, ts), min(t_end, te)
        if b - a < 0.05: continue
        big = val == "9999"
        hud(cam, lens, val, a, b, 0.0, 0.50, 0.095 if not big else 0.14, GOLD if not big else (1.0, 0.25, 0.1), pop=(tm >= ts - 1e-6))
    if label and te > MILE[0][0] and ts < END_T: hud(cam, lens, "PRESSES", max(ts, MILE[0][0]), te, 0.0, 0.73, 0.04, CYAN, pop=False, plate=False)
def mk(extra=None, cnt=True):
    def f(cam, lens, ts, te):
        if cnt: counter(cam, lens, ts, te)
        if extra: extra(cam, lens, ts, te)
    return f
FOXH = (FX, FY, 1.14); WIDEA = (0.10, 0.0, 1.12)
fish_aim = lambda t: fish_pos(t)[0]
RP = (0.88, 0.1, 1.17); BP = (0.88, 0.1, 0.95)
def h_s1(cam, lens, ts, te):
    hud(cam, lens, "3 SECONDS?!", 0.0, te, 0.0, 0.50, 0.10, GOLD, pop=False)
def h_s1b(cam, lens, ts, te): hud(cam, lens, "GOLDFISH", ts, te, 0.0, 0.50, 0.09, CYAN)
def h_s2(cam, lens, ts, te): hud(cam, lens, "WRONG", t_wrong, te, 0.0, 0.50, 0.105, (1.0, 0.2, 0.15))
def h_s2b(cam, lens, ts, te): hud(cam, lens, "RED = FOOD", t_red, te, 0.0, 0.36, 0.06, GREEN)
def h_s2c(cam, lens, ts, te): hud(cam, lens, "BLUE = NOTHING", t_not, te, 0.0, 0.36, 0.055, (0.45, 0.65, 1.0))
def h_s3b(cam, lens, ts, te): hud(cam, lens, "AT LEAST 3 MONTHS", t_least, B3S - 0.1, 0.0, 0.34, 0.052, GOLD)
def h_s3(cam, lens, ts, te): hud(cam, lens, "AT LEAST 3 MONTHS", t_least, B3S - 0.1, 0.0, 0.34, 0.052, GOLD)
def h_s5(cam, lens, ts, te): hud(cam, lens, "WRONG!", t_ew - 0.25, te, 0.0, 0.50, 0.12, (1.0, 0.2, 0.15))
cam_shot("S1", (FX, FY - 1.18, 1.14), (FX, FY - 1.00, 1.14), FOXH, FOXH, 30, mk(h_s1, False))
cam_shot("S1b", (0.40, -0.85, 1.20), (0.52, -0.80, 1.19), fish_aim, fish_aim, 38, mk(h_s1b, False))
cam_shot("S1c", (0.05, -3.2, 1.45), (0.15, -2.9, 1.40), WIDEA, WIDEA, 24, mk(None, True))
cam_shot("S2", (FX + 0.35, FY - 1.9, 1.15), (FX + 0.2, FY - 1.65, 1.12), (FX, FY, 1.05), (FX, FY, 1.07), 32, mk(h_s2, False))
cam_shot("S2a", (0.35, -2.3, 1.35), (0.50, -2.0, 1.25), WIDEA, (0.55, 0.1, 1.15), 28, mk(None, True))
cam_shot("S2b", (0.55, -1.15, 1.22), (0.72, -1.05, 1.20), (0.80, 0.1, 1.17), (0.82, 0.1, 1.16), 36, mk(h_s2b, True))
cam_shot("S2c", (0.60, -1.05, 0.98), (0.78, -0.98, 0.96), (0.85, 0.1, 0.99), (0.86, 0.1, 0.97), 36, mk(h_s2c, True))
cam_shot("S3", (1.30, -3.0, 1.70), (0.30, -3.1, 1.35), WIDEA, WIDEA, 26, mk(h_s3, True))
cam_shot("S3b", (0.45, -0.95, 1.20), (0.60, -0.88, 1.19), fish_aim, fish_aim, 40, mk(h_s3b, True))
cam_shot("S3c", (-0.30, -2.3, 1.30), (0.15, -1.9, 1.25), (0.0, 0.05, 1.15), (0.20, 0.1, 1.15), 28, mk(h_s3, True))
cam_shot("S4", (0.05, -1.6, 1.25), (0.30, -1.45, 1.22), (0.40, 0.1, 1.17), (0.55, 0.1, 1.17), 32, mk(None, True))
cam_shot("S4b", (FX + 0.3, FY - 2.3, 1.20), (FX + 0.05, FY - 1.75, 1.30), (FX, FY, 1.0), (FX, FY, 1.10), 30, mk(None, True))
cam_shot("S4c", (FX, FY - 1.45, 2.05), (FX, FY - 1.25, 1.80), (FX, FY, 1.22), (FX, FY, 1.25), 34, mk(None, True))
cam_shot("S5", (FX, FY - 0.95, 1.14), (FX, FY - 1.18, 1.14), FOXH, FOXH, 30, mk(h_s5, False))
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
