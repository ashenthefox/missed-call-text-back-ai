"""Short (ShoeBilly): why watches in ads show 10:10. Procedural watch. usage: short_clock1010.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "clock1010_vo")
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
t_ad = W_("hook", "ad", 1.6); t_past = W_("hook", "past", 3.4)
t_wrap = W_("b1", "wrap", 2.0); t_brand = W_("b1", "brand", 2.8); t_twelve = W_("b1", "twelve", 3.6)
t_smile = W_("b2", "smile", 1.7); t_eight = W_("b2", "eight", 2.3); t_frown = W_("b2", "frown", 3.4)
t_study = W_("b3", "study", 0.6); t_feel = W_("b3", "feel", 2.0); t_buy = W_("b3", "buy", 3.4)
t_timex = W_("b4", "timex", 0.1); t_thirty = W_("b4", "thirty", 2.6); t_secs = W_("b4", "seconds", 3.3)
t_vis = W_("end", "visible", 1.6); t_happy = W_("end", "happy", 2.5)
CUTS = [("S1", 0.0), ("S1b", t_ad - 0.12), ("S1c", t_past - 0.12), ("S2", T["b1"]["start"] - 0.10), ("S2b", t_wrap - 0.12), ("S2c", t_brand - 0.12),
        ("S2d", t_twelve - 0.1), ("S3", T["b2"]["start"] - 0.10), ("S3b", t_eight - 0.12), ("S3c", t_frown - 0.15), ("S4", T["b3"]["start"] - 0.10),
        ("S4b", t_feel - 0.12), ("S4c", t_buy - 0.12), ("S5", T["b4"]["start"] - 0.10), ("S5b", t_thirty - 0.15), ("S6", T["end"]["start"] - 0.10), ("S6b", t_happy - 0.12)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_brand, t_smile, t_eight, t_happy]; NU = [t_past, t_eight, t_feel, t_buy, t_thirty]
    ZM = [[t_past, 0.16, 1.12], [t_eight, 0.16, 1.12], [t_feel, 0.16, 1.12], [t_buy, 0.16, 1.12], [t_thirty, 0.16, 1.12], [t_happy, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_happy + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_eight - 0.3, 2.6]}, open("out/sclock1010_meta.json", "w")); sys.exit()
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
# ------------------------------------------------ watch
ZC = 1.45; STEEL, _ = pbr("steel", (0.85, 0.7, 0.35), 0.3, 0.65); DIAL, _ = pbr("dial", (0.93, 0.9, 0.82), 0.5); DARK, _ = pbr("dark", (0.04, 0.04, 0.05), 0.5)
STRAP, _ = pbr("strap", (0.06, 0.09, 0.2), 0.6); hand_m, hand_b = pbr("hand", (0.85, 0.86, 0.9), 0.2, 1.0); sec_m, _ = emat((1.0, 0.1, 0.05), 1.2, "sec")
root = bpy.data.objects.new("wroot", None); s.collection.objects.link(root); root.location = (0, 0, ZC); bpy.context.view_layer.update()
def ycyl(r, d, y, mat, v=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=(0, y, ZC), rotation=(D2R(90), 0, 0)); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
PARTS = [ycyl(1.16, 0.2, 0.0, STEEL), ycyl(1.0, 0.05, -0.095, DIAL)]
for k in range(12):
    a = D2R(30 * k); big = k % 3 == 0
    PARTS.append(box((0.86 * math.sin(a), -0.13, ZC + 0.86 * math.cos(a)), (0.07 if big else 0.04, 0.02, 0.2 if big else 0.1), DARK, (0, -a, 0)))
PARTS += [box((0, 0.1, ZC + 1.67), (0.95, 0.12, 1.1), STRAP), box((0, 0.1, ZC - 1.62), (0.95, 0.12, 0.6), STRAP), cyl((1.2, 0, ZC), 0.07, 0.16, STEEL, 24)]
PARTS[-1].rotation_euler = (0, D2R(90), 0)
logo_m, logo_b = emat((0.05, 0.05, 0.07), 0.0, "logo"); cu = bpy.data.curves.new("logo", "FONT"); cu.body = "BILLY & CO"; cu.size = 0.13; cu.align_x = "CENTER"; cu.extrude = 0.01; cu.materials.append(logo_m)
logo = bpy.data.objects.new("logo", cu); s.collection.objects.link(logo); logo.location = (0, -0.125, ZC + 0.42); logo.rotation_euler = (D2R(90), 0, 0); PARTS.append(logo)
def hand(L, wd, y, mat):
    pv = bpy.data.objects.new("pv", None); s.collection.objects.link(pv); pv.location = (0, 0, ZC)
    h = box((0, y, ZC + L / 2 - 0.08), (wd, 0.02, L), mat); return pv, h
pvH, hH = hand(0.55, 0.075, -0.14, hand_m); pvM, hM = hand(0.82, 0.05, -0.16, hand_m); pvS, hS = hand(0.88, 0.014, -0.18, sec_m)
bpy.context.view_layer.update()
for o in PARTS: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
for pv, h in ((pvH, hH), (pvM, hM), (pvS, hS)):
    h.parent = pv; h.matrix_parent_inverse = pv.matrix_world.inverted(); pv.parent = root; pv.matrix_parent_inverse = root.matrix_world.inverted()
# smile / frown arcs on the lower dial
def arc(name, col, sign):
    cv_ = bpy.data.curves.new(name, "CURVE"); cv_.dimensions = "3D"; cv_.bevel_depth = 0.035; sp_ = cv_.splines.new("POLY"); sp_.points.add(24)
    for i in range(25):
        x = -0.5 + i / 24.0; zz = ZC - 0.35 + sign * (0.9 * x * x - 0.22); sp_.points[i].co = (x, -0.2, zz, 1)
    m_, _ = emat(col, 2.2, "m_" + name); cv_.materials.append(m_); ob = bpy.data.objects.new(name, cv_); s.collection.objects.link(ob)
    ob.location = (0, 0, 0); ob.scale = (0.001,) * 3; ob.parent = root; ob.matrix_parent_inverse = root.matrix_world.inverted(); return ob
smile = arc("smile", (1.0, 0.8, 0.1), 1); frown = arc("frown", (1.0, 0.15, 0.1), -1)
def win(ob, t0, t1):
    for f, v in ((1, 0.001), (fr(t0) - 1, 0.001), (fr(t0) + 4, 1.2), (fr(t0) + 8, 1.0), (fr(t1), 1.0), (fr(t1) + 4, 0.001)): ob.scale = (v, v, v); ob.keyframe_insert("scale", frame=f)
win(smile, t_smile - 0.1, t_smile + 1.5); win(frown, t_eight + 0.2, t_frown + 0.7)
def Tmin(t):  # minutes after 12:00 shown by the hands
    base = 610.0
    if t < t_past: return lerp([445.0], [base], seg(t, 0.0, t_past))[0] - 0.0
    T_ = base
    T_ += (500.0 - base) * seg(t, t_eight - 0.25, t_eight + 0.6) + (base - 500.0) * seg(t, t_frown + 0.5, t_frown + 1.3)
    T_ += -0.4 * seg(t, t_thirty - 0.3, t_thirty + 0.5)
    return T_
def pulse(t, ts, k=1.0, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
for f in range(1, N + 1):
    t = (f - 1) / FPS; Tm = Tmin(t)
    pvM.rotation_euler = (0, D2R(6.0 * Tm), 0); pvH.rotation_euler = (0, D2R(0.5 * Tm), 0)
    sec = 360.0 * t / 2.6 if t < t_thirty - 0.8 else 360.0 * (t_thirty - 0.8) / 2.6
    sec_end = 360.0 * math.ceil((360.0 * (t_thirty - 0.8) / 2.6) / 360.0) + 216.0
    sec = lerp([360.0 * t / 2.6], [sec_end], seg(t, t_thirty - 0.8, t_secs + 0.2))[0] if t >= t_thirty - 0.8 else sec
    pvS.rotation_euler = (0, D2R(sec), 0)
    for pv in (pvH, pvM, pvS): pv.keyframe_insert("rotation_euler", frame=f)
    root.rotation_euler = (D2R(4 * math.sin(t * 0.8)), 0, D2R(11 * math.sin(t * 0.55 + 0.6))); root.keyframe_insert("rotation_euler", frame=f)
    logo_b = logo_m.node_tree.nodes["Emission"]; logo_b.inputs["Strength"].default_value = pulse(t, [t_brand, t_vis], 2.5, 0.5); logo_b.inputs["Color"].default_value = (*lerp((0.05, 0.05, 0.07), (1.0, 0.75, 0.1), min(1.0, pulse(t, [t_brand, t_vis], 1.0, 0.5))), 1)
    logo_b.inputs["Strength"].keyframe_insert("default_value", frame=f); logo_b.inputs["Color"].keyframe_insert("default_value", frame=f)
    gl = pulse(t, [t_smile, t_happy], 1.0, 0.6); rd = pulse(t, [t_eight + 0.4], 1.0, 0.7)
    hand_b.inputs["Emission Color"].default_value = (*lerp((1.0, 0.8, 0.1), (1.0, 0.15, 0.1), min(1.0, rd)), 1); hand_b.inputs["Emission Strength"].default_value = 1.6 * min(1.0, gl + rd)
    hand_b.inputs["Emission Color"].keyframe_insert("default_value", frame=f); hand_b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# sparkles (b3 'feel better')
sp_m, _ = emat((1.0, 0.85, 0.2), 3.0, "spk"); rr = random.Random(3)
for i in range(26):
    o = sph((0, 40, 0), 0.04, sp_m, 8, 6); ts = t_feel - 0.2 + 1.6 * rr.random(); x0 = -0.9 + 1.8 * rr.random(); z0 = ZC - 0.9 + 0.5 * rr.random(); LIFE = 1.1
    for f in range(fr(ts) - 1, fr(ts + LIFE) + 2):
        u = ((f - 1) / FPS - ts) / LIFE
        if 0 <= u <= 1: o.location = (x0, -0.25, z0 + 1.6 * u); o.scale = (1 - 0.5 * u,) * 3
        else: o.location = (0, 40, 0)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
# ------------------------------------------------ texts
NAVY = (0.03, 0.07, 0.42); RED_T = (0.8, 0.05, 0.04); GR = (0.0, 0.45, 0.2)
def txt(t_, loc, tin, hold, size, col): return num(t_, loc, tin, hold, size, col)
txt("10:10", (0, -0.45, ZC - 0.66), t_past, 1.7, 0.32, NAVY); txt("8:20", (0, -0.45, ZC - 0.66), t_eight, 1.7, 0.32, RED_T)
txt("HAPPY", (0, -0.45, ZC - 0.66), t_feel, 1.0, 0.26, GR); txt("BUY", (0, -0.45, ZC - 0.66), t_buy, 1.4, 0.28, GR); txt("10:09:36", (0, -0.45, ZC - 0.66), t_thirty, 1.9, 0.21, NAVY)
# ------------------------------------------------ cameras
def cam_shot(name, p0, p1, a0, a1, lens=28, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(lerp(p0, p1, u)); cam.keyframe_insert("location", frame=f); aim.location = Vector(lerp(a0, a1, u)); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
AIM = (0, 0, ZC)
SH = {"S1": ((0.3, -3.5, ZC + 0.1), (0.1, -3.0, ZC + 0.05), AIM, AIM, 28), "S1b": ((-0.9, -2.5, ZC + 0.3), (-0.5, -2.2, ZC + 0.2), AIM, AIM, 30), "S1c": ((0.0, -2.0, ZC - 0.3), (0.0, -1.7, ZC - 0.1), AIM, AIM, 30),
      "S2": ((0.8, -3.2, ZC + 0.2), (0.5, -2.8, ZC + 0.2), AIM, AIM, 28), "S2b": ((-1.0, -2.4, ZC - 0.2), (-0.6, -2.0, ZC), (0, 0, ZC + 0.1), (0, 0, ZC + 0.1), 30),
      "S2c": ((0.4, -1.9, ZC + 0.7), (0.1, -1.6, ZC + 0.6), (0, 0, ZC + 0.45), (0, 0, ZC + 0.45), 30), "S2d": ((0.0, -3.3, ZC + 0.3), (0.0, -2.9, ZC + 0.2), AIM, AIM, 28),
      "S3": ((-0.7, -3.3, ZC + 0.1), (-0.3, -2.9, ZC + 0.1), AIM, AIM, 28), "S3b": ((0.9, -2.3, ZC + 0.2), (0.5, -2.0, ZC + 0.1), AIM, AIM, 30), "S3c": ((-0.6, -2.1, ZC - 0.4), (-0.3, -1.8, ZC - 0.3), (0, 0, ZC - 0.2), (0, 0, ZC - 0.2), 30),
      "S4": ((0.6, -3.4, ZC + 0.2), (0.3, -3.0, ZC + 0.2), AIM, AIM, 28), "S4b": ((-1.0, -2.6, ZC - 0.1), (-0.6, -2.3, ZC), AIM, AIM, 30), "S4c": ((0.7, -2.4, ZC - 0.3), (0.4, -2.1, ZC - 0.2), AIM, AIM, 30),
      "S5": ((-0.5, -3.3, ZC + 0.2), (-0.2, -2.9, ZC + 0.1), AIM, AIM, 28), "S5b": ((0.5, -2.0, ZC - 0.1), (0.2, -1.7, ZC), AIM, AIM, 30),
      "S6": ((0.6, -3.5, ZC + 0.2), (0.3, -3.0, ZC + 0.1), AIM, AIM, 28), "S6b": ((-0.6, -2.3, ZC + 0.2), (-0.2, -2.0, ZC + 0.1), AIM, AIM, 30)}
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

