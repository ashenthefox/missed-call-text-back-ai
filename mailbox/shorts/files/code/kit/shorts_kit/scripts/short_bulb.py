"""Short: Centennial Light (reference scene). usage:
  short_bulb.py plan                                   shot lengths + cue times, writes out/sbulb_meta.json
  short_bulb.py check <out> 360 640 1                   per-frame safe-margin check of hero + 3D text (fails if anything leaves the 6% safe area)
  short_bulb.py stills <out> <w> <h> <spp> <frames..>   QA stills
  short_bulb.py anim <out> <w> <h> <spp> [start end]    render a frame range (resumable)
Camera is SMOOTH by default (CAM_SHAKE=0). Set env CAM_SHAKE=0.008 for the old hand-held jitter."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo8"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"1901": ("1901", "nineteen", "190"), "four": ("4", "four", "for"), "1924": ("1924", "nineteen", "twenty"), "1000": ("1000", "thousand", "1,000"), "oh": ("oh", "o", "0")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
LINES = ["hook", "made", "dim", "off", "record", "cartel", "twist"]; ORDER = ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_1901 = W("1901", "hook", 2.2); t_hand = W("handblown", "made", 0.2); t_carbon = W("carbon", "made", 1.9)
t_four = W("four", "dim", 1.3); t_night = W("nightlight", "dim", 2.3)
t_off = W("off", "off", 2.7); t_few = W("few", "off", 3.2)
t_guin = W("guinness", "record", 0.1); t_long = W("longest", "record", 1.1)
t_die = W("die", "cartel", 1.1); t_capped = W("capped", "cartel", 5.0); t_hours = W("hours", "cartel", 6.4); t_1000 = W("1000", "cartel", 5.8)
t_plan = W("planned", "twist", 0.9)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(t1901=t_1901, hand=t_hand, carbon=t_carbon, four=t_four, night=t_night, off=t_off, few=t_few, guin=t_guin, long=t_long, die=t_die, capped=t_capped, t1000=t_1000, hours=t_hours, plan=t_plan).items()})
    GL = [t_1901, t_hand, t_four, t_off, t_guin, t_capped, t_plan]; NU = [t_1901, t_hand, t_four, t_off, t_guin, t_1000, t_plan]
    ZM = [[t_1901, 0.18, 1.2], [t_hand, 0.16, 1.12], [t_four, 0.16, 1.12], [t_off, 0.16, 1.1], [t_guin, 0.16, 1.15], [t_capped, 0.18, 1.18], [t_plan, 0.2, 1.2]]
    SK = [[t_1901, 0.30, 12], [t_guin, 0.30, 12], [t_hours, 0.35, 16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sbulb_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
import framecheck as fc
CAM_SHAKE = float(os.environ.get('CAM_SHAKE', '0'))
TEXTS = []
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 6; s.cycles.transmission_bounces = 8; s.cycles.max_bounces = 8
z.sky("assets/ph/abandoned_parking_1k.hdr", 0.7)
D2R = math.radians; ORANGE = (1.0, 0.42, 0.05); WARM = (1.0, 0.55, 0.15); GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.22, 0.1); CYAN = (0.2, 0.8, 1.0)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def key(ob, f, loc=None, rot=None, scl=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: ob.scale = scl; ob.keyframe_insert("scale", frame=f)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, rotz)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; TEXTS.append(ob); return ob
# ------------------------------------------------ models
BULB_T = z.prop(z.ph_model("lightbulb_01")); z.hide_tree(BULB_T); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(BULB_T)); BH = hi.z - lo.z; BULB_T.scale = (1.0 / BH,) * 3; BULB_T.location = (-(lo.x + hi.x) / 2 / BH, -(lo.y + hi.y) / 2 / BH, -lo.z / BH); BULB_T.rotation_euler = (0, 0, 0)
# normalised bulb: base at z=0, top of glass at z=1.0; glass centre approx z=0.66
BCZ = 0.66
def filament_curve(name, mat):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.006; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); pts = [(-0.15, 0.0, 0.26)]
    for i in range(41):
        a = math.pi - math.pi * i / 40; pts.append((0.15 * math.cos(a), 0.0, BCZ + 0.15 * math.sin(a) + 0.012 * math.sin(a * 30)))
    pts.append((0.15, 0.0, 0.26)); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new(name, cu); s.collection.objects.link(ob); cu.materials.append(mat); return ob
def make_bulb(name, top, scale=1.0):
    """Bulb hangs base-up: `top` = world point of the screw base; glass hangs below. Outer root r has scale `scale` and is flipped (rot x = pi)."""
    r = bpy.data.objects.new(name + "_r", None); s.collection.objects.link(r); r.location = Vector(top); r.scale = (scale,) * 3; r.rotation_euler = (math.pi, 0, 0)
    c = z.clone_prop(BULB_T); c.parent = r; c.matrix_parent_inverse.identity()
    fm, fem = emat(ORANGE, 0.0, name + "_fil"); fil = filament_curve(name + "_f", fm); fil.parent = r
    hm = bpy.data.materials.new(name + "_halo"); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*ORANGE, 1); em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.36, location=(0, 0, BCZ)); halo = bpy.context.object; halo.data.materials.append(hm); halo.parent = r; halo.location = (0, 0, BCZ); halo.visible_shadow = False
    return {"root": r, "fem": fem, "mix": mx, "halo": halo, "top": top, "scale": scale}
def cord_to(b, ztop, mat):
    x, y, zt = b["top"]; L = ztop - zt
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.02, depth=L, location=(x, y, zt + L / 2)); o = bpy.context.object; o.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.06 * b["scale"] / 0.85 + 0.02, depth=0.22 * b["scale"] / 0.85, location=(x, y, zt + 0.08)); k = bpy.context.object; k.data.materials.append(mat)
def glow(b, level_fn, f0=1, f1=None):
    f1 = f1 or N
    for f in range(f0, f1 + 1, 2):
        v = level_fn((f - 1) / FPS)
        b["fem"].inputs["Strength"].default_value = 5.0 * v; b["fem"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        b["mix"].inputs[0].default_value = 0.10 * min(v, 1.4); b["mix"].inputs[0].keyframe_insert("default_value", frame=f)
def pulse_fn(base, pulses):  # pulses [(t, peak, hold)]
    def f(t):
        v = base(t) if callable(base) else base
        for tp, pk, hd in pulses:
            if tp <= t <= tp + hd: u = (t - tp) / hd; v = max(v, v + (pk - v) * (math.sin(math.pi * min(u * 1.0, 1.0)) ** 0.7))
        return v
    return f
# ------------------------------------------------ set A: fire station corner (X = 0)
def wall(x, y, w=14, h=7, tex="brick_wall_001", tile=7):
    g = z.ground(z.ph_tex(tex), size=w, tile=tile); g.rotation_euler = (D2R(90), 0, 0); g.location = (x, y, h / 2 - 0.5); g.scale = (1, h / w, 1); return g
floor = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); floor.location = (0, 0, 0)
wall(0, 3.0, 16, 9)
EXT = z.prop(z.ph_model("korean_fire_extinguisher_01")); LAD = z.prop(z.ph_model("wooden_ladder")); ALM = z.prop(z.ph_model("fire_alarm"))
def fit(root, height, loc, rotz=0.0):
    bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(root)); k = height / (hi.z - lo.z); root.scale = (k,) * 3; bpy.context.view_layer.update()
    lo, hi = z._world_bounds(z._descendants(root)); root.rotation_euler.z = D2R(rotz); root.location = Vector((loc[0] - (lo.x + hi.x) / 2, loc[1] - (lo.y + hi.y) / 2, loc[2] - lo.z))
fit(EXT, 1.1, (-1.5, 2.2, 0.0), 20); fit(ALM, 0.5, (1.8, 2.85, 2.2)); ALM.rotation_euler.x = D2R(0)
fit(LAD, 3.4, (2.4, 2.2, 0.0), 0); LAD.rotation_euler.x = D2R(-12); bpy.context.view_layer.update()
CORD_Z = 7.5; HERO_TOP = 3.4; HERO_S = 1.2; HERO_Z = HERO_TOP - HERO_S
hero = make_bulb("hero", (0, 0.4, HERO_TOP), HERO_S)
cm = bpy.data.materials.new("cord"); cm.use_nodes = True; cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1); cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
cord_to(hero, CORD_Z, cm)
# lights for set A
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    if kind == "POINT": ld.shadow_soft_size = 0.15
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
hero_pt, hero_ld = light("POINT", (0, 0.1, HERO_TOP - BCZ * HERO_S), 0, WARM)
def hero_level(t):
    v = 1.0
    if t > t_four - 0.3: v = 1.0 - 0.62 * seg(t, t_four - 0.3, t_four + 0.6)
    return v
HP = pulse_fn(hero_level, [(t_1901, 1.55, 1.2), (t_hand, 1.6, 0.9), (t_four, 0.8, 1.0), (t_off, 1.2, 1.2), (t_guin, 1.6, 1.4), (t_plan, 1.6, 1.8)])
glow(hero, HP)
for f in range(1, N + 1, 2):
    hero_ld.energy = 900 * HP((f - 1) / FPS); hero_ld.keyframe_insert("energy", frame=f)
light("AREA", (-3.2, -1.5, 3.0), 260, (0.55, 0.7, 1.0), 2.5, (D2R(75), 0, D2R(-40)))
light("AREA", (3.2, -1.5, 2.4), 200, (1.0, 0.75, 0.55), 2.5, (D2R(80), 0, D2R(40)))
light("AREA", (0, -3.0, 0.6), 90, (0.9, 0.9, 1.0), 3.0, (D2R(80), 0, 0))
# ------------------------------------------------ set B: bulb wall for the cartel (X = 40)
XB = 40.0
wall(XB, 3.0, 22, 12, "concrete_block_wall", 8)
fl2 = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); fl2.location = (XB, 0, -0.5)
COLS, ROWS = 4, 5; SPX, SPZ = 0.95, 1.18; grid = []; random.seed(5)
BS = 0.85; TOPB = 5.7
cells = [(c, r) for r in range(ROWS) for c in range(COLS)]; mid = (1, 2); blist = []; hero2 = None
def cellpos(c, r): return (XB + (c - (COLS - 1) / 2) * SPX, 0.4, 6.6 - r * SPZ)
for (c, r) in cells:
    x, y, zt = cellpos(c, r)
    b = make_bulb(f"b{c}{r}", (x, y, zt), BS); cord_to(b, zt + 0.3, cm)
    if (c, r) == mid: hero2 = b
    else: blist.append(b)
random.shuffle(blist)
t_d0 = t_capped - 0.1; t_d1 = T["cartel"]["end"] - 0.15; stag = (t_d1 - t_d0) / max(len(blist), 1)
for i, b in enumerate(blist):
    td = t_d0 + i * stag
    def lv(t, td=td):
        if t < td: return 0.8
        u = (t - td)
        if u < 0.22: return 0.8 * (0.5 + 0.5 * (math.sin(u * 60) > 0)) * (1 - u / 0.22)
        return 0.0
    glow(b, lv)
hero2_fn = lambda t: 0.9 if t < t_plan - 0.2 else 1.0 + 0.5 * seg(t, t_plan - 0.2, t_plan + 0.3)
glow(hero2, hero2_fn)
hx, hy, hz = hero2["top"]
hp2, hld2 = light("POINT", (hx, -0.4, hz - BCZ * BS), 0, WARM)
for f in range(1, N + 1, 2): hld2.energy = 240 * hero2_fn((f - 1) / FPS); hld2.keyframe_insert("energy", frame=f)
light("AREA", (XB - 3.0, -2.0, 3.0), 300, (0.55, 0.7, 1.0), 3.0, (D2R(80), 0, D2R(-35)))
light("AREA", (XB + 3.0, -2.0, 2.0), 200, (0.9, 0.85, 1.0), 3.0, (D2R(80), 0, D2R(35)))
# ------------------------------------------------ texts
HC = HERO_TOP - BCZ * HERO_S
TXZ = HC + 1.2
num("1901", (0.0, -0.2, HC + 1.0), t_1901, 1.7, 0.40, GOLD)
num("HANDBLOWN", (0.0, -0.3, HC + 0.85), t_hand, 1.9, 0.115, WARM)
num("4 WATTS", (0.0, -0.3, HC + 0.95), t_four, 2.0, 0.24, WARM)
num("24/7", (0.0, -0.3, TXZ), t_off, 2.2, 0.50, CYAN)
num("WORLD RECORD", (0.0, -0.3, HC + 0.95), t_guin, 2.2, 0.125, GOLD)
hxz = hz - BCZ * BS
num("1,000 HOURS", (XB, -0.4, 6.1), t_1000, 2.0, 0.26, RED)
num("PLANNED OBSOLESCENCE", (hx, -0.4, hxz + 1.25), t_plan, 2.0, 0.10, RED)
# ------------------------------------------------ cameras
def cam_shot(name, posf, aimf, lens=30, fstop=8.0, shake=None):
    shake = CAM_SHAKE if shake is None else shake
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
cam_shot("S1", mv((0.3, -4.2, HC + 0.3), (0.1, -3.2, HC + 0.2)), mv((0, 0.4, HC + 0.5), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S2", mv((0.7, -2.7, HC + 0.2), (0.3, -2.3, HC + 0.15)), mv((0, 0.4, HC + 0.1), (0, 0.4, HC + 0.1)), lens=32, fstop=5.0)
cam_shot("S3", mv((-0.5, -3.0, HC + 0.2), (-0.1, -2.6, HC + 0.15)), mv((0, 0.4, HC + 0.3), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S4", mv((1.0, -4.6, 3.1), (0.4, -3.8, 2.9)), mv((0.2, 0.8, 2.9), (0.2, 0.8, 2.8)), lens=30, fstop=9.0)
cam_shot("S5", mv((-0.3, -3.2, HC + 0.3), (0.2, -2.6, HC + 0.2)), mv((0, 0.4, HC + 0.4), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S6", mv((XB + 0.2, -6.6, 4.0), (XB + 0.1, -5.8, 3.9)), mv((XB, 0.4, 4.0), (XB, 0.4, 4.0)), lens=30, fstop=11.0)
cam_shot("S7", mv((XB + 0.1, -5.8, 3.9), (hx, -3.2, hxz + 0.3), 1.0), mv((XB, 0.4, 4.0), (hx, 0.4, hxz + 0.3)), lens=30, fstop=8.0)
s.frame_start, s.frame_end = 1, N
if mode == "check":
    rep = fc.check(s, heroes=[hero["root"], hero2["root"]], texts=TEXTS, margin=0.06, step=2); fc.report(rep); sys.exit(0)
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
