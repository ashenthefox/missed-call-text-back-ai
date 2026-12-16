"""Short: why a ball drops at midnight on New Year's Eve (ShoeBilly look, procedural objects, HDRI night, glow, 3D number text, 60 fps).
usage: short_nye.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=nye_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "nye_vo")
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
t_glow = W_("hook", "glowing", 1.5); t_mid = W_("hook", "midnight", 2.6); t_year = W_("hook", "year", 4.0)
t_clock = W_("b1", "clock", 1.0); t_sail = W_("b1", "sailors", 1.8)
t_eight = W_("b2", "eighteen", 0.4); t_red = W_("b2", "red", 1.9); t_fell = W_("b2", "fell", 3.3); t_one = W_("b2", "one", 3.9)
t_then = W_("b3", "then", 2.9); t_set = W_("b3", "set", 3.2); t_match = W_("b3", "match", 4.4)
t_nine = W_("b4", "nineteen", 0.4); t_york = W_("b4", "york", 2.0); t_banned = W_("b4", "banned", 2.6); t_so = W_("b4", "so", 3.5); t_news = W_("b4", "newspaper", 4.0)
t_copied = W_("b5", "copied", 0.3); t_seven = W_("b5", "seven", 1.6); t_h1 = W_("b5", "hundred", 2.0)
t_h2 = word("hundred", t_h1 + 0.6, T["b5"]["end"] + 0.3, T["b5"]["start"] + 3.6); t_bulbs = W_("b5", "bulbs", 4.2)
t_twelve = W_("end", "twelve", 1.5); t_but = W_("end", "but", 3.0); t_still = W_("end", "still", 3.9); t_clk2 = W_("end", "clock", 4.6)
CUT = {"S1": 0.0, "S1b": t_mid - 0.12, "S1c": t_year - 0.15, "S2": T["b1"]["start"] - 0.10, "S2b": t_sail - 0.12,
       "S3": T["b2"]["start"] - 0.10, "S3b": t_fell - 0.15, "S4": T["b3"]["start"] - 0.10, "S4b": t_set - 0.15,
       "S5": T["b4"]["start"] - 0.10, "S5b": t_banned - 0.15, "S5c": t_so - 0.10,
       "S6": T["b5"]["start"] - 0.10, "S6b": t_h2 - 0.15, "S7": T["end"]["start"] - 0.10, "S7b": t_still - 0.12}
ORDER = list(CUT); SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    print("fell", round(t_fell, 2), "clk2", round(t_clk2, 2))
    GL = [t_mid, t_red, t_banned, t_h2, t_twelve]; NU = [t_mid, t_year, t_eight + 0.6, t_one, t_set, t_nine, t_banned, t_seven, t_h2, t_twelve, t_clk2]
    ZM = [[t_mid, 0.16, 1.12], [t_fell, 0.16, 1.12], [t_banned, 0.16, 1.12], [t_h2, 0.16, 1.12], [t_twelve, 0.16, 1.12], [t_clk2, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_clk2 + 0.2,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [t_fell - 0.2, 2.6]}, open("out/snye_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 5
z.sky("assets/ph/dikhololo_night_1k.hdr", float(os.environ.get("SKY_K", 0.75)))
D2R = math.radians; WARM = (1.0, 0.55, 0.15); GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.18, 0.1); CYAN = (0.2, 0.85, 1.0); WHITE = (1.0, 0.95, 0.85)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def pbr(name, col, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; return m, b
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
def cyl(c, r, d, mat, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat); return o
def sph(c, r, mat, seg_=24, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def ground(x, tex="asphalt_02", tint=0.5):
    g = z.ground(z.ph_tex(tex), size=38, tile=10); g.location = (x, 0, 0)
    for sl in g.material_slots:
        b = sl.material.node_tree.nodes.get("Principled BSDF")
        if b and not b.inputs["Base Color"].is_linked: b.inputs["Base Color"].default_value = (tint, tint, tint, 1)
    return g
DARK, _ = pbr("dark", (0.025, 0.027, 0.035), 0.6)
# ------------------------------------------------ crystal ball (modern) + tower
def crystal_ball(cx, cz, r, name):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(cx, 0, cz)); ob = bpy.context.object; ob.name = name
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.inset_individual(bm, faces=list(bm.faces), thickness=r * 0.075, depth=-0.012 * r)
    for f in bm.faces: f.material_index = 1 if len(f.verts) == 3 else 0
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = False
    fm, _ = pbr(name + "_frame", (0.55, 0.57, 0.62), 0.3, 1.0)
    tm = bpy.data.materials.new(name + "_tile"); tm.use_nodes = True; nt = tm.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 3.0
    rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position = 0.25; el[0].color = (0.1, 0.3, 1.0, 1); el[1].position = 0.8; el[1].color = (1.0, 1.0, 1.0, 1)
    e2 = el.new(0.45); e2.color = (0.95, 0.2, 0.8, 1); e3 = el.new(0.62); e3.color = (1.0, 0.72, 0.2, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.4; o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], o.inputs[0])
    ob.data.materials.append(fm); ob.data.materials.append(tm); return ob, nz, em
def tower(x, ballz_fn, r=1.1, dark=True):
    box((x, 0, 2.5), (4.0, 4.0, 5.0), DARK)
    wm, _ = emat((1.0, 0.82, 0.5), 2.0, "win"); rnd = random.Random(int(x) + 3)
    for cx_ in range(-3, 4):
        for cz_ in range(0, 9):
            if rnd.random() < 0.55: box((x + cx_ * 0.5, -2.02, 0.5 + cz_ * 0.5), (0.22, 0.02, 0.28), wm)
    pm, _ = pbr("pole", (0.6, 0.6, 0.65), 0.3, 1.0); cyl((x, 0, 9.0), 0.055, 8.0, pm, v=12)
    bob, nz, em = crystal_ball(x, 11.2, r, f"ball{int(x)}")
    return bob, nz, em
def ball_anim(bob, nz, em, x, zfn, level):
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS; bob.location = (x, 0, zfn(t)); bob.keyframe_insert("location", frame=f)
        nz.inputs["W"].default_value = t * 0.9; nz.inputs["W"].keyframe_insert("default_value", frame=f)
        em.inputs["Strength"].default_value = level(t); em.inputs["Strength"].keyframe_insert("default_value", frame=f)
def pulse(t, ts, k=1.2, dur=0.5): return sum(k * max(0.0, 1 - abs(t - a) / dur) for a in ts)
for xg in (0, 40, 80, 120, 160, 200): ground(float(xg))
# set A (x=0): hook ball slides down the pole at "midnight"
XA = 0.0
bA, nzA, emA = tower(XA, None)
zA = lambda t: 11.2 - 3.2 * seg(t, t_mid - 0.05, t_mid + 1.25)
ball_anim(bA, nzA, emA, XA, zA, lambda t: 1.6 + pulse(t, [t_glow, t_mid, t_year], 1.5, 0.45))
light("POINT", (XA, -3.0, 9.5), 900, (0.7, 0.8, 1.0)); light("AREA", (XA - 4, -6, 6), 140, (0.6, 0.7, 1.0), 4.0, (D2R(70), 0, D2R(-30)))
# set A2 (x=200): the modern ball, ending
XE2 = 200.0
bZ, nzZ, emZ = tower(XE2, None, 1.2)
zZ = lambda t: 11.2 - 3.7 * seg(t, t_still + 0.3, t_still + 1.6)
lvlZ = lambda t: (0.0 if t > t_clk2 + 0.25 else (2.0 + pulse(t, [t_twelve], 1.2, 0.5)) * (1 - seg(t, t_clk2 - 0.1, t_clk2 + 0.25)))
ball_anim(bZ, nzZ, emZ, XE2, zZ, lvlZ)
lz, lzd = light("POINT", (XE2, -3.0, 9.5), 0, (0.7, 0.8, 1.0))
for f in range(1, N + 1, 2): lzd.energy = 900 * (0.0 if (f - 1) / FPS > t_clk2 + 0.25 else 1.0 - seg((f - 1) / FPS, t_clk2 - 0.1, t_clk2 + 0.25)); lzd.keyframe_insert("energy", frame=f)
light("AREA", (XE2 - 4, -6, 6), 120, (0.6, 0.7, 1.0), 4.0, (D2R(70), 0, D2R(-30)))
# set B (x=40): Greenwich time ball
XB = 40.0
stone, _ = pbr("stone", (0.42, 0.38, 0.32), 0.85); box((XB, 0.4, 1.1), (2.8, 2.8, 2.2), stone); box((XB, 0.4, 2.25), (3.1, 3.1, 0.12), stone)
pm2, _ = pbr("pole2", (0.45, 0.45, 0.5), 0.35, 1.0); cyl((XB, 0.4, 4.4), 0.055, 4.4, pm2, v=12)
redm, rb = pbr("redball", (0.85, 0.04, 0.03), 0.28); RB = sph((XB, 0.4, 5.0), 0.5, redm, 32, 16)
def rz(t):
    if t < t_fell - 0.1: return 3.0 + 1.3 * seg(t, t_eight + 0.1, t_eight + 0.9) + 1.3 * seg(t, t_red - 0.2, t_red + 0.5)
    return 5.6 - 2.6 * min(1.0, ((t - (t_fell - 0.1)) / 0.55) ** 2)
for f in range(1, N + 1, 2): RB.location = (XB, 0.4, rz((f - 1) / FPS)); RB.keyframe_insert("location", frame=f)
light("AREA", (XB - 3, -4, 6), 260, (1.0, 0.85, 0.65), 3.0, (D2R(70), 0, D2R(-30))); light("AREA", (XB + 3, -3, 4), 160, (0.6, 0.7, 1.0), 3.0, (D2R(75), 0, D2R(30))); light("POINT", (XB, -2.0, 5.0), 300, (1.0, 0.7, 0.5))
# set C (x=80): chronometer + ship on dark water
XC = 80.0
wmat, wb = pbr("water", (0.02, 0.04, 0.09), 0.08); wp = box((XC, 6, -0.02), (38, 30, 0.04), wmat)
def make_ship(x, y):
    vt = [(-2.0, -.6, .5), (1.0, -.7, .5), (2.4, 0, .5), (1.0, .7, .5), (-2.0, .6, .5), (-1.8, -.4, -.1), (.9, -.45, -.1), (2.0, 0, -.1), (.9, .45, -.1), (-1.8, .4, -.1)]
    fs = [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]
    me = bpy.data.meshes.new("hull"); me.from_pydata([(a * 1.1, b * 1.1, c) for a, b, c in vt], [], fs); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("hull", me); s.collection.objects.link(ob); hm, _ = pbr("hullm", (0.10, 0.06, 0.04), 0.7); me.materials.append(hm); ob.location = (x, y, 0.15)
    wd, _ = pbr("mast", (0.2, 0.12, 0.07), 0.7); cyl((x + 0.2, y, 2.4), 0.06, 4.5, wd, v=10); cyl((x + 0.2, y, 3.6), 0.04, 2.2, wd, rot=(0, D2R(90), 0), v=8)
    sm, _ = pbr("sail", (0.75, 0.72, 0.62), 0.9); sp_ = box((x + 0.2, y - 0.05, 2.7), (1.9, 0.03, 1.7), sm)
    lm, _ = emat((1.0, 0.65, 0.25), 6.0, "lant"); sph((x - 1.7, y, 0.95), 0.1, lm, 12, 8); light("POINT", (x - 1.7, y - 0.4, 1.0), 120, (1.0, 0.6, 0.3))
make_ship(XC + 0.6, 3.2)
CC = (XC, -1.0, 1.0); brass, _ = pbr("brass", (0.8, 0.55, 0.18), 0.25, 1.0); dialm, _ = pbr("dial", (0.03, 0.05, 0.12), 0.5); ivory, _ = emat((0.95, 0.92, 0.8), 1.6, "tick")
bpy.ops.mesh.primitive_torus_add(major_radius=0.8, minor_radius=0.07, location=CC, rotation=(D2R(90), 0, 0)); tr = bpy.context.object; tr.data.materials.append(brass)
cyl((CC[0], CC[1] + 0.03, CC[2]), 0.8, 0.06, dialm, rot=(D2R(90), 0, 0), v=48)
for k in range(12):
    a = D2R(30 * k); big = (k % 3 == 0); box((CC[0] + 0.66 * math.sin(a), CC[1] - 0.012, CC[2] + 0.66 * math.cos(a)), (0.045 if big else 0.025, 0.02, 0.13 if big else 0.08), ivory, rot=(0, a, 0))
def hand(length, width, mat, y_off):
    piv = bpy.data.objects.new("piv", None); s.collection.objects.link(piv); piv.location = (CC[0], CC[1] - y_off, CC[2])
    h = box((0, 0, 0), (width, 0.02, length), mat); h.parent = piv; h.location = (0, 0, length * 0.45); return piv
gold, _ = emat((1.0, 0.75, 0.25), 2.2, "hand"); redh, _ = emat((1.0, 0.15, 0.1), 2.6, "sech")
HP_M = hand(0.62, 0.035, gold, 0.03); HP_H = hand(0.42, 0.055, gold, 0.045); HP_S = hand(0.66, 0.012, redh, 0.06)
cyl((CC[0], CC[1] - 0.07, CC[2]), 0.045, 0.03, brass, rot=(D2R(90), 0, 0), v=16)
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; mm = 246.0 + 114.0 * seg(t, t_then, t_match + 0.2); hh = 20.5 + 9.5 * seg(t, t_then, t_match + 0.2)
    for piv, ang in ((HP_M, mm), (HP_H, hh), (HP_S, (t * 24.0) % 360.0)): piv.rotation_euler = (0, D2R(ang), 0); piv.keyframe_insert("rotation_euler", frame=f)
light("AREA", (XC - 2, -4, 3), 220, (1.0, 0.85, 0.65), 2.5, (D2R(70), 0, D2R(-25))); light("AREA", (XC + 3, -3, 2), 120, (0.6, 0.7, 1.0), 3.0, (D2R(75), 0, D2R(30)))
# set D (x=120): fireworks, crowd, then the ban
XD = 120.0; crowd, _ = pbr("crowd", (0.01, 0.01, 0.014), 0.8); rnd = random.Random(11)
for i in range(30):
    cx_ = XD + rnd.uniform(-5, 5); cy_ = rnd.uniform(-0.4, 3.5); hgt = rnd.uniform(0.85, 1.05)
    cyl((cx_, cy_, hgt / 2), 0.17, hgt, crowd, v=10); sph((cx_, cy_, hgt + 0.13), 0.13, crowd, 12, 8)
BURSTS = [(t_nine - 0.3, (XD - 1.8, 3.0, 6.0), (1.0, 0.3, 0.2)), (t_nine + 0.5, (XD + 2.0, 3.0, 5.2), (0.3, 0.6, 1.0)), (t_nine + 1.3, (XD - 0.2, 3.0, 6.8), (1.0, 0.8, 0.2)), (t_york - 0.3, (XD + 1.2, 3.0, 5.8), (0.4, 1.0, 0.5))]
fwm = []
for bi, (t0, c0, col) in enumerate(BURSTS):
    m, em = emat(col, 9.0, f"fw{bi}"); rr = random.Random(30 + bi); parts = []
    for j in range(60):
        v = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() * rr.uniform(2.2, 3.8); o = sph((XD, 40, 0), 0.13, m, 8, 6); parts.append((o, v))
    L, Ld = light("POINT", c0, 0, col)
    for f in range(1, N + 1):
        t = (f - 1) / FPS; u = t - t0; live = 0.0 <= u <= 1.7 and t < t_banned
        for o, v in parts:
            if live: o.location = (c0[0] + v.x * u, c0[1] + v.y * u * 0.4, c0[2] + v.z * u - 1.6 * u * u); o.scale = (1.0 - u / 1.9,) * 3
            else: o.location = (XD, 40, 0)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        Ld.energy = (900 * (1 - u / 1.7) if live else 0.0); Ld.keyframe_insert("energy", frame=f)
ashm, _ = emat((1.0, 0.45, 0.1), 20.0, "ash"); ashes = []; ra = random.Random(7)
for j in range(34): ashes.append((sph((XD, 40, 0), 0.09, ashm, 8, 6), ra.uniform(-5, 5), ra.uniform(0, 3.0), ra.uniform(0, 2.4), ra.uniform(3.0, 4.6)))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for o, ax_, ay_, off, h0 in ashes:
        u = (t - t_york + 0.2 - off * 0.25); on = 0.0 <= u <= 2.2 and t < t_banned
        o.location = (XD + ax_ + 0.3 * math.sin(u * 3), ay_, h0 - 1.8 * u) if on else (XD, 40, 0); o.keyframe_insert("location", frame=f)
ban_m, ban_e = emat((1.0, 0.04, 0.03), 0.0, "ban")
bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.1, location=(XD, -0.6, 3.5), rotation=(D2R(90), 0, 0)); ring = bpy.context.object; ring.data.materials.append(ban_m)
bar = cyl((XD, -0.6, 3.5), 0.1, 2.2, ban_m, rot=(0, D2R(45), 0), v=12)
for ob_ in (ring, bar):
    for f, k in ((1, 0.001), (fr(t_banned - 0.06), 0.001), (fr(t_banned - 0.06) + 3, 1.0)): ob_.scale = (k, k, k) if ob_ is ring else (k, k, k); ob_.keyframe_insert("scale", frame=f)
for f in range(1, N + 1, 2): t = (f - 1) / FPS; ban_e.inputs["Strength"].default_value = 2.0 * seg(t, t_banned - 0.05, t_banned + 0.25); ban_e.inputs["Strength"].keyframe_insert("default_value", frame=f)
light("AREA", (XD - 3, -5, 4), 120, (0.6, 0.7, 1.0), 3.0, (D2R(75), 0, D2R(-25))); light("POINT", (XD, -3, 3.5), 260, (1.0, 0.2, 0.15))
# set E (x=160): the first ball, 700 lb, 100 bulbs
XF = 160.0; iron, _ = pbr("iron", (0.10, 0.055, 0.03), 0.6, 0.3); RF = sph((XF, 0.4, 3.3), 1.0, iron, 40, 20)
pm3, _ = pbr("pole3", (0.5, 0.5, 0.55), 0.35, 1.0); cyl((XF, 0.4, 1.5), 0.07, 3.0, pm3, v=12)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, 0)); tmpv = [v.co.copy() for v in bpy.context.object.data.vertices]; bpy.data.objects.remove(bpy.context.object)
pick = random.Random(5).sample(range(len(tmpv)), 100); bmats = []
for g in range(10): m, em = emat((1.0, 0.82, 0.45), 0.2, f"bulb{g}"); bmats.append(em)
bulb_sph = []
for i, vi in enumerate(pick):
    p = tmpv[vi].normalized() * 1.02; o = sph((XF + p.x, 0.4 + p.y, 3.3 + p.z), 0.075, bpy.data.materials[f"bulb{i % 10}"], 10, 6)
t_on0 = t_h2 - 0.1
for g, em in enumerate(bmats):
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS; v = 0.25 + 14.0 * seg(t, t_on0 + g * 0.11, t_on0 + g * 0.11 + 0.18); em.inputs["Strength"].default_value = v; em.inputs["Strength"].keyframe_insert("default_value", frame=f)
lf, lfd = light("POINT", (XF, -2.2, 3.3), 0, (1.0, 0.8, 0.5))
for f in range(1, N + 1, 2): t = (f - 1) / FPS; lfd.energy = 150 + 900 * seg(t, t_on0, t_on0 + 1.1); lfd.keyframe_insert("energy", frame=f)
light("AREA", (XF - 3, -5, 5), 170, (0.65, 0.75, 1.0), 3.0, (D2R(70), 0, D2R(-25))); light("AREA", (XF + 3, -4, 3), 100, (1.0, 0.8, 0.6), 3.0, (D2R(75), 0, D2R(30)))
# ------------------------------------------------ texts
num("12 AM", (XA, -1.8, 9.9), t_mid, 1.3, 0.8, GOLD)
num("NEW YEAR", (XA, -2.0, 13.4), t_year, 1.4, 0.9, CYAN)
num("1833", (XB, -1.0, 6.7), t_eight + 0.6, 1.7, 0.75, GOLD)
num("1 PM", (XB, -1.0, 2.0), t_one, 1.8, 0.7, RED)
num("SET", (XC, -1.4, 2.35), t_set, 1.4, 0.7, CYAN)
num("1907", (XD, -1.0, 6.2), t_nine, 1.8, 0.9, GOLD)
num("BANNED", (XD, -1.0, 1.4), t_banned, 1.8, 0.65, RED)
num("700 LB", (XF, -1.3, 5.4), t_seven, 1.9, 0.7, GOLD)
num("100 BULBS", (XF, -1.3, 4.95), t_h2, 1.9, 0.42, WARM)
num("12,000 LB", (XE2, -2.0, 12.9), t_twelve, 1.9, 0.62, GOLD)
num("A CLOCK", (XE2, -2.0, 11.2), t_clk2, 1.4, 0.8, CYAN)
# ------------------------------------------------ cameras
def cam_shot(name, posf, aimf, lens=30, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
tt = lambda f: (f - 1) / FPS
cam_shot("S1", mv((XA, -8.6, 7.6), (XA, -7.0, 8.4)), mv((XA, 0, 10.9), (XA, 0, 11.1)), 34, 8.0)
cam_shot("S1b", lambda u, f: (XA + 1.4, -6.0, zA(tt(f)) - 0.6), lambda u, f: (XA, 0, zA(tt(f))), 30, 6.0)
cam_shot("S1c", mv((XA - 3.0, -9.5, 4.6), (XA - 1.5, -9.0, 5.4)), mv((XA, 0, 9.0), (XA, 0, 9.4)), 26, 8.0)
cam_shot("S2", mv((XC + 0.3, -4.6, 1.2), (XC, -4.0, 1.05)), mv((XC, -1.0, 1.0), (XC, -1.0, 1.0)), 40, 6.0)
cam_shot("S2b", mv((XC - 4.2, -6.5, 1.8), (XC - 2.8, -6.0, 1.9)), mv((XC + 0.4, 2.0, 1.4), (XC + 0.4, 2.0, 1.5)), 34, 8.0)
cam_shot("S3", mv((XB - 1.0, -7.0, 3.4), (XB - 0.4, -6.4, 3.8)), mv((XB, 0.4, 4.2), (XB, 0.4, 4.4)), 30, 8.0)
cam_shot("S3b", lambda u, f: (XB + 1.2, -5.4, rz(tt(f)) - 0.2), lambda u, f: (XB, 0.4, rz(tt(f)) - 0.2), 32, 6.0)
cam_shot("S4", mv((XC + 1.0, -6.0, 1.5), (XC + 0.4, -5.4, 1.6)), mv((XC + 0.3, 1.0, 1.4), (XC + 0.2, 1.0, 1.4)), 32, 8.0)
cam_shot("S4b", mv((XC, -4.6, 1.1), (XC, -3.9, 1.05)), mv((XC, -1.0, 1.0), (XC, -1.0, 1.0)), 40, 6.0)
cam_shot("S5", mv((XD - 0.5, -6.5, 1.8), (XD + 0.3, -5.8, 2.0)), mv((XD, 3, 4.6), (XD, 3, 4.9)), 28, 8.0)
cam_shot("S5b", mv((XD, -5.4, 3.0), (XD, -4.7, 3.2)), mv((XD, -0.6, 2.9), (XD, -0.6, 3.0)), 30, 7.0)
cam_shot("S5c", mv((XD, -6.0, 1.8), (XD, -6.0, 2.0)), mv((XD, 2, 2.4), (XD, 2, 7.0)), 28, 8.0)
cam_shot("S6", mv((XF + 1.0, -6.8, 3.2), (XF + 0.4, -6.2, 3.4)), mv((XF, 0.4, 3.3), (XF, 0.4, 3.4)), 30, 8.0)
cam_shot("S6b", mv((XF, -4.6, 3.3), (XF, -4.0, 3.4)), mv((XF, 0.4, 3.4), (XF, 0.4, 3.45)), 34, 6.0)
cam_shot("S7", mv((XE2 + 1.0, -6.6, 9.0), (XE2 + 0.3, -6.0, 9.8)), mv((XE2, 0, 11.6), (XE2, 0, 11.8)), 30, 6.0)
cam_shot("S7b", lambda u, f: (XE2 - 0.5, -8.4, zZ(tt(f)) - 1.2), lambda u, f: (XE2, 0, zZ(tt(f)) + 0.6), 28, 8.0)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
