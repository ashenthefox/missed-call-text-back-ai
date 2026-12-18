"""Short (ShoeBilly slot 1, 2026-12-18): why do storm drain grates look like that? (bike-safe grates). Street Object Secrets #3.
Fully procedural: overcast wet street, bike-lane green, one bike, grates with bars along / across the road, rods, water drops, train-track tease.
Camera grammar: low side dolly, tilted overhead, macro slot cam, low tracking (no orbits, no helicopters).
usage: short_stormdrain.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "stormdrain_vo")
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
END_T = T["end"]["end"] + 1.8; N = fr(END_T)
# ---- word times
t_look = W_("hook", "like", 1.34)
t_bars = W_("b1", "bars", 0.5); t_along = W_("b1", "along", 1.0); t_trap = W_("b1", "trap", 2.0)
t_side = W_("b2", "sideways", 1.4); t_across = W_("b2", "across", 1.7)
t_rods = W_("b3", "rods", 0.6); t_gaps = W_("b3", "gaps", 1.3)
t_water = W_("b4", "water", 0.1); t_wheel = W_("b4", "wheel", 1.0)
t_secret = W_("b5", "secret", 0.1); t_next = W_("b5", "next", 1.1)
t_that = W_("end", "that", 2.0)
CUTS = [("S1", 0.0), ("S1b", t_look - 0.14),
        ("S2", T["b1"]["start"] - 0.10), ("S2b", t_trap - 0.14),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_across - 0.14),
        ("S4", T["b3"]["start"] - 0.10), ("S4b", t_gaps - 0.14),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_wheel - 0.14),
        ("S6", T["b5"]["start"] - 0.10), ("S6b", t_next - 0.14),
        ("S7", T["end"]["start"] - 0.10), ("S7b", END_T - 2.55)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_along, t_trap, t_side, t_rods, t_water, t_secret, t_next, t_that]
    NU = [t_trap, t_side, t_rods, t_water, t_secret, t_next]
    ZM = [[t_trap, 0.16, 1.12], [t_side, 0.16, 1.12], [t_rods, 0.16, 1.12], [t_water, 0.16, 1.12], [t_next, 0.16, 1.12], [t_that, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_that + 0.4,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [T["b2"]["start"], 2.2]}, open("out/sstormdrain_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky(z.ph_hdri("kloofendal_overcast_puresky"), float(os.environ.get("SKY_K", 1.15)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); CYAN = (0.15, 0.9, 1.0); WHITEC = (1, 1, 1); ORANGE = (1.0, 0.3, 0.02)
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
def torus(c, R, r, mat, rot=(0, D2R(90), 0), ms=48, mn=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=ms, minor_segments=mn, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def tube(p0, p1, r, mat, v=10):
    a = Vector(p0); b = Vector(p1); d = b - a; o = cyl(((a + b) / 2).to_tuple(), r, d.length, mat, v)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def parent_all(root, objs):
    bpy.context.view_layer.update()
    for o in objs: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
# ------------------------------------------------ world: overcast wet street, 5 sets
XA, XC, XB, XS, XT = 0.0, 40.0, 80.0, 120.0, 160.0
g = z.ground(z.ph_tex("asphalt_04"), size=600, tile=300)
gm = g.data.materials[0]; gb = gm.node_tree.nodes["Principled BSDF"]
for lk in list(gm.node_tree.links):
    if lk.to_socket == gb.inputs["Roughness"]: gm.node_tree.links.remove(lk)
gb.inputs["Roughness"].default_value = 0.22; gb.inputs["Base Color"].default_value = (0.1, 0.1, 0.11, 1)
lamp("SUN", (0, 0, 30), 1.3, (0.9, 0.93, 1.0), rot=(D2R(40), 0, D2R(-20)))
for x0 in (XA, XC, XB, XS, XT):
    lamp("AREA", (x0 + 1.6, -2.4, 2.6), 90, (1.0, 0.97, 0.92), 2.5, (D2R(48), 0, D2R(32))); lamp("AREA", (x0 - 2.0, 2.2, 2.2), 50, (0.8, 0.88, 1.0), 2.5, (D2R(-50), 0, D2R(-35)))
GREEN, _ = pbr("lane", (0.015, 0.2, 0.07), 0.6); METAL, MB = pbr("grate", (0.5, 0.52, 0.56), 0.4, 0.9)
MB.inputs["Emission Color"].default_value = (*CYAN, 1); MB.inputs["Emission Strength"].default_value = 0.0
DARK, _ = pbr("pit", (0.004, 0.004, 0.006), 0.9); WHITE_LINE, _ = pbr("paint", (0.85, 0.85, 0.8), 0.4)
G = 0.9; PITCH = 0.1; BARW = 0.03; BARH = 0.05
def make_grate(x0, kind="along", rods=False):
    """root empty at (x0,0,0); bars along +y (kind along) in slots 0.07 wide; returns root and rod objects."""
    root = bpy.data.objects.new("grate", None); s.collection.objects.link(root); root.location = (x0, 0, 0); parts = []
    parts.append(box((x0, 0, 0.003), (G + 0.12, G + 0.12, 0.004), DARK))
    for i in range(9): parts.append(box((x0 - 0.4 + i * PITCH, 0, BARH / 2), (BARW, G, BARH), METAL))
    for sx in (-1, 1): parts.append(box((x0 + sx * (G / 2 + 0.03), 0, 0.0275), (0.06, G + 0.12, 0.055), METAL)); parts.append(box((x0, sx * (G / 2 + 0.03), 0.0275), (G, 0.06, 0.055), METAL))
    rod_objs = []
    if rods:
        for j in range(7): rod_objs.append(cyl((x0, -0.42 + j * 0.14, 0.04), 0.012, G - 0.02, METAL, 12, (0, D2R(90), 0)))
    parent_all(root, parts); return root, rod_objs
def lane(x0, y0=0.0, ln=14.0): box((x0, y0, 0.006), (2.0, ln, 0.004), GREEN)
for x0 in (XA, XC, XB, XS): lane(x0)
gA, _ = make_grate(XA); gC, rodsC = make_grate(XC, rods=True); gB, _ = make_grate(XB); gB.rotation_euler = (0, 0, D2R(90)); gS, _ = make_grate(XS); gS.rotation_euler = (0, 0, D2R(90))
# ---------- bike (front axle at the root origin, heading +y, wheels radius 0.34)
R_W = 0.34
def make_bike(name):
    root = bpy.data.objects.new(name, None); s.collection.objects.link(root)
    FRAME, _ = pbr(name + "frame", (0.9, 0.1, 0.04), 0.25, 0.2); TIRE, _ = pbr(name + "tire", (0.015, 0.015, 0.018), 0.7); RIM, _ = pbr(name + "rim", (0.8, 0.8, 0.82), 0.25, 1.0)
    SADDLE, _ = pbr(name + "saddle", (0.03, 0.03, 0.035), 0.6); STRIPE, _ = pbr(name + "stripe", (0.9, 0.9, 0.9), 0.5)
    wheels = []
    for wy in (0.0, -1.0):
        wr = bpy.data.objects.new(f"{name}w{wy}", None); s.collection.objects.link(wr); wr.location = (0, wy, 0); wr.parent = root; wheels.append(wr)
        parts = [torus((0, wy, 0), 0.31, 0.032, TIRE), torus((0, wy, 0), 0.275, 0.012, RIM), cyl((0, wy, 0), 0.025, 0.1, RIM, 12, (0, D2R(90), 0)), box((0, wy, 0.337), (0.075, 0.07, 0.01), STRIPE)]
        for k in range(16):
            a = k * math.pi / 8; parts.append(tube((0, wy, 0), (0, wy + 0.28 * math.sin(a), 0.28 * math.cos(a)), 0.0035, RIM, 6))
        bpy.context.view_layer.update()
        for o in parts: o.parent = wr; o.matrix_parent_inverse = wr.matrix_world.inverted()
    HTb = (0, -0.10, 0.30); HTt = (0, -0.16, 0.47); BB = (0, -0.50, -0.07); STt = (0, -0.74, 0.46); RA = (0, -1.0, 0.0)
    fr_parts = [tube((0, 0, 0), HTb, 0.014, FRAME), tube(HTb, HTt, 0.02, FRAME), tube(HTt, STt, 0.018, FRAME), tube(HTb, BB, 0.022, FRAME), tube(BB, STt, 0.018, FRAME),
                tube(STt, (0.04, -1.0, 0.0), 0.01, FRAME, 8), tube(STt, (-0.04, -1.0, 0.0), 0.01, FRAME, 8), tube(BB, (0.04, -1.0, 0.0), 0.01, FRAME, 8), tube(BB, (-0.04, -1.0, 0.0), 0.01, FRAME, 8),
                tube(STt, (0, -0.76, 0.58), 0.012, FRAME), box((0, -0.74, 0.595), (0.085, 0.2, 0.03), SADDLE), tube(HTt, (0, -0.17, 0.56), 0.012, FRAME), tube((-0.21, -0.17, 0.56), (0.21, -0.17, 0.56), 0.011, SADDLE),
                tube((0, 0, 0), (0.0, -0.04, 0.02), 0.01, FRAME)]
    parent_all(root, fr_parts); return root, wheels
bike, bwheels = make_bike("bike")
# ---------- bike state over time
T_S2 = T["b1"]["start"] - 0.10; T_S3 = T["b2"]["start"] - 0.10; T_S3b = t_across - 0.14; T_S4 = T["b3"]["start"] - 0.10; T_S4b = t_gaps - 0.14
T_S5 = T["b4"]["start"] - 0.10; T_S5b = t_wheel - 0.14; T_S6 = T["b5"]["start"] - 0.10; T_S7 = T["end"]["start"] - 0.10; T_S7b = END_T - 2.55
def bike_state(t):
    """returns (vis, x, y, z, pitch, roll, spinF, spinR)"""
    if t < T_S2:                                    # stuck wheel, tipping forward (frame 0 already mid-crash)
        u = t / T_S2; sink = 0.06 + 0.08 * ease(u); pitch = -12 - 26 * ease(u)
        return (1, XA + 0.05, 0.15, R_W - sink, D2R(pitch), D2R(3 + 5 * u), 0.0, -t * 2.0)
    if t < T_S3:                                    # rolls straight into a slot and stops
        y = -1.7 + 1.7 * seg(t, T_S2, t_trap + 0.35); sink = 0.14 * seg(y, -0.40, -0.02); pitch = -36 * seg(y, -0.30, -0.02)
        return (1, XA + 0.05, y, R_W - sink, D2R(pitch), D2R(6 * seg(y, -0.2, 0.0)), -y / R_W, -y / R_W)
    if T_S3b <= t < T_S4:                           # rolls across the bars-across grate
        y = -1.9 + 3.6 * ((t - T_S3b) / max(T_S4 - T_S3b, 1e-6)); return (1, XA + 0.05, y, R_W, 0, 0, -y / R_W, -y / R_W)
    if T_S4b <= t < T_S5:
        u = (t - T_S4b) / max(T_S5 - T_S4b, 1e-6); y = -1.7 + 3.2 * u; return (1, XC + 0.05, y, R_W, 0, 0, -y / R_W, -y / R_W)
    if T_S5b <= t < T_S6:
        u = (t - T_S5b) / max(T_S6 - T_S5b, 1e-6); y = -1.9 + 3.6 * u; return (1, XB + 0.05, y, R_W, 0, 0, -y / R_W, -y / R_W)
    if t >= T_S7b:                                  # loop: same camera as frame 0, bike now rolling safely over the sideways bars
        u = (t - T_S7b) / max(END_T - T_S7b, 1e-6); y = 0.15 - 0.12 * (1 - u) * 0.0 + 0.05 * u
        return (1, XA + 0.05, 0.15 + 0.0 * u, R_W, D2R(-1.5), 0, -(t) * 1.2, -(t) * 1.2)
    return (0, XA, -30, R_W, 0, 0, 0, 0)
for f in range(1, N + 1):
    t = (f - 1) / FPS; vis, x, y, zz, pt, rl, sf, sr = bike_state(t)
    k = 1.0 if vis else 0.001; bike.scale = (k, k, k); bike.location = (x, y, zz); bike.rotation_euler = (pt, 0, rl)
    for ob in (bike,): ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f); ob.keyframe_insert("scale", frame=f)
    bwheels[0].rotation_euler = (sf, 0, 0); bwheels[1].rotation_euler = (sr, 0, 0); bwheels[0].keyframe_insert("rotation_euler", frame=f); bwheels[1].keyframe_insert("rotation_euler", frame=f)
# ---------- grate A: bars turn to run across the road at "sideways"; cyan glow pulses
for f in range(1, N + 1):
    t = (f - 1) / FPS
    gA.rotation_euler = (0, 0, D2R(90) * seg(t, t_side - 0.05, t_side + 0.45)); gA.keyframe_insert("rotation_euler", frame=f)
    MB.inputs["Emission Strength"].default_value = pulse(t, [t_along, t_bars + 0.1], 1.3, 0.35) + pulse(t, [t_side + 0.2], 1.0, 0.3); MB.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# ---------- set C: rods pop onto the parallel bars
for j, ro in enumerate(rodsC):
    tp = t_rods + j * 0.055
    for f in range(1, N + 1):
        t = (f - 1) / FPS; k = 0.001 if t < tp else (1.0 + (0.5 * math.sin(math.pi * (t - tp) / 0.2) if t < tp + 0.2 else 0.0)); ro.scale = (k, 1.0 if k > 0.01 else 0.001, k) if False else (k, k, k)
        ro.keyframe_insert("scale", frame=f)
# ---------- set B: water drops disappear through the slots
WD_M, wdb = pbr("water", (0.25, 0.6, 0.95), 0.05, 0.0, 0.8); wdb.inputs["Emission Color"].default_value = (0.3, 0.7, 1.0, 1); wdb.inputs["Emission Strength"].default_value = 0.5
import random; random.seed(11); DROPS = []
for i in range(36): DROPS.append((sph((XB, 0, 1), 0.02, WD_M, 12, 8), -0.4 + 0.1 * random.randint(0, 8) + 0.05, random.uniform(-0.38, 0.38), random.uniform(0, 0.7)))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for (o, dx, dy, ph) in DROPS:
        on = t >= t_water - 0.05 and t < T_S6
        cyc = ((t - t_water + ph) % 0.7) / 0.7; zz = 0.55 * (1 - cyc ** 1.6)
        k = 1.0 if (on and zz > 0.03) else 0.001
        o.location = (XB + dx, dy, zz); o.scale = (k, k, k * 1.6); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
# ---------- set T: train track tease
STEEL, _ = pbr("rail", (0.35, 0.36, 0.4), 0.35, 1.0); WOOD, _ = pbr("sleeper", (0.22, 0.14, 0.09), 0.7)
BALLAST = texmat("ballast", z.ph_tex("gray_rocks"), 0.5, 0.9)
box((XT, 0, -0.1), (3.6, 80, 0.4), BALLAST, bake=True)
for sx in (-1, 1): box((XT + sx * 0.72, 0, 0.14), (0.07, 80, 0.16), STEEL)
for i in range(60): box((XT, -20 + i * 0.6, 0.06), (2.3, 0.22, 0.1), WOOD)
# ------------------------------------------------ cameras
def lin(p0, p1, a0, a1):
    def fn(u): return tuple(lerp(p0, p1, u)), tuple(lerp(a0, a1, u))
    return fn
def X(x0, p): return (x0 + p[0], p[1], p[2])
CAM0 = ((XA + 0.85, 0.95, 0.30), (XA + 0.05, 0.02, 0.20))
SH = {"S1": (lin(CAM0[0], (XA + 0.78, 0.90, 0.31), CAM0[1], (XA + 0.05, 0.05, 0.22)), 30),
      "S1b": (lin((XA + 0.7, 0.9, 0.14), (XA + 0.55, 0.72, 0.12), (XA + 0.05, 0.15, 0.07), (XA + 0.05, 0.15, 0.05)), 35),
      "S2": (lin((XA + 1.4, -1.9, 1.3), (XA + 1.2, -1.4, 1.1), (XA + 0.0, -0.95, 0.1), (XA + 0.05, -0.25, 0.05)), 28),
      "S2b": (lin((XA + 0.6, -0.95, 0.14), (XA + 0.5, -0.78, 0.12), (XA + 0.05, -0.12, 0.08), (XA + 0.05, -0.05, 0.06)), 32),
      "S3": (lin((XA + 0.3, -1.35, 1.15), (XA + 0.2, -1.05, 0.95), (XA, 0.0, 0.0), (XA, 0.0, 0.0)), 28),
      "S3b": (lin((XA + 1.2, -2.3, 0.35), (XA + 1.2, 0.2, 0.35), (XA + 0.05, -1.4, 0.2), (XA + 0.05, 1.2, 0.2)), 30),
      "S4": (lin((XC + 0.7, -0.85, 0.75), (XC + 0.5, -0.62, 0.55), (XC, 0.0, 0.03), (XC, 0.0, 0.03)), 35),
      "S4b": (lin((XC + 1.2, -2.2, 0.38), (XC + 1.2, 0.6, 0.38), (XC + 0.05, -1.4, 0.2), (XC + 0.05, 1.1, 0.2)), 30),
      "S5": (lin((XB + 0.55, -0.75, 0.2), (XB + 0.42, -0.58, 0.22), (XB, 0.0, 0.1), (XB, 0.0, 0.14)), 30),
      "S5b": (lin((XB + 1.2, -2.3, 0.35), (XB + 1.2, 0.2, 0.35), (XB + 0.05, -1.4, 0.2), (XB + 0.05, 1.2, 0.2)), 30),
      "S6": (lin((XS + 0.6, -1.0, 0.45), (XS + 1.4, -3.0, 1.2), (XS, 0.0, 0.05), (XS, 0.0, 0.25)), 28),
      "S6b": (lin((XT, -3.2, 0.6), (XT, -1.4, 0.5), (XT, 4.0, 0.12), (XT, 4.0, 0.12)), 28),
      "S7": (lin((XA + 0.75, -1.45, 0.65), (XA + 0.55, -1.1, 0.45), (XA, 0.0, 0.05), (XA, 0.0, 0.05)), 30)}
SH["S7b"] = (lin((XA + 0.98, 1.08, 0.34), CAM0[0], (XA + 0.05, 0.08, 0.22), CAM0[1]), 30)
def cam_at(name, t):
    fn, ln = SH[name]; a, b = SHOT[name]; f = t * FPS + 1; u = ease((f - a) / max(b - a, 1)); p, aim = fn(u); return Vector(p), Vector(aim), ln
def shot_at(t):
    f = fr(t)
    for n in ORDER:
        if SHOT[n][0] <= f <= SHOT[n][1]: return n
    return ORDER[-1]
PLATE_M, _pb = pbr("plate", (0.015, 0.02, 0.035), 0.6, 0.0, 0.62)
def num(txt, t_in, hold, color, dz=0.0, frac=0.72, dist=0.95, dx=0.0, plate=True, tref=None):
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
num("TRAPPED", t_trap - 0.02, 1.0, GOLD, 0.17, 0.8, 0.45)
num("ACROSS", t_side - 0.05, 1.0, CYAN, 0.55, 0.75, 0.5)
num("RODS", t_rods - 0.05, 0.95, GOLD, 0.3, 0.6, 0.5)
num("WATER", t_water - 0.02, 0.9, CYAN, 0.12, 0.62, 0.5)
num("SECRET 3", t_secret - 0.05, 1.0, WHITEC, 0.3, 0.8, 0.6)
num("SECRET 4", t_next - 0.05, 1.5, GOLD, 0.0, 0.62, 3.0)
def cam_shot(name):
    fn, ln = SH[name]; a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = ln; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = 8.0 if ln <= 30 else 5.6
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
