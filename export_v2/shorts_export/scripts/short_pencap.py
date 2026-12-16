"""Short (ShoeBilly slot 2, 2026-12-16): why pen caps have a tiny hole (ISO 11540 vent, 8 L/min). Procedural: cap (lathe), cut-away cap, windpipe tube, pens, air particles.
usage: short_pencap.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "pencap_vo")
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
t_tiny = W_("hook", "tiny", 1.4); t_hole0 = W_("hook", "hole", 1.9)
t_inh = W_("b1", "inhales", 1.4); t_block = W_("b1", "block", 2.7); t_wind = W_("b1", "windpipe", 3.2); t_hole = W_("b1", "hole", 4.3); t_flow = W_("b1", "flowing", 5.3)
t_eight = W_("b2", "eight", 2.0); t_liters = W_("b2", "liters", 2.5); t_min = W_("b2", "minute", 3.7)
t_kids = W_("b3", "kids", 1.0); t_fourteen = W_("b3", "fourteen", 2.0)
t_air4 = W_("b4", "air", 1.2); t_tip = W_("b4", "tip", 2.4)
t_breath = W_("end", "breath", 2.2); t_going = W_("end", "going", 2.7)
CUTS = [("S1", 0.0), ("S1b", t_tiny - 0.12), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_inh - 0.12), ("S2c", t_block - 0.12), ("S2d", t_hole - 0.12),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_eight - 0.12), ("S4", T["b3"]["start"] - 0.10), ("S4b", t_fourteen - 0.15), ("S4c", T["b4"]["start"] - 0.10), ("S4d", t_air4 - 0.12), ("S5", T["end"]["start"] - 0.10), ("S5b", t_breath - 0.12)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
T_TUBE_ON = CUT["S2"]; T_TUBE_OFF = CUT["S4"]; T_CAP_BACK = CUT["S5"]; T_CUT_SWAP = CUT["S2d"]
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_tiny, t_hole, t_air4, t_breath]; NU = [t_block, t_flow, t_eight, t_fourteen]
    ZM = [[t_block, 0.16, 1.12], [t_hole, 0.16, 1.12], [t_eight, 0.16, 1.12], [t_fourteen, 0.16, 1.12], [t_air4, 0.16, 1.12], [t_breath, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_going + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_hole - 0.3, 2.6]}, open("out/spencap_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky(z.ph_hdri("kloppenheim_06_puresky"), float(os.environ.get("SKY_K", 0.7)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.1, 0.07); CYAN = (0.15, 0.9, 1.0); WHITE = (0.93, 0.91, 0.86)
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
def box(c, sz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat); return o
def cyl(c, r, d, mat, v=48, fill="NGON"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, end_fill_type=fill); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=64, rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def torus(c, R, r, mat, maj=64, mn=12):
    bpy.ops.mesh.primitive_torus_add(location=c, major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mn); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
# ------------------------------------------------ set: warm mustard wall, concrete floor, clear sky (new look vs teal/asphalt night)
WALL, _ = pbr("wall", (0.62, 0.30, 0.04), 0.75)
g = z.ground(z.ph_tex("concrete_floor_worn_001"), size=38, tile=14)
box((0, 3.6, 4.0), (16, 0.2, 10), WALL)
light("AREA", (-3.2, -4.5, 4.2), 260, (1.0, 0.95, 0.85), 3.0, (D2R(60), 0, D2R(-28))); light("AREA", (3.6, -3.5, 2.6), 150, (0.75, 0.85, 1.0), 3.0, (D2R(72), 0, D2R(30)))
light("AREA", (0, 1.5, 6.0), 120, (0.9, 0.95, 1.0), 3.0, (0, 0, 0))
ZC = 1.6
def lathe(name, prof, mat, a0, a1, K, caps=False):
    verts, faces = [], []; n = len(prof)
    for i in range(n):
        p, q = prof[i], prof[(i + 1) % n]; base = len(verts)
        for k in range(K + 1):
            a = a0 + (a1 - a0) * k / K; ca, sa = math.cos(a), math.sin(a)
            verts.append((p[0] * ca, p[0] * sa, p[1])); verts.append((q[0] * ca, q[0] * sa, q[1]))
        for k in range(K): faces.append((base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2))
    if caps:
        for a in (a0, a1):
            base = len(verts); ca, sa = math.cos(a), math.sin(a)
            for p in prof: verts.append((p[0] * ca, p[0] * sa, p[1]))
            faces.append(tuple(range(base, base + n)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob
CAP_H = 1.25; TOP = ZC + CAP_H
PROF = [(0.50, -1.25), (0.50, 1.10), (0.47, 1.20), (0.40, 1.25), (0.09, 1.25), (0.09, 1.15), (0.37, 1.15), (0.43, 1.09), (0.43, -1.25)]
BLUE, _ = pbr("capblue", (0.04, 0.22, 0.95), 0.22, 0.0)
cap = bpy.data.objects.new("caproot", None); s.collection.objects.link(cap); cap.location = (0, 0, ZC); bpy.context.view_layer.update()
capF = lathe("capF", PROF, BLUE, 0, 2 * math.pi, 72)
capC = lathe("capC", PROF, BLUE, D2R(-30), D2R(210), 48, caps=True)
ring_m, ring_e = emat(CYAN, 2.0, "holering"); ring = torus((0, 0, TOP), 0.12, 0.022, ring_m, 48, 8)
CLIPM, _ = pbr("clip", (0.8, 0.8, 0.85), 0.25, 1.0); clip = box((0, -0.52, ZC + 0.45), (0.13, 0.03, 1.3), CLIPM)
for o in (capF, capC, ring): o.location = (0, 0, ZC) if o is not ring else (0, 0, TOP)
bpy.context.view_layer.update()
for o in (capF, capC, ring): o.parent = cap; o.matrix_parent_inverse = cap.matrix_world.inverted()
clip.parent = capF; clip.matrix_parent_inverse = capF.matrix_world.inverted()
# windpipe tube + cartilage rings
TUBE_M, _ = pbr("tube", (0.95, 0.45, 0.5), 0.3, 0.0, 0.28); CART_M, _ = pbr("cart", (0.96, 0.72, 0.72), 0.45)
tube_root = bpy.data.objects.new("tuberoot", None); s.collection.objects.link(tube_root); tube_root.location = (0, 0, ZC); bpy.context.view_layer.update()
def arc_ring(zc, R, r, a0, a1, mat, K=40, M=10):
    verts, faces = [], []
    for k in range(K + 1):
        a = a0 + (a1 - a0) * k / K
        for m in range(M):
            b = 2 * math.pi * m / M; rho = R + r * math.cos(b); verts.append((rho * math.cos(a), rho * math.sin(a), zc + r * math.sin(b)))
    for k in range(K):
        for m in range(M): faces.append((k * M + m, k * M + (m + 1) % M, (k + 1) * M + (m + 1) % M, (k + 1) * M + m))
    me = bpy.data.meshes.new("arc"); me.from_pydata(verts, [], faces); me.update(); ob = bpy.data.objects.new("arc", me); s.collection.objects.link(ob); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob
TP = [cyl((0, 0, ZC), 0.56, 3.6, TUBE_M, 64, "NOTHING")] + [arc_ring(ZC - 1.5 + 0.5 * k, 0.575, 0.04, D2R(-5), D2R(185), CART_M) for k in range(7)]
bpy.context.view_layer.update()
for o in TP: o.parent = tube_root; o.matrix_parent_inverse = tube_root.matrix_world.inverted()
# kid pens
pens_root = bpy.data.objects.new("pensroot", None); s.collection.objects.link(pens_root); pens_root.location = (0, 0, ZC); bpy.context.view_layer.update()
PEN_COLS = [(0.9, 0.12, 0.1), (0.1, 0.65, 0.2), (0.95, 0.75, 0.05)]; PP = []; hole_m, _ = emat(CYAN, 2.5, "penhole"); CAPW, _ = pbr("capw", (0.8, 0.9, 1.0), 0.15, 0.0, 0.3); TIPM, _ = pbr("tipm", (0.15, 0.15, 0.18), 0.3, 0.9)
PEN_X = (-0.78, 0.0, 0.78); PEN_Z0 = [ZC - 0.35, ZC - 0.23, ZC - 0.35]
for i, (x, col) in enumerate(zip(PEN_X, PEN_COLS)):
    zb = PEN_Z0[i]; body, _b = pbr(f"pen{i}", col, 0.3)
    PP.append(cyl((x, 0, zb), 0.16, 1.9, body, 32)); PP.append(cyl((x, 0, zb + 1.2), 0.18, 0.55, CAPW, 32)); PP.append(cyl((x, 0, zb + 1.1), 0.04, 0.32, TIPM, 16)); PP.append(sph((x, 0, zb + 1.49), 0.055, hole_m, 16, 8))
    PP.append(cyl((x, 0, zb - 0.98), 0.07, 0.12, body, 16))
bpy.context.view_layer.update()
for o in PP: o.parent = pens_root; o.matrix_parent_inverse = pens_root.matrix_world.inverted()
# air particles (world space, keyed per frame)
red_m, _ = emat(RED, 3.0, "pred"); cy_m, _ = emat(CYAN, 3.2, "pcy"); rr = random.Random(11)
def pathB(u, x0, y0):
    if u < 0.42:
        k = ease(u / 0.42); return (x0 * (1 - k), y0 * (1 - k), ZC + 2.6 - (2.6 - (CAP_H + 0.08)) * k)
    if u < 0.58:
        k = (u - 0.42) / 0.16; return (0.0, 0.0, TOP + 0.08 - 0.55 * k)
    k = (u - 0.58) / 0.42; return (x0 * 0.5 * k, y0 * 0.5 * k, TOP - 0.47 - 2.5 * k)
def pathA(u, x0, y0):
    if u < 0.5:
        k = ease(u / 0.5); return (x0, y0, ZC + 2.6 - (2.6 - (CAP_H + 0.12)) * k)
    k = (u - 0.5) / 0.5; return (x0 * (1 + 0.9 * k), y0 * (1 + 0.9 * k), TOP + 0.12 + 0.55 * math.sin(math.pi * k) * (1 - 0.3 * k))
def stream(mat, n, t0, t1, P, path, r=0.045, scl=lambda u: 1.0):
    for i in range(n):
        o = sph((0, 40, 0), r, mat, 8, 6); ang = rr.random() * 6.283; rad = 0.38 * math.sqrt(rr.random()); x0, y0 = rad * math.cos(ang), rad * math.sin(ang) - 0.0; off = rr.random() * P
        fa, fb = fr(t0), fr(t1); o.location = (0, 40, 0); o.scale = (0.001,) * 3; o.keyframe_insert("location", frame=1); o.keyframe_insert("scale", frame=1)
        for f in range(fa, fb + 1):
            t = (f - 1) / FPS; u = ((t - t0 + off) % P) / P
            o.location = pathpos = path(u, x0, y0); k = scl(u); o.scale = (k, k, k); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        o.location = (0, 40, 0); o.scale = (0.001,) * 3; o.keyframe_insert("location", frame=fb + 1); o.keyframe_insert("scale", frame=fb + 1)
def pathPen(u, x0, y0, cx, zt, ph):
    if u < 0.3:
        k = ease(u / 0.3); return (cx + x0 * 0.3 * (1 - k), y0 * 0.3 * (1 - k), zt + 0.8 - 0.78 * k)
    if u < 0.6:
        k = (u - 0.3) / 0.3; return (cx, 0.0, zt + 0.02 - 0.38 * k)
    k = (u - 0.6) / 0.4; a = 2 * math.pi * 1.3 * k + ph; r = 0.09 + 0.12 * k; return (cx + r * math.cos(a), r * math.sin(a), zt - 0.36 - 0.8 * k)
fade = lambda u: max(0.05, min(1.0, u * 8) * min(1.0, (1 - u) * 6))
stream(red_m, 22, t_block - 0.3, t_hole - 0.12, 1.0, pathA, 0.05, lambda u: max(0.05, min(1.0, u * 8) * (1.0 if u < 0.5 else (1 - (u - 0.5) * 1.6))))
stream(cy_m, 44, t_hole - 0.12, T_TUBE_OFF, 1.15, pathB, 0.045, fade)
stream(cy_m, 36, t_eight - 0.2, T["b2"]["end"] + 0.5, 0.75, pathB, 0.04, fade)
for i, cx in enumerate(PEN_X):
    zt = PEN_Z0[i] + 1.5; stream(cy_m, 18 if i == 1 else 8, T["b4"]["start"] - 0.1, T["end"]["start"] - 0.1, 1.1, (lambda u, x0, y0, cx=cx, zt=zt: pathPen(u, x0, y0, cx, zt, x0 * 20)), 0.03, fade)
# breath puff above hole (frame 0 and the end, loop)
def puff(t0, t1):
    for i in range(16):
        o = sph((0, 40, 0), 0.04, cy_m, 8, 6); ang = rr.random() * 6.283; rad = 0.1 * rr.random(); off = rr.random(); fa, fb = fr(t0), fr(t1)
        o.keyframe_insert("location", frame=max(1, fa - 1)); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=max(1, fa - 1))
        for f in range(fa, fb + 1):
            t = (f - 1) / FPS; u = ((t - t0) / 1.2 + off) % 1.0
            o.location = (0.35 + rad * math.cos(ang) + 0.15 * u, -0.25 + rad * math.sin(ang), TOP + 0.05 + 0.9 * u); k = max(0.05, math.sin(math.pi * u)); o.scale = (k, k, k)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        o.location = (0, 40, 0); o.scale = (0.001,) * 3; o.keyframe_insert("location", frame=fb + 1); o.keyframe_insert("scale", frame=fb + 1)
# ------------------------------------------------ animation of roots
def env(t): return math.sin(math.pi * min(max(t / END_T, 0.0), 1.0))
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
def key_vis(ob, vis_fn):
    for f in range(1, N + 1):
        k = 1.0 if vis_fn((f - 1) / FPS) else 0.001; ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
key_vis(tube_root, lambda t: T_TUBE_ON <= t < T_TUBE_OFF); key_vis(pens_root, lambda t: T_TUBE_OFF <= t < T_CAP_BACK)
key_vis(capF, lambda t: not (T_CUT_SWAP <= t < T_TUBE_OFF)); key_vis(capC, lambda t: T_CUT_SWAP <= t < T_TUBE_OFF)
for f in range(1, N + 1):
    t = (f - 1) / FPS; e = env(t)
    if T_TUBE_ON <= t < T_TUBE_OFF:
        fall = seg(t, t_inh - 0.15, t_block - 0.2); cap.location = (0, 0, ZC + 2.2 * (1 - fall)); cap.rotation_euler = (D2R(14 * math.sin(t * 6) * (1 - fall) * (1 if t > t_inh - 0.2 else 0)), 0, D2R(25 * (1 - fall))); k = 1.0
    elif T_TUBE_OFF <= t < T_CAP_BACK:
        cap.location = (0, 0, ZC); cap.rotation_euler = (0, 0, 0); k = 0.001
    else:
        cap.location = (0, 0, ZC); cap.rotation_euler = (D2R(26 + 5 * math.sin(t * 0.8) * e), 0, D2R(10 * math.sin(t * 0.55 + 0.6) * e)); k = 1.0
    cap.scale = (k, k, k); cap.keyframe_insert("location", frame=f); cap.keyframe_insert("rotation_euler", frame=f); cap.keyframe_insert("scale", frame=f)
    pens_root.rotation_euler = (0, 0, D2R(6 * math.sin(t * 1.3))); pens_root.keyframe_insert("rotation_euler", frame=f)
    ring_e.inputs["Strength"].default_value = 0.8 + pulse(t, [t_tiny, t_hole, t_breath], 3.0, 0.55); ring_e.inputs["Strength"].keyframe_insert("default_value", frame=f)
puff(0.0, 1.9); puff(T["end"]["end"] - 0.2, END_T - 0.05)
# ------------------------------------------------ cameras (declared first: texts are placed from the shot table)
AIM = (0, 0, ZC)
SH = {"S1": ((0.35, -3.4, ZC + 0.5), (0.2, -3.0, ZC + 0.45), (0, 0, ZC + 0.35), (0, 0, ZC + 0.4), 30),
      "S1b": ((0.25, -1.9, ZC + 1.7), (0.1, -1.6, ZC + 1.55), (0, 0, ZC + 0.9), (0, 0, ZC + 0.95), 35),
      "S2": ((0.3, -5.0, ZC + 1.6), (0.1, -4.7, ZC + 1.4), (0, 0, ZC + 1.5), (0, 0, ZC + 1.3), 26),
      "S2b": ((-0.5, -4.2, ZC + 1.4), (-0.2, -3.9, ZC + 0.6), (0, 0, ZC + 2.0), (0, 0, ZC + 0.6), 26),
      "S2c": ((0.9, -2.9, ZC + 2.7), (0.6, -2.6, ZC + 2.3), (0, 0, ZC + 1.3), (0, 0, ZC + 1.25), 30),
      "S2d": ((0.0, -3.6, ZC + 1.0), (0.0, -3.2, ZC + 0.8), (0, 0, ZC + 0.7), (0, 0, ZC + 0.4), 30),
      "S3": ((1.0, -3.6, ZC - 0.7), (0.7, -3.3, ZC - 0.5), (0, 0, ZC - 0.3), (0, 0, ZC - 0.1), 30),
      "S3b": ((-0.5, -4.2, ZC + 0.9), (-0.2, -3.8, ZC + 0.7), (0, 0, ZC + 0.4), (0, 0, ZC + 0.3), 28),
      "S4": ((0.5, -3.3, ZC + 0.2), (0.3, -3.0, ZC + 0.1), (0, 0, ZC - 0.1), (0, 0, ZC - 0.1), 28),
      "S4b": ((-0.6, -3.0, ZC + 0.5), (-0.3, -2.7, ZC + 0.4), (0, 0, ZC + 0.2), (0, 0, ZC + 0.2), 30),
      "S4c": ((0.4, -2.4, ZC + 1.6), (0.2, -2.1, ZC + 1.5), (0, 0, ZC + 1.0), (0, 0, ZC + 0.95), 32),
      "S4d": ((0.15, -1.7, ZC + 1.5), (0.05, -1.5, ZC + 1.25), (0, 0, ZC + 1.0), (0, 0, ZC + 0.85), 35),
      "S5": ((0.9, -4.2, ZC + 0.9), (0.6, -3.7, ZC + 0.6), (0, 0, ZC + 0.35), (0, 0, ZC + 0.35), 30),
      "S5b": ((0.6, -3.7, ZC + 0.6), (0.35, -3.4, ZC + 0.5), (0, 0, ZC + 0.35), (0, 0, ZC + 0.35), 30)}
SH["S5b"] = (SH["S5b"][0], SH["S1"][0], (0, 0, ZC + 0.35), SH["S1"][2], 30)
def cam_at(name, t):
    p0, p1, a0, a1, ln = SH[name]; a, b = SHOT[name]; f = t * FPS + 1; u = ease((f - a) / max(b - a, 1)); return Vector(lerp(p0, p1, u)), Vector(lerp(a0, a1, u)), ln
def shot_at(t):
    f = fr(t)
    for n in ORDER:
        if SHOT[n][0] <= f <= SHOT[n][1]: return n
    return ORDER[-1]
def num(txt, t_in, hold, color, dz=-1.0, frac=0.72, dist=0.95):
    nm = shot_at(t_in + 0.25); cp, ap, ln = cam_at(nm, t_in + 0.25); d = (cp - ap); d.z = d.z * 0.3; d.normalize(); pos = ap + d * dist + Vector((0, 0, dz))
    dd = (cp - pos).length; cov = 2 * dd * 10.125 / ln; size = frac * cov / (0.68 * len(txt))
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = pos; ob.rotation_euler = (D2R(90), 0, math.atan2(d.x, -d.y))
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
num("BLOCKED", t_block, 1.5, RED, -0.5); num("AIR FLOWS", t_flow, 1.5, CYAN, -0.75); num("8 L/MIN", t_eight, 2.0, GOLD, -0.8); num("AGE 14", t_fourteen, 1.8, GOLD, -0.8)
def cam_shot(name, p0, p1, a0, a1, lens=28, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(lerp(p0, p1, u)); cam.keyframe_insert("location", frame=f); aim.location = Vector(lerp(a0, a1, u)); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
for n in ORDER:
    p0, p1, a0, a1, ln = SH[n]; cam_shot(n, p0, p1, a0, a1, ln, 8.0 if ln == 28 else 5.5)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
