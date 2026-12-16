"""Short: Pringles can inventor Fredric Baur, buried in his own can. usage: short_pringles.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py). RULES v7: calm camera (no shake); demo shot S6 = a small brass urn drops into the tall can and the lid snaps on.
People lane: Quaternius man = the inventor (S2). Hero model: Poly Haven brass_vase_01 (CC0), used as the urn."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo13"); LOOK_ID = "L7-dawn-peach"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 1.7; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["stack"]["start"] - 0.10, "S4": T["patent"]["start"] - 0.10,
       "S5": T["died"]["start"] - 0.10, "S6": T["urn"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_buried = W_("hook", "buried", 1.3); t_can = W_("hook", "can", 2.0)
t_baur = W_("answer", ("fredric", "frederick", "fred"), 0.2); t_pringles = W_("answer", ("pringles", "pringle"), 1.4)
t_year = W_("stack", ("nineteen", "1966"), 0.3); t_stack = W_("stack", "stack", 3.6); t_unbroken = W_("stack", ("unbroken", "broken"), 4.4)
t_patent = W_("patent", "patent", 1.0); t_1970 = W_("patent", ("nineteen", "1970"), 1.6)
t_died = W_("died", "died", 0.6); t_2008 = W_("died", ("two", "2008"), 1.0); t_request = W_("died", "request", 3.2)
t_ashes = W_("urn", "ashes", 1.4); t_incan = W_("urn", "can", 2.2)
t_bought = W_("twist", "bought", 0.4); t_drug = W_("twist", ("drugstore", "drug"), 1.2); t_funeral = W_("twist", "funeral", 2.6)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_buried, t_pringles, t_stack, t_patent, t_2008, t_ashes, t_drug]; NU = [t_buried, t_baur, t_year, t_patent, t_2008, t_incan, t_drug]
    ZM = [[t_buried, 0.18, 1.20], [t_baur, 0.16, 1.12], [t_year, 0.16, 1.12], [t_patent, 0.16, 1.14], [t_2008, 0.16, 1.10], [t_drug, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_pringles.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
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
def box(loc, size, material, rot=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def cyl(loc, r, h, material, rot=(0, 0, 0), verts=40, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def sph(loc, r, material, scale=(1, 1, 1), seg=24, rings=14, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc); o = bpy.context.object; o.scale = scale; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def torus(loc, R, r, material, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=10, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def lamp(loc, energy, color=(1, 1, 1), size=0.6):
    ld = bpy.data.lights.new("lamp", "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    lo = bpy.data.objects.new("lamp", ld); s.collection.objects.link(lo); lo.location = loc; return lo
def aim_at(ob, target):
    ob.rotation_euler = (Vector(target) - Vector(ob.location)).to_track_quat("-Z", "Y").to_euler()
PEND = []
def num(txt, shot, t_in, hold=1.6, wf=0.6, color=NUMC, screen_y=0.80):
    """3D text parented to the shot camera (cannot drift out of frame). Built after the cameras exist. wf = target width as a fraction of the frame (<= 0.62 so the 1.25x pop stays < 0.78)."""
    hold = min(hold, (SHOT[shot][1] - fr(t_in)) / FPS - 0.10); PEND.append((txt, shot, t_in, hold, wf, color, screen_y))
def key_scale(ob, pairs):
    for f, k in pairs:
        ob.scale = k if isinstance(k, tuple) else (k,) * 3; ob.keyframe_insert("scale", frame=f)
def key_loc(ob, pairs):
    for f, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=f)
def glow(m, frames, color, peak=0.9):
    f0, f1, f2 = frames; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
        b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def pop(ob, t, k=1.0, over=1.18):
    f = fr(t); key_scale(ob, [(f - 1, 0.001), (f + 3, k * over), (f + 6, k)]); ob.scale = (0.001,) * 3
def table(cx, cy, w=1.4, d=0.8, h=0.85, material=None):
    m = material or TBL
    box((cx, cy, h - 0.03), (w, d, 0.06), m, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1): box((cx + sx * (w / 2 - 0.05), cy + sy * (d / 2 - 0.05), (h - 0.06) / 2), (0.07, 0.07, h - 0.06), m)
def astro(loc, yaw=0.0, k=1.0, name="a", parent=None):
    r = bpy.data.objects.new("astro_" + name, None); s.collection.objects.link(r); r.location = loc; r.rotation_euler.z = yaw; r.scale = (k,) * 3
    wh = mat("suit", (0.93, 0.93, 0.95), 0.55); gold = mat("visor", (0.95, 0.70, 0.18), 0.12, 1.0); gr = mat("suitgrey", (0.55, 0.56, 0.60), 0.5)
    cyl((0, 0, 0.62), 0.15, 0.52, wh, parent=r); sph((0, 0, 0.90), 0.15, wh, (1, 1, 0.7), parent=r); sph((0, 0, 1.08), 0.145, wh, parent=r)
    sph((0, -0.085, 1.09), 0.11, gold, (1, 0.7, 0.9), parent=r); box((0, 0.17, 0.78), (0.26, 0.12, 0.34), gr, bevel=0.02, parent=r)
    for sx in (-1, 1):
        cyl((sx * 0.07, 0, 0.18), 0.06, 0.36, wh, parent=r); cyl((sx * 0.21, 0, 0.74), 0.05, 0.40, wh, parent=r)
    r.parent = parent; return r
def square_filter(parent, name, size=0.34, depth=0.34):
    """square CO2 canister: grey body + dark frame + 3 ribs on the face. its square face looks along local -x? no: axis = local +x (insertion direction)"""
    grey = mat("canister" + name, (0.60, 0.63, 0.68), 0.45, 0.6); dark = mat("cframe" + name, (0.08, 0.09, 0.10), 0.5, 0.2); lab = mat("clabel" + name, (0.95, 0.75, 0.10), 0.5)
    box((0, 0, 0), (depth, size, size), grey, bevel=0.012, parent=parent)
    box((-depth / 2 - 0.004, 0, 0), (0.016, size * 0.92, size * 0.92), dark, bevel=0.004, parent=parent)
    box((-depth / 2 - 0.012, 0, size * 0.28), (0.012, size * 0.9, size * 0.07), lab, parent=parent)
    box((0, -size / 2 - 0.004, 0.0), (depth * 0.86, 0.010, size * 0.30), lab, parent=parent); box((0, -size / 2 - 0.008, 0.0), (depth * 0.5, 0.008, size * 0.10), dark, parent=parent)
    for j in (-1, 0, 1): box((-depth / 2 - 0.012, 0, j * size * 0.12 - size * 0.02), (0.010, size * 0.78, 0.018), grey, parent=parent)
# =============================================================== palette + props
TBL = mat("woodtable", (0.42, 0.30, 0.20), 0.5, 0.0)
RED = mat("canred", (0.72, 0.04, 0.06), 0.40, 0.0); CREAM = mat("cancream", (0.95, 0.90, 0.78), 0.5); STEEL = mat("steel", (0.75, 0.77, 0.80), 0.3, 1.0); LID = mat("lidred", (0.55, 0.03, 0.05), 0.5)
STONE = mat("granite", (0.62, 0.62, 0.65), 0.55); PAPER = mat("paper", (0.97, 0.95, 0.88), 0.8); INK = mat("ink", (0.08, 0.09, 0.12), 0.6); STAMP = mat("stampred", (0.85, 0.08, 0.10), 0.5, emit=((0.9, 0.1, 0.1), 0.35))
CHIP = mat("chip", (0.86, 0.60, 0.20), 0.55); GLASS = mat("tubeglass", (0.85, 0.92, 1.0), 0.05)
gb = GLASS.node_tree.nodes["Principled BSDF"]; gb.inputs["Alpha"].default_value = 0.30
def can(loc, k=1.0, name="can", with_lid=True, parent=None):
    r = bpy.data.objects.new("can_" + name, None); s.collection.objects.link(r); r.location = loc; r.scale = (k,) * 3; r.parent = parent
    cyl((0, 0, 0.21), 0.14, 0.42, RED, parent=r); cyl((0, 0, 0.005), 0.145, 0.015, STEEL, parent=r)
    cyl((0, 0, 0.26), 0.1415, 0.10, CREAM, verts=48, parent=r)
    cyl((0, 0, 0.422), 0.128, 0.004, INK, parent=r)
    lid = None
    if with_lid:
        lid = bpy.data.objects.new("lid_" + name, None); s.collection.objects.link(lid); lid.parent = r; lid.location = (0, 0, 0.43)
        cyl((0, 0, 0.012), 0.147, 0.024, LID, parent=lid); torus((0, 0, 0.026), 0.138, 0.007, LID, parent=lid)
    return r, lid
def headstone(loc, k=1.0, parent=None):
    r = bpy.data.objects.new("stone", None); s.collection.objects.link(r); r.location = loc; r.scale = (k,) * 3
    box((0, 0, 0.45), (0.80, 0.14, 0.90), STONE, bevel=0.02, parent=r); cyl((0, 0, 0.90), 0.40, 0.13, STONE, rot=(math.radians(90), 0, 0), verts=40, parent=r)
    box((0, 0, 0.02), (1.0, 0.40, 0.04), STONE, bevel=0.01, parent=r); return r
def saddle_chip(loc, parent=None):
    c = sph(loc, 0.14, CHIP, (1.0, 0.72, 0.085), seg=24, rings=12, parent=parent)
    md = c.modifiers.new("bend", "SIMPLE_DEFORM"); md.deform_method = "BEND"; md.angle = math.radians(80); md.deform_axis = "X"
    return c
def dawn_lamp(loc, e=260):
    return lamp(loc, e, (1.0, 0.88, 0.78), 1.2)
# =============================================================== S1 (x=0): the can beside a headstone
S1X = 0.0
headstone((S1X, 0.55, 0.0), 1.0)
c1, l1 = can((S1X, -0.05, 0.0), 1.15, "s1")
for f, rz in ((1, -18), (SHOT["S1"][1] + 1, 24)): c1.rotation_euler.z = math.radians(rz); c1.keyframe_insert("rotation_euler", frame=f)
RIM2 = mat("rim2", ACC, 0.3, emit=(ACC, 1.2)); ring1 = torus((S1X, -0.05, 0.02), 0.28, 0.012, RIM2, rot=(0, 0, 0))
glow(RIM2, (fr(t_can), fr(t_can) + 6, fr(t_can) + 40), ACC, peak=3.5)
for dx, dz in ((-0.55, 0.06), (0.60, 0.10)):
    fl = z.prop(z.ph_model("flower_gazania")); bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(fl))
    fl.scale = (0.9 / max(hi_.z - lo_.z, 1e-6) * 0.45,) * 3; fl.location = (S1X + dx, 0.28, 0.0 - lo_.z * 0.0)
dawn_lamp((S1X + 0.9, -1.6, 2.2), 280)
num("BURIED", "S1", t_buried - 0.05, hold=9.0, wf=0.58, color=ACC)
# =============================================================== S2 (x=20): the inventor behind a table with a can
S2X = 20.0
table(S2X, 0.0, 1.3, 0.7)
TZ = 0.85
c2, l2 = can((S2X, -0.02, TZ), 1.0, "s2")
hero = z.character(f"{A}/q_animatedmen/FBX/Male_Suit.fbx", "Idle", 1.8, N + 30)
BASEZ = hero.location.z; YAW = math.pi - hero["facing"]
MANPOS = {"S2": (S2X + 0.55, 0.50, math.radians(float(os.environ.get("MAN_FACE2", 255))))}
def man_update(scene, *args):
    f = scene.frame_current
    for sh, (x, y, face) in MANPOS.items():
        a, b = SHOT[sh]
        if a <= f <= b: hero.location = (x, y, BASEZ); hero.rotation_euler.z = YAW + (face - math.pi); return
    hero.location = (0, 0, -60)
bpy.app.handlers.frame_change_pre.append(man_update)
glow(RIM2, (fr(t_pringles), fr(t_pringles) + 6, fr(t_pringles) + 30), ACC, peak=0.0)
c2.scale = (1.0, 1.0, 1.0); key_scale(c2, [(1, 1.0), (fr(t_pringles) - 1, 1.0), (fr(t_pringles) + 3, 1.14), (fr(t_pringles) + 9, 1.0)])
dawn_lamp((S2X + 0.4, -1.7, 2.4), 300); lamp((S2X - 0.9, 0.9, 2.0), 90, tuple(ACC), 0.6)
num("FREDRIC BAUR", "S2", t_baur - 0.05, hold=max(1.0, t_pringles - t_baur - 0.1), wf=0.62, color=ACC); num("PRINGLES", "S2", t_pringles - 0.05, hold=2.0, wf=0.55, color=(1.0, 0.35, 0.25))
# =============================================================== S3 (x=40): chips drop into the tube and stack unbroken
S3X = 40.0
box((S3X, 0.7, 1.0), (2.0, 0.08, 2.0), mat("backwall", (0.18, 0.36, 0.42), 0.7), bevel=0.01); box((S3X, 0.0, 0.01), (2.0, 1.4, 0.02), mat("floor3", (0.35, 0.28, 0.22), 0.6))
for k_ in range(8):
    ang = k_ * math.pi / 4; cyl((S3X + 0.158 * math.cos(ang), 0.158 * math.sin(ang), 0.50), 0.007, 1.0, STEEL, verts=12)
for zz_ in (0.03, 0.40, 0.80, 1.0): torus((S3X, 0.0, zz_), 0.158, 0.007, STEEL)
cyl((S3X, 0.0, 0.01), 0.17, 0.03, STEEL, verts=48)
chips3 = []; nchip = 12; f_s = fr(t_stack) - 6
for i in range(nchip):
    ch = saddle_chip((S3X, 0.0, 1.75), None); chips3.append(ch); fd = f_s + i * 7; zt = 0.05 + i * 0.045
    for f, zz in ((1, 1.75), (fd, 1.75), (fd + 6, zt + 0.02), (fd + 8, zt)): ch.location = (S3X, 0.0, zz); ch.keyframe_insert("location", frame=f)
dawn_lamp((S3X + 0.3, -1.7, 2.4), 260)
num("1966", "S3", t_year - 0.05, hold=max(1.0, t_stack - t_year - 0.25), wf=0.45, color=ACC); num("UNBROKEN", "S3", t_unbroken - 0.05, hold=9.0, wf=0.58, color=(1.0, 0.75, 0.2))
# =============================================================== S4 (x=60): the patent, stamped
S4X = 60.0
box((S4X, 0.5, 1.0), (1.9, 0.06, 2.0), mat("wall4", (0.30, 0.34, 0.45), 0.6))
box((S4X, 0.30, 1.12), (0.80, 0.012, 1.05), PAPER, bevel=0.004)
for j in range(7): box((S4X - 0.04, 0.29, 1.52 - j * 0.052), (0.55 if j else 0.45, 0.004, 0.018), INK)
cyl((S4X - 0.18, 0.285, 0.95), 0.10, 0.004, RED, rot=(math.radians(90), 0, 0), verts=32)
for j in range(3): box((S4X + 0.12, 0.29, 0.93 - j * 0.05), (0.30, 0.004, 0.014), INK)
mark = bpy.data.objects.new("approved", None); s.collection.objects.link(mark); mark.location = (S4X + 0.12, 0.275, 0.80); mark.rotation_euler.y = math.radians(-8)
box((0, 0, 0.14), (0.36, 0.008, 0.020), STAMP, parent=mark); box((0, 0, -0.14), (0.36, 0.008, 0.020), STAMP, parent=mark); box((-0.18, 0, 0), (0.020, 0.008, 0.30), STAMP, parent=mark); box((0.18, 0, 0), (0.020, 0.008, 0.30), STAMP, parent=mark)
for j in range(2): box((0, 0, 0.04 - j * 0.08), (0.28, 0.008, 0.028), STAMP, parent=mark)
fm = fr(t_patent); key_scale(mark, [(fm - 1, 0.001), (fm + 1, 0.001), (fm + 4, 1.0)]); mark.scale = (0.001,) * 3
stampob = bpy.data.objects.new("stamper", None); s.collection.objects.link(stampob)
cyl((0, 0, 0.12), 0.03, 0.14, mat("woodh", (0.35, 0.2, 0.1), 0.6), parent=stampob); box((0, 0, 0.03), (0.34, 0.14, 0.05), INK, bevel=0.006, parent=stampob)
for f, p in ((1, (S4X + 0.12, 0.10, 2.0)), (fm - 7, (S4X + 0.12, 0.10, 1.35)), (fm - 1, (S4X + 0.12, 0.26, 0.82)), (fm + 1, (S4X + 0.12, 0.26, 0.80)), (fm + 8, (S4X + 0.12, 0.26, 1.2)), (fm + 16, (S4X + 0.12, 0.10, 2.0))): stampob.location = p; stampob.keyframe_insert("location", frame=f)
stampob.rotation_euler.x = math.radians(90)
dawn_lamp((S4X + 0.3, -1.6, 2.3), 280)
num("PATENT", "S4", t_patent - 0.05, hold=max(0.6, min(1.3, t_1970 - t_patent - 0.15)), wf=0.55, color=STAMP.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]); num("1970", "S4", t_1970 - 0.05, hold=9.0, wf=0.45, color=ACC)
# =============================================================== S5 (x=80): the headstone at dawn, the can, flowers
S5X = 80.0
headstone((S5X, 0.55, 0.0), 1.15); c5, l5 = can((S5X, -0.10, 0.0), 1.15, "s5")
for dx in (-0.7, -0.45, 0.55, 0.80):
    fl = z.prop(z.ph_model("flower_gazania")); bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(fl))
    fl.scale = (0.45 / max(hi_.z - lo_.z, 1e-6),) * 3; fl.location = (S5X + dx, 0.15 + 0.1 * (dx > 0), 0.0)
dawn_lamp((S5X + 0.6, -1.7, 1.8), 220)
num("2008", "S5", t_2008 - 0.05, hold=9.0, wf=0.40, color=ACC)
# =============================================================== S6 (x=100): DEMO. the lid lifts, the urn goes in, the lid snaps shut
S6X = 100.0
table(S6X, 0.0, 1.2, 0.8)
c6, l6 = can((S6X, 0.0, TZ), 1.5, "s6")
urn = z.prop(z.ph_model("brass_vase_01")); bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(urn))
ku = 0.26 / max(hi_.z - lo_.z, 1e-6); urn.scale = (ku,) * 3; bpy.context.view_layer.update(); lo_, hi_ = z._world_bounds(z._descendants(urn))
UH = hi_.z - lo_.z; ux = S6X - (lo_.x + hi_.x) / 2; uy = 0.0 - (lo_.y + hi_.y) / 2
def urn_at(zbase): urn.location = (ux, uy, zbase - lo_.z)
CZ = TZ + 0.42 * 1.5
f0 = fr(T["urn"]["start"]); fa = fr(t_ashes); fl_ = fa + 22
l6.location = (0, 0, 0.43)
for f, zz in ((1, 0.43), (f0 + 4, 0.43), (f0 + 14, 0.43 + 0.45), (fl_ + 10, 0.43 + 0.45), (fl_ + 22, 0.43)): l6.location = (0, 0, zz / 1.0); l6.keyframe_insert("location", frame=f)
for f, zb in ((1, CZ + 0.80), (f0 + 14, CZ + 0.80), (fa, CZ + 0.50), (fa + 14, CZ + 0.02), (fa + 22, CZ - UH - 0.02)): urn_at(zb); urn.keyframe_insert("location", frame=f)
urn_at(CZ + 0.80)
glow(RIM2, (fr(t_incan), fr(t_incan) + 6, fr(t_incan) + 40), ACC, peak=0.0)
ring6 = torus((S6X, 0.0, TZ + 0.02), 0.26, 0.012, mat("rim6", ACC, 0.3, emit=(ACC, 1.2)), rot=(0, 0, 0))
dawn_lamp((S6X + 0.3, -1.7, 2.6), 300); dawn_lamp((S6X - 0.5, -0.6, 2.4), 120)
num("IN THE CAN", "S6", t_incan - 0.30, hold=9.0, wf=0.60, color=ACC)
# =============================================================== S7 (x=120): the drugstore shelf, one can goes into the basket
S7X = 120.0
box((S7X, 0.8, 1.0), (3.0, 0.08, 2.4), mat("wall7", (0.80, 0.86, 0.80), 0.7)); box((S7X, 0.0, 0.01), (3.0, 3.0, 0.02), mat("floor7", (0.55, 0.52, 0.48), 0.5))
for zz in (0.70, 1.15, 1.60):
    box((S7X, 0.55, zz - 0.01), (2.2, 0.45, 0.04), mat("shelf", (0.85, 0.85, 0.88), 0.4, 0.3), bevel=0.005)
    for j in range(8):
        if zz == 1.15 and j == 3: continue
        can((S7X - 0.95 + j * 0.27, 0.52, zz + 0.01), 0.55, f"sh{int(zz*100)}{j}", with_lid=True)
pick, pl = can((S7X - 0.95 + 3 * 0.27, 0.52, 1.16), 0.55, "pick")
box((S7X + 0.0, -0.45, 0.55), (0.55, 0.38, 0.04), mat("basketbase", (0.1, 0.2, 0.7), 0.4), bevel=0.01)
for sy, sx in ((1, 0), (-1, 0)): box((S7X, -0.45 + sy * 0.19, 0.64), (0.55, 0.02, 0.18), mat("basketside", (0.1, 0.2, 0.7), 0.4))
for sx in (-1, 1): box((S7X + sx * 0.275, -0.45, 0.64), (0.02, 0.38, 0.18), mat("basketside2", (0.1, 0.2, 0.7), 0.4))
fb = fr(t_bought)
for f, p in ((1, (S7X - 0.95 + 3 * 0.27, 0.52, 1.16)), (fb, (S7X - 0.95 + 3 * 0.27, 0.52, 1.16)), (fb + 8, (S7X - 0.30, 0.20, 1.55)), (fb + 18, (S7X - 0.05, -0.25, 1.15)), (fb + 28, (S7X, -0.45, 0.74)), (fb + 34, (S7X, -0.45, 0.68)), (fb + 38, (S7X, -0.45, 0.70))): pick.location = p; pick.keyframe_insert("location", frame=f)
for f, r in ((fb, 0), (fb + 12, -25), (fb + 28, 0)): pick.rotation_euler.y = math.radians(r); pick.keyframe_insert("rotation_euler", frame=f)
dawn_lamp((S7X + 0.2, -1.8, 2.6), 380); lamp((S7X + 0.6, 0.2, 2.2), 160, (0.9, 1.0, 0.95), 1.0)
num("DRUGSTORE", "S7", t_drug - 0.05, hold=max(0.8, t_funeral - t_drug - 0.15), wf=0.58, color=ACC); num("FUNERAL HOME", "S7", t_funeral - 0.05, hold=9.0, wf=0.60, color=(1.0, 0.78, 0.55))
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
cam_shot("S1", mv((S1X + 0.35, -2.55, 0.95), (S1X + 0.15, -2.15, 0.90)), mv((S1X, 0.2, 0.62), (S1X, 0.2, 0.68)), lens=32, fstop=7.0)
cam_shot("S2", mv((S2X - 0.05, -2.15, 1.35), (S2X + 0.10, -1.85, 1.30)), mv((S2X + 0.25, 0.3, 1.12), (S2X + 0.25, 0.3, 1.08), 0.9), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X + 0.0, -2.9, 1.20), (S3X + 0.0, -2.5, 1.15)), mv((S3X, 0.0, 0.92), (S3X, 0.0, 0.90)), lens=30, fstop=9.0)
cam_shot("S4", mv((S4X + 0.05, -1.9, 1.20), (S4X + 0.02, -1.6, 1.15)), mv((S4X, 0.3, 1.08), (S4X, 0.3, 1.05)), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X + 0.25, -2.7, 0.90), (S5X + 0.05, -2.25, 0.88)), mv((S5X, 0.2, 0.68), (S5X, 0.2, 0.72)), lens=32, fstop=7.0)
cam_shot("S6", mv((S6X + 0.15, -2.2, 1.85), (S6X + 0.05, -1.95, 1.80)), mv((S6X, 0.0, 1.35), (S6X, 0.0, 1.30)), lens=30, fstop=9.0)
cam_shot("S7", mv((S7X - 0.10, -2.9, 1.25), (S7X, -2.55, 1.20)), mv((S7X, 0.1, 1.05), (S7X, 0.1, 1.05)), lens=30, fstop=9.0)
# ================= camera-parented 3D text (inside the frustum by construction)
from bpy_extras.object_utils import world_to_camera_view
def build_text(txt, shot, t_in, hold, wf, color, screen_y):
    cam = CAMS[shot]; depth = max(0.45, CAMD[shot] * 0.45); hold = max(hold, 0.5)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.bevel_depth = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]
    ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = wf / max(wid, 1e-6); ob["key_fit"] = fit
    m = bpy.data.materials.new("mt_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in); fh = f0 + int(hold * FPS)
    cu2 = bpy.data.curves.new("o_" + txt, "FONT"); cu2.body = txt; cu2.size = 0.2; cu2.extrude = 0.016; cu2.bevel_depth = 0.014; cu2.align_x = "CENTER"; cu2.align_y = "CENTER"
    ob2 = bpy.data.objects.new("o_" + txt, cu2); s.collection.objects.link(ob2); ob2.parent = cam; ob2.location = (ob.location.x, ob.location.y, ob.location.z - 0.03 * fit)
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
