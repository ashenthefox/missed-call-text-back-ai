"""Short (ShoeBilly slot 2, 2026-12-17): why do power lines have balls on them (aviation marker balls). Street Object Secrets #2.
Fully procedural: canyon with river, pylons, power line, marker balls, helicopters, storm-drain tease. Bright daytime canyon (new vs night/dusk/mustard looks);
camera grammar = lateral dolly, pilot-POV flight, chase cam, aerial, hover (no orbits).
usage: short_powerline.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "powerline_vo")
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
# ---- word times
t_balls_h = W_("hook", "balls", 1.2)
t_thin = W_("b1", "thin", 1.8); t_wire = W_("b1", "wire", 2.1); t_invis = W_("b1", "invisible", 2.6)
t_hang = W_("b2", "hang", 0.7); t_three = W_("b2", "three", 1.8); t_canyons = W_("b2", "canyons", 3.0); t_rivers = W_("b2", "rivers", 3.5); t_lakes = W_("b2", "lakes", 4.1)
t_orange = W_("b3", "orange", 1.3); t_white = W_("b3", "white", 1.8); t_yellow = W_("b3", "yellow", 2.3)
t_fit = W_("b4", "fit", 0.9); t_them = W_("b4", "them", 1.3); t_heli = W_("b4", "helicopters", 1.5)
t_two = W_("b5", "two", 0.6); t_next = W_("b5", "next", 1.3); t_storm = W_("b5", "storm", 1.7)
t_safe = W_("end", "safe", 1.4); t_those = W_("end", "those", 3.2); t_there = W_("end", "there", 4.0)
CUTS = [("S1", 0.0), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_thin - 0.14),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_canyons - 0.14), ("S3c", t_lakes - 0.14),
        ("S4", T["b3"]["start"] - 0.10), ("S4b", t_white - 0.14),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_them - 0.14),
        ("S6", T["b5"]["start"] - 0.10), ("S6b", t_next - 0.14),
        ("S7", T["end"]["start"] - 0.10), ("S7b", END_T - 2.55)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_balls_h, t_thin, t_three, t_canyons, t_orange, t_fit, t_next, t_there]
    NU = [t_thin, t_three, t_canyons, t_orange, t_white, t_yellow, t_two, t_storm]
    ZM = [[t_thin, 0.16, 1.12], [t_three, 0.16, 1.12], [t_canyons, 0.16, 1.12], [t_orange, 0.16, 1.12], [t_fit, 0.16, 1.12], [t_next, 0.16, 1.12], [t_there, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_there + 0.4,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [T["b2"]["start"], 2.6]}, open("out/spowerline_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky(z.ph_hdri("kloofendal_48d_partly_cloudy_puresky"), float(os.environ.get("SKY_K", 1.0)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.1, 0.07); CYAN = (0.15, 0.9, 1.0); ORANGE = (1.0, 0.3, 0.02); WHITEC = (1, 1, 1); YELC = (1.0, 0.85, 0.0)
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
def rockmat(name, tex, scale=0.22, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n, l = nt.nodes, nt.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; l.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex["diff"]); t.projection = "BOX"; t.projection_blend = 0.25; l.new(mp.outputs["Vector"], t.inputs["Vector"])
    if tint:
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1); l.new(t.outputs["Color"], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"])
    else: l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85; return m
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
def sph(c, r, mat, seg_=32, rings=16, scl=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.scale = scl; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def half_sphere(r, mat, sign, name="half"):
    """hemisphere of a UV sphere (y>0 for sign>0, y<0 for sign<0), flat cap on the y=0 plane, centred on origin."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=r)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=0.0001, plane_co=(0, 0, 0), plane_no=(0, sign, 0), clear_inner=True, clear_outer=False)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.edgeloop_fill(bm, edges=edges) if edges else None
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob
def text3d(txt, size, mat, loc, ext=0.05, rot=(D2R(90), 0, 0)):
    cu = bpy.data.curves.new("tx_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = ext * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("tx_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; cu.materials.append(mat); return ob
def parent_all(root, objs):
    bpy.context.view_layer.update()
    for o in objs: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
def key_scale(ob, pairs):
    for f, k in pairs: ob.scale = (k, k, k) if not isinstance(k, tuple) else k; ob.keyframe_insert("scale", frame=f)
def key_vis(ob, fn, base=1.0):
    for f in range(1, N + 1):
        k = base if fn((f - 1) / FPS) else 0.001; ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
def key_pop(ob, t0, pop=0.3, over=1.18, base=1.0):
    f0 = fr(t0); ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=1)
    for f, k in ((f0 - 1, 0.001), (f0 + 3, over * base), (f0 + int(pop * FPS) + 3, base)): ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
# ------------------------------------------------ the world: canyon (x walls, river along y), wire along x at y=0
RIVER_W = 9.0; WALL_X = 12.0; RIM_Z = 7.2; WIRE_ZT = 10.6; SAG = 1.5; POLE_X = 12.4
def wire_z(x): return WIRE_ZT - SAG * (1 - (x / POLE_X) ** 2)
BALL_R = 0.8; BALL_Z = wire_z(0.0)
g = z.ground(z.ph_tex("dry_ground_rocks"), size=400, tile=70)
sun = lamp("SUN", (0, 0, 30), 3.6, (1.0, 0.95, 0.85), rot=(D2R(52), 0, D2R(-32)))
for x0 in (0, 60, 80, 120):
    lamp("AREA", (x0 - 3.2, -4.8, 4.6), 200, (1.0, 0.95, 0.9), 3.0, (D2R(60), 0, D2R(-28))); lamp("AREA", (x0 + 3.6, -3.8, 2.8), 120, (0.75, 0.85, 1.0), 3.0, (D2R(72), 0, D2R(30)))
ROCK = rockmat("rock", z.ph_tex("gray_rocks"), 0.3, (1.05, 1.0, 0.95)); STEEL, _ = pbr("steel", (0.5, 0.52, 0.56), 0.35, 1.0); WIRE_M, _ = pbr("wire", (0.03, 0.03, 0.035), 0.5)
RIVER_M, _ = pbr("river", (0.01, 0.16, 0.25), 0.28); RIVER_M.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
for sx in (-1, 1):
    wall = box((sx * (WALL_X + 9), -12, RIM_Z / 2), (18, 60, RIM_Z), ROCK)
box((0, 17, 9), (110, 2, 18), ROCK)
riv = box((0, -10, 0.05), (RIVER_W, 100, 0.06), RIVER_M)
for sx in (-1, 1):
    cyl((sx * POLE_X, 0, RIM_Z + 2.2), 0.3, 4.4, STEEL, 12); box((sx * POLE_X, 0, WIRE_ZT - 0.2), (0.3, 2.6, 0.18), STEEL); box((sx * POLE_X, 0, WIRE_ZT + 0.6), (0.2, 0.2, 1.5), STEEL)
def wire_curve(x0, x1, zfn, y=0.0, bevel=0.03, name="wire"):
    pts = [(x0 + (x1 - x0) * i / 60, y, zfn(x0 + (x1 - x0) * i / 60)) for i in range(61)]
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = bevel; cu.bevel_resolution = 2; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new(name, cu); s.collection.objects.link(ob); cu.materials.append(WIRE_M); return ob
wire_curve(-POLE_X, POLE_X, wire_z, 0.0, 0.032)
BM_O, BM_ob = pbr("ball_o", (0.9, 0.2, 0.01), 0.3); BM_O.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.3, 0.02, 1); BM_O.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
BALL_X = [-6.0, -3.0, 0.0, 3.0, 6.0]
# ---------------- balls on the main wire (centre ball is the hero)
MAIN_BALLS = []
for i, bx in enumerate(BALL_X):
    mm, _bb = pbr(f"ballm{i}", (0.9, 0.2, 0.01), 0.3); mm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.3, 0.02, 1); mm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    b = sph((bx, 0, wire_z(bx)), BALL_R, mm, 40, 20); MAIN_BALLS.append(b)
HERO = MAIN_BALLS[2]
# ---------------- helicopter builder
def make_heli(name, scl=0.55):
    root = bpy.data.objects.new(name, None); s.collection.objects.link(root); parts = []
    body_m, _ = pbr(name + "body", (0.85, 0.08, 0.06), 0.25, 0.1); white_m, _ = pbr(name + "white", (0.92, 0.92, 0.92), 0.35); glass_m, _ = pbr(name + "glass", (0.08, 0.2, 0.32), 0.05, 0.0)
    dark_m, _ = pbr(name + "dark", (0.05, 0.05, 0.06), 0.5)
    parts += [sph((0, 0, 0), 1.0, body_m, 24, 12, (1.15, 0.62, 0.68)), sph((0.78, 0, 0.1), 0.55, glass_m, 20, 10, (0.8, 0.8, 0.7))]
    parts += [cyl((-2.0, 0, 0.12), 0.1, 2.4, white_m, 12, (0, D2R(90), 0)), box((-3.15, 0, 0.5), (0.05, 0.1, 0.7), white_m), cyl((-3.2, 0.1, 0.45), 0.28, 0.04, dark_m, 16, (D2R(90), 0, 0))]
    for sy in (-0.5, 0.5):
        parts += [cyl((0, sy, -0.95), 0.05, 2.4, dark_m, 10, (0, D2R(90), 0)), box((0.55, sy, -0.7), (0.05, 0.05, 0.5), dark_m), box((-0.55, sy, -0.7), (0.05, 0.05, 0.5), dark_m)]
    parts.append(cyl((0, 0, 0.82), 0.07, 0.3, dark_m, 10))
    parent_all(root, parts)
    rot = bpy.data.objects.new(name + "rotor", None); s.collection.objects.link(rot); rot.parent = root; rot.location = (0, 0, 0.97)
    blades = [box((0, 0, 0), (3.6, 0.14, 0.03), dark_m), box((0, 0, 0), (0.14, 3.6, 0.03), dark_m)]
    for b in blades: b.parent = rot
    disc_m, _ = pbr(name + "disc", (0.6, 0.65, 0.7), 0.5, 0.0, 0.12); disc = cyl((0, 0, 0), 1.85, 0.01, disc_m, 40); disc.parent = rot
    root.scale = (scl,) * 3; return root, rot
heliA, rotA = make_heli("heliA", 0.55)
heliC, rotC = make_heli("heliC", 0.75)
# ---------------- set B (x=40): colour balls on a short wire against the sky
B_X = 60.0; B_Z = 3.0
wire_curve(B_X - 5.0, B_X + 5.0, lambda x: B_Z - 0.25 * (1 - ((x - B_X) / 5.0) ** 2), 0.0, 0.03, "wireB")
B_COLS = []; B_BALLS = []; GRAY = (0.45, 0.46, 0.5)
for i, dx in enumerate((-1.9, 0.0, 1.9)):
    mm, bb = pbr(f"ballB{i}", GRAY, 0.3); B_COLS.append(bb); B_BALLS.append(sph((B_X + dx, 0, B_Z - 0.25 * (1 - (dx / 5.0) ** 2)), BALL_R, mm, 40, 20))
# ---------------- set C (x=80): helicopter hover + two halves clamp
C_X = 80.0; C_Z = 3.0
wire_curve(C_X - 5.0, C_X + 5.0, lambda x: C_Z, 0.0, 0.03, "wireC")
HALF_M, hb = pbr("half", (0.9, 0.2, 0.01), 0.3); hb.inputs["Emission Color"].default_value = (1.0, 0.3, 0.02, 1); hb.inputs["Emission Strength"].default_value = 0.35
halfF = half_sphere(BALL_R, HALF_M, -1, "halfF"); halfB = half_sphere(BALL_R, HALF_M, 1, "halfB")
ROPE_M, _ = pbr("rope", (0.8, 0.75, 0.2), 0.6); rope = box((C_X, 0, 4.5), (0.03, 0.03, 1.0), ROPE_M)
# ---------------- set D (x=120): storm drain
D_X = 120.0; ASPH, _ = pbr("road", (0.06, 0.06, 0.07), 0.8); CURB, _ = pbr("curb", (0.62, 0.62, 0.6), 0.7); GRATE_M, _ = pbr("grate", (0.28, 0.3, 0.33), 0.35, 1.0); HOLE, _ = pbr("hole", (0.005, 0.005, 0.008), 0.9)
box((D_X, 0, 0.01), (14, 14, 0.02), ASPH); box((D_X, 3.2, 0.1), (14, 0.5, 0.2), CURB); box((D_X, 0.0, 0.025), (3.2, 1.6, 0.03), HOLE)
box((D_X, 0.0, 0.05), (3.4, 0.14, 0.05), GRATE_M); box((D_X, 0.0, 0.05), (0.14, 1.8, 0.05), GRATE_M); box((D_X, 0.82, 0.05), (3.4, 0.14, 0.05), GRATE_M); box((D_X, -0.82, 0.05), (3.4, 0.14, 0.05), GRATE_M)
for i in range(9): box((D_X - 1.4 + i * 0.35, 0, 0.055), (0.07, 1.65, 0.06), GRATE_M)
# ---------------- animation
LOOP_K = 22.0 / END_T   # integer number of sway cycles over the whole short => frame 0 == last frame
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for i, b in enumerate(MAIN_BALLS):
        ph = 0.0 if i == 2 else i * 1.3
        b.rotation_euler = (D2R(6) * math.sin(2 * math.pi * LOOP_K * t + ph), D2R(4) * math.sin(2 * math.pi * LOOP_K * t * 2 + ph), 0); b.keyframe_insert("rotation_euler", frame=f)
        b.location = (BALL_X[i], 0, wire_z(BALL_X[i]) + 0.04 * math.sin(2 * math.pi * LOOP_K * t + ph)); b.keyframe_insert("location", frame=f)
    rotA.rotation_euler = (0, 0, t * 38.0); rotA.keyframe_insert("rotation_euler", frame=f)
    rotC.rotation_euler = (0, 0, t * 38.0); rotC.keyframe_insert("rotation_euler", frame=f)
# hero + other balls: hidden while the wire must look "invisible", pop at "hang"
T_HIDE0 = T["b1"]["start"] - 0.12; T_SHOW = T["b2"]["start"] + 0.05
def ball_vis(b, i):
    tp = T_SHOW + abs(i - 2) * 0.17 + (0.0 if i == 2 else 0.08)
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        if i == 2:
            k = 1.0 if (t < T_HIDE0 or t >= tp) else 0.001
            if tp <= t < tp + 0.25: k = 1.0 + 0.3 * math.sin(math.pi * (t - tp) / 0.25)
        else:
            k = 0.001 if t < tp else (1.0 + (0.3 * math.sin(math.pi * (t - tp) / 0.25) if t < tp + 0.25 else 0.0))
        b.scale = (k, k, k); b.keyframe_insert("scale", frame=f)
for i, b in enumerate(MAIN_BALLS): ball_vis(b, i)
# helicopter A: flies behind the hero ball at frame 0 (leaving), chase-cam approach at "thin", re-enters in the last second so the end frame == frame 0
HA_Y0 = 9.0; HA_Z0 = BALL_Z + 4.0; HA_X0 = 4.5; HA_SPD = 3.0; T_CHASE0 = t_thin - 0.2; T_CHASE1 = T["b2"]["start"] - 0.05; T_RE = END_T - 1.5
for f in range(1, N + 1):
    t = (f - 1) / FPS
    if t < T["b1"]["start"] - 0.1:
        heliA.location = (HA_X0 - HA_SPD * t, HA_Y0, HA_Z0); heliA.rotation_euler = (0, D2R(6), D2R(180)); k = 1.0
    elif T_CHASE0 <= t < T_CHASE1:
        u = (t - T_CHASE0) / (T_CHASE1 - T_CHASE0); heliA.location = (0.0, -15.0 + 12.4 * u, BALL_Z - 0.2 + 0.1 * math.sin(t * 5)); heliA.rotation_euler = (0, D2R(5), D2R(90)); k = 1.0
    elif t >= T_RE:
        heliA.location = (HA_X0 + HA_SPD * (END_T - t), HA_Y0, HA_Z0); heliA.rotation_euler = (0, D2R(6), D2R(180)); k = 1.0
    else:
        heliA.location = (0, -40, 0); heliA.rotation_euler = (0, 0, 0); k = 0.001
    heliA.scale = (0.55 * k,) * 3 if k > 0.5 else (0.001,) * 3; heliA.keyframe_insert("location", frame=f); heliA.keyframe_insert("rotation_euler", frame=f); heliA.keyframe_insert("scale", frame=f)
# set B ball colours
def set_col(bb, col, f): bb.inputs["Base Color"].default_value = (*col, 1); bb.keyframe_insert("default_value", frame=f) if False else None
for i, (bb, tc, col) in enumerate(zip(B_COLS, (t_orange, t_white, t_yellow), ((0.9, 0.2, 0.01), (0.95, 0.95, 0.95), (1.0, 0.78, 0.0)))):
    for f in range(1, N + 1):
        t = (f - 1) / FPS; u = seg(t, tc - 0.05, tc + 0.12); c = lerp(GRAY, col, u)
        bb.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1); bb.inputs["Base Color"].keyframe_insert("default_value", frame=f)
key_vis(B_BALLS[0], lambda t: True)
# set C: halves hang under heli C, lower, then clamp round the wire
HC_X = C_X; HC_Y = 0.0; HC_Z = 6.4; T_LOW0 = T["b4"]["start"] - 0.1; T_LOW1 = t_fit - 0.12; T_CLAMP = t_them - 0.1
for f in range(1, N + 1):
    t = (f - 1) / FPS
    hz = 4.5 - 1.5 * seg(t, T_LOW0, T_LOW1)
    gap = 0.85 * (1 - seg(t, T_CLAMP, T_CLAMP + 0.4))
    heliC.location = (HC_X, HC_Y, HC_Z + 0.08 * math.sin(t * 4)); heliC.rotation_euler = (0, 0, D2R(-90) + D2R(-8) * 0); heliC.scale = (0.75,) * 3
    for ob in (heliC,): ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
    halfF.location = (C_X, -gap, hz); halfB.location = (C_X, gap, hz)
    halfF.keyframe_insert("location", frame=f); halfB.keyframe_insert("location", frame=f)
    top = hz + BALL_R + 0.1; hookz = HC_Z - 0.7; ln = max(hookz - top, 0.05); rope.location = (C_X, 0, (hookz + top) / 2); rope.scale = (0.03, 0.03, ln)
    rope.keyframe_insert("location", frame=f); rope.keyframe_insert("scale", frame=f)
    hb.inputs["Emission Strength"].default_value = 0.35 + pulse(t, [T_CLAMP + 0.42], 1.4, 0.22); hb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# ------------------------------------------------ cameras
def lin(p0, p1, a0, a1):
    def fn(u): return tuple(lerp(p0, p1, u)), tuple(lerp(a0, a1, u))
    return fn
P0 = (-0.8, -2.85, BALL_Z + 0.15); A0 = (0.0, 0.0, BALL_Z + 0.02); DP = (1.4, 0.0, 0.08); DA = (0.28, 0.0, 0.05)
def add3(a, b, k=1.0): return tuple(a[i] + k * b[i] for i in range(3))
SH = {"S1": (lin(P0, add3(P0, DP), A0, add3(A0, DA)), 32),
      "S2": (lin((0.0, -26.0, 9.5), (0.0, -9.0, 9.6), (0.0, 0.0, 9.3), (0.0, 0.0, 9.3)), 24),
      "S2b": (lin((0.0, -21.0, BALL_Z + 1.9), (0.0, -9.5, BALL_Z + 1.5), (0.0, -8.0, BALL_Z - 0.2), (0.0, -1.0, BALL_Z - 0.1)), 26),
      "S3": (lin((-3.0, -8.2, 8.3), (3.0, -7.8, 8.9), (-1.2, 0, 9.0), (1.8, 0, 9.2)), 26),
      "S3b": (lin((0.0, -24.0, 1.6), (0.0, -14.0, 3.4), (0.0, 8.0, 7.0), (0.0, 6.0, 8.0)), 20),
      "S3c": (lin((7.0, -15.0, 18.0), (3.0, -10.0, 15.0), (0.0, 2.0, 6.0), (0.0, 2.0, 7.0)), 24),
      "S4": (lin((B_X - 1.8, -7.2, 1.3), (B_X - 0.4, -6.8, 1.6), (B_X - 0.6, 0, 3.0), (B_X - 0.1, 0, 3.0)), 28),
      "S4b": (lin((B_X + 2.4, -6.0, 1.2), (B_X + 0.6, -5.6, 1.4), (B_X + 0.9, 0, 3.1), (B_X + 0.4, 0, 3.1)), 28),
      "S5": (lin((C_X - 1.5, -9.0, 4.4), (C_X + 0.8, -8.2, 4.8), (C_X, 0, 4.8), (C_X, 0, 4.4)), 28),
      "S5b": (lin((C_X + 2.5, -3.9, 3.7), (C_X + 1.3, -3.2, 3.4), (C_X, 0, 3.0), (C_X, 0, 3.0)), 32),
      "S6": (lin((-2.0, -28.0, 14.0), (0.0, -20.0, 20.0), (0.0, 0, 8.0), (0.0, 0, 7.0)), 24),
      "S6b": (lin((D_X - 3.0, -4.2, 1.3), (D_X - 1.3, -3.0, 1.9), (D_X, 0, 0.0), (D_X, 0, 0.0)), 24),
      "S7": (lin((7.5, -17.0, 5.0), (-1.5, -14.0, 7.0), (0.0, 0, 8.6), (0.0, 0, 9.0)), 24)}
SH["S7b"] = (lin(add3(P0, DP, -1.0), P0, add3(A0, DA, -1.0), A0), 32)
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
        pl = box(tuple(pos - d * 0.09), (frac * cov * 1.12 + 0.2 * size, 0.02, size * 1.55), PLATE_M, (0, 0, yaw)); objs.append(pl)
    for o in objs:
        for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
            o.scale = (k,) * 3 if o is ob else (k * (frac * cov * 1.12 + 0.2 * size), 0.02 * k, k * size * 1.55); o.keyframe_insert("scale", frame=f)
        o.scale = (0.001,) * 3
    return ob
num("THIN", t_thin - 0.02, 1.0, GOLD, 1.3, 0.45, 2.0, tref=t_thin + 0.8)
num("3 FT+", t_three, 1.0, GOLD, 1.3, 0.55, 0.95)
num("CANYONS", t_canyons, 1.0, CYAN, -2.6, 0.7, 5.0)
num("ORANGE", t_orange - 0.05, 0.55, ORANGE, 1.1, 0.7, 0.95); num("WHITE", t_white - 0.05, 0.55, WHITEC, 1.1, 0.62, 0.95); num("YELLOW", t_yellow - 0.05, 1.1, YELC, 1.1, 0.7, 0.95)
num("SECRET 2", t_two - 0.2, 1.3, WHITEC, 0.0, 0.7, 4.0)
num("STORM DRAINS", t_storm - 0.05, 1.5, CYAN, 0.9, 0.82, 0.8)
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
