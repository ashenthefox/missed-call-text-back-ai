"""Short (Ashen): why do your zippers say YKK. Procedural: zipper teeth + slider + pull tab.
usage: short_baseball.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=zipper_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "zipper_vo")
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
t_zip = W_("hook", "zippers", 0.8); t_ykk = W_("hook", "ykk", 1.6); t_them = W_("hook", "them", 2.2)
t_yosh = W_("b1", "yoshida", 1.0); t_manu = W_("b1", "manufacturing", 1.6); t_jap = W_("b1", "japanese", 2.4)
t_est = W_("b2", "estimate", 0.8); t_half = W_("b2", "half", 1.8); t_earth = W_("b2", "earths", 2.1)
t_on = W_("hook", "on", 1.9)
t_one = W_("b4", "one", 0.8); t_qr = W_("b4", "qr", 1.6)
t_why = W_("end", "why", 0.5); t_ykk2 = W_("end", "ykk", 1.7)
CUTS = [("S1", 0.0), ("S1b", t_ykk - 0.12), ("S1c", t_on - 0.10), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_yosh - 0.12), ("S2c", t_jap - 0.15),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_half - 0.12), ("S3c", t_half + 0.85),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_qr - 0.12), ("S6", T["end"]["start"] - 0.10), ("S6b", t_ykk2 - 0.12), ("S6c", t_ykk2 + 0.7)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_ykk, t_yosh, t_half, t_qr]; NU = [t_yosh, t_half, t_qr]
    ZM = [[t_ykk, 0.16, 1.12], [t_yosh, 0.16, 1.12], [t_half, 0.16, 1.12], [t_qr, 0.16, 1.12], [t_ykk2, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_ykk2 + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_yosh - 0.2, 2.6]}, open("out/szipper_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky("assets/ph/dikhololo_night_1k.hdr", float(os.environ.get("SKY_K", 0.55)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); RED = (0.85, 0.05, 0.08); CYAN = (0.2, 0.85, 1.0)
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
def cyl(c, r, d, mat, v=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def txt3d(body, size, mat, extrude=0.06):
    cu = bpy.data.curves.new("tx_" + body, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.015 * size
    ob = bpy.data.objects.new("tx_" + body, cu); s.collection.objects.link(ob); cu.materials.append(mat); return ob
def num(body, loc, t_in, hold=1.5, size=0.3, color=GOLD):
    """pop-in 3D label on a DARK backing plate (readable on any background); faces -y (camera side)"""
    m, _ = emat(color, 1.3, "m_" + body); ob = txt3d(body, size, m); ob.location = loc; ob.rotation_euler = (D2R(90), 0, 0)
    pm, _ = pbr("pl_" + body, (0.03, 0.02, 0.08), 0.6); w = 0.62 * size * max(len(body), 3) + 0.25 * size; h = 1.45 * size
    pl = box((0, 0, 0), (w, h, 0.02), pm); pl.parent = ob; pl.location = (0, 0, -0.045); pl.scale = (w, h, 0.02)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
# ---- set: violet studio wall, warm light floor (differs from teal wall / asphalt of earlier shorts)
WALL, _ = pbr("wall", (0.30, 0.07, 0.48), 0.55); FLOOR, _ = pbr("floor", (0.93, 0.86, 0.78), 0.28)
box((0, 3.4, 3.0), (18, 0.2, 12), WALL); box((0, 0, -0.1), (30, 30, 0.2), FLOOR)
light("AREA", (-3.2, -4.5, 4.2), 300, (1.0, 0.95, 0.88), 3.0, (D2R(60), 0, D2R(-28))); light("AREA", (3.6, -3.5, 2.6), 180, (0.8, 0.88, 1.0), 3.0, (D2R(72), 0, D2R(30)))
light("AREA", (0, 1.5, 6.0), 140, (0.95, 0.9, 1.0), 3.0, (0, 0, 0))
# ---- slider path (z over time): starts mid-zip going UP, ends at the same pose going UP (loop)
KP = [(0.0, 0.9), (2.8, 2.5), (6.0, 0.45), (9.4, 2.5), (END_T - 1.7, 0.35), (END_T, 0.9)]
def zs(t):
    for i in range(len(KP) - 1):
        t0, z0 = KP[i]; t1, z1 = KP[i + 1]
        if t <= t1 or i == len(KP) - 2:
            u = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
            e = (1 - (1 - u) ** 2) if i == 0 else (u * u if i == len(KP) - 2 else ease(u))
            return z0 + (z1 - z0) * e
# ---- zipper
root = bpy.data.objects.new("zroot", None); s.collection.objects.link(root); root.location = (0, 0, 0)
TAPE, _ = pbr("tape", RED, 0.8); TOOTH, _ = pbr("tooth", (0.95, 0.72, 0.25), 0.25, 1.0); CHROME, _ = pbr("chrome", (0.9, 0.9, 0.95), 0.12, 1.0)
PITCH = 0.1; NR = 24; Z0 = 0.2; HALF = []
for i in range(NR):
    for side in (-1, 1):
        h = Z0 + i * PITCH + (PITCH / 2 if side == 1 else 0.0)
        e = bpy.data.objects.new("hr", None); s.collection.objects.link(e); e.parent = root
        tooth = box((0, 0, 0), (0.1, 0.07, 0.046), TOOTH); tape = box((0, 0, 0), (0.70, 0.016, PITCH * 1.02), TAPE)
        tooth.parent = e; tape.parent = e; tooth.location = (0, 0, 0); tape.location = (-side * 0.40, 0.03, 0); HALF.append((e, side, h))
SLR = bpy.data.objects.new("slider", None); s.collection.objects.link(SLR); SLR.parent = root
body_ = box((0, 0, 0), (0.28, 0.15, 0.30), CHROME); body_.parent = SLR
TABM, _ = pbr("tab", (1.0, 0.78, 0.2), 0.22, 1.0); tab = box((0, -0.115, -0.40), (0.34, 0.03, 0.56), TABM); tab.parent = SLR
bv = tab.modifiers.new("bv", "BEVEL"); bv.width = 0.03; bv.segments = 3
LET, LETB = emat((1.0, 0.1, 0.05), 0.0, "letters")
ykk = txt3d("YKK", 0.15, LET, 0.05); ykk.parent = SLR; ykk.location = (0, -0.145, -0.40); ykk.rotation_euler = (D2R(90), 0, 0)
ring = cyl((0, -0.07, -0.13), 0.04, 0.2, CHROME, 16, (D2R(90), 0, 0)); ring.parent = SLR
bpy.context.view_layer.update()
for f in range(1, N + 1):
    t = (f - 1) / FPS; zz = zs(t)
    SLR.location = (0, 0, zz); SLR.rotation_euler = (0, 0, D2R(6 * math.sin(t * 2.2))); SLR.keyframe_insert("location", frame=f); SLR.keyframe_insert("rotation_euler", frame=f)
    for e, side, h in HALF:
        c = ease((zz - h + 0.06) / 0.16); o = 1 - c
        e.location = (side * (0.038 + 0.30 * o), 0.0, h); e.rotation_euler = (0, 0, -side * D2R(24) * o); e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)
    pu = max(math.exp(-((t - tt) / 0.35) ** 2) for tt in (t_ykk, t_ykk2, t_yosh))
    LETB.inputs["Strength"].default_value = 6.0 * pu; LETB.inputs["Strength"].keyframe_insert("default_value", frame=f)
    root.rotation_euler = (0, 0, D2R(10 * math.sin(t * 0.7))); root.keyframe_insert("rotation_euler", frame=f)
# ---- labels (on dark plates; placed in front of the zipper, facing the camera)
num("YOSHIDA", (0, -0.55, 1.45), t_yosh, 1.9, 0.30, (1.0, 0.85, 0.2))
num("HALF", (0, -0.55, 1.5), t_half, 1.5, 0.45, (0.3, 1.0, 0.85))
# QR teaser: 7x7 grid of dark squares with finder corners, pops at 'QR'
qr = bpy.data.objects.new("qr", None); s.collection.objects.link(qr); qr.location = (0, -0.6, 1.4)
QW, _ = pbr("qrw", (0.97, 0.97, 0.97), 0.5); QB, _ = pbr("qrb", (0.03, 0.03, 0.05), 0.5)
bg = box((0, 0, 0), (0.66, 0.02, 0.66), QW); bg.parent = qr; bg.location = (0, 0.03, 0)
rr = random.Random(11)
for ix in range(7):
    for iy in range(7):
        fin = (ix < 3 and iy < 3) or (ix > 3 and iy < 3) or (ix < 3 and iy > 3)
        if fin: on = (ix in (0, 2, 4, 6) or iy in (0, 2, 4, 6)) and not ((ix, iy) in ((1, 1), (5, 1), (1, 5)) and False); on = True
        else: on = rr.random() < 0.5
        if on:
            c = box((0, 0, 0), (0.07, 0.03, 0.07), QB); c.parent = qr; c.location = ((ix - 3) * 0.08, 0, (3 - iy) * 0.08)
f0 = fr(t_qr)
for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.2), (f0 + 7, 1.0), (fr(t_qr + 1.8), 1.0), (fr(t_qr + 1.8) + 3, 0.001)):
    qr.scale = (k, k, k); qr.keyframe_insert("scale", frame=f)
qr.scale = (0.001,) * 3; qr.rotation_euler = (0, 0, 0)
# ---- cameras (arcs around the zipper; slider-following aim for close shots)
def cam_shot(name, p0, p1, a0, a1, lens=28, fstop=8.0, follow=None):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(lerp(p0, p1, u)); cam.keyframe_insert("location", frame=f)
        if follow is not None:
            ap = (0.0, 0.0, zs((f - 1) / FPS) + follow)
        else: ap = lerp(a0, a1, u)
        aim.location = Vector(ap); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
WIDE = (0, 0, 1.4)
SH = {"S1": ((0.0, -3.6, 1.2), (0.3, -3.2, 1.4), WIDE, WIDE, 28, None), "S1b": ((-0.8, -2.2, 1.0), (-0.4, -1.8, 1.0), None, None, 32, -0.2),
      "S1c": ((0.5, -1.6, 1.0), (0.2, -1.2, 1.0), None, None, 36, -0.4), "S2": ((-1.2, -3.3, 1.6), (0.9, -3.0, 1.5), WIDE, WIDE, 28, None),
      "S2b": ((0.9, -2.6, 1.9), (0.3, -2.4, 1.6), (0, 0, 1.4), (0, 0, 1.4), 30, None), "S2c": ((-0.9, -2.2, 0.7), (-0.4, -1.9, 0.9), None, None, 32, 0.0),
      "S3": ((1.1, -3.4, 1.0), (-0.9, -3.1, 1.2), WIDE, WIDE, 28, None), "S3b": ((0.6, -2.7, 1.3), (-0.2, -2.5, 1.5), (0, 0, 1.4), (0, 0, 1.4), 30, None),
      "S3c": ((-0.9, -3.0, 2.0), (0.7, -2.9, 1.6), WIDE, WIDE, 28, None),
      "S5": ((0.8, -3.3, 1.1), (-0.2, -3.1, 1.3), WIDE, WIDE, 28, None), "S5b": ((0.0, -2.3, 1.4), (0.0, -2.0, 1.4), (0, -0.4, 1.4), (0, -0.4, 1.4), 32, None),
      "S6": ((1.0, -3.2, 1.9), (-0.6, -3.0, 1.3), WIDE, WIDE, 28, None), "S6c": ((0.0, -3.6, 1.2), (0.3, -3.2, 1.4), WIDE, WIDE, 28, None), "S6b": ((0.5, -1.6, 1.0), (0.2, -1.2, 1.0), None, None, 36, -0.4)}
for n in ORDER:
    p0, p1, a0, a1, ln, fo = SH[n]; cam_shot(n, p0, p1, a0, a1, ln, 8.0 if ln == 28 else 5.5, fo)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
