"""Short (Ashen): why a major league baseball has 108 stitches. Procedural: sphere + parametric seam + 216 stitches, needle, air streaks.
usage: short_baseball.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=baseball_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "baseball_vo")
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
t_hund = W_("hook", "hundred", 2.0); t_eight = W_("hook", "eight", 2.4); t_red = W_("hook", "red", 2.8)
t_two = W_("b1", "two", 0.9); t_leather = W_("b1", "leather", 1.3); t_figure = W_("b1", "figure", 2.2); t_core = W_("b1", "core", 3.6)
t_machine = W_("b2", "machine", 0.5); t_sew = W_("b2", "workers", 2.0); t_hand = W_("b2", "hand", 2.6)
t_dbl = W_("b3", "double", 1.8); t_sixteen = W_("b3", "sixteen", 3.3)
t_raised = W_("b4", "raised", 0.5); t_air = W_("b4", "air", 1.6); t_flies = W_("b4", "flies", 3.2)
t_stitches = W_("end", "stitches", 1.3); t_flight = W_("end", "flight", 2.3)
CUTS = [("S1", 0.0), ("S1b", t_hund - 0.12), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_leather - 0.12), ("S2c", t_core - 0.15),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_sew - 0.12), ("S4", T["b3"]["start"] - 0.10), ("S4b", t_dbl - 0.12), ("S4c", t_sixteen - 0.2),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_air - 0.15), ("S5c", t_flies - 0.12), ("S6", T["end"]["start"] - 0.10), ("S6b", t_flight - 0.12)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_eight, t_two, t_hand, t_sixteen, t_air]; NU = [t_eight, t_two, t_hand, t_sixteen, t_air]
    ZM = [[t_eight, 0.16, 1.12], [t_two, 0.16, 1.12], [t_hand, 0.16, 1.12], [t_sixteen, 0.16, 1.12], [t_air, 0.16, 1.12], [t_flight, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_flight + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_sew - 0.2, 2.6]}, open("out/sbaseball_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
z.sky("assets/ph/dikhololo_night_1k.hdr", float(os.environ.get("SKY_K", 0.55)))
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); RED = (0.8, 0.07, 0.05); CYAN = (0.2, 0.85, 1.0); WHITE = (0.93, 0.91, 0.86)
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
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, 0)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
def box(c, sz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat); return o
def cyl(c, r, d, mat, v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=64, rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
WALL, _ = pbr("wall", (0.05, 0.30, 0.45), 0.7)
g = z.ground(z.ph_tex("asphalt_02"), size=38, tile=10)
for sl in g.material_slots:
    b_ = sl.material.node_tree.nodes.get("Principled BSDF")
    if b_ and not b_.inputs["Base Color"].is_linked: b_.inputs["Base Color"].default_value = (0.3, 0.3, 0.3, 1)
box((0, 3.6, 4.0), (16, 0.2, 10), WALL)
light("AREA", (-3.2, -4.5, 4.2), 260, (1.0, 0.95, 0.85), 3.0, (D2R(60), 0, D2R(-28))); light("AREA", (3.6, -3.5, 2.6), 150, (0.75, 0.85, 1.0), 3.0, (D2R(72), 0, D2R(30)))
light("AREA", (0, 1.5, 6.0), 120, (0.9, 0.95, 1.0), 3.0, (0, 0, 0))
# ------------------------------------------------ ball, seam, stitches
R = 1.0; ZC = 1.2
alpha = 0.4
def seam_pt(t):
    x = (1 - alpha) * math.cos(t) + alpha * math.cos(3 * t); y = (1 - alpha) * math.sin(t) - alpha * math.sin(3 * t); zz = 2 * math.sqrt(alpha * (1 - alpha)) * math.sin(2 * t)
    v = Vector((x, y, zz)); return v.normalized()
M = 4000; pts = [seam_pt(2 * math.pi * i / M) for i in range(M + 1)]; cum = [0.0]
for i in range(1, M + 1): cum[i - 1 + 1:i + 1] = [cum[-1] + (pts[i] - pts[i - 1]).length]
L = cum[-1]
def at_len(sv):
    lo, hi = 0, M
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cum[mid] < sv: lo = mid
        else: hi = mid
    return lo
leather, _ = pbr("leather", WHITE, 0.55); ridge_m, ridge_b = pbr("ridge", (0.88, 0.86, 0.8), 0.5)
bpy.context.view_layer.update()
ballroot = bpy.data.objects.new("ballroot", None); s.collection.objects.link(ballroot); ballroot.location = (0, 0, ZC); bpy.context.view_layer.update()
ball = sph((0, 0, ZC), R, leather)
cv = bpy.data.curves.new("seam", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = 0.014; cv.resolution_u = 2; sp = cv.splines.new("POLY"); sp.points.add(M // 4 - 1)
for k in range(M // 4):
    p_ = pts[k * 4] * (R + 0.004); sp.points[k].co = (p_.x, p_.y, p_.z, 1)
sp.use_cyclic_u = True; seamob = bpy.data.objects.new("seam", cv); s.collection.objects.link(seamob); seamob.location = (0, 0, ZC); cv.materials.append(ridge_m)
matA, bA = pbr("stA", RED, 0.45); matB, bB = pbr("stB", RED, 0.45)
NS = 108; STITCH = []
for k in range(NS):
    i = at_len((k + 0.5) / NS * L); p = pts[i]; Tg = (pts[min(i + 8, M)] - pts[max(i - 8, 0)]).normalized(); n = p.normalized(); sv = n.cross(Tg).normalized()
    for sign, mat in ((1, matA), (-1, matB)):
        d = (sv + Tg * (0.6 * sign)).normalized(); c = n * (R + 0.012) + Tg * (0.022 * sign)
        o = cyl((0, 0, ZC), 0.016, 0.24, mat, 8); o.location = Vector((0, 0, ZC)) + c; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        STITCH.append((k, sign, o))
needle_m, _ = pbr("needle", (0.85, 0.87, 0.9), 0.2, 1.0); needle = cyl((0, 0, ZC), 0.014, 0.9, needle_m, 12); needle.rotation_mode = "QUATERNION"
for o in (ball, seamob, needle, *[x[2] for x in STITCH]): o.parent = ballroot; o.matrix_parent_inverse = ballroot.matrix_world.inverted()
T_REV0 = 0.25; T_REV1 = t_eight + 0.1; T_B2S = T["b2"]["start"] + 0.1; T_B2E = t_hand + 0.1
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
# stitch scale keys: reveal in hook, pulse when the needle passes (b2)
for k, sign, o in STITCH:
    tr = T_REV0 + (T_REV1 - T_REV0) * (k / NS); f0 = fr(tr); tp = T_B2S + (T_B2E - T_B2S) * (k / NS); fp = fr(tp)
    for f, v in ((1, 0.001), (f0, 0.001), (f0 + 3, 1.0), (fp - 1, 1.0), (fp + 1, 1.9), (fp + 6, 1.0)):
        o.scale = (v, v, v); o.keyframe_insert("scale", frame=f)
    o.scale = (0.001,) * 3
ridge_b.inputs["Emission Color"].default_value = (*CYAN, 1)
for f in range(1, N + 1):
    t = (f - 1) / FPS
    spin = 22 * t + 70 * ease((t - t_air) / 1.0) * (t - t_air if t > t_air else 0) + 14 * math.sin(t * 0.9)
    ballroot.rotation_euler = (D2R(12 * math.sin(t * 0.7)), D2R(-8), D2R(spin)); ballroot.location = (0, 0, ZC + 0.04 * math.sin(t * 2.0)); ballroot.keyframe_insert("rotation_euler", frame=f); ballroot.keyframe_insert("location", frame=f)
    ridge_b.inputs["Emission Strength"].default_value = pulse(t, [t_two, t_figure, t_core], 1.4, 0.45); ridge_b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    dbl = seg(t, t_dbl - 0.1, t_dbl + 0.2) * (1 - seg(t, T["b3"]["end"] + 0.1, T["b3"]["end"] + 0.5))
    bA.inputs["Base Color"].default_value = (*lerp(RED, (1.0, 0.65, 0.05), dbl), 1); bB.inputs["Base Color"].default_value = (*lerp(RED, (0.1, 0.75, 1.0), dbl), 1)
    bA.inputs["Base Color"].keyframe_insert("default_value", frame=f); bB.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    # needle: travels along the seam during b2, hidden otherwise
    u = seg(t, T_B2S, T_B2E); on = 1.0 if T_B2S - 0.15 < t < T_B2E + 0.4 else 0.001
    idx = at_len(u * L * 0.999); p = pts[idx]; needle.location = p * (R + 0.46); needle.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p); needle.scale = (on, on, on)
    needle.keyframe_insert("location", frame=f); needle.keyframe_insert("rotation_quaternion", frame=f); needle.keyframe_insert("scale", frame=f)
# ------------------------------------------------ air streaks (b4)
strk_m, _ = emat((0.8, 0.95, 1.0), 2.2, "strk"); rr = random.Random(5); STR = []
for i in range(40):
    ts = t_raised - 0.1 + (t_flies + 0.9 - t_raised) * i / 40; zl = 0.15 + 2.2 * rr.random(); yl = -0.9 + 1.0 * rr.random()
    STR.append((box((0, 40, 0), (0.55, 0.012, 0.012), strk_m), ts, zl, yl, rr.uniform(0.7, 1.3)))
for o, ts, zl, yl, sp_ in STR:
    LIFE = 1.0 / sp_; f0 = fr(ts) - 1; f1 = fr(ts + LIFE) + 1
    for f in range(f0, f1 + 1):
        u = ((f - 1) / FPS - ts) / LIFE
        if 0.0 <= u <= 1.0:
            x = -3.4 + 6.8 * u; dz = zl - ZC; infl = math.exp(-(x * x) / 0.9) * 0.45; zz = zl + math.copysign(infl, dz if abs(dz) > 0.05 else 1.0) + (0.14 * math.sin(6 * u + zl * 3) if x > 0.6 else 0.0)
            o.location = (x, yl, zz)
        else: o.location = (0, 40, 0)
        o.keyframe_insert("location", frame=f)
# ------------------------------------------------ texts
NAVY = (0.03, 0.07, 0.42)
num("108", (0, -1.4, ZC - 0.28), t_eight, 1.7, 0.40, NAVY)
num("2 PIECES", (0, -1.4, ZC - 0.12), t_two, 1.7, 0.12, NAVY)
num("BY HAND", (0, -1.4, ZC - 0.12), t_hand, 1.5, 0.12, NAVY)
num("216", (0, -1.4, ZC - 0.28), t_sixteen, 1.6, 0.40, NAVY)
num("DRAG", (0, -1.4, ZC - 0.17), t_air, 1.8, 0.26, NAVY)
# ------------------------------------------------ cameras
def cam_shot(name, p0, p1, a0, a1, lens=28, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(lerp(p0, p1, u)); cam.keyframe_insert("location", frame=f); aim.location = Vector(lerp(a0, a1, u)); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
AIM = (0, 0, 1.3)
SH = {"S1": ((0.3, -3.5, 1.4), (0.1, -3.0, 1.35), AIM, AIM, 28), "S1b": ((0.9, -2.2, 1.7), (0.5, -1.9, 1.6), (0, 0, 1.5), (0, 0, 1.5), 30),
      "S2": ((-0.7, -3.4, 1.7), (-0.3, -3.0, 1.55), AIM, AIM, 28), "S2b": ((-1.0, -2.2, 1.2), (-0.6, -1.9, 1.2), (0, 0, 1.2), (0, 0, 1.2), 30),
      "S2c": ((0.6, -3.3, 1.0), (0.3, -2.9, 1.1), AIM, AIM, 28),
      "S3": ((0.8, -3.2, 1.3), (0.5, -2.8, 1.3), AIM, AIM, 28), "S3b": ((1.2, -2.0, 1.5), (0.8, -1.7, 1.5), (0, 0, 1.3), (0, 0, 1.3), 30),
      "S4": ((-0.5, -3.3, 1.1), (-0.2, -2.9, 1.15), AIM, AIM, 28), "S4b": ((0.4, -2.2, 1.35), (0.1, -1.9, 1.3), (0, 0, 1.3), (0, 0, 1.3), 30), "S4c": ((-0.9, -3.0, 1.6), (-0.5, -2.7, 1.5), AIM, AIM, 28),
      "S5": ((-0.6, -3.6, 1.3), (-0.3, -3.2, 1.3), AIM, AIM, 28), "S5b": ((1.0, -2.6, 1.0), (0.6, -2.3, 1.1), (0, 0, 1.2), (0, 0, 1.2), 30), "S5c": ((-1.4, -3.2, 1.5), (-0.9, -2.9, 1.4), AIM, AIM, 28),
      "S6": ((0.5, -3.4, 1.3), (0.2, -2.9, 1.3), AIM, AIM, 28), "S6b": ((0.8, -2.1, 1.5), (0.4, -1.8, 1.45), (0, 0, 1.4), (0, 0, 1.4), 30)}
for n in ORDER:
    p0, p1, a0, a1, ln = SH[n]; cam_shot(n, p0, p1, a0, a1, ln, 8.0 if ln == 28 else 5.5)

# place each text on the camera side of the ball, facing the camera, centred
def _place(txt, t_in, drop, dist):
    f = fr(t_in) + 10
    shot = [n for n in ORDER if SHOT[n][0] <= f <= SHOT[n][1]][0]
    a_, b_ = SHOT[shot]; u_ = ease((f - a_) / max(b_ - a_, 1)); cp = Vector(lerp(SH[shot][0], SH[shot][1], u_))
    cen = Vector((0, 0, ZC)); d = (cp - cen).normalized()
    ob = bpy.data.objects["t_" + txt]; ob.location = cen + d * (R + dist) + Vector((0, 0, -drop))
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    ob.rotation_euler = (d.to_track_quat("Z", "Y")).to_euler()
for _tx, _t, _dr, _ds in (("108", t_eight, 0.28, 0.30), ("2 PIECES", t_two, 0.12, 0.30), ("BY HAND", t_hand, 0.12, 0.30), ("216", t_sixteen, 0.28, 0.30), ("DRAG", t_air, 0.17, 0.30)):
    _place(_tx, _t, _dr, _ds)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
