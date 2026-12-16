"""Short: why manhole covers are round. usage: short_manhole.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps via assemble60b.py."""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo6"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"three": ("300", "three"), "diagonal": ("diagonal", "diagnol", "diagonally"), "triangle": ("triangle", "triangles")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
ORDER = ["S1", "S2", "S3", "S4", "S5", "S6"]; LINES = ["hook", "drop", "edge", "circle", "weight", "twist"]
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_round = W("round", "hook", 1.0); t_sq = W("square", "drop", 0.4); t_fall = W("fall", "drop", 1.2); t_hole = W("hole", "drop", 2.2)
t_edge = W("edge", "edge", 0.9); t_line = W("line", "edge", 1.4); t_diag = W("diagonal", "edge", 2.0); t_down = W("down", "edge", 2.9)
t_same = W("same", "circle", 1.0); t_angle = W("angle", "circle", 2.5)
t_300 = W("three", "weight", 2.6); t_tri = W("triangle", "twist", 2.6); t_const = W("constant", "twist", 3.3)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(round=t_round, sq=t_sq, fall=t_fall, hole=t_hole, edge=t_edge, line=t_line, diag=t_diag, down=t_down, same=t_same, angle=t_angle, t300=t_300, tri=t_tri, const=t_const).items()})
    GL = [t_round, t_fall, t_diag, t_same, t_300, t_const]; NU = [t_round, t_sq, t_diag, t_same, t_300, t_const]
    ZM = [[t_round, 0.18, 1.22], [t_fall, 0.16, 1.15], [t_diag, 0.16, 1.15], [t_same, 0.16, 1.12], [t_300, 0.18, 1.22], [t_const, 0.2, 1.25]]
    SK = [[t_round, 0.30, 12], [t_300, 0.35, 18], [t_tri, 0.40, 20]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sm_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri("abandoned_parking"), strength=0.75, rot_deg=0); z.sun(elev=24, azim=205, strength=4.4, color=(1.0, 0.86, 0.68), angle=2.5)
gp = z.ground(z.ph_tex("asphalt_02"), size=300, tile=120); GMAT = gp.data.materials[0]; bpy.data.objects.remove(gp)
ORANGE = (1.0, 0.40, 0.04); CYAN = (0.15, 0.85, 1.0); GOLD = (1.0, 0.62, 0.05); RED = (1.0, 0.25, 0.12)
CD = 0.06; RC = 0.50; HC = 0.47                           # cover thickness, cover radius, hole radius (cover 6% wider than hole)
# ---------------- shapes
def circle(r, n=96): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def square(side, k=24):
    h = side / 2; pts = []
    for (x0, y0, x1, y1) in ((-h, -h, h, -h), (h, -h, h, h), (h, h, -h, h), (-h, h, -h, -h)):
        pts += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return pts
def reuleaux(w, k=32):
    rc = w / math.sqrt(3); V = [(rc * math.cos(math.radians(90 + 120 * i)), rc * math.sin(math.radians(90 + 120 * i))) for i in range(3)]; pts = []
    for i in range(3):
        a, b, c = V[i], V[(i + 1) % 3], V[(i + 2) % 3]
        a0 = math.atan2(a[1] - c[1], a[0] - c[0]); a1 = math.atan2(b[1] - c[1], b[0] - c[0]); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        pts += [(c[0] + w * math.cos(a0 + d * j / k), c[1] + w * math.sin(a0 + d * j / k)) for j in range(k)]
    return pts
def scaled(pts, k): return [(x * k, y * k) for x, y in pts]
def mat(col, rough=0.4, metal=0.0, name="m"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*ORANGE, 1); b.inputs["Emission Strength"].default_value = 0.0; return m
def mesh_obj(name, bm, m, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); ob.location = loc
    if m is not None: me.materials.append(m)
    return ob
def prism(name, pts, z0, z1, m, loc=(0, 0, 0)):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return mesh_obj(name, bm, m, loc)
def ring_flat(name, inner, outer, zz, m, loc=(0, 0, 0)):
    bm = bmesh.new(); I = [bm.verts.new((x, y, zz)) for x, y in inner]; O = [bm.verts.new((x, y, zz)) for x, y in outer]; n = len(inner)
    for i in range(n): bm.faces.new((I[i], O[i], O[(i + 1) % n], I[(i + 1) % n]))
    return mesh_obj(name, bm, m, loc)
def ground_hole(hole, cx, depth=4.0):
    n = len(hole); outer = []
    for x, y in hole:
        a = math.atan2(y, x); outer.append((75 * math.cos(a), 75 * math.sin(a)))
    bm = bmesh.new(); I = [bm.verts.new((x, y, 0)) for x, y in hole]; O = [bm.verts.new((x, y, 0)) for x, y in outer]
    for i in range(n): bm.faces.new((I[i], O[i], O[(i + 1) % n], I[(i + 1) % n]))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / 300 + 0.5, l.vert.co.y / 300 + 0.5)
    g = mesh_obj("gnd", bm, GMAT, (cx, 0, 0))
    B = [None] * n; bm2 = bmesh.new(); T_ = [bm2.verts.new((x, y, 0)) for x, y in hole]; Bm = [bm2.verts.new((x, y, -depth)) for x, y in hole]
    for i in range(n): bm2.faces.new((T_[i], T_[(i + 1) % n], Bm[(i + 1) % n], Bm[i]))
    bm2.faces.new(Bm[::-1]); bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces[:])
    mesh_obj("shaft", bm2, mat((0.012, 0.012, 0.014), 0.9, 0.0, "shaft"), (cx, 0, 0))
def cover(name, pts, cx, cz=CD / 2):
    body = prism(name, pts, -CD / 2, CD / 2, mat((0.10, 0.10, 0.12), 0.45, 0.7, "cov"), (cx, 0, cz))
    inset = prism(name + "_in", scaled(pts, 0.80), CD / 2, CD / 2 + 0.014, mat((0.26, 0.26, 0.29), 0.40, 0.7, "cov_in"), (0, 0, 0)); inset.parent = body
    return body, [body.data.materials[0], inset.data.materials[0]]
def pulse(ms, t, hold=1.0, color=ORANGE, peak=0.9):
    f0, f1, f2 = fr(t), fr(t + 0.18), fr(t + hold)
    for m in ms:
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rotz)
    m = bpy.data.materials.new("m_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def glow_bar(loc, size, rotz, t_in, t_out, color=CYAN):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc); b = bpy.context.object; b.dimensions = size; b.rotation_euler.z = rotz
    m = bpy.data.materials.new("bar"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 2.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); b.data.materials.append(m)
    f0, f1 = fr(t_in), fr(t_out); sz = tuple(size)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.0), (f1, 1.0), (f1 + 3, 0.001)):
        b.scale = (sz[0] * k, sz[1] * k, sz[2] * k); b.keyframe_insert("scale", frame=f)
    b.scale = (0.001,) * 3
    return b
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def key(ob, f, loc=None, rot=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
lamp_t = z.prop(z.ph_model("street_lamp_01")); z.hide_tree(lamp_t)
def lamp(x, y):
    r = z.clone_prop(lamp_t); r.location = (x, y, 0); return r
# ---------------- sets (one per shot, 160 units apart so each has its own ground/hole)
X1, X2, X3, X4, X5, X6 = 0.0, 160.0, 320.0, 480.0, 640.0, 800.0
SQ_H = 0.94; SQ_C = 1.0
H = {"round": circle(HC), "sq": square(SQ_H), "reu": reuleaux(0.94)}
for x, k in ((X1, "round"), (X2, "sq"), (X3, "sq"), (X4, "round"), (X5, "round"), (X6, "reu")): ground_hole(H[k], x)
for x in (X1, X2, X3, X4, X5, X6): lamp(x - 4.0, 3.5); lamp(x + 5.5, 4.5)
D2R = math.radians
# ---- S1 hook: disc rolls in on edge, topples onto the hole at "round"
a1, b1 = SHOT["S1"]; c1, m1 = cover("c1", circle(RC), X1); c1.rotation_mode = "ZXY"
t0 = 0.05; t_roll_end = max(t_round - 0.50, 0.9); t_land = t_round - 0.04; x_start = -3.4
for f in range(a1, b1 + 1):
    t = (f - 1) / FPS
    if t < t_roll_end:
        u = max(0.0, (t - t0) / (t_roll_end - t0)); x = x_start + (-0.25 - x_start) * u; tilt = 90.0; zc = RC + 0.0; spin = -(x - x_start) / RC
    else:
        u = seg(t, t_roll_end, t_land); x = -0.25 * (1 - u); tilt = 90.0 * (1 - u * u); zc = RC * (1 - u) * (1 - u) + CD / 2; spin = -(-0.25 - x_start) / RC
        if t > t_land:
            bnc = 0.045 * math.exp(-(t - t_land) * 9) * abs(math.sin((t - t_land) * 18)); zc = CD / 2 + bnc
    key(c1, f, (X1 + x, 0, zc), (D2R(tilt), 0, spin))
pulse(m1, t_round, 1.3)
num("ROUND?", (X1, -0.15, 0.85), t_round, hold=1.6, size=0.22, color=GOLD)
# ---- S2: square cover tilts, aligns, plunges through its own square hole
a2, b2 = SHOT["S2"]; c2, m2 = cover("c2", square(SQ_C), X2); c2.rotation_mode = "XYZ"
tl0, tl1 = t_sq - 0.10, t_sq + 0.38; ty1 = t_fall - 0.12; tp1 = t_fall + 0.50
def square_drop(c, X, f0, f1, tl0, tl1, ty0, ty1, tp0, tp1):
    for f in range(f0, f1 + 1):
        t = (f - 1) / FPS; u = seg(t, tl0, tl1); v = seg(t, ty0, ty1); w = (t - tp0) / max(tp1 - tp0, 1e-6)
        tilt = 90 * u; zc = CD / 2 + (RC + 0.06 - CD / 2) * u; yaw = 45 * v
        if w > 0: zc = (RC + 0.06) - 5.2 * (min(w, 1.6) ** 2)
        key(c, f, (X, 0, zc), (D2R(tilt), 0, D2R(yaw)))
square_drop(c2, X2, a2, b2, tl0, tl1, tl1 - 0.02, ty1, ty1, tp1)
rg = ring_flat("ring2", H["sq"], scaled(H["sq"], 1.10), 0.006, None, (X2, 0, 0)); rm = mat((0, 0, 0));
rm.node_tree.nodes.clear(); em = rm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*RED, 1); o = rm.node_tree.nodes.new("ShaderNodeOutputMaterial"); rm.node_tree.links.new(em.outputs[0], o.inputs[0]); rg.data.materials.append(rm)
for f, v in ((fr(t_fall) - 1, 0.0), (fr(t_fall), 0.0), (fr(t_fall + 0.25), 4.0), (fr(t_fall + 1.4), 0.0)):
    em.inputs["Strength"].default_value = v; em.inputs["Strength"].keyframe_insert("default_value", frame=f)
num("SQUARE", (X2, -0.15, 1.15), t_sq, hold=1.7, size=0.26, color=RED)
# ---- S3: replay slowly: stand on edge, diagonal bar appears, align, drop
a3, b3 = SHOT["S3"]; c3, m3 = cover("c3", square(SQ_C), X3); c3.rotation_mode = "XYZ"
square_drop(c3, X3, a3, b3, t_edge - 0.55, t_edge + 0.15, t_line + 0.10, t_diag + 0.12, t_down - 0.05, t_down + 0.50)
dg = SQ_H * math.sqrt(2)
glow_bar((X3, 0, 0.012), (dg, 0.045, 0.02), D2R(45), t_line + 0.05, t_down + 0.35)
# ---- S4: round cover stands on edge, sinks until it jams on the rim, then spins through every angle
a4, b4 = SHOT["S4"]; c4, m4 = cover("c4", circle(RC), X4); c4.rotation_mode = "XYZ"
tdrop = CUT["S4"] + 0.25; zstuck = RC - 0.329
for f in range(a4, b4 + 1):
    t = (f - 1) / FPS; w = max(0.0, (t - tdrop) / 0.45)
    if t < tdrop: zc = 1.35
    elif w < 1: zc = 1.35 - (1.35 - zstuck) * w * w
    else: zc = zstuck + 0.05 * math.exp(-(w - 1) * 5) * abs(math.sin((w - 1) * 9))
    yaw = 215 * seg(t, tdrop + 0.45, t_angle + 0.5)
    key(c4, f, (X4, 0, zc), (D2R(90), 0, D2R(yaw)))
pulse(m4, tdrop + 0.45, 1.8, ORANGE, 0.8)
num("SAME WIDTH", (X4, -0.15, 1.45), t_same, hold=2.0, size=0.16, color=CYAN)
# ---- S5: heavy slam onto the hole, 300 lb
a5, b5 = SHOT["S5"]; c5, m5 = cover("c5", circle(RC), X5)
tslam = CUT["S5"] + 0.12
for f in range(a5, b5 + 1):
    t = (f - 1) / FPS; w = (t - tslam) / 0.28
    if w < 0: zc = 2.6
    elif w < 1: zc = CD / 2 + 2.6 * (1 - w * w)
    else: zc = CD / 2 + 0.06 * math.exp(-(w - 1) * 6) * abs(math.sin((w - 1) * 10))
    key(c5, f, (X5, 0, zc), (0, 0, D2R(10) * (t - tslam)))
pulse(m5, t_300 - 0.1, 1.6, ORANGE, 0.85)
num("300 LB", (X5, -0.15, 0.80), t_300, hold=2.0, size=0.22, color=RED)
# ---- S6: Reuleaux cover turns between two fixed rails and always touches both (constant width)
a6, b6 = SHOT["S6"]; RW = 1.0; c6, m6 = cover("c6", reuleaux(RW), X6); c6.rotation_mode = "XYZ"
base = reuleaux(RW)
def shift_for(psi):
    cs, sn = math.cos(psi), math.sin(psi); xs = [x * cs - y * sn for x, y in base]; return -(max(xs) + min(xs)) / 2
tr0 = CUT["S6"] + 0.2
for f in range(a6, b6 + 1):
    t = (f - 1) / FPS; psi = D2R(540) * seg(t, tr0, T["twist"]["end"] + 0.6)
    key(c6, f, (X6 + shift_for(psi), 0, CD / 2), (0, 0, psi))
for sx in (-1, 1): glow_bar((X6 + sx * (RW / 2 + 0.014), 0, 0.045), (0.028, 1.15, 0.09), 0.0, CUT["S6"] + 0.05, T["twist"]["end"] + 0.8)
pulse(m6, t_tri, 1.8, ORANGE, 0.8)
# ================= cameras
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
def cam_shot(name, posf, aimf, lens=30, fstop=6.0, shake=0.010):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); p = posf(u, f); q = aimf(u, f)
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j); cam.keyframe_insert("location", frame=f); aim.location = q; aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
off = lambda X, p: (X + p[0], p[1], p[2])
cam_shot("S1", mv(off(X1, (-0.4, -2.7, 1.6)), off(X1, (0.1, -2.3, 1.35))), mv(off(X1, (-0.6, 0, 0.35)), off(X1, (0.0, 0, 0.3))), lens=30)
cam_shot("S2", mv(off(X2, (1.2, -2.7, 1.5)), off(X2, (0.5, -2.3, 1.3))), mv(off(X2, (0, 0, 0.35)), off(X2, (0, 0, 0.2))), lens=30)
cam_shot("S3", mv(off(X3, (0.9, -2.4, 1.7)), off(X3, (0.3, -2.0, 1.45))), mv(off(X3, (0, 0, 0.4)), off(X3, (0, 0, 0.1))), lens=30)
cam_shot("S4", mv(off(X4, (1.3, -2.6, 1.5)), off(X4, (0.7, -2.3, 1.35))), mv(off(X4, (0, -0.3, 0.4)), off(X4, (0, -0.3, 0.3))), lens=30)
cam_shot("S5", mv(off(X5, (0.7, -2.4, 0.9)), off(X5, (0.3, -2.0, 1.2))), mv(off(X5, (0, -0.35, 0.3)), off(X5, (0, -0.35, 0.3))), lens=30)
cam_shot("S6", mv(off(X6, (0.0, -1.8, 2.3)), off(X6, (0.0, -1.5, 2.0))), mv(off(X6, (0, -0.55, 0.2)), off(X6, (0, -0.55, 0.2))), lens=30)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
