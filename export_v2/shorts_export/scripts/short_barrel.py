"""Short: why an oil barrel is 42 gallons. usage: short_barrel.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py)."""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo5"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"fortytwo": ("42", "fortytwo"), "hundreds": ("1400s", "hundreds", "fourteenhundreds"), "tierce": ("tierce", "tears", "tiers", "tears"), "forty": ("40", "forty"), "fifty": ("50", "fifty"), "three": ("300", "three")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["king"]["start"] - 0.10, "S3": T["ship"]["start"] - 0.10, "S4": T["mess"]["start"] - 0.10,
       "S5": T["fix"]["start"] - 0.10, "S6": T["weight"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
# ---- key moments (seconds)
t42a = word("fortytwo", 0, T["hook"]["end"]); t42b = word("fortytwo", T["king"]["start"] - 0.05, T["king"]["end"]); t_tierce = word("tierce", T["king"]["start"] - 0.05)
t_king = word("king", T["king"]["start"] - 0.05); t_wine = word("wine", T["king"]["start"] - 0.05)
t_40 = word("forty", T["mess"]["start"] - 0.05, T["mess"]["end"]); t_50 = word("fifty", T["mess"]["start"] - 0.05)
t_agreed = word("agreed", T["fix"]["start"] - 0.05); t_300 = word("three", T["weight"]["start"] - 0.05); t_wrestle = word("wrestle", T["weight"]["start"] - 0.05)
t_hund = word("hundreds", T["twist"]["start"] - 0.05); t_wine2 = word("wine", T["twist"]["start"] - 0.05)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    GL = [t42a, t_tierce, t_agreed, t_wrestle, t_wine2]; NU = [t42a, t42b, t_40, t_50, t_300, t_hund]
    ZM = [[t42a, 0.18, 1.30], [t_tierce, 0.16, 1.20], [t_40, 0.16, 1.04], [t_agreed, 0.18, 1.05], [t_300, 0.18, 1.12], [t_hund, 0.20, 1.32]]
    SK = [[t42a, 0.30, 14], [t_300, 0.35, 18], [t_hund, 0.45, 22]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta.json", "w")); sys.exit()
import zshorts as z, zh, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri("abandoned_parking"), strength=0.75, rot_deg=0); z.sun(elev=19, azim=205, strength=4.4, color=(1.0, 0.84, 0.64), angle=2.5)
z.ground(z.ph_tex("asphalt_02"), size=300, tile=120)
GOLD = (1.0, 0.62, 0.05); WINE = (0.62, 0.05, 0.14); CYAN = (1.0, 0.86, 0.12)
BARREL = f"{A}/ph/barrel_03_1k/barrel_03_1k.gltf"
# ---------- a standing barrel template normalised to height 1.0 (bottom on the ground, centred)
tmpl = z.prop(BARREL); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(tmpl)); hgt = hi.z - lo.z; tmpl.scale = (1 / hgt,) * 3; bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(tmpl)); tmpl.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); bpy.context.view_layer.update()
RAD = (hi.x - lo.x) / 2; z.hide_tree(tmpl)
def own_mats(root):                                      # unique materials per instance so each barrel can glow alone
    ms = []
    for o in z._descendants(root):
        if o.type == "MESH":
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials):
                nm = m.copy(); o.data.materials[i] = nm; ms.append(nm)
    return ms
def barrel(x, y=0.0, sc=1.0, rot=0.0):
    r = z.clone_prop(tmpl); r.location = (x, y, 0); r.scale = (sc, sc, sc); r.rotation_euler.z = rot; return r, own_mats(r)
def glow_mats(ms, frames, color=(0.12, 0.45, 1.0), peak=0.9):
    f0, f1, f2 = frames
    for m in ms:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None: continue
        b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def G(ms, t, hold=1.0, color=(0.12, 0.45, 1.0)): glow_mats(ms, (fr(t), fr(t + 0.2), fr(t + hold)), color)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.03; cu.align_x = "CENTER"; cu.bevel_depth = 0.01
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rotz)
    m = bpy.data.materials.new("m_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def crown(loc, t_in, t_out, spin=True):
    mt = bpy.data.materials.new("gold"); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.62, 0.08, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.22
    b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.05, 1); b.inputs["Emission Strength"].default_value = 0.35
    root = bpy.data.objects.new("crown", None); s.collection.objects.link(root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.30, depth=0.14, location=(0, 0, 0)); ring = bpy.context.object; ring.data.materials.append(mt); ring.parent = root
    for k in range(7):
        a = k * 2 * math.pi / 7
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.075, radius2=0.0, depth=0.26, location=(0.285 * math.cos(a), 0.285 * math.sin(a), 0.19)); c = bpy.context.object; c.data.materials.append(mt); c.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(0.285 * math.cos(a), 0.285 * math.sin(a), 0.33)); g = bpy.context.object; g.data.materials.append(mt); g.parent = root
    f_in, f_out = fr(t_in), fr(t_out)
    for f, k, dz in ((f_in - 1, 0.001, 0.8), (f_in, 0.001, 0.8), (f_in + 7, 1.15, 0.12), (f_in + 11, 1.0, 0.0), (f_out, 1.0, 0.0), (f_out + 3, 0.001, 0.0)):
        root.scale = (k, k, k); root.location = (loc[0], loc[1], loc[2] + dz); root.keyframe_insert("scale", frame=f); root.keyframe_insert("location", frame=f)
    if spin:
        for f in range(f_in, f_out + 1, 6): root.rotation_euler.z = (f - f_in) * 0.07; root.keyframe_insert("rotation_euler", frame=f)
    root.scale = (0.001,) * 3; return root
def lamp(x, y): z.prop(z.ph_model("street_lamp_01"), loc=(x, y, 0))
# ================= SET A (x=0): hero tierce for S1, S2, S6, S7
BH = 1.15; hero, hm = barrel(0, 0, BH)
G(hm, t42a, 1.4); G(hm, t_tierce, 1.2); G(hm, t_wrestle, 1.4); G(hm, t_wine2, 1.8)
num("42", (0.0, -0.40 * BH, 0.64 * BH), t42a, hold=1.5, size=0.42, color=CYAN)
num("42 GAL", (0.0, -0.40 * BH, 0.64 * BH), t42b, hold=2.2, size=0.24, color=CYAN)
num("300+ LB", (0.0, -0.40 * BH, 0.64 * BH), t_300, hold=2.3, size=0.17, color=(1.0, 0.30, 0.10))
num("1400s", (0.0, -0.40 * BH, 0.64 * BH), t_hund, hold=2.0, size=0.26, color=GOLD)
crown((0.0, 0.0, BH + 0.20), t_king, T["king"]["end"] + 0.4)
crown((0.0, 0.0, BH + 0.20), t_wine2, T["twist"]["end"] + 0.7)
# rock the barrel under the weight (S6)
a6, b6 = SHOT["S6"]
for f in range(a6, b6 + 1, 2):
    k = (f - a6) / max(b6 - a6, 1); hero.rotation_euler.z = 0.0
    hero.rotation_euler.x = math.radians(2.2) * math.sin((f - a6) * 0.9) * (1 - k * 0.5); hero.rotation_euler.y = math.radians(1.6) * math.sin((f - a6) * 1.3)
    hero.keyframe_insert("rotation_euler", frame=f)
for f in (a6 - 1, b6 + 1): hero.rotation_euler = (0, 0, 0); hero.keyframe_insert("rotation_euler", frame=f)
for x in (-5.5, 6.0): lamp(x, 3.0)
# ================= SET B (x=25..): rolling barrels for S3 (shipping)
a3, b3 = SHOT["S3"]
rt, R = z.barrel_template(BARREL, scale=1.0 / hgt * 0.62)
z.hide_tree(rt)
for k, (xs, delay) in enumerate(((23.0, 0), (24.4, 4), (25.8, 8), (27.2, 12), (28.6, 16))):
    keys = z.sim_roll(xs, xs + 7.5, a3 + delay, vmax=3.0, acc=4.0, dec=3.0, f_end=b3 + 2, fps=FPS)
    z.roll_instance(rt, R, xs, 0.0 + (0.0 if k % 2 == 0 else -0.5), keys, frame_first=1)
for x in (21.0, 33.0): lamp(x, 3.0)
# ================= SET C (x=60..): the 1866 mess, then the fix (S4, S5)
SIZES = [0.82, 0.93, 1.05, 1.17, 1.30]; LAB = ["40", "42", "45", "48", "50"]; XS = [60 + 0.86 * i for i in range(5)]
a4, b4 = SHOT["S4"]; a5, b5 = SHOT["S5"]; C_ALL = []
for i, (sc, lab, x) in enumerate(zip(SIZES, LAB, XS)):
    r, ms = barrel(x, 0, sc * 0.88); C_ALL += ms
    # morph to the common size at the S5 cut ("the cask everyone already had" = 1.0 * 0.88)
    r.scale = (sc * 0.88,) * 3; r.keyframe_insert("scale", frame=a5 - 1)
    tgt = 1.0 * 0.88; r.scale = (tgt,) * 3; r.keyframe_insert("scale", frame=a5 + 10)
for i, x in enumerate(XS):                                   # size labels float above the row, pop on forty / fifty
    t_in = t_40 + (0.0 if i == 0 else (t_50 - t_40) * (i / 4.0) * 0.9)
    num(LAB[i], (x, -0.9, 0.88 * SIZES[i] + 0.38), t_in, hold=max(T["mess"]["end"] - t_in + 0.15, 0.8), size=0.24, color=(1.0, 0.45, 0.1))
num("42", (XS[2], -0.9, 1.45), t_agreed, hold=2.4, size=0.42, color=CYAN)
glow_mats(C_ALL, (fr(t_agreed), fr(t_agreed + 0.2), fr(t_agreed + 1.8)), (0.12, 0.45, 1.0), 0.45)
for x in (57.0, 66.5): lamp(x, 3.0)
# ================= cameras (one per shot, bound by markers)
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
def cam_shot(name, posf, aimf, lens=30, fstop=3.2, shake=0.012):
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
cam_shot("S1", mv((-0.9, -3.0, 0.45), (-0.25, -2.2, 0.80)), mv((0.0, 0.0, 0.55), (0.0, 0.0, 0.72)), lens=36, fstop=2.8)
cam_shot("S2", mv((1.3, -3.4, 0.55), (0.5, -2.7, 1.20), 0.9), mv((0.0, 0.0, 0.80), (0.0, 0.0, 1.05)), lens=34, fstop=2.8)
cam_shot("S3", lambda u, f: (23.8 + 6.0 * u, -3.8, 0.45 + 0.25 * u), lambda u, f: (24.8 + 6.2 * u, 0.0, 0.40), lens=32, fstop=4.0)
cam_shot("S4", mv((61.6, -8.5, 0.95), (61.7, -7.9, 1.0)), mv((61.7, 0.0, 0.85), (61.7, 0.0, 0.85)), lens=30, fstop=4.0)
cam_shot("S5", mv((62.0, -8.2, 0.9), (61.8, -7.6, 1.05)), mv((61.7, 0.0, 0.85), (61.7, 0.0, 0.95)), lens=30, fstop=4.0)
cam_shot("S6", mv((0.6, -2.9, 0.4), (0.2, -2.3, 0.75)), mv((0.0, 0.0, 0.62), (0.0, 0.0, 0.70)), lens=38, fstop=9.0)
cam_shot("S7", mv((-0.9, -3.6, 0.5), (-0.3, -2.9, 1.3)), mv((0.0, 0.0, 0.85), (0.0, 0.0, 1.10)), lens=34, fstop=2.8)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
