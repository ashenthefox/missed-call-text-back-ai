"""Short (ShoeBilly 12:30 ET slot, 2026-12-20): why do coins have ridges? Everyday Object Secrets #1. Bet SB-1.
Fully procedural. Silver coins on a dark teal table: a blade shaves a smooth coin (nobody notices) and a ridged coin (a smooth strip shows),
silver stack + shavings pile, a coin press with a ridged collar (1690s), a spinning 118-ridge coin, tiny alarm bells on the ridges (gag), return to frame 0.
Camera grammar: high 3/4 view of two coins, wheel-free macros of the edge, low stack push, press 3/4, top 3/4 bells (no orbits, no shake, no cuts before 2.9 s).
usage: short_coinridges.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "coinridges_vo")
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
END_T = T["end"]["end"] + 1.2; N = fr(END_T)
# ---- word times
t_thieves = W_("hook", "thieves", 2.0)
t_silver = W_("b1", "silver", 1.6); t_shaved = W_("b1", "shaved", 2.6); t_every = W_("b1", "every", 3.0)
t_smooth = W_("b2", "smooth", 0.1); t_notices = W_("b2", "notices", 1.2); t_ridgedB = W_("b2", "ridged", 1.9); t_obvious = W_("b2", "obvious", 3.0)
t_1690 = W_("b3", "nineties", 1.0); t_newton = W_("b3", "newton", 1.5); t_fought = W_("b3", "fought", 2.0); t_ridged3 = W_("b3", "ridged", 3.0)
t_dime = W_("b4", "dime", 0.3); t_118 = W_("b4", "eighteen", 1.4); t_tiny = W_("b4", "tiny", 3.0); t_alarm = W_("b4", "alarm", 3.4); t_bells = W_("b4", "bells", 3.8)
t_why = W_("end", "why", 1.2)
CUTS = [("S1", 0.0), ("S1b", 2.8),
        ("S2", T["b1"]["start"] + 0.20), ("S2b", t_shaved - 0.14),
        ("S3", T["b2"]["start"] - 0.10), ("S3b", t_ridgedB - 0.14),
        ("S4", T["b3"]["start"] - 0.10), ("S4b", t_fought - 0.14),
        ("S5", T["b4"]["start"] - 0.10), ("S5b", t_tiny - 0.14),
        ("S6", T["end"]["start"] - 0.10)]
CUT = dict(CUTS); ORDER = [n for n, _ in CUTS]; SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
# demo timing in set A (frame 0 = blade already on the edge, mid-demo)
BX0 = -0.12; BSPEED = 0.50           # blade x(t) = BX0 + BSPEED*t in set A
SWAP_X = 0.20; T_SW_A = (SWAP_X - BX0) / BSPEED
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [T_SW_A, t_silver, t_shaved, t_notices, t_obvious, t_ridged3, t_118, t_bells, t_why]
    NU = [2.95, t_silver, t_shaved, t_notices, t_obvious, t_1690, t_ridged3, t_118, t_bells]
    ZM = [[t_silver, 0.16, 1.12], [t_obvious, 0.16, 1.12], [t_ridged3, 0.16, 1.12], [t_118, 0.16, 1.12], [t_bells, 0.16, 1.12], [t_why, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["end"]["end"] - 0.2,
               "cuts": [SHOT[n][0] for n in ORDER], "demo": [0.2, 2.3]}, open("out/scoinridges_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.max_bounces = 6
try: z.sky(z.ph_hdri("studio_small_03"), float(os.environ.get("SKY_K", 0.9)))
except Exception as _e:
    print("HDRI fallback", _e); z.sky(z.ph_hdri("kiara_7_late-afternoon"), float(os.environ.get("SKY_K", 0.6)))
_nt = s.world.node_tree; _bg = _nt.nodes["Background"]; _src = [l for l in _nt.links if l.to_node == _bg and l.to_socket.name == "Color"][0].from_socket
_lp = _nt.nodes.new("ShaderNodeLightPath"); _mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.inputs[7].default_value = (0.02, 0.085, 0.105, 1)
_nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _nt.links.new(_src, _mx.inputs[6]); _nt.links.new(_mx.outputs[2], _bg.inputs["Color"])
D2R = math.radians; GOLD = (1.0, 0.7, 0.1); CYAN = (0.15, 0.9, 1.0); WHITEC = (1, 1, 1); RED = (1.0, 0.12, 0.06); GREENC = (0.3, 1.0, 0.4)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def pbr(name, col, rough=0.35, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*RED, 1); b.inputs["Emission Strength"].default_value = 0.0; return m, b
def lamp(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob
def box(c, sz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(mat); return o
def cyl(c, r, d, mat, v=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(c, r, mat, seg_=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=rings, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def cone(c, r1, depth, mat, v=14):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=0.0, depth=depth, location=c); o = bpy.context.object; o.data.materials.append(mat); return o
def parent_all(root, objs):
    bpy.context.view_layer.update()
    for o in objs: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
def key_scale(o, pts):
    base = o.scale.copy()
    for f, k in pts: o.scale = (base[0] * k, base[1] * k, base[2] * k); o.keyframe_insert("scale", frame=f)
def key(ob, f, loc=None, rot=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
def pulse_mat(b, t, hold=1.2, peak=3.0, color=RED):
    f0, f1, f2 = fr(t), fr(t + 0.15), fr(t + hold); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 8, peak * 0.6), (f2, 0.0)):
        b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def hide_show(o, t_hide=None, t_show=None):
    """scale-swap: visible (1) until t_hide, hidden after; or hidden until t_show. Adjacent-frame keys = instant on integer frames."""
    if t_show is not None:
        f = fr(t_show); key_scale(o, [(1, 0.001), (f - 1, 0.001), (f, 1.0)])
    if t_hide is not None:
        f = fr(t_hide); key_scale(o, [(1, 1.0), (f - 1, 1.0), (f, 0.001)])
# ------------------------------------------------ world
XA, XB, XC, XD, XP, XG, XH, XE = 0.0, 40.0, 80.0, 120.0, 160.0, 200.0, 240.0, 280.0
TABLE, _ = pbr("table", (0.02, 0.11, 0.13), 0.55, 0.0)
bpy.ops.mesh.primitive_plane_add(size=900, location=(140, 0, 0)); tb = bpy.context.object; tb.data.materials.append(TABLE)
for x0 in (XA, XB, XC, XD, XP, XG, XH, XE):
    lamp("AREA", (x0 - 1.8, -2.4, 3.0), 95, (1.0, 0.93, 0.82), 2.5, (D2R(40), 0, D2R(-30))); lamp("AREA", (x0 + 2.0, -1.2, 2.2), 45, (0.8, 0.9, 1.0), 2.5, (D2R(55), 0, D2R(40)))
    lamp("AREA", (x0 + 0.3, 2.4, 1.8), 55, (1.0, 0.85, 0.7), 2.0, (D2R(-60), 0, D2R(10)))
# ------------------------------------------------ materials
SILVER, SB_ = pbr("silver", (0.80, 0.82, 0.86), 0.26, 1.0)
INSET, _ = pbr("inset", (0.55, 0.57, 0.62), 0.42, 1.0); STARM, _ = pbr("star", (0.04, 0.05, 0.07), 0.55, 0.0)
CUTM, CUTB = pbr("cutface", (0.97, 0.93, 0.86), 0.07, 1.0)
STEEL, _ = pbr("steel", (0.10, 0.11, 0.14), 0.28, 1.0); WOOD, _ = pbr("wood", (0.85, 0.32, 0.05), 0.55)
DARK, _ = pbr("dark", (0.06, 0.06, 0.07), 0.5, 0.6); GOLDM, GB = pbr("goldm", (1.0, 0.78, 0.25), 0.3, 1.0)
CYANM, CYB = pbr("collar", (0.35, 0.37, 0.42), 0.3, 1.0)
R = 0.5; TH = 0.09; NRID = 118; DEP = 0.017; RG = R - DEP; SECT = D2R(26); RS_R = R - 2.6 * DEP; RS_S = R * 0.982
# ------------------------------------------------ coin geometry
def edge_pts(kind, shaved):
    pts = []
    def insect(th): return shaved and abs(((th + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi) < SECT
    if kind == "smooth":
        n = 120
        for i in range(n):
            th = 2 * math.pi * i / n; ins = insect(th); r = RS_S if ins else R; pts.append((r * math.cos(th), r * math.sin(th), ins))
    else:
        for k in range(NRID):
            for p, rr in ((0.0, R), (0.4, R), (0.5, RG), (0.9, RG)):
                th = 2 * math.pi * (k + p) / NRID; ins = insect(th); r = RS_R if ins else rr; pts.append((r * math.cos(th), r * math.sin(th), ins))
    return pts
def star(ro, ri, n=5):
    return [((ro if i % 2 == 0 else ri) * math.cos(math.pi / 2 + math.pi * i / n), (ro if i % 2 == 0 else ri) * math.sin(math.pi / 2 + math.pi * i / n)) for i in range(2 * n)]
def prism_obj(name, pts, z0, z1, mats, loc=(0, 0, 0)):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); ob.location = loc
    for m in mats: me.materials.append(m)
    return ob
def make_coin(name, loc, kind, shaved=False, z_off=None):
    E = edge_pts(kind, shaved); bm = bmesh.new(); lo = [bm.verts.new((x, y, -TH / 2)) for x, y, _ in E]; hi = [bm.verts.new((x, y, TH / 2)) for x, y, _ in E]; n = len(E)
    fc = bm.faces.new(hi); fc.material_index = 0; fb = bm.faces.new(lo[::-1]); fb.material_index = 0
    for i in range(n):
        j = (i + 1) % n; f = bm.faces.new((lo[i], lo[j], hi[j], hi[i])); f.material_index = 1 if (kind == 'ridged' and E[i][2] and E[j][2]) else 0; f.smooth = (kind == "smooth") or (E[i][2] and E[j][2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); ob.location = loc; me.materials.append(SILVER); me.materials.append(CUTM)
    disc = prism_obj(name + "_d", [(0.78 * R * math.cos(2 * math.pi * i / 64), 0.78 * R * math.sin(2 * math.pi * i / 64)) for i in range(64)], TH / 2, TH / 2 + 0.010, [INSET]); disc.parent = ob
    st = prism_obj(name + "_s", star(0.31, 0.15), TH / 2 + 0.010, TH / 2 + 0.024, [STARM]); st.parent = ob
    return ob
ZC = TH / 2 + 0.001
random.seed(11)
def blade(name, X, Y, tfun, scale_out=None):
    """thin steel blade tangent to the coin front edge at y=Y, wooden handle toward -x; position keyed per frame from x(t)=tfun(t)."""
    root = bpy.data.objects.new(name, None); s.collection.objects.link(root)
    b1 = box((0, 0, 0), (0.34, 0.014, 0.10), STEEL); h1 = box((-0.36, -0.012, 0.0), (0.26, 0.09, 0.10), WOOD); parent_all(root, [b1, h1])
    for f in range(1, N + 1):
        t = (f - 1) / FPS; x = tfun(t); key(root, f, (X + x, Y - 0.012, ZC + 0.02))
    return root
def slivers(X, Y, t_sw, n=9, pre=0, seedkey="x"):
    """silver shavings flying from the cut point to the table; `pre` static ones already on the table (visible from frame 1, identical for the same seedkey)"""
    rng = random.Random(seedkey); objs = []
    for i in range(n + pre):
        sx = rng.uniform(-0.22, 0.22); lx = sx + rng.uniform(-0.12, 0.18); ly = Y - rng.uniform(0.07, 0.30); rz = rng.uniform(0, 3.1)
        o = box((X + lx, ly, 0.004), (0.034, 0.011, 0.004), CUTM if i % 2 else SILVER, (0, 0, rz)); objs.append(o)
        if i < pre: continue
        t0 = t_sw + (i - pre) * 0.045; f0 = fr(t0); fl = 16; z0 = ZC + 0.03
        key_scale(o, [(1, 0.001), (f0 - 1, 0.001), (f0, 1.0)])
        for k in range(fl + 1):
            u = k / fl; p = (X + sx + (lx - sx) * u, Y - 0.02 + (ly - (Y - 0.02)) * u, z0 + (0.004 - z0) * u + 0.10 * 4 * u * (1 - u))
            key(o, f0 + k, p, (0, 0, rz + u * 7.0))
        key(o, 1, (X + sx, Y - 0.02, z0), (0, 0, rz))
    return objs
def coin_demo(X, Y, kind, t_sw, bx_fun, tag, pre=0, shave=True):
    """coin at (X,Y); blade along its front edge; at t_sw the unshaved coin is swapped for the shaved variant; shavings fly"""
    c0 = make_coin(tag + "_u", (X, Y, ZC), kind, False)
    if shave: c1 = make_coin(tag + "_s", (X, Y, ZC), kind, True); hide_show(c0, t_hide=t_sw); hide_show(c1, t_show=t_sw)
    blade(tag + "_b", X, Y - R, bx_fun)
    slivers(X, Y - R, t_sw, 9 if shave else 0, pre, kind + str(round(Y, 2)))
    return c0
# ---- set A: smooth (back) + ridged (front), blade mid-sweep at frame 0
bxA = lambda t: BX0 + BSPEED * t if t < 2.4 else BX0 + BSPEED * 2.4 + 1.2 * (t - 2.4)
YB, YF = 0.55, -0.55
coin_demo(XA, YB, "smooth", T_SW_A + 0.03, bxA, "As", pre=6)
coin_demo(XA, YF, "ridged", T_SW_A, bxA, "Ar", pre=6)
_, _e = emat(RED, 1.0)   # (unused)
CUTB.inputs["Emission Color"].default_value = (*RED, 1)
# ---- set E: identical opening state; blades slide in during the last 1.3 s and stop exactly where set A's blades are at frame 0
t_e0 = END_T - 1.3
bxE = lambda t: BX0 - 1.1 * (1 - seg(t, t_e0, END_T))
coin_demo(XE, YB, "smooth", 999.0, bxE, "Es", pre=6, shave=False)
coin_demo(XE, YF, "ridged", 999.0, bxE, "Er", pre=6, shave=False)
# slivers for E: static only (same random stream order as A to match positions): re-seed trick -> regenerate with same seed
# ---- set C: smooth coin macro; set D: ridged coin macro (blade sweeps through during the shot)
tC = CUT["S3"]; tD = CUT["S3b"]
bxC = lambda t: -0.42 + 0.50 * (t - tC) if t >= tC else -0.42
bxD = lambda t: -0.42 + 0.50 * (t - tD) if t >= tD else -0.42
T_SW_C = tC + 0.84; T_SW_D = tD + 0.84
coin_demo(XC, 0.0, "smooth", T_SW_C, bxC, "C")
coin_demo(XD, 0.0, "ridged", T_SW_D, bxD, "D")
# red flash on the shaved strip in set D (the cut-face material is shared: pulse it at the swap and at the word 'obvious')
pulse_mat(CUTB, 0.7, 0.7, 3.0, RED); pulse_mat(CUTB, 2.9, 1.2, 4.0, RED); pulse_mat(CUTB, T_SW_D, 1.4, 4.0, RED); pulse_mat(CUTB, t_obvious - 0.1, 1.2, 4.0, RED)
# ---- set B: silver stack (S2) + shavings pile (S2b)
stack = []
for i in range(14):
    c = make_coin("stk%d" % i, (XB + random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), TH / 2 + i * (TH + 0.008)), "smooth"); c.rotation_euler = (0, 0, random.uniform(0, 6)); stack.append(c)
SPARK, SPB = pbr("spark", (0.9, 0.95, 1.0), 0.2, 1.0); SPB.inputs["Emission Color"].default_value = (0.85, 0.95, 1.0, 1)
for f, v in ((1, 0.0), (fr(t_silver) - 1, 0.0), (fr(t_silver) + 3, 1.6), (fr(t_silver) + 18, 0.0)):
    SB_.inputs["Emission Color"].default_value = (0.8, 0.9, 1.0, 1); SB_.inputs["Emission Strength"].default_value = v; SB_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
bladeB = blade("Bb", XB, -0.5, lambda t: 0.0)
# blade travelling down the side of the stack (vertical sweep): re-key z over time instead of x
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = seg(t, t_shaved - 0.45, t_shaved + 1.5); zz = 2.5 - 2.4 * u; xx = XB + 0.0
    key(bladeB, f, (XB + 0.0, -0.5 - 0.02, zz))
pile = []
for i in range(46):
    a = random.uniform(0, 6.28); rr = random.uniform(0, 0.28) * (1 - i / 80.0); px = XB + 0.72 + math.cos(a) * rr; py = -0.35 + math.sin(a) * rr * 0.8
    h = 0.012 + 0.07 * max(0.0, 1 - (rr / 0.28)) * (i / 46.0 + 0.4)
    o = box((px, py, h), (0.075, 0.026, 0.008), CUTM if i % 3 else SILVER, (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 3.1))); pile.append(o)
    t0 = t_shaved + 0.30 + i * 0.022; f0 = fr(t0); key_scale(o, [(1, 0.001), (f0 - 1, 0.001), (f0, 1.0)])
# ---- set P: coin press with a ridged collar (1690s)
tp = t_ridged3
base = box((XP, 0.0, -0.02), (1.3, 1.3, 0.12), DARK); rod = cyl((XP, 0, 2.5), 0.07, 2.4, DARK, 16)
# collar: ring with a ridged inner wall
def collar():
    outer = cyl((XP, 0, (TH + 0.01) / 2), 0.75, TH + 0.01, CYANM, 64)
    cutter = prism_obj("cut", [(x, y) for x, y, _ in edge_pts("ridged", False)], -0.05, TH + 0.06, [CYANM], (XP, 0, 0))
    md = outer.modifiers.new("b", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cutter; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = outer; outer.select_set(True); bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cutter); outer.name = "collar"
    for p_ in outer.data.polygons: p_.use_smooth = False
    return outer
col = collar()
for f, v in ((1, 0.0), (fr(tp) - 1, 0.0), (fr(tp) + 2, 3.0), (fr(tp) + 20, 0.0)):
    CYB.inputs["Emission Color"].default_value = (*CYAN, 1); CYB.inputs["Emission Strength"].default_value = v; CYB.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
blank = make_coin("blank", (XP, 0, TH / 2 + 0.004), "smooth"); pressed = make_coin("pressed", (XP, 0, TH / 2 + 0.004), "ridged"); hide_show(blank, t_hide=tp); hide_show(pressed, t_show=tp)
die = cyl((XP, 0, 1.2), 0.46, 0.35, DARK, 48)
for f in range(1, N + 1):
    t = (f - 1) / FPS; zd = 1.2 - 1.07 * seg(t, tp - 0.55, tp) + 1.07 * seg(t, tp + 0.15, tp + 0.7); key(die, f, (XP, 0, zd)); key(rod, f, (XP, 0, zd + 1.37))
    lift = 0.38 * seg(t, tp + 0.55, tp + 1.1); tilt = D2R(52) * seg(t, tp + 0.6, tp + 1.15)
    key(pressed, f, (XP, -0.0 * lift, TH / 2 + 0.004 + lift), (-tilt, 0, 0))
# ---- set G: spinning ridged coin (118)
cg = make_coin("g", (XG, 0, ZC), "ridged")
for f in range(1, N + 1):
    t = (f - 1) / FPS; key(cg, f, (XG, 0, ZC), (0, 0, D2R(-40) * (t - CUT["S5"])))
# ---- set H: bells on the ridges (gag)
ch = make_coin("h", (XH, 0, ZC), "ridged"); NB = 30; bells = []
for i in range(NB):
    a = 2 * math.pi * i / NB + 0.1; rr = R + 0.06
    root = bpy.data.objects.new("bell%d" % i, None); s.collection.objects.link(root)
    b_ = sph((0, 0, 0.0), 0.034, GOLDM, 12, 8); b_.scale = (1, 1, 0.9); c_ = cone((0, 0, 0.04), 0.012, 0.045, GOLDM, 8); parent_all(root, [b_, c_]); bells.append(root); root.location = (XH + rr * math.cos(a), rr * math.sin(a), ZC + 0.03)
    t0 = t_tiny + 0.0 + i * ((t_bells - t_tiny + 0.1) / NB); f0 = fr(t0)
    key_scale(root, [(1, 0.001), (f0 - 1, 0.001), (f0 + 3, 1.4), (f0 + 6, 1.0)]); key(root, 1, (XH + rr * math.cos(a), rr * math.sin(a), ZC + 0.03), (0, 0, 0))
    for f in range(fr(t_bells), fr(t_bells) + 40, 2):
        k = (f - fr(t_bells)); wob = D2R(22) * math.sin(k * 0.9 + i) * math.exp(-k / 26.0); hop = 0.025 * abs(math.sin(k * 0.8 + i * 0.5)) * math.exp(-k / 22.0)
        key(root, f, (XH + rr * math.cos(a), rr * math.sin(a), ZC + 0.03 + hop), (wob, wob * 0.7, 0))
# ------------------------------------------------ cameras (positions are functions of (t, u))
P0 = ((XA + 0.12, -1.95, 1.75), (XA, -0.05, 0.04))
def camA(t, u):   return tuple(lerp(P0[0], (XA, -1.75, 1.6), u)), tuple(lerp(P0[1], (XA, -0.1, 0.04), u))
def camAb(t, u):  return tuple(lerp((XA - 0.06, -1.78, 0.40), (XA + 0.02, -1.62, 0.34), u)), (XA, -1.05, 0.05)
def camB(t, u):   return tuple(lerp((XB + 0.7, -2.6, 0.55), (XB + 0.45, -2.2, 0.6), u)), (XB, 0, 0.64)
def camBb(t, u):  return tuple(lerp((XB + 1.5, -2.3, 0.6), (XB + 1.25, -2.0, 0.55), u)), (XB + 0.3, -0.3, 0.42)
def camC(t, u):   return tuple(lerp((XC - 0.1, -1.5, 0.55), (XC, -1.2, 0.45), u)), (XC, -0.5, 0.05)
def camD(t, u):   return tuple(lerp((XD - 0.1, -1.5, 0.55), (XD, -1.2, 0.45), u)), (XD, -0.5, 0.05)
def camP(t, u):   return tuple(lerp((XP + 0.9, -2.1, 1.15), (XP + 0.65, -1.7, 0.95), u)), (XP, 0, 0.3)
def camPb(t, u):  return tuple(lerp((XP - 0.85, -1.6, 0.75), (XP - 0.5, -1.25, 0.62), u)), (XP, 0, 0.3)
def camG(t, u):   return tuple(lerp((XG + 0.2, -1.25, 0.48), (XG, -1.0, 0.4), u)), (XG, -0.5, 0.05)
def camH(t, u):   return tuple(lerp((XH, -1.8, 1.55), (XH, -1.45, 1.25), u)), (XH, -0.02, 0.1)
def camE(t, u):   return tuple(lerp((XE + 0.12 + 0.35, -1.95 - 0.5, 1.75 + 0.3), (XE + 0.12, -1.95, 1.75), u)), tuple(lerp((XE, -0.05 - 0.04, 0.04), (XE, -0.05, 0.04), u))
SH = {"S1": (camA, 30), "S1b": (camAb, 35), "S2": (camB, 30), "S2b": (camBb, 30), "S3": (camC, 35), "S3b": (camD, 35), "S4": (camP, 30), "S4b": (camPb, 30),
      "S5": (camG, 35), "S5b": (camH, 30), "S6": (camE, 30)}
def cam_at(name, t):
    fn, ln = SH[name]; a, b = SHOT[name]; f = t * FPS + 1; u = ease((f - a) / max(b - a, 1)); p, aim = fn(t, u); return Vector(p), Vector(aim), ln
def shot_at(t):
    f = fr(t)
    for n in ORDER:
        if SHOT[n][0] <= f <= SHOT[n][1]: return n
    return ORDER[-1]
PLATE_M, _pb = pbr("plate", (0.02, 0.02, 0.03), 0.6, 0.0, 0.7)
def num(txt, t_in, hold, color, dz=0.0, frac=0.72, dist=0.95, dx=0.0, plate=True, tref=None):
    tr = t_in + 0.25 if tref is None else tref; nm = shot_at(tr); cp, ap, ln = cam_at(nm, tr); d = (cp - ap); d.z = d.z * 0.3; d.normalize(); pos = ap + d * dist + Vector((0, 0, dz)) + Vector((-d.y, d.x, 0)).normalized() * dx
    dd = (cp - pos).length; cov = 2 * dd * 10.125 / ln; size = frac * cov / (0.68 * len(txt)); yaw = math.atan2(d.x, -d.y)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = pos; ob.rotation_euler = (D2R(90), 0, yaw)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in); objs = [ob]
    if plate:
        pl = box(tuple(pos - d * 0.02), (frac * cov * 1.12 + 0.2 * size, 0.01, size * 1.55), PLATE_M, (0, 0, yaw)); objs.append(pl)
    for o in objs:
        for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
            o.scale = (k,) * 3 if o is ob else (k * (frac * cov * 1.12 + 0.2 * size), 0.01 * k, k * size * 1.55); o.keyframe_insert("scale", frame=f)
        o.scale = (0.001,) * 3
    return ob
num("SHAVED", 3.0, 1.5, RED, 0.30, 0.62, 0.30)
num("REAL SILVER", t_silver - 0.05, 1.5, WHITEC, 0.25, 0.8, 0.5)
num("FREE SILVER", t_shaved + 0.55, 1.6, GOLD, 0.30, 0.8, 0.55)
num("LOOKS FINE", t_notices - 0.35, 1.4, GREENC, 0.12, 0.7, 0.35)
num("OBVIOUS", t_obvious - 0.1, 1.3, RED, 0.12, 0.62, 0.35)
num("1690s", t_1690 - 0.1, 1.5, GOLD, 0.35, 0.55, 0.6)
num("RIDGED", t_ridged3 + 0.1, 1.2, CYAN, 0.2, 0.62, 0.6)
num("118", t_118 - 0.05, 1.8, GOLD, 0.1, 0.5, 0.35)
num("RING", t_bells - 0.02, 1.2, GOLD, 0.3, 0.45, 0.7)
def cam_shot(name):
    fn, ln = SH[name]; a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = ln; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = 8.0 if ln <= 30 else 6.3
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        t = (f - 1) / FPS; u = ease((f - a) / max(b - a, 1)); p, ai = fn(t, u); cam.location = Vector(p); cam.keyframe_insert("location", frame=f); aim.location = Vector(ai); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
    return cam
CAMS = {n: cam_shot(n) for n in ORDER}
def qtext(cam, line1, line2, f0, f1):
    objs = []
    for i, txt in enumerate((line1, line2)):
        cu = bpy.data.curves.new("q", "FONT"); cu.body = txt; cu.size = 0.082 if i == 0 else 0.07; cu.extrude = 0.008; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = 0.002
        ob = bpy.data.objects.new("q", cu); s.collection.objects.link(ob); ob.parent = cam; ob.location = (0, 0.56 - i * 0.115, -1.3); ob.rotation_euler = (0, 0, 0)
        m, _ = emat(GOLD if i == 1 else WHITEC, 1.4, "q%d" % i); cu.materials.append(m); objs.append(ob)
    pl = box((0, 0, 0), (0.9, 0.3, 0.01), PLATE_M); pl.parent = cam; pl.location = (0, 0.5, -1.31); pl.scale = (0.98, 0.28, 0.01); objs.append(pl)
    for o in objs:
        base = o.scale.copy()
        for f, k in ((1, 0.001), (max(1, f0 - 1), 0.001), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.001)): o.scale = base * k; o.keyframe_insert("scale", frame=f)
        o.scale = base
qtext(CAMS["S1"], "WHY DO COINS", "HAVE RIDGES?", 1, SHOT["S1b"][1])
qtext(CAMS["S6"], "WHY DO COINS", "HAVE RIDGES?", SHOT["S6"][0], N)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
