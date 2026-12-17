"""Short (ShoeBilly slot 1, 2026-12-17): why are stop signs octagons (1923 more-sides=more-danger rule). Street Object Secrets #1.
Fully procedural: octagon/diamond/rect/circle signs, staircase lineup, railroad train, intersection + car, power line with orange balls. Dusk violet look (new vs teal night / mustard wall).
usage: short_stopsign.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "stopsign_vo")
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
END_T = T["end"]["end"] + 1.1; N = fr(END_T)
t_octs = W_("hook", "octagons", 1.0)
t_more1 = W_("b1", "more", 1.4); t_sides1 = W_("b1", "sides", 1.7); t_more2 = W_("b1", "more", 2.6, after=t_sides1 + 0.4); t_danger = W_("b1", "danger", 3.0, after=t_more2 - 0.05)
t_rule = W_("b1", "decided", 1.6)
t_circle = W_("b2", "circle", 0.3); t_endless = W_("b2", "endless", 0.9); t_rail = W_("b2", "railroad", 1.9)
t_octagon = T["b3"]["start"]; t_eight = W_("b3", "eight", 0.1); t_worst = W_("b3", "worst", 1.5); t_inter = W_("b3", "intersection", 2.4)
t_dia = W_("b4", "diamonds", 0.1); t_lesser = W_("b4", "lesser", 0.8); t_rect = W_("b4", "rectangles", 1.9); t_inf = W_("b4", "informed", 2.5)
t_one = W_("b5", "one", 0.5); t_next = W_("b5", "next", 1.3); t_power = W_("b5", "power", 2.7); t_balls = W_("b5", "balls", 2.2)
t_dangerE = W_("end", "danger", 0.1); t_eightE = W_("end", "eight", 0.5); t_octE = W_("end", "octagons", 2.2)
CUTS = [("S1", 0.0), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_more1 - 0.12), ("S2c", t_danger - 0.14),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_rail - 0.14), ("S4", T["b3"]["start"] - 0.10), ("S4b", t_inter - 0.14),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_rect - 0.14), ("S6", T["b5"]["start"] - 0.10), ("S6b", t_next - 0.14),
        ("S7", T["end"]["start"] - 0.10), ("S7b", t_eightE + 0.55)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_octs, t_sides1, t_endless, t_eight, t_lesser, t_next, t_octE]; NU = [t_rule, t_more1 + 0.9, t_endless, t_eight, t_inter, t_dia, t_one, t_next]
    ZM = [[t_more1, 0.16, 1.12], [t_danger, 0.16, 1.12], [t_endless, 0.16, 1.12], [t_eight, 0.16, 1.12], [t_inter, 0.16, 1.12], [t_next, 0.16, 1.12], [t_octE, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_octE + 0.4,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_more1 - 0.2, 2.8]}, open("out/sstopsign_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky(z.ph_hdri("qwantani_dusk_2_puresky"), float(os.environ.get("SKY_K", 0.9)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.1, 0.07); CYAN = (0.15, 0.9, 1.0); ORANGE = (1.0, 0.32, 0.03)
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
def lamp(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob
def box(c, sz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat); return o
def cyl(c, r, d, mat, v=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def torus(c, R, r, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=c, rotation=rot, major_radius=R, minor_radius=r, major_segments=48, minor_segments=10); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def prism(n, R, depth, rot0, mat, smooth=False, name="pr"):
    """n-gon prism in the XZ plane, faces toward -y; centred on origin."""
    v, f = [], []; h = depth / 2
    for i in range(n):
        a = rot0 + 2 * math.pi * i / n; v.append((R * math.cos(a), -h, R * math.sin(a)))
    for i in range(n):
        a = rot0 + 2 * math.pi * i / n; v.append((R * math.cos(a), h, R * math.sin(a)))
    f.append(tuple(range(n - 1, -1, -1))); f.append(tuple(range(n, 2 * n)))
    for i in range(n): f.append((i, (i + 1) % n, n + (i + 1) % n, n + i))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    return ob
def text3d(txt, size, mat, loc, ext=0.05):
    cu = bpy.data.curves.new("tx_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = ext * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("tx_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, 0); cu.materials.append(mat); return ob
def parent_all(root, objs):
    bpy.context.view_layer.update()
    for o in objs: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
# ------------------------------------------------ look: dusk sky, asphalt, warm sun + violet fill
g = z.ground(z.ph_tex("asphalt_03"), size=500, tile=90)
sun = lamp("SUN", (0, 0, 20), 3.2, (1.0, 0.72, 0.5), rot=(D2R(62), 0, D2R(-35)))
for x0 in (0, 40, 80, 120, 160, 200):
    lamp("AREA", (x0 - 3.2, -4.8, 4.6), 230, (1.0, 0.9, 0.8), 3.0, (D2R(60), 0, D2R(-28))); lamp("AREA", (x0 + 3.6, -3.8, 2.8), 140, (0.7, 0.62, 1.0), 3.0, (D2R(72), 0, D2R(30)))
WHITE_M, _ = pbr("white", (0.93, 0.93, 0.9), 0.4); RED_M, _ = pbr("red", (0.68, 0.015, 0.02), 0.28); POLE_M, _ = pbr("pole", (0.55, 0.57, 0.62), 0.3, 1.0)
YEL_M, _ = pbr("yel", (1.0, 0.68, 0.0), 0.3); BLK_M, _ = pbr("blk", (0.02, 0.02, 0.03), 0.4); BLUE_M, _ = pbr("blue", (0.03, 0.2, 0.75), 0.3)
TXTW, _ = emat((1, 1, 1), 1.4, "stoptxt"); TXTB, _ = emat((0.02, 0.02, 0.03), 1.0, "blktxt"); TXTWB, _ = emat((1, 1, 1), 1.3, "wtxt")
RT_ROOT = {}
def make_sign(kind, x, y, zc, h_pole=None, bulbs=False, R=0.62):
    """root at base of pole (x,y,0); sign centre at zc."""
    root = bpy.data.objects.new("sign_" + kind, None); s.collection.objects.link(root); root.location = (x, y, 0); parts = []
    parts.append(cyl((x, y + 0.08, zc / 2), 0.045, zc, POLE_M, 16))
    if kind == "oct":
        parts += [prism(8, R * 1.0, 0.05, D2R(22.5), WHITE_M), prism(8, R * 0.93, 0.07, D2R(22.5), RED_M)]; parts[-2].location = (x, y, zc); parts[-1].location = (x, y - 0.012, zc)
        t = text3d("STOP", R * 0.62, TXTW, (x, y - 0.075, zc), 0.04); parts.append(t)
    elif kind == "dia":
        parts += [prism(4, R * 1.28, 0.05, 0.0, BLK_M), prism(4, R * 1.17, 0.07, 0.0, YEL_M)]; parts[-2].location = (x, y, zc); parts[-1].location = (x, y - 0.012, zc)
        parts.append(text3d("!", R * 1.0, TXTB, (x, y - 0.075, zc), 0.04))
    elif kind == "rect":
        a = box((x, y, zc), (R * 1.15, 0.05, R * 1.5), WHITE_M); b = box((x, y - 0.012, zc), (R * 1.05, 0.07, R * 1.4), BLUE_M); parts += [a, b]
        parts.append(text3d("i", R * 1.2, TXTWB, (x, y - 0.075, zc), 0.04))
    elif kind == "circ":
        parts += [prism(64, R * 1.0, 0.05, 0.0, BLK_M, True), prism(64, R * 0.92, 0.07, 0.0, YEL_M, True)]; parts[-2].location = (x, y, zc); parts[-1].location = (x, y - 0.012, zc)
        for sgn in (1, -1): parts.append(box((x, y - 0.08, zc), (R * 1.35, 0.03, 0.11), BLK_M, (0, D2R(45 * sgn), 0)))
    bl = []
    if bulbs:
        for i in range(8):
            a = D2R(22.5) + 2 * math.pi * i / 8; m, e = emat(GOLD, 0.6, f"bulb{i}"); b = sph((x + R * 1.03 * math.cos(a), y - 0.09, zc + R * 1.03 * math.sin(a)), 0.065, m, 16, 8); parts.append(b); bl.append(e)
    parent_all(root, parts); return root, bl
def key_vis(ob, fn):
    for f in range(1, N + 1):
        k = 1.0 if fn((f - 1) / FPS) else 0.001; ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
def key_pop(ob, t0, pop=0.3, over=1.18):
    f0 = fr(t0); ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=1)
    for f, k in ((f0 - 1, 0.001), (f0 + 3, over), (f0 + int(pop * FPS) + 3, 1.0)): ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
def env(t): return math.sin(math.pi * min(max(t / END_T, 0.0), 1.0))
# ---------------- set A (x=0): hero octagon, frame 0 + loop end
A_X = 0.0; ZA = 1.9
heroA, bulbsA = make_sign("oct", A_X, 0.0, ZA, bulbs=True, R=0.95)
LOOP_T0 = T["end"]["start"] - 0.1
BUL_T = [[0.05 + i * 0.17 for i in range(8)], [t_eight - 0.5 + i * 0.1 for i in range(8)], [END_T + 0.05 + i * 0.17 - 1.36 for i in range(8)]]
# ---------------- set B (x=40): staircase lineup
B_X = 40.0; LN = []
LINE = [("rect", -1.95, 1.3, t_more1 - 0.1, 0.74, "4"), ("dia", -0.65, 2.15, t_more1 + 0.2, 0.6, "4"), ("oct", 0.65, 3.0, t_more1 + 0.46, 0.72, "8"), ("circ", 1.95, 3.85, t_more1 + 0.72, 0.72, "INF")]
CNT_M, _ = emat(GOLD, 1.3, "cntm")
for k_, x_, zc_, tp_, r_, lab_ in LINE:
    sg, _b = make_sign(k_, B_X + x_, 0.0, zc_, R=r_); LN.append((sg, tp_)); parts_ = [sg]
    cy_ = zc_ - r_ * 1.35 - 0.12
    if lab_ == "INF":
        o1 = torus((B_X + x_ - 0.17, -0.12, cy_), 0.15, 0.04, CNT_M, (D2R(90), 0, 0)); o2 = torus((B_X + x_ + 0.17, -0.12, cy_), 0.15, 0.04, CNT_M, (D2R(90), 0, 0)); extra = [o1, o2]
    else:
        extra = [text3d(lab_, 0.62, CNT_M, (B_X + x_, -0.12, cy_), 0.1)]
    cr_ = bpy.data.objects.new("cnt", None); s.collection.objects.link(cr_); cr_.location = (0, 0, 0); parent_all(cr_, extra); key_pop(cr_, tp_ + 0.15, 0.3, 1.3)
    key_pop(sg, tp_)
cnt_m = [emat(GOLD, 1.2, "cnt")[0] for _ in range(3)]
# ---------------- set C (x=80): railroad circle + train
C_X = 80.0; circC, _b = make_sign("circ", C_X, 0.0, 1.9, R=0.78)
RAIL_M, _ = pbr("rail", (0.35, 0.35, 0.38), 0.4, 1.0); TIE_M, _ = pbr("tie", (0.16, 0.1, 0.06), 0.8)
for yy in (3.9, 4.55): box((C_X, yy, 0.05), (40, 0.07, 0.1), RAIL_M)
for xx in range(-18, 19): box((C_X + xx, 4.22, 0.02), (0.22, 1.1, 0.05), TIE_M)
train = bpy.data.objects.new("train", None); s.collection.objects.link(train); TP_ = []
TC = [(0.7, 0.8, 0.95), (0.85, 0.2, 0.15), (0.2, 0.55, 0.85), (0.9, 0.7, 0.1)]
hl_m, _ = emat((1.0, 0.95, 0.7), 6.0, "headlight")
loco = box((C_X, 4.22, 0.9), (3.2, 0.9, 1.4), pbr("loco", (0.8, 0.12, 0.08), 0.35)[0]); TP_.append(loco)
TP_.append(box((C_X - 0.4, 4.22, 1.75), (1.4, 0.8, 0.5), pbr("cab", (0.15, 0.15, 0.18), 0.4)[0])); TP_.append(sph((C_X - 1.62, 4.22, 1.0), 0.22, hl_m, 16, 8))
for i in range(1, 4):
    TP_.append(box((C_X + 3.6 * i, 4.22, 0.95), (3.2, 0.85, 1.5), pbr(f"car{i}", TC[i], 0.4)[0]))
parent_all(train, TP_)
# ---------------- set D (x=120): intersection + car + octagon with bulbs
D_X = 120.0; ASPH, _ = pbr("road", (0.05, 0.05, 0.06), 0.8); LINEM, _ = pbr("line", (0.95, 0.95, 0.9), 0.5)
box((D_X, 0, 0.012), (3.4, 40, 0.02), ASPH); box((D_X, 0, 0.014), (40, 3.4, 0.02), ASPH)
box((D_X + 0.0, -2.05, 0.03), (3.4, 0.22, 0.02), LINEM)
for yy in (-9, -7, -5, 3, 5, 7, 9): box((D_X, yy, 0.03), (0.12, 0.9, 0.02), LINEM)
for xx in (-9, -7, -5, 3, 5, 7, 9): box((D_X + xx, 0, 0.03), (0.9, 0.12, 0.02), LINEM)
octD, bulbsD = make_sign("oct", D_X + 2.35, -2.45, 1.7, bulbs=True, R=0.62)
car = bpy.data.objects.new("car", None); s.collection.objects.link(car); CP = []
car_m, _ = pbr("carbody", (0.1, 0.5, 0.95), 0.2, 0.2); glass_m, _ = pbr("glass", (0.6, 0.8, 0.95), 0.1)
CP += [box((D_X + 0.8, 0, 0.55), (1.05, 2.3, 0.55), car_m), box((D_X + 0.8, -0.1, 1.05), (0.9, 1.2, 0.5), glass_m)]
for sx in (-0.5, 0.5):
    for sy in (-0.8, 0.8): CP.append(cyl((D_X + 0.8 + sx * 1.1, sy, 0.27), 0.27, 0.2, BLK_M, 20, (0, D2R(90), 0)))
brk_m, brk_e = emat((1.0, 0.05, 0.03), 0.4, "brake"); CP += [box((D_X + 0.8 + sx, -1.16, 0.62), (0.22, 0.04, 0.12), brk_m) for sx in (-0.38, 0.38)]
parent_all(car, CP)
# ---------------- set E (x=160): diamond + info rectangle
E_X = 160.0; diaE, _b = make_sign("dia", E_X - 1.15, 0.0, 1.85, R=0.78); rectE, _b2 = make_sign("rect", E_X + 1.2, 0.0, 1.55, R=0.7)
# ---------------- set F (x=200): power line + orange balls
F_X = 200.0; CAB_M, _ = pbr("cable", (0.04, 0.04, 0.05), 0.5, 0.0); WOOD, _ = pbr("wood", (0.28, 0.18, 0.1), 0.85)
ORG_M, ORG_E = pbr("orangeball", (1.0, 0.32, 0.03), 0.25, 0.0)
ORG_M.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.3, 0.02, 1); ORG_M.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5
for px in (-4.0, 4.0):
    cyl((F_X + px, 2.0, 3.3), 0.12, 6.6, WOOD, 16); box((F_X + px, 2.0, 5.9), (0.22, 2.2, 0.16), WOOD)
def cable(y, zt, sag):
    pts = []
    for i in range(41):
        u = i / 40; x = F_X - 4.0 + 8.0 * u; pts.append((x, y, zt - sag * 4 * u * (1 - u)))
    cu = bpy.data.curves.new("cab", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.035; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new("cab", cu); s.collection.objects.link(ob); cu.materials.append(CAB_M); return pts
for yy in (1.1, 2.0, 2.9):
    pts = cable(yy, 5.85, 1.1); BALLS = [sph((F_X + dx, yy, 5.85 - 1.1 * 4 * ((dx + 4) / 8) * (1 - (dx + 4) / 8) - 0.02), 0.26, ORG_M, 24, 12) for dx in (-1.2, 0.0, 1.2)]
# ---------------- animation
key_vis(heroA, lambda t: not (T["b1"]["start"] + 2.0 <= t < LOOP_T0 - 0.01))  # hero only visible in intro/outro
for f in range(1, N + 1):
    t = (f - 1) / FPS
    heroA.rotation_euler = (0, 0, D2R(18 * math.sin(t * 1.7 + 0.4))) if t < T["b1"]["start"] + 2.0 else (0, 0, D2R(18 * math.sin((t - LOOP_T0) * 1.7 + 0.4 + 0.0)))
    heroA.keyframe_insert("rotation_euler", frame=f)
    for i, e in enumerate(bulbsA):
        grp = BUL_T[0] if t < 3.0 else BUL_T[2]; e.inputs["Strength"].default_value = 0.5 + pulse(t, [grp[i]], 9.0, 0.45) + (pulse(t, [BUL_T[2][i]], 0.0, 0.1)); e.inputs["Strength"].keyframe_insert("default_value", frame=f)
    for i, e in enumerate(bulbsD):
        e.inputs["Strength"].default_value = 0.4 + pulse(t, [BUL_T[1][i]], 9.0, 0.4); e.inputs["Strength"].keyframe_insert("default_value", frame=f)
    # train sweeps right->left across rail while the circle sign is on screen
    tt = seg(t, t_rail - 1.0, t_rail + 1.5); train.location = (14 - 34 * tt, 0, 0); train.keyframe_insert("location", frame=f)
    # car approaches the stop line and brakes
    ca = seg(t, T["b3"]["start"] - 0.4, t_inter + 0.3); car.location = (0, -17 + 14.9 * (1 - (1 - ca) ** 2.2), 0); car.keyframe_insert("location", frame=f)
    brk_e.inputs["Strength"].default_value = 0.4 + (7.0 if 0.35 < ca < 1.0 else 0.0); brk_e.inputs["Strength"].keyframe_insert("default_value", frame=f)
    # signs in E set pop with their words
for ob, t0 in ((diaE, t_dia), (rectE, t_rect)): key_pop(ob, t0 - 0.2)
key_pop(circC, T["b2"]["start"] - 0.2); key_pop(octD, T["b3"]["start"] - 0.2)
# ------------------------------------------------ cameras
def orb(cx, cy, r, zc, a0, a1, az, az1=None):
    az1 = az if az1 is None else az1
    def fn(u): a = D2R(a0 + (a1 - a0) * u); return (cx + r * math.sin(a), cy - r * math.cos(a), zc), (cx, cy, az + (az1 - az) * u)
    return fn
def lin(p0, p1, a0, a1):
    def fn(u): return tuple(lerp(p0, p1, u)), tuple(lerp(a0, a1, u))
    return fn
SH = {"S1": (orb(A_X, 0, 3.6, ZA + 0.15, -14, 8, ZA), 32),
      "S2": (lin((A_X + 1.0, -5.4, ZA + 1.2), (A_X + 0.3, -5.0, ZA + 0.7), (A_X, 0, ZA - 0.2), (A_X, 0, ZA - 0.1)), 28),
      "S2b": (lin((B_X - 3.2, -6.0, 1.3), (B_X - 1.6, -6.4, 2.2), (B_X - 1.6, 0, 1.6), (B_X - 0.4, 0, 2.5)), 22),
      "S2c": (lin((B_X - 0.5, -7.2, 2.3), (B_X + 0.4, -7.0, 2.9), (B_X, 0, 2.5), (B_X + 0.3, 0, 2.9)), 20),
      "S3": (lin((C_X + 1.6, -3.6, 1.6), (C_X + 0.4, -3.1, 1.9), (C_X, 0, 1.9), (C_X, 0, 1.9)), 30),
      "S3b": (lin((C_X + 3.4, -5.4, 1.4), (C_X + 2.6, -5.0, 1.9), (C_X - 0.6, 2.0, 1.3), (C_X - 1.0, 3.0, 1.4)), 26),
      "S4": (lin((D_X + 4.0, -5.2, 1.5), (D_X + 3.2, -4.4, 1.7), (D_X + 2.35, -2.45, 1.7), (D_X + 2.35, -2.45, 1.7)), 30),
      "S4b": (lin((D_X - 4.4, -8.0, 1.5), (D_X - 3.2, -6.8, 1.9), (D_X + 0.9, -1.8, 0.9), (D_X + 1.0, -1.8, 1.0)), 26),
      "S5": (lin((E_X - 3.6, -4.6, 2.0), (E_X - 2.2, -4.0, 1.9), (E_X - 1.15, 0, 1.85), (E_X - 1.15, 0, 1.85)), 30),
      "S5b": (lin((E_X + 0.2, -4.2, 1.2), (E_X + 1.0, -3.6, 1.55), (E_X + 1.2, 0, 1.55), (E_X + 1.2, 0, 1.55)), 30),
      "S6": (lin((F_X - 3.2, -6.0, 1.6), (F_X - 1.6, -6.5, 2.4), (F_X, 2, 4.3), (F_X, 2, 4.6)), 26),
      "S6b": (lin((F_X + 1.6, -4.4, 3.4), (F_X + 0.2, -4.0, 4.0), (F_X + 0.1, 2, 4.9), (F_X, 2, 4.8)), 30),
      "S7": (orb(A_X, 0, 5.4, ZA + 0.5, 16, 4, ZA), 28),
      "S7b": (orb(A_X, 0, 3.6, ZA + 0.15, 4, -14, ZA), 32)}
SH["S7b"] = (orb(A_X, 0, 3.6, ZA + 0.15, -4, -14, ZA), 32)
def cam_at(name, t):
    fn, ln = SH[name]; a, b = SHOT[name]; f = t * FPS + 1; u = ease((f - a) / max(b - a, 1)); p, aim = fn(u); return Vector(p), Vector(aim), ln
def shot_at(t):
    f = fr(t)
    for n in ORDER:
        if SHOT[n][0] <= f <= SHOT[n][1]: return n
    return ORDER[-1]
def num(txt, t_in, hold, color, dz=-1.0, frac=0.72, dist=0.95, dx=0.0):
    nm = shot_at(t_in + 0.25); cp, ap, ln = cam_at(nm, t_in + 0.25); d = (cp - ap); d.z = d.z * 0.3; d.normalize(); pos = ap + d * dist + Vector((0, 0, dz)) + Vector((-d.y, d.x, 0)).normalized() * dx
    dd = (cp - pos).length; cov = 2 * dd * 10.125 / ln; size = frac * cov / (0.68 * len(txt))
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = pos; ob.rotation_euler = (D2R(90), 0, math.atan2(d.x, -d.y))
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
num("1923", t_rule - 0.55, 1.5, GOLD, 1.5, 0.5)
pass
num("DANGER", t_danger, 1.6, RED, 1.5, 0.6, 0.95, -0.9); num("ENDLESS", t_endless, 0.95, CYAN, 0.7, 0.7)
num("8", t_eight, 1.6, GOLD, -0.85, 0.2); num("INTERSECTION", t_inter + 0.05, 1.5, RED, 1.7, 0.8, 0.95, -0.2)
num("WARNING", t_lesser, 1.5, GOLD, 1.0, 0.7); num("INFO", t_inf - 0.2, 1.2, CYAN, 0.95, 0.6)
num("SECRET 1", t_one - 0.1, 1.1, (1, 1, 1), 1.3, 0.7); num("SECRET 2", t_next + 0.3, 2.2, (1, 1, 1), 1.4, 0.72)
def cam_shot(name):
    fn, ln = SH[name]; a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = ln; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = 8.0 if ln <= 28 else 5.5
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); p, ai = fn(u); cam.location = Vector(p); cam.keyframe_insert("location", frame=f); aim.location = Vector(ai); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
for n in ORDER: cam_shot(n)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
