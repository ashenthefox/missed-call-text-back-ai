"""Short (Ashen): why propane smells like rotten eggs. Procedural tank. usage: short_propane.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "propane_vo")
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
t_eggs = W_("hook", "eggs", 1.6); t_no = W_("hook", "no", 3.0)
t_add = W_("b1", "add", 1.6); t_one = W_("b1", "one", 2.0); t_sulfur = W_("b1", "sulfur", 2.4)
t_leak = W_("b2", "leaking", 0.7); t_room = W_("b2", "room", 1.8); t_never = W_("b2", "never", 2.6)
t_eggs2 = W_("b3", "eggs", 1.4); t_cab = W_("b3", "cabbage", 2.0); t_skunk = W_("b3", "skunk", 3.0)
t_warn = W_("b4", "warning", 1.0); t_catch = W_("b4", "catch", 1.8); t_danger = W_("b4", "dangerous", 3.0)
t_stink = W_("end", "stink", 0.6); t_safety = W_("end", "safety", 1.8)
CUTS = [("S1", 0.0), ("S1b", t_eggs - 0.12), ("S1c", t_no - 0.12), ("S2", T["b1"]["start"] - 0.10), ("S2b", W_("b1", "companies", 1.2) - 0.12), ("S2c", t_sulfur - 0.12),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_room - 0.12), ("S3c", t_never - 0.12), ("S4", T["b3"]["start"] - 0.10), ("S4b", t_cab - 0.12), ("S4c", t_skunk - 0.12),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_catch - 0.12), ("S5c", t_danger - 0.12), ("S6", T["end"]["start"] - 0.10), ("S6b", t_safety - 0.12)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_no, t_sulfur, t_skunk, t_safety]; NU = [t_no, t_one, t_never, t_danger, t_safety]
    ZM = [[t_no, 0.16, 1.12], [t_one, 0.16, 1.12], [t_never, 0.16, 1.12], [t_cab, 0.16, 1.12], [t_danger, 0.16, 1.12], [t_safety, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_safety + 0.3,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_leak, 2.6]}, open("out/spropane_meta.json", "w")); sys.exit()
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
# ------------------------------------------------ propane tank
ZC = 1.2
ORANGE, ob_ = pbr("tank", (0.9, 0.36, 0.05), 0.35, 0.25); BRASS, _ = pbr("brass", (0.85, 0.65, 0.22), 0.3, 0.9); BAND, _ = pbr("band", (0.92, 0.92, 0.9), 0.4)
root = bpy.data.objects.new("troot", None); s.collection.objects.link(root); root.location = (0, 0, 0); bpy.context.view_layer.update()
def torus(R_, r_, loc, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r_, major_segments=48, minor_segments=12, location=loc); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
PARTS = [cyl((0, 0, 0.95), 0.62, 1.6, ORANGE, 64), sph((0, 0, 1.75), 0.62, ORANGE), sph((0, 0, 0.15), 0.62, ORANGE), cyl((0, 0, 0.1), 0.5, 0.2, BRASS, 48), cyl((0, 0, 1.0), 0.635, 0.28, BAND, 64),
         torus(0.42, 0.05, (0, 0, 2.02), BRASS), cyl((0, 0, 2.1), 0.07, 0.34, BRASS, 24), torus(0.2, 0.03, (0, 0, 2.3), BRASS)]
PARTS[1].scale = (1, 1, 0.38); PARTS[2].scale = (1, 1, 0.3)
for k in range(4):
    a = math.pi / 2 * k; PARTS.append(cyl((0.42 * math.cos(a), 0.42 * math.sin(a), 1.9), 0.025, 0.25, BRASS, 12))
for k in range(3):
    a = math.pi / 3 * k; b_ = box((0, 0, 2.3), (0.4, 0.03, 0.03), BRASS, (0, 0, a)); PARTS.append(b_)
bpy.context.view_layer.update()
for o in PARTS: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
# stink cloud: green puffs from the valve
puff_m, _ = emat((0.45, 0.85, 0.12), 0.9, "puff"); rr = random.Random(11); PUFFS = []
def puff_times():
    return [(t_eggs - 0.3, t_eggs + 2.0), (T["b1"]["start"] + 0.2, t_add), (t_cab - 0.3, t_cab + 2.0), (T["b4"]["start"], T["b4"]["end"] + 0.6), (t_stink - 0.2, T["end"]["end"] + 0.5)]
for (ta, tb) in puff_times():
    n_ = int((tb - ta) * 9)
    for i in range(n_):
        o = sph((0, 40, 0), 0.16, puff_m, 12, 8); ts = ta + (tb - ta) * i / n_; PUFFS.append((o, ts, rr.uniform(-0.5, 0.5), rr.uniform(-0.3, 0.3), rr.uniform(1.4, 2.0)))
for o, ts, dx, dy, life in PUFFS:
    for f in range(fr(ts) - 1, fr(ts + life) + 2):
        u = ((f - 1) / FPS - ts) / life
        if 0 <= u <= 1:
            o.location = (dx * u * 2.2 + 0.1 * math.sin(u * 9 + dx * 5), -0.1 + dy * u * 2.2, 2.4 + 1.5 * u); sc = (0.3 + 1.3 * u) * (1 - u ** 3); o.scale = (sc, sc, sc)
        else: o.location = (0, 40, 0); o.scale = (0.001,) * 3
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
# odorant droplet falling into the tank (b1)
drop_m, _ = emat((1.0, 0.85, 0.1), 2.2, "drop"); drop = sph((0, 40, 0), 0.11, drop_m, 16, 10)
for f in range(fr(t_add) - 2, fr(t_sulfur + 1.2) + 2):
    u = ((f - 1) / FPS - (t_add - 0.1)) / 1.2
    if 0 <= u <= 1: drop.location = (0.0, -0.1, 3.4 - 1.1 * ease(u) - 0.0); sc = 1.0 if u < 0.95 else 0.2; drop.scale = (sc,) * 3
    else: drop.location = (0, 40, 0)
    drop.keyframe_insert("location", frame=f); drop.keyframe_insert("scale", frame=f)
# invisible leak gas: translucent expanding sphere (b2)
gas_m, gas_b = pbr("gas", (0.55, 0.75, 0.9), 0.1, 0.0, 0.18); gas = sph((0, 0, 1.5), 2.2, gas_m, 48, 24)
try: gas_m.blend_method = "BLEND"
except Exception: pass
for f in range(1, N + 1):
    t = (f - 1) / FPS; k_ = 0.001 + seg(t, t_leak, T["b2"]["end"] + 0.2) * (1 - seg(t, T["b3"]["start"] - 0.2, T["b3"]["start"] + 0.2)); gas.scale = (max(k_, 0.001),) * 3; gas.keyframe_insert("scale", frame=f)
    root.rotation_euler = (0, 0, D2R(25 * math.sin(t * 0.7) + 40 * t / 6.0)); root.location = (0, 0, 0.03 * math.sin(t * 2.0)); root.keyframe_insert("rotation_euler", frame=f); root.keyframe_insert("location", frame=f)
    ob_.inputs["Emission Color"].default_value = (*lerp((1.0, 0.45, 0.05), (0.3, 1.0, 0.3), seg(t, t_safety - 0.1, t_safety + 0.3)), 1)
    ob_.inputs["Emission Strength"].default_value = 0.6 * max(pulse_ := max(0.0, 1 - abs(t - t_safety) / 0.8), max(0.0, 1 - abs(t - t_danger) / 0.6)); ob_.inputs["Emission Color"].keyframe_insert("default_value", frame=f); ob_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# props for b3: egg, cabbage, skunk stripe capsule
EGG, _ = pbr("egg", (0.95, 0.88, 0.7), 0.35); CAB, _ = pbr("cab", (0.55, 0.78, 0.25), 0.6); SK, _ = pbr("sk", (0.04, 0.04, 0.05), 0.5); STR, _ = pbr("str", (0.95, 0.95, 0.95), 0.5)
egg = sph((-0.95, -0.85, 0.3), 0.2, EGG); egg.scale = (0.8, 0.8, 1.1); cab = sph((0, -1.0, 0.28), 0.25, CAB)
sk = sph((0.95, -0.85, 0.28), 0.2, SK); sk.scale = (0.8, 1.3, 0.8); skb = box((0.95, -0.85, 0.42), (0.05, 0.36, 0.22), STR)
for ob, t0 in ((egg, t_eggs2), (cab, t_cab), ((sk, skb), t_skunk)):
    for o in (ob if isinstance(ob, tuple) else (ob,)):
        base = tuple(o.scale)
        for f, v in ((1, 0.001), (fr(t0) - 1, 0.001), (fr(t0) + 4, 1.25), (fr(t0) + 8, 1.0), (fr(T["b3"]["end"] + 0.4), 1.0), (fr(T["b3"]["end"] + 0.4) + 4, 0.001)):
            o.scale = tuple(b * v for b in base); o.keyframe_insert("scale", frame=f)
# ------------------------------------------------ texts
NAVY = (0.03, 0.07, 0.42); RED_T = (0.8, 0.05, 0.04); GR = (0.0, 0.45, 0.2); YEL = (0.9, 0.55, 0.0)
num("NO SMELL", (0, -0.9, 0.55), t_no, 1.6, 0.24, (0.97, 0.97, 0.97)); num("1 ADDED", (0, -0.9, 0.55), t_one, 1.8, 0.24, YEL); num("SILENT", (0, -0.9, 0.55), t_never, 1.4, 0.28, RED_T)
num("LEAK!", (0, -0.9, 0.55), t_catch, 1.4, 0.30, RED_T); num("SAFE", (0, -0.9, 0.55), t_safety, 1.8, 0.34, GR)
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
SH = {"S1": ((0.3, -3.6, ZC + 0.1), (0.1, -3.2, ZC + 0.05), AIM, AIM, 28), "S1b": ((-1.0, -2.6, ZC + 0.7), (-0.6, -2.3, ZC + 0.7), (0, 0, ZC + 0.7), (0, 0, ZC + 0.7), 30), "S1c": ((0.9, -3.3, ZC), (0.5, -2.9, ZC), AIM, AIM, 28),
      "S2": ((-0.7, -3.4, ZC + 0.2), (-0.3, -3.0, ZC + 0.2), AIM, AIM, 28), "S2b": ((0.8, -2.5, ZC + 1.0), (0.4, -2.2, ZC + 1.0), (0, 0, ZC + 1.0), (0, 0, ZC + 1.0), 30), "S2c": ((-0.6, -2.4, ZC + 0.4), (-0.3, -2.0, ZC + 0.4), (0, 0, ZC + 0.4), (0, 0, ZC + 0.4), 30),
      "S3": ((0.6, -3.6, ZC + 0.2), (0.3, -3.2, ZC + 0.2), AIM, AIM, 28), "S3b": ((-1.1, -3.0, ZC + 0.3), (-0.7, -2.7, ZC + 0.3), AIM, AIM, 28), "S3c": ((0.0, -2.6, ZC - 0.4), (0.0, -2.2, ZC - 0.3), AIM, AIM, 30),
      "S4": ((0.5, -3.7, ZC - 0.1), (0.2, -3.3, ZC - 0.1), (0, 0, ZC - 0.1), (0, 0, ZC - 0.1), 28), "S4b": ((-0.6, -3.0, ZC - 0.5), (-0.3, -2.6, ZC - 0.5), (0, -0.7, ZC - 0.5), (0, -0.7, ZC - 0.5), 30), "S4c": ((0.9, -2.8, ZC - 0.5), (0.5, -2.4, ZC - 0.5), (0.4, -0.8, ZC - 0.5), (0.4, -0.8, ZC - 0.5), 30),
      "S5": ((-0.8, -3.4, ZC + 0.2), (-0.4, -3.0, ZC + 0.2), AIM, AIM, 28), "S5b": ((0.7, -2.5, ZC + 0.9), (0.3, -2.2, ZC + 0.9), (0, 0, ZC + 0.9), (0, 0, ZC + 0.9), 30), "S5c": ((-0.4, -3.2, ZC + 0.4), (-0.1, -2.8, ZC + 0.4), AIM, AIM, 28),
      "S6": ((0.5, -3.5, ZC + 0.1), (0.2, -3.1, ZC + 0.1), AIM, AIM, 28), "S6b": ((-0.7, -2.6, ZC + 0.4), (-0.3, -2.3, ZC + 0.3), AIM, AIM, 30)}
for n in ORDER:
    p0, p1, a0, a1, ln = SH[n]; cam_shot(n, p0, p1, a0, a1, ln, 8.0 if ln == 28 else 5.5)


def _place(txt, t_in, zc, dist):
    f = fr(t_in) + 10
    shot = [n for n in ORDER if SHOT[n][0] <= f <= SHOT[n][1]][0]
    a_, b_ = SHOT[shot]; u_ = ease((f - a_) / max(b_ - a_, 1)); cp = Vector(lerp(SH[shot][0], SH[shot][1], u_)); cen = Vector((0, 0, zc))
    d = Vector((cp.x, cp.y, 0)).normalized(); ob = bpy.data.objects["t_" + txt]; ob.location = cen + d * dist
    ob.rotation_euler = (d.to_track_quat("Z", "Y")).to_euler()
    ob.rotation_euler = (D2R(90), 0, math.atan2(d.x, -d.y))
for _tx, _t in (("NO SMELL", t_no), ("1 ADDED", t_one), ("SILENT", t_never), ("LEAK!", t_catch), ("SAFE", t_safety)): _place(_tx, _t, 0.75, 0.85)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")


