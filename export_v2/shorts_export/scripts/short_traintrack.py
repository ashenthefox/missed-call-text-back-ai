"""Short (ShoeBilly slot 1, 2026-12-19): why are train tracks built on rocks? Street Object Secrets #4.
Fully procedural. Golden late-afternoon sun, dry ground, one red boxcar on a ballast bed (hundreds of angular 3D stones), cross-section diorama with
load arrows, sharp-vs-smooth stone ramps, rain drops, weed sprouts, rock-pile gag with a flag, bridge-gap tease.
Camera grammar: low tracking side dolly with the wheel, wheel-level macro, wide low static, front diorama push, front ramp push, low rain pass,
low pile push, bridge top tilt (no orbits, no helicopters, no pylons, no cuts before 2.9 s).
usage: short_traintrack.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "traintrack_vo")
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
# ---- word times
t_rocks = W_("hook", "rocks", 0.4)
t_take = W_("b1", "take", 1.5); t_sink = W_("b1", "sink", 2.6)
t_spread = W_("b2", "spread", 0.6); t_ground = W_("b2", "ground", 1.7)
t_sharp = W_("b3", "sharp", 0.1); t_lock = W_("b3", "lock", 0.9); t_slides = W_("b3", "slides", 1.8)
t_rain = W_("b4", "rain", 0.1); t_drains = W_("b4", "drains", 0.6); t_weeds = W_("b4", "weeds", 1.4)
t_honest = W_("b5", "honestly", 0.1); t_pile = W_("b5", "pile", 1.0); t_secret = W_("b5", "secret", 2.6); t_next = W_("b5", "next", 3.4)
t_that = W_("end", "that", 1.2)
CUTS = [("S1", 0.0), ("S1b", T["b1"]["start"] + 0.62),
        ("S2", t_take - 0.12), ("S2b", t_sink - 0.14),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_ground - 0.14),
        ("S4", T["b3"]["start"] - 0.10), ("S4b", t_slides - 0.14),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_weeds - 0.14),
        ("S6", T["b5"]["start"] - 0.10), ("S6b", t_secret - 0.14), ("S6c", t_next - 0.14),
        ("S7", T["end"]["start"] - 0.10), ("S7b", END_T - 2.0)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_take + 0.3, t_sink, t_spread, t_lock, t_slides, t_drains, t_weeds, t_secret, t_next, t_that]
    NU = [t_take + 0.5, t_sink, t_spread, t_lock, t_slides, t_drains, t_weeds, t_secret, t_next]
    ZM = [[t_take, 0.16, 1.12], [t_spread, 0.16, 1.12], [t_lock, 0.16, 1.12], [t_drains, 0.16, 1.12], [t_secret, 0.16, 1.12], [t_that, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_that + 0.4,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_lock - 0.2, 2.4]}, open("out/straintrack_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky(z.ph_hdri("kiara_7_late-afternoon"), float(os.environ.get("SKY_K", 0.55)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); CYAN = (0.15, 0.9, 1.0); WHITEC = (1, 1, 1); ORANGE = (1.0, 0.3, 0.02); GREENC = (0.3, 1.0, 0.3)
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
def texmat(name, tex, scale=0.22, rough=0.85, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n, l = nt.nodes, nt.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; l.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex["diff"]); t.projection = "BOX"; t.projection_blend = 0.25; l.new(mp.outputs["Vector"], t.inputs["Vector"])
    if tint:
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1); l.new(t.outputs["Color"], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"])
    else: l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; return m
def lamp(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob
def box(c, sz, mat, rot=(0, 0, 0), bake=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat)
    if bake: bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o
def cyl(c, r, d, mat, v=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=24, rings=12, scl=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.scale = scl; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def cone(c, r1, depth, mat, v=14):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=0, depth=depth, location=c); o = bpy.context.object; o.data.materials.append(mat); return o
def tube(p0, p1, r, mat, v=10):
    a = Vector(p0); b = Vector(p1); d = b - a; o = cyl(((a + b) / 2).to_tuple(), r, d.length, mat, v)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def parent_all(root, objs):
    bpy.context.view_layer.update()
    for o in objs: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
def key_scale(o, pts):
    """pts = [(frame, k)] uniform scale keys"""
    for f, k in pts: o.scale = (k, k, k); o.keyframe_insert("scale", frame=f)
# ------------------------------------------------ world
XA, XB, XC, XE, XG = 0.0, 40.0, 80.0, 160.0, 200.0
g = z.ground(z.ph_tex("dry_ground_01"), size=700, tile=260)
lamp("SUN", (0, 0, 30), 1.7, (1.0, 0.78, 0.55), rot=(D2R(66), 0, D2R(-52)))
for x0 in (XA, XB, XC, XE, XG):
    lamp("AREA", (x0 + 2.2, -2.8, 2.6), 55, (1.0, 0.92, 0.82), 3.0, (D2R(52), 0, D2R(38))); lamp("AREA", (x0 - 2.4, 2.4, 2.4), 28, (0.75, 0.85, 1.0), 3.0, (D2R(-50), 0, D2R(-35)))
for yy in (-2.0, 1.5, 5.0, 8.5):
    lamp('AREA', (XA + 3.6, yy, 1.1), 95, (1.0, 0.9, 0.78), 3.0, (0, D2R(-80), 0)); lamp('AREA', (XA + 1.9, yy, 0.7), 22, (1.0, 0.92, 0.82), 1.5, (0, D2R(-70), 0))
# ------------------------------------------------ materials
STEEL, SB = pbr("rail", (0.42, 0.40, 0.38), 0.4, 1.0)
WOOD, _ = pbr("tie", (0.2, 0.12, 0.07), 0.8)
CAR, _ = pbr("car", (0.55, 0.08, 0.04), 0.4, 0.1); CARD, _ = pbr("card", (0.18, 0.03, 0.02), 0.5, 0.1); STRIPE, _ = pbr("stripe", (0.95, 0.75, 0.15), 0.5)
UNDER, _ = pbr("under", (0.05, 0.05, 0.055), 0.6, 0.4); WHEELM, _ = pbr("wheel", (0.3, 0.3, 0.32), 0.35, 1.0); BOLT, _ = pbr("bolt", (0.8, 0.7, 0.5), 0.3, 1.0)
BEDM = texmat("bed", z.ph_tex("gray_rocks"), 0.5, 0.9, tint=(0.8, 0.78, 0.74))
SOIL, _ = pbr("soil", (0.16, 0.1, 0.06), 0.95)
STM = []
for i, c in enumerate([(0.17, 0.165, 0.16), (0.26, 0.24, 0.21), (0.11, 0.11, 0.115), (0.3, 0.22, 0.15), (0.2, 0.2, 0.22)]):
    m, b = pbr("st%d" % i, c, 0.85, 0.0); b.inputs["Emission Color"].default_value = (*CYAN, 1); b.inputs["Emission Strength"].default_value = 0.0; STM.append((m, b))
random.seed(5)
def stone_mesh(k):
    random.seed(100 + k); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); o = bpy.context.object; me = o.data
    for v in me.vertices: v.co = (v.co.x * random.uniform(0.7, 1.25), v.co.y * random.uniform(0.7, 1.25), v.co.z * random.uniform(0.55, 1.0))
    for p in me.polygons: p.use_smooth = False
    bpy.data.objects.remove(o, do_unlink=True); return me
MESHES = [stone_mesh(k) for k in range(6)]
# stone meshes share one material slot; per-object material override via object link
def stone_m(loc, size, mi, k=None, rot=None):
    k = random.randrange(6) if k is None else k
    o = bpy.data.objects.new("stone", MESHES[k]); s.collection.objects.link(o)
    o.location = loc; o.scale = (size * random.uniform(0.85, 1.2), size * random.uniform(0.85, 1.2), size * random.uniform(0.6, 0.9))
    o.rotation_euler = rot if rot else (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28))
    if not o.material_slots: o.data.materials.append(STM[0][0])
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = STM[mi][0]; return o
# ------------------------------------------------ SET A: track on ballast
RX = 0.72; TIE_Y = [round(-7.0 + 0.6 * i, 3) for i in range(33)]; ANIM_TIE = [y for y in TIE_Y if -3.2 <= y <= 9.0]
BEDS = [box((XA, 4, 0.0), (3.7, 60, 0.26), BEDM, bake=True)]
for sx in (-1, 1): BEDS.append(box((XA + sx * 2.25, 4, 0.015), (0.8, 60, 0.1), BEDM, rot=(0, sx * D2R(10), 0), bake=True))
ties = {}; rails = {}
for y in TIE_Y:
    t_ = box((XA, y, 0.15), (2.5, 0.24, 0.17), WOOD); ties[y] = t_
for y in TIE_Y:
    pieces = []
    for sx in (-1, 1):
        r_ = box((XA + sx * RX, y, 0.33), (0.07, 0.62, 0.15), STEEL); pieces.append(r_)
    rails[y] = pieces
# ballast stones (cribs + shoulders)
STONES = []; random.seed(21)
for i in range(1500):
    x = random.uniform(-1.85, 1.85) + (0.0); y = random.uniform(-4.6, 8.0)
    if random.random() < 0.4: x = random.choice((-1, 1)) * random.uniform(1.6, 2.55)
    near_tie = min(abs(y - ty) for ty in TIE_Y) < 0.15 and abs(x) < 1.28
    if near_tie: continue
    hh = 0.13 if abs(x) < 1.85 else max(0.0, 0.13 - (abs(x) - 1.85) * 0.19)
    sz = random.uniform(0.07, 0.13)
    STONES.append((stone_m((XA + x, y, hh + 0.01), sz, random.randrange(len(STM))), x, y))
# ---------- boxcar
Y_AX = (-4.1, -2.9, 2.9, 4.1)
car = bpy.data.objects.new("car", None); s.collection.objects.link(car)
cparts = [box((0, 0, 2.9), (2.8, 10.0, 2.6), CAR), box((0, 0, 4.26), (2.9, 10.1, 0.12), CARD), box((0, 0, 1.55), (2.9, 10.1, 0.18), CARD),
          box((1.41, 0.0, 2.7), (0.05, 3.2, 2.0), CARD), box((-1.41, 0.0, 2.7), (0.05, 3.2, 2.0), CARD), box((1.42, 0.0, 2.7), (0.04, 0.12, 2.0), STRIPE), box((-1.42, 0.0, 2.7), (0.04, 0.12, 2.0), STRIPE),
          box((1.42, 0, 3.95), (0.04, 9.8, 0.14), STRIPE), box((-1.42, 0, 3.95), (0.04, 9.8, 0.14), STRIPE)]
for yv in (-3.7, -2.0, 2.0, 3.7):
    for sx in (-1, 1): cparts.append(box((sx * 1.42, yv, 2.7), (0.05, 0.07, 2.4), CARD))
for yb in (-3.5, 3.5): cparts.append(box((0, yb, 0.78), (1.1, 2.4, 0.3), UNDER)); cparts.append(box((0, yb, 1.2), (0.9, 0.6, 0.55), UNDER))
parent_all(car, cparts)
wheel_roots = []; wheel_parts = []
for ya in Y_AX:
    for sx in (-1, 1):
        wr = bpy.data.objects.new("wr", None); s.collection.objects.link(wr); wr.location = (sx * RX, ya, 0.875); wr.parent = car
        parts = [cyl((sx * RX, ya, 0.875), 0.46, 0.12, WHEELM, 32, (0, D2R(90), 0)), cyl((sx * RX, ya, 0.875), 0.2, 0.16, STEEL, 16, (0, D2R(90), 0))]
        for kk in range(8):
            a = kk * math.pi / 4; parts.append(box((sx * RX + sx * 0.075, ya + 0.33 * math.sin(a), 0.875 + 0.33 * math.cos(a)), (0.03, 0.07, 0.07), BOLT))
        bpy.context.view_layer.update()
        for o in parts: o.parent = wr; o.matrix_parent_inverse = wr.matrix_world.inverted()
        wheel_roots.append(wr)
V_CAR = 1.6; Y_C0 = 3.5; T_S1b = CUT["S1b"]; T_S2 = CUT["S2"]; T_S3 = CUT["S3"]; T_S7 = CUT["S7"]; T_S7b = CUT["S7b"]
def tau_car(t):
    """car travel time: constant speed, brakes to a stop after 'take'."""
    if t <= t_take: return t
    x = min(1.0, (t - t_take) / 0.8); return t_take + 0.4 * (1 - (1 - x) ** 2)
def car_state(t):
    """returns vis, y_center"""
    if t < T_S3: return 1, Y_C0 + V_CAR * tau_car(t)
    if t >= T_S7: return 1, Y_C0 + V_CAR * (t - T_S7)
    return 0, -60.0
def sinkf(t): return seg(t, t_take + 0.2, t_take + 1.0) * (1 - seg(t, T_S3 - 0.03, T_S3))
random.seed(7); SINK = {y: (random.uniform(0.09, 0.14), D2R(random.uniform(-9, 9)), D2R(random.uniform(-5, 5))) for y in TIE_Y}
for f in range(1, N + 1):
    t = (f - 1) / FPS; vis, yc = car_state(t); k = 1.0 if vis else 0.001; sk = sinkf(t) if vis else 0.0
    car.scale = (k, k, k); car.location = (XA, yc, -0.18 * sk); car.rotation_euler = (D2R(1.2) * sk, D2R(3.0) * sk, 0)
    for ob in (car,): ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f); ob.keyframe_insert("scale", frame=f)
    ang = -(V_CAR * (tau_car(t) if t < T_S3 else (t - T_S7 if t >= T_S7 else 0))) / 0.46
    for wr in wheel_roots: wr.rotation_euler = (ang, 0, 0); wr.keyframe_insert("rotation_euler", frame=f)
for y in TIE_Y:
    sd, rx_, ry_ = SINK[y]; active = y in ANIM_TIE
    for f in (range(1, N + 1, 2) if active else (1,)):
        t = (f - 1) / FPS; sk = sinkf(t) if active else 0.0
        ties[y].location = (XA, y, 0.15 - sd * sk); ties[y].rotation_euler = (rx_ * sk * 0.3, ry_ * sk, 0); ties[y].keyframe_insert("location", frame=f); ties[y].keyframe_insert("rotation_euler", frame=f)
        for sx, r_ in zip((-1, 1), rails[y]):
            r_.location = (XA + sx * RX, y, 0.33 - sd * sk); r_.rotation_euler = (D2R(7) * rx_ / D2R(9) * sk * 0.6, ry_ * sk, 0); r_.keyframe_insert("location", frame=f); r_.keyframe_insert("rotation_euler", frame=f)
for bo in BEDS:
    z0 = bo.location.z
    for f in range(1, N + 1):
        t = (f - 1) / FPS; bo.location.z = z0 - 0.4 * sinkf(t) * 1.0 if False else z0 - 0.4 * (seg(t, t_take + 0.1, t_take + 0.7) * (1 - seg(t, T_S3 - 0.03, T_S3))); bo.keyframe_insert('location', frame=f)
# stones: bounce under the wheels, vanish at 'take', return at the S3 cut
random.seed(3); f_t0 = fr(t_take + 0.1); f_ret = fr(T_S3)
for (o, x, y) in STONES:
    base = o.location.copy(); dl = random.uniform(0, 0.35); f_a = fr(t_take + 0.1 + dl); f_b = f_a + 9
    bs = o.scale.copy()
    for ff, kk in [(1, 1.0), (f_a, 1.0), (f_b, 0.001), (f_ret - 1, 0.001), (f_ret, 1.0)]: o.scale = bs * kk; o.keyframe_insert("scale", frame=ff)
    o.scale = bs
    if abs(abs(x) - RX) < 0.8 and -3.5 < y < 9.0:
        ph = random.uniform(0, 6.28)
        for f in range(1, min(f_t0, N) + 1, 2):
            t = (f - 1) / FPS; yc = car_state(t)[1]; d = min(abs(y - (yc + a_)) for a_ in Y_AX); amp = 0.014 * max(0.0, 1 - d / 1.3)
            o.location = (base.x, base.y, base.z + amp * (1 + math.sin(46 * t + ph))); o.keyframe_insert("location", frame=f)
        o.location = base; o.keyframe_insert("location", frame=min(f_t0, N) + 2)
# ------------------------------------------------ SET B: cross-section diorama
box((XB, 0, -0.06), (2.4, 0.5, 0.12), SOIL)
random.seed(31); BST = []
for row in range(4):
    for i in range(13):
        x = -1.0 + i * 0.165 + (0.08 if row % 2 else 0) + random.uniform(-0.02, 0.02); zz = 0.07 + row * 0.115 + random.uniform(-0.01, 0.01)
        BST.append(stone_m((XB + x, random.uniform(-0.04, 0.04), zz), 0.095, random.randrange(len(STM))))
for row in range(3):
    for i in range(13): stone_m((XB - 1.0 + i * 0.165 + 0.08, 0.22, 0.12 + row * 0.12), 0.095, random.randrange(len(STM)))
box((XB, 0, 0.60), (1.2, 0.26, 0.16), WOOD); box((XB, 0, 0.73), (1.0, 0.07, 0.1), STEEL)
carb = box((XB, 0, 1.13), (1.0, 0.3, 0.6), CAR); box((XB, -0.151, 1.13), (1.0, 0.01, 0.1), STRIPE)
HEAVY, hb = emat(ORANGE, 2.2, "heavy"); AR_M, arb = emat(GOLD, 2.6, "arrow")
def arrow(p0, p1, mat, r=0.022):
    root = bpy.data.objects.new("arrow", None); s.collection.objects.link(root); root.location = p0
    d = Vector(p1) - Vector(p0); L = d.length; tb = tube(p0, (Vector(p0) + d * 0.78).to_tuple(), r, mat, 8)
    cn = cone((Vector(p0) + d * 0.89).to_tuple(), r * 2.6, L * 0.22, mat); cn.rotation_mode = "QUATERNION"; cn.rotation_quaternion = d.to_track_quat("Z", "Y")
    parent_all(root, [tb, cn]); return root
ARR = []
fan = [(-1.0, -0.62), (-0.7, -0.78), (-0.35, -0.95), (0.0, -1.0), (0.35, -0.95), (0.7, -0.78), (1.0, -0.62)]
for i, (dx, dzv) in enumerate(fan):
    L = 0.5 if i in (0, 6) else (0.56 if i in (1, 5) else 0.6); n_ = math.hypot(dx, dzv)
    ARR.append(arrow((XB + 0.18 * dx, -0.2, 0.505), (XB + 0.18 * dx + dx / n_ * L, -0.2, 0.505 + dzv / n_ * L), AR_M))
for i, a_ in enumerate(ARR):
    tp = t_spread + 0.15 + abs(i - 3) * 0.09; key_scale(a_, [(1, 0.001), (fr(tp) - 1, 0.001), (fr(tp) + 4, 1.2), (fr(tp) + 7, 1.0), (N, 1.0)])
hv = arrow((XB, -0.2, 1.75), (XB, -0.2, 0.9), HEAVY, 0.03); key_scale(hv, [(1, 0.001), (fr(T_S3) - 1, 0.001), (fr(T_S3) + 3, 1.2), (fr(T_S3) + 7, 1.0), (N, 1.0)])
# ------------------------------------------------ SET C: two ramps, smooth balls vs sharp stones
RAMPS = []
for zr in (1.25, 0.32):
    root = bpy.data.objects.new("ramp", None); s.collection.objects.link(root); root.location = (XC, 0, zr); RAMPS.append(root)
    pl = box((XC, 0, zr - 0.03), (2.4, 0.6, 0.06), pbr("plank", (0.3, 0.2, 0.12), 0.7)[0]); parent_all(root, [pl])
random.seed(41); BALLM, _ = pbr("ball", (0.92, 0.9, 0.82), 0.15); BALLS = []; SHP = []
for row in (-0.17, 0.17):
    for i in range(6):
        xl = -0.85 + i * 0.3 + (0.1 if row > 0 else 0); b_ = sph((XC + xl, row, 1.25 + 0.03 + 0.12), 0.12, BALLM); parent_all(RAMPS[0], [b_]); BALLS.append((b_, xl, row))
for row in (-0.17, 0.17):
    for i in range(7):
        xl = -0.9 + i * 0.27 + (0.09 if row > 0 else 0); st_ = stone_m((XC + xl, row, 0.32 + 0.03 + 0.07), 0.11, random.randrange(len(STM))); parent_all(RAMPS[1], [st_]); SHP.append((st_, xl, row, st_.location.z - 0.32))
TH = lambda t: D2R(22) * seg(t, t_lock - 0.1, t_lock + 1.0)
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for r_ in RAMPS: r_.rotation_euler = (0, TH(t), 0); r_.keyframe_insert("rotation_euler", frame=f)
for (b_, xl, row) in BALLS:
    t0 = t_lock + 0.15 + (xl + 0.9) * 0.05
    for f in range(fr(T_S3), N + 1):
        t = (f - 1) / FPS; dtm = max(0.0, t - t0); xx = xl + 0.5 * 2.6 * dtm * dtm; vis = 1.0 if xx < 1.9 else 0.001
        b_.location = (XC + xx, row, 1.25 + 0.15); b_.rotation_euler = (0, xx / 0.12, 0); b_.scale = (vis,) * 3
        b_.keyframe_insert("location", frame=f); b_.keyframe_insert("rotation_euler", frame=f); b_.keyframe_insert("scale", frame=f)
random.seed(43)
for (st_, xl, row, zl) in SHP:
    r0 = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 6.28)); r1 = st_.rotation_euler.copy()
    for f in range(fr(T_S3), N + 1, 2):
        t = (f - 1) / FPS; jig = max(0.0, 1 - (t - t_lock) / 0.6) * seg(t, t_sharp, t_sharp + 0.3) * 0.5
        st_.location = (XC + xl, row, 0.32 + zl); st_.rotation_euler = (r1[0] + jig * 0.12 * math.sin(30 * t + xl * 9), r1[1] + jig * 0.12 * math.cos(27 * t + xl * 7), r1[2]); st_.keyframe_insert("location", frame=f); st_.keyframe_insert("rotation_euler", frame=f)
LOCKM = STM[1][1]
# ------------------------------------------------ SET E: rock pile with flag
random.seed(51); PILE = []
for i in range(120):
    r = random.uniform(0, 1.0) ** 0.7 * 0.62; a = random.uniform(0, 6.28); hgt = max(0.04, 0.55 * (1 - r / 0.64)) * random.uniform(0.7, 1.0)
    PILE.append(stone_m((XE + r * math.cos(a), r * math.sin(a) * 0.8, hgt), random.uniform(0.07, 0.12), random.randrange(len(STM))))
STICK, _ = pbr("stick", (0.8, 0.8, 0.8), 0.4, 0.6); FLAGM, _ = pbr("flag", (0.05, 0.7, 0.1), 0.5)
fl_root = bpy.data.objects.new("flag", None); s.collection.objects.link(fl_root); fl_root.location = (XE, 0, 0.55)
fparts = [tube((XE, 0, 0.55), (XE, 0, 1.15), 0.012, STICK), box((XE + 0.14, 0, 1.06), (0.28, 0.01, 0.17), FLAGM)]; parent_all(fl_root, fparts)
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; fl_root.rotation_euler = (0, 0, D2R(10) * math.sin(5.0 * t)); fl_root.keyframe_insert("rotation_euler", frame=f)
box((XE, 1.8, 0.1), (2.5, 0.24, 0.17), WOOD); box((XE, 1.8 + 0.6, 0.1), (2.5, 0.24, 0.17), WOOD)
for sx in (-1, 1): box((XE + sx * RX, 2.1, 0.28), (0.07, 3.0, 0.15), STEEL)
# ------------------------------------------------ SET G: bridge gap tease
SLAB, _ = pbr("slab", (0.35, 0.37, 0.42), 0.35, 0.9); GAPM, gmb = emat(CYAN, 3.0, "gap")
box((XG - 0.9, 0, 0.4), (1.5, 1.6, 0.45), SLAB); box((XG + 0.9, 0, 0.4), (1.5, 1.6, 0.45), SLAB); box((XG, 0, 0.35), (0.3, 1.5, 0.5), GAPM)
for sx in (-1, 1):
    box((XG + sx * 1.25, 0, -0.2), (0.5, 1.3, 1.0), pbr("pier", (0.5, 0.48, 0.45), 0.8)[0])
for sy in (-0.45, 0.45): box((XG, sy, 0.7), (3.5, 0.07, 0.1), STEEL)
# ------------------------------------------------ rain + weeds (set A)
RAIN_M, rmb = pbr("rain", (0.45, 0.7, 1.0), 0.05, 0.0, 0.85); rmb.inputs["Emission Color"].default_value = (0.4, 0.7, 1.0, 1); rmb.inputs["Emission Strength"].default_value = 0.9
random.seed(61); DROPS = []
for i in range(70): DROPS.append((sph((XA, 0, 1), 0.016, RAIN_M, 10, 6), random.uniform(-1.8, 1.8), random.uniform(5.6, 9.0), random.uniform(0, 1.0), random.uniform(0.45, 0.75)))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for (o, dx, dy, ph, per) in DROPS:
        on = (T["b4"]["start"] - 0.15) <= t < CUT["S6"]; cyc = ((t - T["b4"]["start"] + ph) % per) / per; zz = 2.2 * (1 - cyc ** 1.0) + 0.12
        kk = 1.0 if (on and zz > 0.14) else 0.001; o.location = (XA + dx, dy, zz); o.scale = (kk, kk, kk * 2.2); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
WEEDM, _ = pbr("weed", (0.12, 0.5, 0.08), 0.6); random.seed(71); WEEDS = []
for i in range(34):
    x = random.uniform(2.9, 3.6); y = random.uniform(5.9, 7.9)
    c1 = cone((XA + x, y, 0.0), 0.05, 0.5, WEEDM); c1.location.z = 0.22; WEEDS.append((c1, random.uniform(0, 0.4)))
for (c1, dl) in WEEDS:
    tp = t_weeds - 0.2 + dl; key_scale(c1, [(1, 0.001), (fr(tp) - 1, 0.001), (fr(tp) + 6, 1.2), (fr(tp) + 10, 1.0), (N, 1.0)])
# ------------------------------------------------ cameras: fn(t, u) -> (pos, aim)
def wy(t): return car_state(t)[1] + Y_AX[1]
def camA(t, u):   return (XA + 3.3, wy(t) - 2.3, 0.42), (XA + RX, wy(t) + 0.35, 0.95)
def camAb(t, u):  p = lerp((XA + 2.3, wy(t) - 1.8, 0.22), (XA + 2.0, wy(t) - 1.4, 0.2), u); return tuple(p), (XA + 0.85, wy(t) + 0.25, 0.2)
def camS2(t, u):  yw = wy(t_take + 0.9); p = lerp((XA + 3.4, yw - 1.3, 0.55), (XA + 3.0, yw - 0.9, 0.5), u); return tuple(p), (XA + 0.5, yw + 0.1, 0.38)
def camS2b(t, u): yw = wy(t_take + 0.9); p = lerp((XA + 3.0, yw - 1.6, 0.5), (XA + 2.7, yw - 1.3, 0.45), u); return tuple(p), (XA + 0.7, yw + 0.1, 0.3)
def camB(t, u):   p = lerp((XB + 0.1, -2.5, 0.75), (XB, -2.1, 0.7), u); return tuple(p), (XB, 0, 0.78)
def camBb(t, u):  p = lerp((XB - 0.3, -2.6, 1.0), (XB + 0.2, -3.4, 1.1), u); return tuple(p), (XB, 0, 0.62)
def camC(t, u):   p = lerp((XC, -3.5, 0.85), (XC, -3.0, 0.85), u); return tuple(p), (XC, 0, 0.85)
def camCb(t, u):  p = lerp((XC + 0.3, -2.2, 0.55), (XC + 0.7, -1.7, 0.45), u); return tuple(p), (XC + 0.35, 0, 0.62)
def camD(t, u):   p = lerp((XA + 2.7, 5.0, 0.38), (XA + 2.3, 5.6, 0.34), u); return tuple(p), (XA + 0.2, 7.3, 0.45)
def camDb(t, u):  p = lerp((XA + 0.6, 4.6, 0.55), (XA + 1.3, 5.0, 0.5), u); return tuple(p), (XA + 3.0, 6.9, 0.3)
def camE(t, u):   p = lerp((XE + 0.4, -2.0, 0.35), (XE + 0.25, -1.55, 0.45), u); return tuple(p), (XE, 0, 0.62)
def camEb(t, u):  p = lerp((XE - 0.3, -1.6, 0.9), (XE - 0.1, -1.3, 0.8), u); return tuple(p), (XE, 0, 0.62)
def camG(t, u):   p = lerp((XG + 1.5, -2.1, 1.05), (XG + 1.1, -1.7, 0.95), u); return tuple(p), (XG, 0, 0.5)
def camF(t, u):   return camA(t, u)
SH = {"S1": (camA, 26), "S1b": (camAb, 36), "S2": (camS2, 26), "S2b": (camS2b, 34), "S3": (camB, 30), "S3b": (camBb, 30), "S4": (camC, 30), "S4b": (camCb, 32),
      "S5": (camD, 28), "S5b": (camDb, 28), "S6": (camE, 28), "S6b": (camEb, 30), "S6c": (camG, 30), "S7": (camAb, 36), "S7b": (camF, 26)}
def cam_at(name, t):
    fn, ln = SH[name]; a, b = SHOT[name]; f = t * FPS + 1; u = ease((f - a) / max(b - a, 1)); p, aim = fn(t, u); return Vector(p), Vector(aim), ln
def shot_at(t):
    f = fr(t)
    for n in ORDER:
        if SHOT[n][0] <= f <= SHOT[n][1]: return n
    return ORDER[-1]
PLATE_M, _pb = pbr("plate", (0.02, 0.02, 0.03), 0.6, 0.0, 0.7)
def num(txt, t_in, hold, color, dz=0.0, frac=0.72, dist=0.95, dx=0.0, plate=True, tref=None, scale_to=None):
    tr = t_in + 0.25 if tref is None else tref; nm = shot_at(tr); cp, ap, ln = cam_at(nm, tr); d = (cp - ap); d.z = d.z * 0.3; d.normalize(); pos = ap + d * dist + Vector((0, 0, dz)) + Vector((-d.y, d.x, 0)).normalized() * dx
    dd = (cp - pos).length; cov = 2 * dd * 10.125 / ln; size = frac * cov / (0.68 * len(txt)); yaw = math.atan2(d.x, -d.y)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = pos; ob.rotation_euler = (D2R(90), 0, yaw)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in); objs = [ob]
    if plate:
        pl = box(tuple(pos - d * 0.02), (frac * cov * 1.12 + 0.2 * size, 0.01, size * 1.55), PLATE_M, (0, 0, yaw)); objs.append(pl)
    for o in objs:
        for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
            o.scale = (k,) * 3 if o is ob else (k * (frac * cov * 1.12 + 0.2 * size), 0.01 * k, k * size * 1.55); o.keyframe_insert("scale", frame=f)
        o.scale = (0.001,) * 3
    return ob
# 3D texts anchored to the shot camera, in the world at the time of the event
num("SINKS", t_sink - 0.02, 1.2, ORANGE, 0.1, 0.7, 0.45)
num("SPREAD", t_spread - 0.02, 1.6, GOLD, 0.55, 0.62, 0.3)
num("LOCK", t_lock - 0.02, 1.1, CYAN, 0.35, 0.5, 0.55)
num("SLIDE", t_slides - 0.02, 1.2, WHITEC, 0.5, 0.6, 0.55)
num("DRAINS", t_drains - 0.02, 1.2, CYAN, 0.08, 0.7, 0.9)
num("NO WEEDS", t_weeds - 0.02, 1.4, GREENC, 0.25, 0.8, 0.6)
num("SECRET 4", t_secret - 0.05, 1.0, WHITEC, 0.35, 0.72, 0.4)
num("SECRET 5", t_next - 0.05, 1.8, GOLD, 0.55, 0.72, 0.3)
def cam_shot(name):
    fn, ln = SH[name]; a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = ln; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = 8.0 if ln <= 30 else 5.6
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        t = (f - 1) / FPS; u = ease((f - a) / max(b - a, 1)); p, ai = fn(t, u); cam.location = Vector(p); cam.keyframe_insert("location", frame=f); aim.location = Vector(ai); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
    return cam
CAMS = {n: cam_shot(n) for n in ORDER}
# question caption parented to the camera (frame 0 and the final frame); two lines
def qtext(cam, line1, line2, f0, f1):
    objs = []
    for i, txt in enumerate((line1, line2)):
        cu = bpy.data.curves.new("q", "FONT"); cu.body = txt; cu.size = 0.082 if i == 0 else 0.07; cu.extrude = 0.008; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.002
        ob = bpy.data.objects.new("q", cu); s.collection.objects.link(ob); ob.parent = cam; ob.location = (0, 0.56 - i * 0.115, -1.3); ob.rotation_euler = (0, 0, 0)
        m, _ = emat(GOLD if i == 1 else WHITEC, 1.4, "q%d" % i); cu.materials.append(m); objs.append(ob)
    pl = box((0, 0, 0), (0.9, 0.3, 0.01), PLATE_M); pl.parent = cam; pl.location = (0, 0.5, -1.31); pl.scale = (0.98, 0.28, 0.01); objs.append(pl)
    for o in objs:
        base = o.scale.copy()
        for f, k in ((1, 0.001), (max(1, f0 - 1), 0.001), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.001)): o.scale = base * k; o.keyframe_insert("scale", frame=f)
        o.scale = base
qtext(CAMS["S1"], "WHY ARE TRAIN", "TRACKS ON ROCKS?", 1, SHOT["S1b"][1])
qtext(CAMS["S7b"], "WHY ARE TRAIN", "TRACKS ON ROCKS?", SHOT["S7b"][0], N)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
