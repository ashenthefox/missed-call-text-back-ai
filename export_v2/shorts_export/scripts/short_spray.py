"""Short (Ashen): why a spray paint can rattles (agitator ball). Procedural ShoeBilly look: studio set, cutaway can, 3D number text.
usage: short_spray.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=spray_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "spray_vo")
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
t_hshake = W_("hook", "shake", 2.3); t_rat = W_("hook", "rattle", 1.5)
t_one1 = W_("b1", "one", 1.2); t_ball = W_("b1", "ball", 1.7)
t_sett = W_("b2", "settles", 2.0); t_sludge = W_("b2", "sludge", 3.0)
t_spray = W_("b3", "spray", 0.1); t_thin = W_("b3", "thin", 2.0); t_streak = W_("b3", "streaky", 2.7)
t_shake = W_("b4", "shake", 0.9); t_smash = W_("b4", "smashes", 2.0); t_liquid = W_("b4", "liquid", 3.3)
t_one5 = W_("b5", "one", 2.0); t_min = W_("b5", "minute", 2.5); t_rattle = W_("b5", "rattle", 3.8)
t_one6 = W_("end", "one", 0.4); t_even = W_("end", "even", 1.9)
CUT = {"S1": 0.0, "S1b": t_hshake - 0.12, "S2": T["b1"]["start"] - 0.10, "S2b": t_ball - 0.12,
       "S3": T["b2"]["start"] - 0.10, "S3b": t_sludge - 0.15, "S4": T["b3"]["start"] - 0.10, "S4b": t_thin - 0.12,
       "S5": T["b4"]["start"] - 0.10, "S5b": t_smash - 0.15, "S5c": t_liquid - 0.10,
       "S6": T["b5"]["start"] - 0.10, "S6b": t_min - 0.12, "S7": T["end"]["start"] - 0.10, "S7b": t_even - 0.12}
ORDER = list(CUT); SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_ball, t_sludge, t_smash, t_min, t_even]; NU = [t_one1, t_thin, t_one5, t_even]
    ZM = [[t_hshake, 0.16, 1.12], [t_ball, 0.16, 1.12], [t_sludge, 0.16, 1.12], [t_smash, 0.16, 1.12], [t_min, 0.16, 1.12], [t_even, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_even + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_smash - 0.3, 2.6]}, open("out/sspray_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8
z.sky("assets/ph/dikhololo_night_1k.hdr", float(os.environ.get("SKY_K", 0.55)))
D2R = math.radians; WARM = (1.0, 0.55, 0.15); GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.18, 0.1); CYAN = (0.2, 0.85, 1.0); ORANGE = (0.95, 0.36, 0.05)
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
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, rotz)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    if kind == "POINT": ld.shadow_soft_size = 0.15
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
def box(c, sz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat); return o
def cyl(c, r, d, mat, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def ground(x, tint=0.30):
    g = z.ground(z.ph_tex("asphalt_02"), size=38, tile=10); g.location = (x, 0, 0)
    for sl in g.material_slots:
        b = sl.material.node_tree.nodes.get("Principled BSDF")
        if b and not b.inputs["Base Color"].is_linked: b.inputs["Base Color"].default_value = (tint, tint, tint, 1)
    return g
WALL, _ = pbr("wall", (0.05, 0.30, 0.45), 0.7)
def stage(x):
    ground(float(x)); box((x, 3.6, 4.0), (16, 0.2, 10), WALL)
    light("AREA", (x - 3.2, -4.5, 4.2), 260, (1.0, 0.95, 0.85), 3.0, (D2R(60), 0, D2R(-28))); light("AREA", (x + 3.6, -3.5, 2.6), 150, (0.75, 0.85, 1.0), 3.0, (D2R(72), 0, D2R(30)))
    light("AREA", (x, 1.5, 6.0), 120, (0.9, 0.95, 1.0), 3.0, (0, 0, 0))
def shake_fn(t, t0, t1, a=1.0, f=5.0):
    on = seg(t, t0 - 0.05, t0 + 0.12) * (1 - seg(t, t1 - 0.15, t1)); return on, on * a * math.sin(2 * math.pi * f * t), on * a * math.sin(2 * math.pi * f * t * 1.37 + 0.8)
for x_ in (0, 40, 80, 120): stage(x_)
# ------------------------------------------------ set A (x=0): closed can, shakes in the hook
XA = 0.0; CAN_R, CAN_H = 0.36, 1.45
tin_m, _ = pbr("tin0", (0.78, 0.80, 0.84), 0.28, 1.0); body_m, _ = pbr("canbody", (0.92, 0.30, 0.04), 0.22, 0.65); label_m, _ = pbr("canlabel", (0.95, 0.95, 0.92), 0.4); cap_m, _ = pbr("cancap", (0.03, 0.03, 0.035), 0.4)
rootA = bpy.data.objects.new("rootA", None); s.collection.objects.link(rootA); rootA.location = (XA, 0, 0.02); bpy.context.view_layer.update()
def cone(c, r1, r2, d, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=d, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def can_parts(cx, cy, zb):
    return [cyl((cx, cy, zb + 0.62), 0.36, 1.24, body_m), cyl((cx, cy, zb + 0.62), 0.363, 0.46, label_m), cone((cx, cy, zb + 1.39), 0.36, 0.15, 0.30, body_m),
            cyl((cx, cy, zb + 1.59), 0.15, 0.10, tin_m), cyl((cx, cy, zb + 1.80), 0.18, 0.34, cap_m), box((cx, cy + 0.13, zb + 1.93), (0.07, 0.24, 0.05), cap_m)]
def closed_can(root):
    bpy.context.view_layer.update(); parts = can_parts(root.location.x, 0, root.location.z)
    for p in parts: p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
closed_can(rootA)
for f in range(1, N + 1):
    t = (f - 1) / FPS; on, dx, dz = shake_fn(t, t_hshake, T["hook"]["end"], 1.0, 5.2)
    rootA.location = (XA + 0.05 * dx, 0, 0.02 + 0.06 * abs(dz)); rootA.rotation_euler = (0, 0.07 * dz, 0.04 * dx); rootA.keyframe_insert("location", frame=f); rootA.keyframe_insert("rotation_euler", frame=f)
# ------------------------------------------------ set B (x=40): cutaway can with paint, sludge, ball
XB = 40.0; WALLT = 0.03; IR = CAN_R - WALLT
def cut_half(ob, cutter_loc=None):
    cu = box((XB, -2.0, 1.0), (4.0, 4.0, 6.0), pbr("cutter", (1, 1, 1))[0]); md = ob.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cu; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="cut"); bpy.data.objects.remove(cu)
tin, _ = pbr("tin", (0.78, 0.80, 0.84), 0.28, 1.0)
outer = cyl((XB, 0, 0.02 + CAN_H / 2), CAN_R, CAN_H, tin); inner = cyl((XB, 0, 0.02 + CAN_H / 2), IR, CAN_H - 2 * WALLT, tin)
md = outer.modifiers.new("hol", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = inner; md.solver = "EXACT"; bpy.context.view_layer.objects.active = outer; bpy.ops.object.modifier_apply(modifier="hol"); bpy.data.objects.remove(inner)
cut_half(outer)
liq_m, liq_b = pbr("liquid", ORANGE, 0.2, 0.0, 0.55); liq = cyl((XB, 0, 0.02 + WALLT + 0.475), IR - 0.005, 0.95, liq_m); cut_half(liq)
slu_m, _ = pbr("sludge", (0.50, 0.13, 0.01), 0.55); slu = cyl((XB, 0, 0.02 + WALLT + 0.21), IR - 0.004, 0.42, slu_m); cut_half(slu)
ball_m, ball_b = pbr("ball", (0.9, 0.92, 0.95), 0.12, 1.0); BR = 0.12; ball = sph((XB, 0, 0.3), BR, ball_m, 40, 20)
rootB = bpy.data.objects.new("rootB", None); s.collection.objects.link(rootB); rootB.location = (XB, 0, 0.0); bpy.context.view_layer.update()
_top = can_parts(XB, 0, 0.23); [bpy.data.objects.remove(_top[i]) for i in (0, 1)]; _top = _top[2:]
for o in (outer, liq, slu, ball, *_top): o.parent = rootB; o.matrix_parent_inverse = rootB.matrix_world.inverted()
BASE = 0.02 + WALLT
t_stop = T["b5"]["end"] - 0.15
PALE = (0.99, 0.80, 0.55)
def sl_of(t): return seg(t, t_sett - 0.2, t_sludge + 0.5) * (1 - seg(t, t_smash - 0.1, t_liquid + 0.5))
def pulse(t, ts, k=1.2, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
for f in range(1, N + 1):
    t = (f - 1) / FPS; on, dx, dz = shake_fn(t, t_shake, t_stop, 1.0, 4.4); sl = sl_of(t)
    rootB.location = (XB + 0.05 * dx, 0, 0.07 * abs(dz)); rootB.rotation_euler = (0, 0.05 * dz, 0.03 * dx); rootB.keyframe_insert("location", frame=f); rootB.keyframe_insert("rotation_euler", frame=f)
    slu.scale = (1, 1, max(sl, 0.001)); slu.location = (XB, 0, BASE + 0.21 * sl); slu.keyframe_insert("scale", frame=f); slu.keyframe_insert("location", frame=f)
    liq_b.inputs["Base Color"].default_value = (*lerp(ORANGE, PALE, min(1.0, sl)), 1); liq_b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    rest = BASE + 0.42 * sl + BR + 0.002
    if on > 0.01:
        bx = 0.17 * math.sin(2 * math.pi * 3.1 * t) * on; bz = rest + on * (0.36 + 0.30 * math.sin(2 * math.pi * 2.3 * t + 1.0)) * (1.0 - 0.5 * seg(t, t_liquid + 0.6, t_stop)) ; bz = max(BASE + BR, min(0.02 + CAN_H - WALLT - BR - 0.02, bz))
        if t_smash - 0.35 < t < t_smash + 0.35: bz = rest + on * 0.12
    else: bx, bz = 0.0, rest
    ball.location = (XB + bx, 0.0, bz); ball.keyframe_insert("location", frame=f)
    ball_b.inputs["Emission Color"].default_value = (*CYAN, 1); ball_b.inputs["Emission Strength"].default_value = pulse(t, [t_ball, t_smash, t_min], 1.8, 0.5); ball_b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# ------------------------------------------------ spray demo sets (C = thin streaks, E = even coat)
BOARD_Y = 2.35; board_m, _ = pbr("board", (0.92, 0.92, 0.9), 0.6)
def spray_set(X, ts, te, count, seed):
    box((X + 0.7, BOARD_Y + 0.07, 1.8), (2.3, 0.1, 3.6), board_m)
    cx = X - 0.55; can_parts(cx, 0.2, 0.0)
    nz = Vector((cx, 0.2 + 0.28, 1.93)); mist, _ = emat((1.0, 0.78, 0.55), 1.6, "mist"); rr = random.Random(seed); P = []
    for i in range(count):
        ts_ = ts + (te - ts) * i / count; tx = X - 0.2 + 1.8 * ((i * 0.618) % 1.0); tz = 0.35 + 2.8 * rr.random(); P.append((sph((X, 40, 0), 0.05, mist, 8, 6), ts_, Vector((tx, BOARD_Y, tz)), rr.uniform(-1, 1)))
    LIFE = 0.42
    for o, ts_, tg, jt in P:
        f0 = fr(ts_) - 1; f1 = fr(ts_ + LIFE) + 1
        for f in range(f0, f1 + 1):
            u = ((f - 1) / FPS - ts_) / LIFE
            if 0.0 <= u <= 1.0:
                p = nz.lerp(tg, u); o.location = (p.x + 0.04 * jt * u, p.y, p.z); o.scale = (1.0 - 0.4 * u,) * 3
            else: o.location = (X, 40, 0)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
    return nz
def coat(X, mat, pieces, t0, t1):
    for (cx_, w, hgt, ztop, st) in pieces:
        b = box((X + cx_, BOARD_Y - 0.0, ztop - hgt / 2), (w, 0.03, hgt), mat)
        for f in range(1, N + 1, 2):
            t = (f - 1) / FPS; k = max(0.001, seg(t, t0 + st, t0 + st + (t1 - t0) * 0.55)); b.scale = (w, 0.03, hgt * k); b.location = (X + cx_, BOARD_Y, ztop - hgt * k / 2); b.keyframe_insert("scale", frame=f); b.keyframe_insert("location", frame=f)
XC = 80.0; spray_set(XC, t_spray, t_thin + 1.0, 46, 3)
thin_m, _ = pbr("thin", (0.97, 0.78, 0.55), 0.5); rs = random.Random(9)
coat(XC, thin_m, [(-0.2 + 0.30 * i + rs.uniform(-0.04, 0.04), rs.uniform(0.08, 0.16), rs.uniform(1.6, 2.7), 3.4, 0.07 * i) for i in range(7)], t_spray, t_thin + 1.0)
XE = 120.0; spray_set(XE, T["end"]["start"], t_even - 0.1, 46, 4)
full_m, _ = pbr("full", ORANGE, 0.25); coat(XE, full_m, [(0.7, 2.2, 3.1, 3.5, 0.0)], T["end"]["start"], t_even + 0.1)
# ------------------------------------------------ texts
num("1 BALL", (XB, -1.0, 2.7), t_one1, 1.5, 0.42, CYAN)
num("THIN", (XC + 0.7, 1.5, 3.95), t_thin, 1.6, 0.5, RED)
num("1 MIN", (XB, -1.0, 2.7), t_one5, 2.0, 0.45, GOLD)
num("EVEN", (XE + 0.7, 1.5, 3.95), t_even, 1.6, 0.5, GOLD)
# ------------------------------------------------ cameras
def cam_shot(name, posf, aimf, lens=28, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((XA + 0.3, -3.8, 1.25), (XA + 0.1, -3.2, 1.2)), mv((XA, 0, 1.0), (XA, 0, 1.05)), 28, 8.0)
cam_shot("S1b", mv((XA + 0.5, -2.6, 1.3), (XA + 0.25, -2.2, 1.6)), mv((XA, 0, 1.2), (XA, 0, 1.6)), 30, 6.0)
cam_shot("S2", mv((XB + 0.2, -3.5, 1.05), (XB, -3.1, 1.0)), mv((XB, 0, 1.0), (XB, 0, 1.0)), 28, 8.0)
cam_shot("S2b", mv((XB + 0.4, -1.5, 0.35), (XB + 0.12, -1.2, 0.3)), mv((XB, 0, 0.25), (XB, 0, 0.25)), 30, 5.0)
cam_shot("S3", mv((XB - 0.4, -3.5, 1.0), (XB - 0.15, -3.1, 0.95)), mv((XB, 0, 0.95), (XB, 0, 0.95)), 28, 8.0)
cam_shot("S3b", mv((XB + 0.3, -1.7, 0.4), (XB + 0.1, -1.4, 0.35)), mv((XB, 0, 0.3), (XB, 0, 0.32)), 30, 5.0)
cam_shot("S4", mv((XC + 0.4, -3.9, 1.6), (XC + 0.4, -3.3, 1.65)), mv((XC + 0.2, 1.5, 1.8), (XC + 0.3, 1.5, 1.85)), 28, 8.0)
cam_shot("S4b", mv((XC + 1.1, -0.8, 2.0), (XC + 0.8, -0.2, 2.0)), mv((XC + 0.7, 2.35, 2.1), (XC + 0.7, 2.35, 2.1)), 30, 7.0)
cam_shot("S5", mv((XB + 0.3, -3.5, 1.0), (XB + 0.1, -3.1, 0.95)), mv((XB, 0, 0.95), (XB, 0, 0.95)), 28, 8.0)
cam_shot("S5b", mv((XB - 0.3, -1.8, 0.5), (XB - 0.1, -1.5, 0.5)), mv((XB, 0, 0.4), (XB, 0, 0.42)), 30, 5.0)
cam_shot("S5c", mv((XB - 0.3, -3.5, 1.0), (XB - 0.1, -3.0, 1.0)), mv((XB, 0, 0.95), (XB, 0, 0.95)), 28, 8.0)
cam_shot("S6", mv((XB + 0.2, -3.5, 1.05), (XB, -3.0, 1.0)), mv((XB, 0, 1.0), (XB, 0, 1.0)), 28, 8.0)
cam_shot("S6b", mv((XB - 0.2, -2.0, 1.1), (XB, -1.7, 1.05)), mv((XB, 0, 0.9), (XB, 0, 0.95)), 30, 6.0)
cam_shot("S7", mv((XE + 0.4, -3.9, 1.6), (XE + 0.4, -3.3, 1.65)), mv((XE + 0.2, 1.5, 1.8), (XE + 0.3, 1.5, 1.85)), 28, 8.0)
cam_shot("S7b", mv((XE + 1.4, -2.6, 2.0), (XE + 1.1, -2.0, 2.0)), mv((XE + 0.7, 2.35, 2.2), (XE + 0.7, 2.35, 2.2)), 30, 7.0)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
