"""Short: why are tires black (PLAYBOOK v9 test: question hook, 14 shots, loop ending). usage: short_tyre.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Object lane (group A), look L4-sunset-gold. Calm camera, no shake. Demo shot S9: pale tire wears down, black tire holds, bars 1x vs 10x. Hero: Poly Haven old_tyre (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo18"); LOOK_ID = "L4-sunset-gold"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
t_basic = W_("answer", "basically", 1.1); t_soot = W_("answer", "soot", 1.6); t_carbon = W_("answer", "carbon", 0.0); t_makes = W_("answer", "makes", 2.0); t_tough = W_("answer", "tough", 2.6)
t_off = W_("pale", ("offwhite", "off"), 1.0); t_early = W_("pale", "early", 1.6); t_white1 = W_("pale", "white", 2.4)
t_five = W_("miles", "five", 1.2); t_miles = W_("miles", "miles", 2.0)
t_mixing = W_("mix", "mixing", 0.0); t_soot2 = W_("mix", "soot", 0.7); t_boost = W_("mix", "boosted", 1.0); t_wear = W_("mix", "wear", 1.4); t_ten = W_("mix", "tenfold", 2.4)
t_heat = W_("heat", "heat", 0.8); t_tread = W_("heat", "tread", 1.5); t_blocks = W_("heat", "blocks", 2.2); t_sun = W_("heat", "sunlight", 2.7)
t_thirty = W_("share", "thirty", 1.0); t_cb = W_("share", "carbon", 2.0)
t_wall = W_("twist", "whitewalls", 0.0); t_nosoot = W_("twist", "soot", 1.9); t_would = W_("twist", "would", 2.6); t_white2 = W_("twist", "white", 4.0)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": t_basic - 0.10, "S4": t_makes - 0.10, "S5": T["pale"]["start"] - 0.10, "S6": t_early - 0.10,
       "S7": T["miles"]["start"] - 0.10, "S8": T["mix"]["start"] - 0.10, "S9": t_boost - 0.10, "S10": T["heat"]["start"] - 0.10, "S11": t_blocks - 0.10,
       "S12": T["share"]["start"] - 0.10, "S13": t_wall - 0.10, "S14": t_would - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_carbon, t_off, t_five, t_ten, t_heat, t_thirty, t_nosoot]; NU = [t_five, t_ten, t_thirty]
    ZM = [[t_carbon, 0.16, 1.12], [t_five, 0.16, 1.12], [t_ten, 0.18, 1.14], [t_heat, 0.16, 1.12], [t_thirty, 0.16, 1.12], [t_nosoot, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_tyre.json", "w")); sys.exit()

import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 250)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"] * float(os.environ.get("SUN_K", 0.85)), color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("asphalt_02"), size=700, tile=105)
_gm = floor.data.materials[0].node_tree; _gb = next(n for n in _gm.nodes if n.type == "BSDF_PRINCIPLED"); _gl = _gb.inputs["Base Color"].links
if _gl:
    _mul = _gm.nodes.new("ShaderNodeMixRGB"); _mul.blend_type = "MULTIPLY"; _mul.inputs[0].default_value = 1.0; _mul.inputs[2].default_value = (0.42, 0.42, 0.44, 1)
    _gm.links.new(_gl[0].from_socket, _mul.inputs[1]); _gm.links.new(_mul.outputs[0], _gb.inputs["Base Color"])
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
_lamp = lamp
LK = float(os.environ.get("LAMP_K", 0.45))
def lamp(loc, energy, color=(1, 1, 1), size=0.6): return _lamp(loc, energy * LK, color, size)

# =============================================================== helpers for this short
ASPH = mat("asph", (0.10, 0.10, 0.11), 0.9); CREAM = mat("cream", (0.90, 0.84, 0.68), 0.55); SOOTM = mat("soot", (0.015, 0.015, 0.017), 0.95)
GREYM = mat("grey", (0.55, 0.56, 0.58), 0.6); WHITEM = mat("whitering", (0.95, 0.95, 0.93), 0.5, emit=((1.0, 1.0, 0.95), 0.0))
RUBB = mat("rubber_raw", (0.80, 0.66, 0.42), 0.5); ORANGE = (1.0, 0.45, 0.05); CREAM_RGB = (0.88, 0.83, 0.70)
TY = {"n": 0}
def make_whitable(m):
    """insert a Mix node after the texture so the tire can fade cream <-> original."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MIX"
    mix.inputs[2].default_value = (*CREAM_RGB, 1)
    dk = nt.nodes.new("ShaderNodeMixRGB"); dk.blend_type = "MIX"; dk.inputs[0].default_value = 0.95; dk.inputs[2].default_value = (0.006, 0.006, 0.008, 1)
    lk = b.inputs["Base Color"].links
    if lk: src = lk[0].from_socket; nt.links.new(src, dk.inputs[1])
    else: dk.inputs[1].default_value = tuple(b.inputs["Base Color"].default_value)
    nt.links.new(dk.outputs[0], mix.inputs[1])
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs: b.inputs[nm].default_value = 0.10; break
    b.inputs["Roughness"].default_value = max(b.inputs["Roughness"].default_value, 0.85) if not b.inputs["Roughness"].links else b.inputs["Roughness"].default_value
    nt.links.new(mix.outputs[0], b.inputs["Base Color"]); mix.inputs[0].default_value = 0.0; return mix
def key_white(mixes, pairs):
    for mx in mixes:
        for f, v in pairs: mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert("default_value", frame=f)
def tyre(loc, yaw=0.0, D=0.70, name="t", white=0.0):
    """real Poly Haven old_tyre. returns pivot (ground point), hub (centre, spin about local Y), mats list (own copies), mix nodes."""
    h = z.prop(z.ph_model("old_tyre")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    kk = D / max(hi.x - lo.x, hi.z - lo.z); h.scale = (kk,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    cen = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2)); R = D / 2
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); hub = bpy.data.objects.new("hub_" + name, None); s.collection.objects.link(hub)
    hub.parent = pv; hub.location = (0, 0, R); h.parent = hub; h.location = -cen; pv.location = loc; pv.rotation_euler.z = yaw
    ms = own_mats(h); mixes = [make_whitable(m) for m in ms]
    for mx in mixes: mx.inputs[0].default_value = white
    return pv, hub, ms, mixes, R
def spin(hub, frames_angles):
    for f, a in frames_angles: hub.rotation_euler = (0, a, 0); hub.keyframe_insert("rotation_euler", frame=f)
def lights(X, key=520, rim=70, kz=1.5):
    lamp((X + 0.7, -1.6, kz), key, (1.0, 0.92, 0.80), 1.0); lamp((X - 1.2, 0.9, 1.7), rim, tuple(ACC), 0.6)
def soot_drop(cx, cy, t0, t1, n, pile_r=0.22, pile_h=0.16, seed=1, zstart=1.4, size=0.02):
    """black particles that fall and settle in a cone pile"""
    rr = random.Random(seed); dur_f = 9
    for i in range(n):
        ang = rr.uniform(0, 6.283); r = pile_r * (rr.random() ** 0.6); zz = pile_h * max(0.0, 1 - r / pile_r) + 0.012
        x1, y1 = cx + r * math.cos(ang), cy + r * math.sin(ang); f0 = fr(t0 + (t1 - t0) * (i / n) ** 1.3)
        p = sph((x1 + rr.uniform(-0.04, 0.04), y1, zstart), size * rr.uniform(0.8, 1.5), SOOTM, seg=10, rings=7)
        for f, loc, sc in ((f0 - 1, (x1, y1, zstart), 0.001), (f0, (x1, y1, zstart), 1.0), (f0 + dur_f, (x1, y1, zz), 1.0)):
            p.location = loc; p.scale = (sc,) * 3; p.keyframe_insert("location", frame=f); p.keyframe_insert("scale", frame=f)
# =============================================================== S1 (x=0): black tire hero, loop start/end
S1X = 0.0
p1, hb1, m1, x1, R1 = tyre((S1X, 0.0, 0.0), yaw=math.radians(-48), D=0.72, name="s1")
# S1 glow removed: it turned the hook tire amber on the first frame
Y0, Y1 = math.radians(-48), math.radians(-30)
for f, a in ((1, Y0), (SHOT["S1"][1] + 1, Y1), (SHOT["S14"][0], Y1), (N + 1, Y0)): p1.rotation_euler.z = a; p1.keyframe_insert("rotation_euler", frame=f)
lights(S1X); num("WHY BLACK?", "S1", 0.02, hold=1.1, wf=0.62, color=(1.0, 0.85, 0.10))
# =============================================================== S2 (x=20): carbon black, tread close-up
S2X = 20.0
p2, hb2, m2, x2, R2 = tyre((S2X, 0.0, 0.0), yaw=math.radians(-72), D=0.72, name="s2")
spin(hb2, [(SHOT["S2"][0], 0.0), (SHOT["S2"][1] + 1, 1.1)])
lights(S2X); num("CARBON BLACK", "S2", t_carbon - 0.05, hold=max(0.6, t_soot - t_carbon - 0.1), wf=0.62, color=(1.0, 0.62, 0.08))
# =============================================================== S3 (x=40): soot pile
S3X = 40.0
soot_drop(S3X, 0.0, t_basic - 0.05, t_soot + 0.25, 110, pile_r=0.36, pile_h=0.26, seed=2, zstart=1.2, size=0.030)
lights(S3X, key=420); num("SOOT", "S3", t_soot - 0.05, hold=9.0, wf=0.46, color=(0.92, 0.92, 0.95))
# =============================================================== S4 (x=60): tire rolls, tough
S4X = 60.0
R4 = 0.40; x_a, x_b = S4X - 1.1, S4X + 1.1
p4, hb4, m4, x4, _ = tyre((x_a, 0.0, 0.0), yaw=0.0, D=0.80, name="s4")
def e_(t): return t * t * (3 - 2 * t)
RX4 = lambda u: x_a + (x_b - x_a) * e_(min(max(u, 0.0), 1.0))
for f in range(SHOT["S4"][0], SHOT["S4"][1] + 2):
    u = (f - SHOT["S4"][0]) / max(SHOT["S4"][1] - SHOT["S4"][0], 1); p4.location = (RX4(u), 0.0, 0.0); p4.keyframe_insert("location", frame=f)
    hb4.rotation_euler = (0, (RX4(u) - x_a) / R4, 0); hb4.keyframe_insert("rotation_euler", frame=f)
lights(S4X + 0.2, key=620); num("TOUGH", "S4", t_tough - 0.05, hold=9.0, wf=0.50, color=(1.0, 0.85, 0.10))
# =============================================================== S5 (x=80): natural rubber, cream
S5X = 80.0
for i, (dx, dy, hh) in enumerate(((-0.20, 0.0, 0.12), (0.12, 0.05, 0.16), (0.0, -0.18, 0.10))):
    sph((S5X + dx, dy, hh), 0.15 - 0.012 * i, RUBB, scale=(1, 1, 0.85), seg=28, rings=16)
box((S5X + 0.38, 0.1, 0.07), (0.34, 0.26, 0.14), RUBB, bevel=0.02)
for i in range(9):
    f0 = fr(T["pale"]["start"]) + 4 + i * 6; gx = S5X - 0.2 + 0.05 * (i % 3)
    d = sph((gx, 0.0, 0.8), 0.022, RUBB, (1, 1, 1.5), seg=10, rings=8)
    for f, zz, sc in ((f0 - 1, 0.7, 0.001), (f0, 0.62, 1.0), (f0 + 8, 0.2, 1.0), (f0 + 9, 0.2, 0.001)):
        d.location = (gx, 0.0, zz); d.scale = (sc,) * 3; d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
lights(S5X, key=480); num("OFF-WHITE", "S5", t_off - 0.05, hold=9.0, wf=0.58, color=(0.97, 0.93, 0.78))
# =============================================================== S6 (x=100): three white tires on the road
S6X = 100.0
k6 = 0
for i, (dx, dy, yw) in enumerate(((-0.55, 0.25, -35), (0.0, -0.05, -50), (0.55, 0.25, -65))):
    p, hb, mm_, xx, _ = tyre((S6X + dx, dy, 0.0), yaw=math.radians(yw), D=0.66, name=f"s6_{i}", white=1.0)
    pop(p, T["pale"]["start"] + 1.4 + 0.30 * i, 1.0, 1.10)
lights(S6X, key=520); num("WHITE", "S6", t_white1 - 0.05, hold=9.0, wf=0.52, color=(1.0, 1.0, 0.95))
# =============================================================== S7 (x=120): white tire wears down over five thousand miles
S7X = 120.0
x_a7, x_b7 = S7X - 1.0, S7X + 1.0
p7, hb7, m7, x7, R7 = tyre((x_a7, 0.0, 0.0), yaw=0.0, D=0.80, name="s7", white=1.0)
RX7 = lambda u: x_a7 + (x_b7 - x_a7) * e_(min(max(u, 0.0), 1.0))
for f in range(SHOT["S7"][0], SHOT["S7"][1] + 2):
    u = (f - SHOT["S7"][0]) / max(SHOT["S7"][1] - SHOT["S7"][0], 1); p7.location = (RX7(u), 0.0, 0.0); p7.keyframe_insert("location", frame=f)
    sc = 1.0 - 0.22 * u; hb7.scale = (sc, 1.0, sc); hb7.location = (0, 0, 0.40 * sc); hb7.rotation_euler = (0, (RX7(u) - x_a7) / 0.40, 0)
    hb7.keyframe_insert("scale", frame=f); hb7.keyframe_insert("location", frame=f); hb7.keyframe_insert("rotation_euler", frame=f)
lights(S7X + 0.2, key=620); num("5,000 MILES", "S7", t_five - 0.05, hold=9.0, wf=0.60, color=(1.0, 0.25, 0.12))
# =============================================================== S8 (x=140): soot rains on the white tire, it turns black
S8X = 140.0
p8, hb8, m8, x8, R8 = tyre((S8X, 0.0, 0.0), yaw=math.radians(-40), D=0.72, name="s8", white=1.0)
key_white(x8, [(SHOT["S8"][0], 1.0), (fr(t_soot2 - 0.1), 1.0), (fr(t_soot2 + 0.55), 0.0), (N + 1, 0.0)])
spin(hb8, [(SHOT["S8"][0], 0.0), (SHOT["S8"][1] + 1, 0.7)])
soot_drop(S8X, 0.0, t_mixing, t_soot2 + 0.6, 70, pile_r=0.35, pile_h=0.02, seed=3, zstart=1.6, size=0.016)
lights(S8X, key=560); num("SOOT", "S8", t_soot2 - 0.05, hold=9.0, wf=0.44, color=(0.92, 0.92, 0.95))
# =============================================================== S9 (x=160): DEMO. top-down chart: pale tire wears, black tire holds, bars 1x vs 10x
S9X = 160.0; a9, b9 = SHOT["S9"]
pw, hbw, mw, xw, Rw = tyre((S9X - 0.36, 0.42, 0.0), yaw=math.radians(-14), D=0.44, name="s9w", white=1.0)
pb, hbb, mb, xb, Rb = tyre((S9X - 0.36, -0.38, 0.0), yaw=math.radians(-14), D=0.44, name="s9b", white=0.0)
spin(hbw, [(a9, 0.0), (b9 + 1, 9.0)]); spin(hbb, [(a9, 0.0), (b9 + 1, 9.0)])
for f, sc in ((a9, 1.0), (fr(t_wear), 0.95), (fr(t_ten - 0.15), 0.78), (b9 + 1, 0.70)):
    hbw.scale = (sc, 1.0, sc); hbw.location = (0, 0, 0.22 * sc); hbw.keyframe_insert("scale", frame=f); hbw.keyframe_insert("location", frame=f)
BARW = mat("barw", (0.9, 0.2, 0.1), 0.4, emit=((1.0, 0.25, 0.1), 0.8)); BARB = mat("barb", (0.1, 0.9, 0.3), 0.4, emit=((0.15, 1.0, 0.35), 0.8))
for yy, mtl_, ln in ((0.42, BARW, 0.08), (-0.38, BARB, 0.66)):
    ob = box((S9X - 0.06 + 0.5, yy, 0.03), (1.0, 0.20, 0.06), mtl_, bevel=0.006)
    for f, lv in ((a9, 0.001), (a9 + 3, 0.001), (fr(t_ten + 0.15), ln)):
        ob.scale = (lv, 1, 1); ob.location = (S9X - 0.06 + lv / 2, yy, 0.03); ob.keyframe_insert("scale", frame=f); ob.keyframe_insert("location", frame=f)
lights(S9X, key=700, kz=1.8); num("10X", "S9", t_ten - 0.05, hold=9.0, wf=0.42, color=(0.35, 1.0, 0.45))
# =============================================================== S10 (x=180): heat pulled away from the tread
S10X = 180.0; a10, b10 = SHOT["S10"]
p10, hb10, m10, x10, R10 = tyre((S10X, 0.0, 0.0), yaw=math.radians(-70), D=0.74, name="s10")
spin(hb10, [(a10, 0.0), (b10 + 1, 0.9)])
for m in m10: glow(m, (fr(t_heat - 0.3), fr(t_heat + 0.1), b10 + 1), ORANGE, peak=0.08)
HEATM = mat("heatb", (1.0, 0.4, 0.05), 0.3, emit=((1.0, 0.45, 0.05), 6.0))
rh = random.Random(5)
for i in range(24):
    f0 = fr(t_heat) + 2 + i * 3; ang = rh.uniform(0.2, 2.9); rx = S10X + 0.15 * math.cos(ang); rz = 0.74 + 0.06
    d = sph((rx, 0.0, 0.74), 0.055, HEATM, seg=10, rings=8)
    ex, ez = rx + rh.uniform(-0.5, 0.5), 1.35 + rh.uniform(0, 0.3)
    for f, loc, sc in ((f0 - 1, (rx, 0.0, 0.74), 0.001), (f0, (rx, 0.0, 0.74), 1.0), (f0 + 14, (ex, rh.uniform(-0.3, 0.1), ez), 0.001)):
        d.location = loc; d.scale = (sc,) * 3; d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
lights(S10X, key=560); lamp((S10X - 0.7, 0.8, 1.3), 150, ORANGE, 0.5); num("HEAT OUT", "S10", t_heat - 0.05, hold=max(0.6, t_blocks - t_heat - 0.25), wf=0.58, color=(1.0, 0.55, 0.1))
# =============================================================== S11 (x=200): sunlight blocked
S11X = 200.0; a11, b11 = SHOT["S11"]
p11, hb11, m11, x11, R11 = tyre((S11X, 0.0, 0.0), yaw=math.radians(-35), D=0.74, name="s11")
SUNM = mat("sunm", (1, 0.95, 0.7), 0.3, emit=((1.0, 0.92, 0.55), 12.0))
sn = sph((S11X - 0.62, 0.5, 1.10), 0.12, SUNM, seg=24, rings=14)
for f, sc in ((a11 - 1, 0.001), (a11 + 2, 1.0), (b11 + 1, 1.1)): sn.scale = (sc,) * 3; sn.keyframe_insert("scale", frame=f)
RAYM = mat("ray", (1, 0.9, 0.5), 0.3, emit=((1.0, 0.9, 0.45), 2.2))
for i in range(6):
    tgt = Vector((S11X - 0.15 + 0.12 * i, 0.0, 0.45 + 0.07 * i)); srcp = Vector((S11X - 0.62, 0.5, 1.10)); mid = (tgt + srcp) / 2; ln = (tgt - srcp).length
    ry = box(tuple(mid), (0.012, 0.012, ln), RAYM); ry.rotation_euler = (tgt - srcp).to_track_quat("Z", "Y").to_euler()
    f0 = a11 + 3 + 2 * i
    for f, sc in ((f0 - 1, 0.001), (f0, 1.0), (b11 + 1, 1.0)): ry.scale = (1, 1, sc); ry.keyframe_insert("scale", frame=f)
SHM = mat("shield", (0.1, 0.8, 1.0), 0.2, emit=((0.15, 0.85, 1.0), 1.6))
sh = torus((S11X, -0.1, 0.37), 0.46, 0.012, SHM, rot=(math.radians(90), 0, math.radians(-35)))
for f, sc in ((fr(t_blocks) - 1, 0.001), (fr(t_blocks) + 4, 1.12), (fr(t_blocks) + 9, 1.0), (b11 + 1, 1.0)): sh.scale = (sc,) * 3; sh.keyframe_insert("scale", frame=f)
lights(S11X, key=480); num("UV BLOCKED", "S11", t_sun - 0.05, hold=9.0, wf=0.60, color=(0.35, 0.9, 1.0), screen_y=0.90)
# =============================================================== S12 (x=220): thirty percent, ten blocks, three are carbon black
S12X = 220.0
for i in range(10):
    mtl = SOOTM if i < 3 else CREAM; col, row = i % 5, i // 5
    b_ = box((S12X - 0.32 + 0.16 * col, 0.0, 0.075 + 0.155 * row), (0.14, 0.14, 0.14), mtl, bevel=0.012)
    tt = (t_thirty + 0.12 * i) if i < 3 else (T["share"]["start"] + 0.05 + 0.05 * i)
    pop(b_, tt, 1.0, 1.15)
lights(S12X, key=520); num("30%", "S12", t_thirty - 0.05, hold=9.0, wf=0.42, color=(1.0, 0.85, 0.10))
# =============================================================== S13 (x=240): whitewall tire, white stripe has no soot
S13X = 240.0; a13, b13 = SHOT["S13"]
p13, hb13, m13, x13, R13 = tyre((S13X, 0.0, 0.0), yaw=math.radians(-38), D=0.74, name="s13")
ring = torus((0, 0.0, 0.0), 0.255, 0.030, WHITEM, rot=(math.radians(90), 0, 0)); ring.parent = hb13
ring.location = (0, -0.098, 0.0)
for f, v in ((a13, 0.0), (fr(t_nosoot - 0.1), 0.0), (fr(t_nosoot + 0.15), 1.4), (b13 + 1, 0.4)):
    WHITEM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v; WHITEM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
spin(hb13, [(a13, 0.0), (b13 + 1, 0.5)])
lights(S13X, key=560); num("NO SOOT", "S13", t_nosoot - 0.05, hold=9.0, wf=0.56, color=(1.0, 1.0, 0.95))
# S14 reuses the S1 set (same tire, camera pushes back to the opening frame) so the last frame matches the first: seamless loop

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

cam_shot("S1", mv((S1X + 0.46, -1.42, 0.50), (S1X + 0.24, -1.08, 0.40)), mv((S1X, 0.0, 0.34), (S1X, 0.0, 0.34)), lens=32, fstop=8.0)
cam_shot("S2", mv((S2X + 0.20, -1.15, 0.30), (S2X + 0.08, -0.95, 0.40)), mv((S2X, 0.0, 0.36), (S2X, 0.0, 0.36)), lens=34, fstop=6.0)
cam_shot("S3", mv((S3X + 0.10, -1.55, 0.52), (S3X + 0.03, -1.25, 0.40)), mv((S3X, 0.0, 0.36), (S3X, 0.0, 0.26)), lens=30, fstop=8.0)
cam_shot("S4", lambda u, f: (RX4(u), -1.95, 0.50), lambda u, f: (RX4(u) + 0.04, 0.0, 0.38), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X + 0.25, -1.50, 0.58), (S5X + 0.06, -1.20, 0.44)), mv((S5X + 0.04, 0.0, 0.14), (S5X + 0.04, 0.0, 0.14)), lens=30, fstop=8.0)
cam_shot("S6", mv((S6X, -2.25, 0.72), (S6X + 0.10, -1.90, 0.60)), mv((S6X, 0.1, 0.30), (S6X, 0.1, 0.30)), lens=28, fstop=9.0)
cam_shot("S7", lambda u, f: (RX7(u), -1.95, 0.50), lambda u, f: (RX7(u) + 0.04, 0.0, 0.36), lens=30, fstop=9.0)
cam_shot("S8", mv((S8X + 0.38, -1.60, 0.82), (S8X + 0.12, -1.28, 0.58)), mv((S8X, 0.0, 0.40), (S8X, 0.0, 0.36)), lens=30, fstop=8.0)
cam_shot("S9", mv((S9X + 0.02, -1.50, 1.60), (S9X + 0.02, -1.30, 1.45)), mv((S9X + 0.02, 0.0, 0.10), (S9X + 0.02, 0.0, 0.10)), lens=24, fstop=9.0)
cam_shot("S10", mv((S10X + 0.70, -1.45, 0.55), (S10X + 0.42, -1.25, 0.62)), mv((S10X, 0.0, 0.66), (S10X, 0.0, 0.70)), lens=30, fstop=8.0)
cam_shot("S11", mv((S11X + 0.22, -1.70, 0.62), (S11X + 0.06, -1.42, 0.52)), mv((S11X - 0.12, 0.0, 0.58), (S11X - 0.10, 0.0, 0.54)), lens=30, fstop=8.0)
cam_shot("S12", mv((S12X - 0.08, -1.45, 0.70), (S12X, -1.18, 0.55)), mv((S12X, 0.0, 0.17), (S12X, 0.0, 0.17)), lens=26, fstop=8.0)
cam_shot("S13", mv((S13X + 0.34, -1.55, 0.64), (S13X + 0.12, -1.25, 0.50)), mv((S13X, 0.0, 0.37), (S13X, 0.0, 0.37)), lens=32, fstop=7.0)
cam_shot("S14", mv((S1X + 0.24, -1.08, 0.40), (S1X + 0.46, -1.42, 0.50)), mv((S1X, 0.0, 0.34), (S1X, 0.0, 0.34)), lens=32, fstop=8.0)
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

