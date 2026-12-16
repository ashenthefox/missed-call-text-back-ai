"""Short: a melted candy bar and the microwave oven (Percy Spencer, Raytheon, 1945). usage: short_microwave.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py). RULES v7: calm camera (no shake), demo shot = kernels pop near the magnetron.
People lane: Quaternius man = Percy Spencer. Hero model: Poly Haven vintage_microwave (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo10"; LOOK_ID = "L2-clear-sky"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["spencer"]["start"] - 0.10, "S3": T["pop"]["start"] - 0.10, "S4": T["waves"]["start"] - 0.10,
       "S5": T["patent"]["start"] - 0.10, "S6": T["big"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, off=0.0, dflt=None):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + (dflt if dflt is not None else 0.3 + off))
t_candy = W_("hook", "candy", dflt=0.7); t_micro = W_("hook", "microwaves", dflt=1.6)
t_year = W_("spencer", ("1945", "nineteen", "nineteenfortyfive", "fortyfive"), dflt=0.2); t_percy = W_("spencer", "percy", dflt=1.6)
t_mag = W_("spencer", "magnetron", dflt=3.1); t_melt = W_("spencer", "melted", dflt=4.2)
t_pop = W_("pop", "popcorn", dflt=1.0); t_popped = W_("pop", "popped", dflt=2.3)
t_waves = W_("waves", "microwaves", dflt=0.6); t_cook = W_("waves", "cooking", dflt=1.4)
t_patent = W_("patent", "patent", dflt=1.4); t_oct = W_("patent", "october", dflt=0.2)
t_big = W_("big", "big", dflt=1.0); t_fridge = W_("big", "refrigerators", dflt=1.4)
t_90 = W_("twist", ("90", "ninety"), dflt=0.3); t_snack = W_("twist", "snack", dflt=3.8)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_candy, t_mag, t_popped, t_cook, t_patent, t_fridge, t_90]; NU = [t_year, t_mag, t_pop, t_waves, t_oct, t_fridge, t_90]
    ZM = [[t_candy, 0.18, 1.20], [t_mag, 0.16, 1.12], [t_popped, 0.16, 1.14], [t_patent, 0.16, 1.12], [t_fridge, 0.16, 1.12], [t_90, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); MICRO = (0.25, 0.85, 1.0); CHOC = (0.16, 0.07, 0.035)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 200)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
rnd = random.Random(11)
floor = z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
WOOD = z.ph_tex("brown_planks_03")
# ---------------- helpers
def mat(name, col, rough=0.35, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m
def own_mats(root):
    ms = []
    for o in z._descendants(root):
        if o.type == "MESH":
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials):
                nm = m.copy(); o.data.materials[i] = nm; ms.append(nm)
    return ms
def box(loc, size, material, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    o.data.materials.append(material); return o
def cyl(loc, r, h, material, rot=(0, 0, 0), verts=40):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material); return o
def sph(loc, r, material, scale=(1, 1, 1), seg=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc); o = bpy.context.object; o.scale = scale; o.data.materials.append(material); return o
PEND = []
def num(txt, shot, t_in, hold=1.6, wf=0.6, color=NUMC, screen_y=0.80):
    """3D text parented to the shot camera (cannot drift out of frame). Built after the cameras exist. wf = target width as a fraction of the frame (<= 0.62 so the 1.25x pop stays < 0.78)."""
    hold = min(hold, (SHOT[shot][1] - fr(t_in)) / FPS - 0.10); PEND.append((txt, shot, t_in, hold, wf, color, screen_y))
def wtext(txt, loc, t_in, hold=1.6, size=0.3, color=NUMC, rotz=0.0, rotx=90.0):
    cu = bpy.data.curves.new("w_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.010; cu.align_x = "CENTER"; cu.bevel_depth = 0.003
    ob = bpy.data.objects.new("w_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(rotx), 0, rotz)
    m = bpy.data.materials.new("mw_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def key_scale(ob, pairs):
    for f, k in pairs:
        ob.scale = k if isinstance(k, tuple) else (k,) * 3; ob.keyframe_insert("scale", frame=f)
def key_loc(ob, pairs):
    for f, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=f)
def glow_mats(ms, frames, color, peak=0.9):
    f0, f1, f2 = frames
    for m in ms:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None: continue
        b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def table(cx, cy, w=1.6, d=0.8, h=0.85):
    top = z.block((cx, cy, h - 0.03), (w, d, 0.06), WOOD, tile=0.5)
    for sx in (-1, 1):
        for sy in (-1, 1): z.block((cx + sx * (w / 2 - 0.05), cy + sy * (d / 2 - 0.05), (h - 0.06) / 2), (0.07, 0.07, h - 0.06), WOOD, tile=0.5)
    return top
ring_m_cache = {}
def wave_rings(origin, direction, t0, t1, period=0.34, travel=1.5, size0=0.10, size1=0.42, life=0.95, axis="x"):
    """expanding cyan rings = microwaves. direction = unit vector on the floor/bench plane; ring axis follows direction."""
    d = Vector(direction).normalized(); k = 0; t = t0
    rot = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    while t < t1:
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.045, major_segments=48, minor_segments=8, location=origin); r = bpy.context.object
        r.rotation_euler = rot; m = mat(f"wave{k}", MICRO, 0.3, emit=(MICRO, 0.0)); r.data.materials.append(m)
        b = m.node_tree.nodes["Principled BSDF"]; fa, fb = fr(t), fr(t + life)
        for f, sc_, u in ((fa - 1, 0.001, 0.0), (fa, size0, 0.0), (fb, size1, 1.0)):
            r.scale = (sc_,) * 3; r.keyframe_insert("scale", frame=f); r.location = Vector(origin) + d * travel * u; r.keyframe_insert("location", frame=f)
        r.scale = (0.001,) * 3; r.keyframe_insert("scale", frame=fb + 1)
        for f, v in ((fa - 1, 0.0), (fa, 3.2), (fb, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        t += period; k += 1
def magnetron(base, rot_z=0.0, glow=None):
    """procedural radar magnetron: finned copper cylinder + steel cap + antenna. base = floor point of its bottom. returns root empty."""
    root = bpy.data.objects.new("magnetron", None); s.collection.objects.link(root); root.location = base; root.rotation_euler.z = rot_z
    cu = mat("copper", (0.85, 0.42, 0.20), 0.28, 1.0); st = mat("steel", (0.55, 0.57, 0.60), 0.30, 1.0); bl = mat("magnet", (0.05, 0.05, 0.06), 0.4, 0.3)
    parts = [cyl((0, 0, 0.10), 0.12, 0.20, st, verts=48), cyl((0, 0, 0.27), 0.085, 0.14, cu, verts=48)]
    for i in range(9): parts.append(cyl((0, 0, 0.04 + i * 0.022), 0.205 - (0.0 if i % 2 == 0 else 0.015), 0.010, cu, verts=56))
    parts.append(cyl((0, 0, 0.38), 0.030, 0.10, st, verts=24)); parts.append(sph((0, 0, 0.44), 0.040, cu))
    for sx in (-1, 1): parts.append(box((sx * 0.165, 0, 0.12), (0.10, 0.10, 0.18), bl, bevel=0.012))
    for p in parts: p.parent = root
    return root
def popcorn_pile(cx, cy, cz, n=30, t0=0.0, gap=0.085, hop=0.22, spread=0.55, seed=5):
    """kernels pop one by one: scale 1->2.1, yellow->white, hop in an arc, land nearby. returns list."""
    rr = random.Random(seed); ker_m = mat("kernel", (0.85, 0.58, 0.10), 0.5); pc_m = mat("popped", (0.98, 0.95, 0.84), 0.7); pcs = []
    for i in range(n):
        ang = rr.uniform(0, 2 * math.pi); rad = 0.085 * math.sqrt(rr.random()); x0 = cx + rad * math.cos(ang); y0 = cy + rad * math.sin(ang)
        k = sph((x0, y0, cz + 0.020), 0.020, ker_m, (0.8, 0.8, 1.15), seg=12, rings=8)
        c = sph((x0, y0, cz + 0.020), 0.020, pc_m, (1.0, 0.9, 0.85), seg=14, rings=9); c.rotation_euler = (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3))
        tp = t0 + i * gap + rr.uniform(0, 0.03); fp = fr(tp); dur = 14
        tx = cx + rr.uniform(-spread, spread) * 0.5; ty = cy + rr.uniform(-spread, spread) * 0.5; hh = hop * rr.uniform(0.7, 1.3)
        key_scale(k, [(fp - 1, (0.8, 0.8, 1.15)), (fp, 0.001), (SHOT["S3"][1] + 1, 0.001)])
        k.scale = (0.8, 0.8, 1.15); k.keyframe_insert("scale", frame=1)
        key_scale(c, [(1, 0.001), (fp - 1, 0.001), (fp, 1.3), (fp + 3, 2.0), (fp + 6, 1.7), (SHOT["S3"][1] + 1, 1.7)])
        for j in range(dur + 1):
            u = j / dur; f = fp + j
            c.location = (x0 + (tx - x0) * u, y0 + (ty - y0) * u, cz + 0.022 + 4 * hh * u * (1 - u)); c.keyframe_insert("location", frame=f)
        c.location = (x0, y0, cz - 5); c.keyframe_insert("location", frame=1); c.location = (x0, y0, cz - 5); c.keyframe_insert("location", frame=fp - 1)
        pcs.append(c)
    return pcs
# =============================================================== S1 (x=0): candy bar melts in front of the magnetron
S1X = 0.0; TZ = 0.85
tbl1 = table(S1X, 0.0, 1.4, 0.9)
BX, BY = S1X + 0.02, -0.15
bar_root = bpy.data.objects.new("bar", None); s.collection.objects.link(bar_root); bar_root.location = (BX, BY, TZ)
choc = mat("chocolate", CHOC, 0.28); foil = mat("foil", (0.95, 0.72, 0.18), 0.22, 1.0); wrap = mat("wrapper", (0.80, 0.08, 0.06), 0.45)
base_b = box((0, 0, 0.025), (0.42, 0.20, 0.05), choc, bevel=0.008); base_b.parent = bar_root
sq = []
for ix in range(5):
    for iy in range(2):
        o = box(((ix - 2) * 0.078 - 0.03, (iy - 0.5) * 0.090, 0.062), (0.068, 0.078, 0.028), choc, bevel=0.008); o.parent = bar_root; sq.append((o, ix, iy))
wr = box((0.17, 0, 0.036), (0.10, 0.215, 0.058), wrap, bevel=0.006); wr.parent = bar_root
fl = box((0.115, 0, 0.036), (0.045, 0.21, 0.056), foil, bevel=0.004); fl.parent = bar_root
puddle = cyl((BX - 0.04, BY, TZ + 0.006), 0.30, 0.012, mat("puddle", CHOC, 0.12), verts=48)
tm = t_candy + 0.30; fm = fr(tm); fe = fr(tm + 1.3)
key_scale(puddle, [(1, (0.001, 0.001, 1)), (fm, (0.05, 0.05, 1)), (fe, (0.62, 0.50, 1))])
for o, ix, iy in sq:
    key_scale(o, [(fm - 1, (1, 1, 1)), (fe, (1.18, 1.15, 0.32))])
    p0 = o.location.copy(); o.keyframe_insert("location", frame=fm - 1); o.location = (p0.x * 1.28, p0.y * 1.7 + (0.01 if iy else -0.01), p0.z - 0.020); o.keyframe_insert("location", frame=fe)
key_scale(base_b, [(fm - 1, (1, 1, 1)), (fe, (1.10, 1.25, 0.45))])
glow_mats([choc], (fm, fm + 8, fe + 14), (1.0, 0.35, 0.06), peak=0.45)
mag1 = magnetron((S1X - 0.12, 0.34, TZ), rot_z=0.4)
wave_rings((S1X - 0.12, 0.34, TZ + 0.20), (0.18, -1.0, -0.12), 0.0, t_micro + 1.2, period=0.30, travel=0.50, size0=0.09, size1=0.27, life=0.85)
num("MELTED", "S1", t_candy + 0.25, hold=9.0, wf=0.60)
# =============================================================== S2 (x=20): Percy Spencer next to the magnetron, candy melts in his pocket
S2X = 20.0
STAND_H = 0.90
stand = z.block((S2X - 0.55, 0.0, STAND_H / 2), (0.55, 0.55, STAND_H), WOOD, tile=0.5)
mag2 = magnetron((S2X - 0.55, 0.0, STAND_H), rot_z=0.2)
wave_rings((S2X - 0.55, 0.0, STAND_H + 0.27), (1.0, -0.15, 0.0), T["spencer"]["start"] + 0.5, T["spencer"]["end"], period=0.38, travel=0.95, size0=0.16, size1=0.40, life=0.95)
hero = z.character(f"{A}/q_animatedmen/FBX/Male_Suit.fbx", "Idle", 1.8, N + 30)
BASEZ = hero.location.z; YAW = math.pi - hero["facing"]
MANPOS = {"S2": (S2X + 0.25, 0.0, math.radians(float(os.environ.get("MAN_FACE2", 225)))), "S6": (100.0 + 0.50, 0.0, math.radians(float(os.environ.get("MAN_FACE6", 250))))}   # value = WORLD direction the man looks (deg, 180 = -x, 270 = toward camera)
def man_update(scene, *args):
    f = scene.frame_current
    for sh, (x, y, face) in MANPOS.items():
        a, b = SHOT[sh]
        if a <= f <= b: hero.location = (x, y, BASEZ); hero.rotation_euler.z = YAW + (face - math.pi); return
    hero.location = (0, 0, -60)
bpy.app.handlers.frame_change_pre.append(man_update)
mx, my, mface = MANPOS["S2"]; fx, fy = math.cos(mface), math.sin(mface); lx, ly = -fy, fx          # front and left-hand directions of the man
PX, PY, PZ = mx + fx * 0.13 + lx * 0.13, my + fy * 0.13 + ly * 0.13, float(os.environ.get("POCKET_Z", 1.28))
cwr = box((PX, PY, PZ + 0.045), (0.050, 0.020, 0.095), wrap, rot=(0, 0, mface), bevel=0.004)          # candy bar peeking out of the pocket
cfo = box((PX, PY, PZ + 0.090), (0.050, 0.021, 0.022), foil, rot=(0, 0, mface), bevel=0.003)
pk = sph((PX, PY, PZ), 0.085, mat("stain", CHOC, 0.25), (1.0, 1.0, 0.8))
tt = t_melt; key_scale(pk, [(fr(tt) - 1, 0.001), (fr(tt) + 5, 1.4), (fr(tt) + 12, 1.0), (SHOT["S2"][1] + 1, 1.0)]); pk.scale = (0.001,) * 3
drip = sph((PX, PY, PZ - 0.06), 0.024, mat("drip", CHOC, 0.2), (0.8, 0.8, 2.6))
key_scale(drip, [(fr(tt) + 6, 0.001), (fr(tt) + 18, 1.0), (SHOT["S2"][1] + 1, 1.0)]); key_loc(drip, [(fr(tt) + 6, (PX, PY, PZ - 0.05)), (fr(tt) + 30, (PX, PY, PZ - 0.20))])
num("1945", "S2", t_year, hold=1.9, wf=0.55)
num("MAGNETRON", "S2", t_mag, hold=1.9, wf=0.62, color=ACC)
# =============================================================== S3 (x=40): DEMO, popcorn kernels pop near the magnetron
S3X = 40.0
tbl3 = table(S3X, 0.0, 1.5, 0.8)
mag3 = magnetron((S3X - 0.28, 0.0, TZ), rot_z=0.3)
wave_rings((S3X - 0.28, 0.0, TZ + 0.20), (1.0, -0.05, 0.0), T["pop"]["start"] - 0.05, T["pop"]["end"] + 0.1, period=0.30, travel=0.45, size0=0.09, size1=0.24, life=0.85)
pile = popcorn_pile(S3X + 0.12, 0.0, TZ, n=30, t0=t_pop + 0.15, gap=0.082, hop=0.20, spread=0.55)
num("POPCORN", "S3", t_pop, hold=2.4, wf=0.60)
# =============================================================== S4 (x=60): microwaves cook a hot dog
S4X = 60.0
tbl4 = table(S4X, 0.0, 1.7, 0.8)
mag4 = magnetron((S4X - 0.28, 0.0, TZ), rot_z=0.5)
wave_rings((S4X - 0.28, 0.0, TZ + 0.20), (1.0, 0.0, 0.0), T["waves"]["start"] - 0.05, T["waves"]["end"] + 0.1, period=0.30, travel=0.45, size0=0.10, size1=0.25, life=0.9)
plate = cyl((S4X + 0.20, 0.0, TZ + 0.007), 0.20, 0.014, mat("plate", (0.95, 0.95, 0.97), 0.2), verts=48)
dog_m = mat("dog", (0.80, 0.34, 0.28), 0.45); bun_m = mat("bun", (0.90, 0.68, 0.38), 0.7)
dog = cyl((S4X + 0.20, 0.0, TZ + 0.062), 0.034, 0.30, dog_m, rot=(0, math.radians(90), 0), verts=24); sph((S4X + 0.35, 0.0, TZ + 0.062), 0.034, dog_m).parent = dog
bun = cyl((S4X + 0.20, 0.0, TZ + 0.050), 0.052, 0.28, bun_m, rot=(0, math.radians(90), 0), verts=24)
bdsf = dog_m.node_tree.nodes["Principled BSDF"]; fc0, fc1 = fr(t_waves), fr(t_cook + 0.9)
for f, col, em in ((fc0, (0.80, 0.34, 0.28), 0.0), (fc1, (0.40, 0.12, 0.05), 0.35)):
    bdsf.inputs["Base Color"].default_value = (*col, 1); bdsf.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    bdsf.inputs["Emission Color"].default_value = (1.0, 0.30, 0.05, 1); bdsf.inputs["Emission Strength"].default_value = em; bdsf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
steam_m = mat("steam", (0.95, 0.96, 1.0), 0.9, emit=((0.95, 0.96, 1.0), 0.15))
for i in range(10):
    sx_, sy_ = S4X + 0.10 + 0.05 * (i % 4), -0.02 + 0.03 * (i % 3)
    st_ = sph((sx_, sy_, TZ + 0.12), 0.030, steam_m); t_s = t_cook + 0.1 + i * 0.16; f_s = fr(t_s)
    key_scale(st_, [(f_s - 1, 0.001), (f_s, 0.6), (f_s + 20, 2.6), (f_s + 26, 0.001)]); key_loc(st_, [(f_s, (sx_, sy_, TZ + 0.12)), (f_s + 26, (sx_ + 0.04, 0.02, TZ + 0.46))])
    st_.scale = (0.001,) * 3
num("MICROWAVES", "S4", t_waves, hold=1.9, wf=0.62, color=MICRO)
# =============================================================== S5 (x=80): the patent
S5X = 80.0
desk = z.block((S5X, 0.0, 0.40), (1.6, 1.0, 0.80), WOOD, tile=0.5)
paper_m = mat("paper", (0.97, 0.96, 0.92), 0.8); ink_m = mat("ink", (0.18, 0.20, 0.26), 0.7); blue_m = mat("hdr", (0.10, 0.25, 0.65), 0.6)
paper = box((0, 0, 0), (0.42, 0.56, 0.006), paper_m, bevel=0.002)
for j in range(9): b_ = box((0, 0.18 - j * 0.045, 0.006), (0.30 if j % 3 else 0.34, 0.012, 0.004), ink_m); b_.parent = paper
hd = box((0, 0.235, 0.007), (0.34, 0.040, 0.004), blue_m); hd.parent = paper
paper.location = (S5X + 1.4, 0.05, 0.828); paper.rotation_euler.z = math.radians(25)
tp = (SHOT["S5"][0] - 1) / FPS + 0.05                      # paper slides in at the very start of its shot, never an empty desk
key_loc(paper, [(fr(tp) - 1, (S5X + 1.4, 0.05, 0.828)), (fr(tp) + 10, (S5X + 0.0, 0.0, 0.828))])
for f, rz in ((fr(tp) - 1, 25), (fr(tp) + 10, 0)): paper.rotation_euler.z = math.radians(rz); paper.keyframe_insert("rotation_euler", frame=f)
stamp = wtext("PATENT", (S5X + 0.0, -0.06, 0.845), t_patent, hold=SHOT["S5"][1] / FPS - t_patent - 0.1, size=0.092, color=(0.9, 0.08, 0.05), rotz=math.radians(-10), rotx=0.0)
num("OCTOBER 1945", "S5", t_oct + 0.05, hold=1.8, wf=0.62, screen_y=0.84)
# =============================================================== S6 (x=100): the real vintage oven on a cabinet = fridge sized, next to the man
S6X = 100.0
PED_H = 1.15; PED_X = S6X - 0.45
cab_m = mat("cabinet", (0.86, 0.84, 0.78), 0.45); dark_m = mat("cabdoor", (0.30, 0.31, 0.34), 0.4, 0.3); steel_m = mat("cabsteel", (0.75, 0.77, 0.80), 0.25, 1.0)
box((PED_X, 0.0, PED_H / 2), (0.98, 0.78, PED_H), cab_m, bevel=0.02)
box((PED_X, -0.395, 0.58), (0.80, 0.012, 0.86), dark_m, bevel=0.004)
box((PED_X + 0.30, -0.412, 0.62), (0.03, 0.03, 0.40), steel_m, bevel=0.004)
mw = z.prop(z.ph_model("vintage_microwave")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(mw))
k_ = 0.96 / max(hi.x - lo.x, 1e-6); mw.scale = (k_,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(mw))
mw.location = Vector((PED_X - (lo.x + hi.x) / 2, 0.0 - (lo.y + hi.y) / 2, PED_H - lo.z)); MW_K = k_
key_scale(mw, [(fr(t_big) - 1, (MW_K,) * 3), (fr(t_big) + 4, (MW_K * 1.06,) * 3), (fr(t_big) + 10, (MW_K,) * 3)])
num("FRIDGE-SIZED", "S6", t_fridge, hold=1.9, wf=0.62)
# =============================================================== S7 (x=120): ninety percent of homes, windows light up (10 houses, 9 lit, 1 dark)
S7X = 120.0
pal = [(0.92, 0.55, 0.45), (0.55, 0.72, 0.90), (0.95, 0.85, 0.50), (0.60, 0.82, 0.62), (0.85, 0.62, 0.80), (0.95, 0.70, 0.40), (0.50, 0.65, 0.85), (0.90, 0.55, 0.55), (0.62, 0.85, 0.75), (0.95, 0.78, 0.55)]
roof_m = mat("roof", (0.30, 0.16, 0.12), 0.8); door_m = mat("door", (0.25, 0.14, 0.08), 0.6); lawn_m = mat("lawn", (0.26, 0.50, 0.20), 0.9)
ROWS, STEP = 5, 0.40
for r in range(ROWS): box((S7X, r * 1.3, (r * STEP + 0.05) / 2 - 0.02), (3.2, 1.22, r * STEP + 0.09), lawn_m)
HOUSES = [(r, c) for r in range(ROWS) for c in (-1, 1)]                                       # (row, column side)
DARK = (0, -1)                                                                                  # nearest-left house stays dark = the other 10 percent
order_lit = [h for h in sorted(HOUSES, key=lambda h: (-h[0], h[1])) if h != DARK]                # back row first, so the lights roll toward the camera
t_a, t_b = t_90 + 0.25, T["twist"]["end"] - 0.9
light_t = {h: t_a + i * (t_b - t_a) / len(order_lit) for i, h in enumerate(order_lit)}
for k, (r, c) in enumerate(HOUSES):
    x, y, zb = S7X + c * 0.72, r * 1.3, r * STEP + 0.05
    box((x, y, zb + 0.50), (0.95, 0.80, 1.00), mat(f"house{k}", pal[k], 0.75), bevel=0.015)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.72, radius2=0.0, depth=0.42, location=(x, y, zb + 1.21)); rf = bpy.context.object; rf.rotation_euler.z = math.radians(45); rf.scale = (1.0, 0.85, 1.0); rf.data.materials.append(roof_m)
    box((x + 0.28, y - 0.405, zb + 0.20), (0.20, 0.02, 0.36), door_m)
    wmat = mat(f"win{k}", (0.20, 0.25, 0.30), 0.2); box((x - 0.18, y - 0.405, zb + 0.58), (0.40, 0.02, 0.38), wmat)
    sc_ = mat(f"scr{k}", MICRO, 0.3, emit=(MICRO, 0.0)); scr = box((x - 0.18, y - 0.418, zb + 0.56), (0.20, 0.012, 0.13), sc_)
    if (r, c) in light_t:
        f_l = fr(light_t[(r, c)]); b_ = wmat.node_tree.nodes["Principled BSDF"]; sb = sc_.node_tree.nodes["Principled BSDF"]
        b_.inputs["Emission Color"].default_value = (1.0, 0.62, 0.20, 1)
        for f, v in ((f_l - 1, 0.0), (f_l + 4, 6.0), (f_l + 9, 4.0)): b_.inputs["Emission Strength"].default_value = v; b_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        for f, v in ((f_l - 1, 0.0), (f_l + 4, 3.5)): sb.inputs["Emission Strength"].default_value = v; sb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
num("90%", "S7", t_90, hold=9.0, wf=0.52, screen_y=0.76)
# ================= cameras (one per shot, bound by markers). NO shake.
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
CAMS = {}; CAMD = {}
def cam_shot(name, posf, aimf, lens=30, fstop=3.2):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam; CAMS[name] = cam; CAMD[name] = (Vector(posf(0.5, 0)) - Vector(aimf(0.5, 0))).length
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((S1X + 0.20, -1.60, 1.34), (S1X + 0.02, -1.30, 1.20)), mv((S1X - 0.04, 0.05, 0.96), (S1X - 0.03, 0.05, 0.95)), lens=32, fstop=5.0)
cam_shot("S2", mv((S2X - 0.30, -3.05, 1.50), (S2X + 0.0, -2.60, 1.52)), mv((S2X - 0.12, 0.0, 1.12), (S2X - 0.05, 0.0, 1.12), 0.9), lens=30, fstop=7.0)
cam_shot("S3", mv((S3X - 0.10, -1.60, 1.16), (S3X + 0.0, -1.40, 1.08)), mv((S3X - 0.06, 0.0, 1.00), (S3X - 0.02, 0.0, 0.99)), lens=30, fstop=7.0)
cam_shot("S4", mv((S4X - 0.10, -1.60, 1.16), (S4X + 0.0, -1.40, 1.08)), mv((S4X - 0.04, 0.0, 1.00), (S4X + 0.0, 0.0, 0.99)), lens=30, fstop=7.0)
cam_shot("S5", mv((S5X + 0.0, -0.80, 1.60), (S5X + 0.0, -0.62, 1.42)), mv((S5X, 0.0, 0.83), (S5X, 0.0, 0.83)), lens=35, fstop=8.0)
cam_shot("S6", mv((S6X - 0.12, -3.30, 1.15), (S6X + 0.02, -2.95, 1.20)), mv((S6X + 0.0, 0.0, 0.92), (S6X + 0.02, 0.0, 0.95), 0.9), lens=28, fstop=9.0)
cam_shot("S7", mv((S7X, -4.7, 6.1), (S7X, -4.2, 5.7)), mv((S7X, 3.2, 0.9), (S7X, 3.2, 0.9)), lens=42, fstop=14.0)
# ================= camera-parented 3D text (inside the frustum by construction)
from bpy_extras.object_utils import world_to_camera_view
def build_text(txt, shot, t_in, hold, wf, color, screen_y):
    cam = CAMS[shot]; depth = max(0.6, CAMD[shot] * 0.85); hold = max(hold, 0.5)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.bevel_depth = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]
    ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = wf / max(wid, 1e-6); ob["key_fit"] = fit
    m = bpy.data.materials.new("mt_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in); fh = f0 + int(hold * FPS)
    cu2 = bpy.data.curves.new("o_" + txt, "FONT"); cu2.body = txt; cu2.size = 0.2; cu2.extrude = 0.016; cu2.bevel_depth = 0.014; cu2.align_x = "CENTER"; cu2.align_y = "CENTER"   # dark outline copy just behind
    ob2 = bpy.data.objects.new("o_" + txt, cu2); s.collection.objects.link(ob2); ob2.parent = cam; ob2.location = (ob.location.x, ob.location.y, ob.location.z - 0.03 * fit)   # outline sits behind the letters by its own thickness
    m2 = bpy.data.materials.new("mo_" + txt); m2.use_nodes = True; nt2 = m2.node_tree; nt2.nodes.clear(); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (0.02, 0.02, 0.03, 1); e2.inputs["Strength"].default_value = 1.0
    o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); nt2.links.new(e2.outputs[0], o2.inputs[0]); cu2.materials.append(m2)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (fh, fit), (fh + 3, .001)):
        for t_ in (ob, ob2): t_.scale = (max(v, .001),) * 3; t_.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; ob2.scale = (.001,) * 3
for spec in PEND: build_text(*spec)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
