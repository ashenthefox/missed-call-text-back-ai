"""Short: why airplane windows have a tiny hole. usage: short_window.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo7"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"tiny": ("tiny", "teeny"), "inner": ("inner", "enner", "inter")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
END_T = T["fog"]["end"] + 0.9; N = fr(END_T)
ORDER = ["S1", "S2", "S3", "S4", "S5", "S6"]; LINES = ["hook", "layers", "push", "hole", "outer", "fog"]
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_tiny = W("tiny", "hook", 0.9); t_hole1 = W("hole", "hook", 1.3)
t_outer2 = W("outer", "layers", 1.2); t_mid2 = W("middle", "layers", 1.7); t_inner2 = W("inner", "layers", 2.3)
t_cabin = W("cabin", "push", 1.0); t_out = W("outward", "push", 2.0)
t_mid4 = W("middle", "hole", 1.3); t_lets = W("lets", "hole", 2.0); t_gap = W("gap", "hole", 3.2)
t_outer5 = W("outer", "outer", 0.7); t_full = W("full", "outer", 1.4)
t_moist = W("moisture", "fog", 0.9); t_fog = W("fog", "fog", 2.4)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(tiny=t_tiny, hole1=t_hole1, outer2=t_outer2, mid2=t_mid2, inner2=t_inner2, cabin=t_cabin, out=t_out, mid4=t_mid4, lets=t_lets, gap=t_gap, outer5=t_outer5, full=t_full, moist=t_moist, fog=t_fog).items()})
    GL = [t_hole1, t_outer2, t_out, t_lets, t_full, t_moist]; NU = [t_outer2, t_mid2, t_inner2, t_cabin, t_full, t_fog]
    ZM = [[t_hole1, 0.18, 1.2], [t_outer2, 0.16, 1.1], [t_out, 0.16, 1.12], [t_lets, 0.16, 1.1], [t_full, 0.18, 1.2], [t_fog, 0.2, 1.15]]
    SK = [[t_out, 0.30, 12], [t_full, 0.35, 16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["fog"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sw_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.012, 0.02, 0.045, 1); bg.inputs[1].default_value = 1.0
z.sun(elev=35, azim=120, strength=1.6, color=(0.8, 0.9, 1.0), angle=4)
ORANGE = (1.0, 0.42, 0.05); CYAN = (0.1, 0.8, 1.0); GREEN = (0.25, 1.0, 0.45); GOLD = (1.0, 0.65, 0.08); WHITE = (1, 1, 1); D2R = math.radians
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, alpha=1.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else: nt.links.new(em.outputs[0], o.inputs[0])
    return m, em
# ---------- pane: translucent principled with emission driver
def pane_mat(col, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.15; b.inputs["Alpha"].default_value = 0.55
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = 0.35; return m, b
def rrect(w, h, r, n=10):
    pts = []; hw, hh = w / 2 - r, h / 2 - r
    for cx, cy, a0 in ((hw, hh, 0), (-hw, hh, 90), (-hw, -hh, 180), (hw, -hh, 270)):
        pts += [(cx + r * math.cos(D2R(a0 + 90 * i / n)), cy + r * math.sin(D2R(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts
def prism(name, pts, z0, z1, m):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me)
    s.collection.objects.link(ob); me.materials.append(m); return ob
PW, PH, PT = 1.30, 2.8, 0.14; PZ = 0.2; YC = {"inner": -0.9, "mid": 0.0, "outer": 0.9}
HOLE = (0.0, -0.95 + PZ + 0.15)  # (x, z)
HR = 0.11
PM = {}; PB = {}
for k, col in (("inner", GREEN), ("mid", CYAN), ("outer", GOLD)):
    m, b = pane_mat(col, "pm_" + k); PM[k] = m; PB[k] = b
    ob = prism("pane_" + k, rrect(PW, PH, 0.35), -PT / 2, PT / 2, m); ob.rotation_euler = (D2R(90), 0, 0); ob.location = (0, YC[k], PZ)
    if k == "mid":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=HR, depth=0.6, location=(HOLE[0], YC[k], HOLE[1])); cu = bpy.context.object; cu.rotation_euler = (D2R(90), 0, 0); cu.hide_render = True; cu.display_type = "WIRE"
        md = ob.modifiers.new("hole", "BOOLEAN"); md.object = cu; md.operation = "DIFFERENCE"; md.solver = "EXACT"
# hole ring glow (emissive torus)
rm, rem = emat(CYAN, 0.0, 1.0, "ring")
bpy.ops.mesh.primitive_torus_add(major_radius=HR + 0.015, minor_radius=0.014, major_segments=40, minor_segments=8, location=(HOLE[0], YC["mid"], HOLE[1])); ring = bpy.context.object; ring.rotation_euler = (D2R(90), 0, 0); ring.data.materials.append(rm)
# floor for grounding
fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Base Color"].default_value = (0.02, 0.03, 0.06, 1); fb.inputs["Roughness"].default_value = 0.25
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, PZ - PH / 2 - 0.02)); bpy.context.object.data.materials.append(fm)
def key_em(inp, pairs):
    for f, v in pairs: inp.default_value = v; inp.keyframe_insert("default_value", frame=f)
def pulse_pane(k, t, hold, color, peak=2.2):
    b = PB[k]; base = 0.35; f0, f1, f2 = fr(t), fr(t + 0.15), fr(t + hold)
    b.inputs["Emission Color"].default_value = (*color, 1)
    key_em(b.inputs["Emission Strength"], ((f0 - 1, base), (f0, base), (f1, peak), (f1 + 6, peak * 0.7), (f2, base)))
def pulse_ring(t, hold, peak=6.0):
    f0, f1, f2 = fr(t), fr(t + 0.12), fr(t + hold)
    key_em(rem.inputs["Strength"], ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f2, peak * 0.8), (f2 + 8, 0.0)))
def num(txt, loc, t_in, hold=1.4, size=0.2, color=GOLD, rotz=0.0, rotx=90.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(rotx), 0, rotz)
    m, _ = emat(color, 1.6, 1.0, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def key(ob, f, loc=None, rot=None, scl=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: ob.scale = scl; ob.keyframe_insert("scale", frame=f)
# ---------- particles
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0); sph = bpy.context.object; sph_mesh = sph.data; bpy.data.objects.remove(sph)
CABM, _ = emat((0.05, 0.45, 1.0), 1.6, 1.0, "cab"); OUTM, _ = emat((0.3, 0.35, 0.6), 0.8, 1.0, "outp"); G2M, _ = emat((0.0, 0.7, 1.0), 2.0, 1.0, "g2"); FOGM, _ = emat((1.0, 1.0, 1.0), 3.0, 1.0, "fog")
MESHES = {}
def spawn(name, mat, r):
    if mat.name not in MESHES: me = sph_mesh.copy(); me.materials.clear(); me.materials.append(mat); MESHES[mat.name] = me
    ob = bpy.data.objects.new(name, MESHES[mat.name]); s.collection.objects.link(ob); ob.scale = (r, r, r); return ob
class Walker:
    def __init__(self, box, p0, sp=0.5):
        self.b = box; self.p = list(p0); self.v = [random.uniform(-sp, sp) for _ in range(3)]; self.sp = sp
    def step(self, dt, drift=(0, 0, 0)):
        for i in range(3):
            self.v[i] += random.gauss(0, 1.2) * dt + drift[i] * dt
            self.v[i] = max(-self.sp * 1.6, min(self.sp * 1.6, self.v[i])); self.p[i] += self.v[i] * dt
            lo, hi = self.b[i]
            if self.p[i] < lo: self.p[i] = lo; self.v[i] = abs(self.v[i])
            if self.p[i] > hi: self.p[i] = hi; self.v[i] = -abs(self.v[i])
random.seed(11)
XB = (-0.58, 0.58); ZB = (PZ - PH / 2 + 0.12, PZ + PH / 2 - 0.12)
FPSTEP = 2
a_all = 1; b_all = N
def animate_walkers(objs, walkers, scale_fn=None, drift_fn=None):
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS
        for ob, w in zip(objs, walkers):
            if (f - a_all) % FPSTEP == 0 or f == b_all:
                dr = drift_fn(t) if drift_fn else (0, 0, 0); w.step(FPSTEP / FPS, dr); key(ob, f, tuple(w.p))
cab = [spawn("cab", CABM, 0.035) for _ in range(70)]
cw = [Walker(((-2.35, -0.12), XB, ZB), (random.uniform(-2.3, -0.15), random.uniform(*XB), random.uniform(*ZB))) for _ in range(70)]
# axis order for walker is (y, x, z): positions stored as (y, x, z) -> convert when keying
def key_yxz(ob, f, p): key(ob, f, (p[1], p[0], p[2]))
def animate(objs, walkers, drift_fn=None):
    for f in range(a_all, b_all + 1):
        if (f - a_all) % FPSTEP == 0 or f == b_all:
            t = (f - 1) / FPS
            for ob, w in zip(objs, walkers):
                w.step(FPSTEP / FPS, drift_fn(t) if drift_fn else (0, 0, 0)); key_yxz(ob, f, w.p)
animate(cab, cw, drift_fn=lambda t: (1.6, 0, 0) if t_cabin - 0.1 < t < t_out + 1.5 else (0.3, 0, 0))
outs = [spawn("outp", OUTM, 0.03) for _ in range(7)]; ow = [Walker(((1.05, 2.4), XB, ZB), (random.uniform(1.1, 2.3), random.uniform(*XB), random.uniform(*ZB)), 0.6) for _ in range(7)]
animate(outs, ow)
# gap-2 population fades in through the hole during S4
g2 = [spawn("g2", G2M, 0.035) for _ in range(46)]; gw = [Walker(((0.09, 0.81), (-0.55, 0.55), ZB), (0.09, HOLE[0], HOLE[1]), 0.45) for _ in range(46)]
t_g0 = t_lets - 0.1; t_g1 = t_gap + 0.9; appear = [t_g0 + (t_g1 - t_g0) * i / len(g2) for i in range(len(g2))]
for ob, w, ta in zip(g2, gw, appear):
    r = 0.035
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS
        if (f - a_all) % FPSTEP == 0 or f == b_all:
            if t < ta: w.p = [0.09, HOLE[0], HOLE[1]]; sc = 0.001
            else:
                w.step(FPSTEP / FPS); sc = r * min(1.0, (t - ta) / 0.15 + 0.05)
            key(ob, f, (w.p[1], w.p[0], w.p[2]), scl=(sc, sc, sc))
# stream travellers cabin -> hole -> gap 2 (S4)
trav = [spawn("trav", CABM, 0.05) for _ in range(10)]
for i, ob in enumerate(trav):
    ts = t_lets - 0.35 + i * 0.28; yy0 = -1.7; zoff = random.uniform(-0.35, 0.35); xoff = random.uniform(-0.3, 0.3)
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS; u = (t - ts) / 1.15
        if 0 <= u <= 1:
            yv = -1.7 + (0.55 + 1.7) * u; zv = HOLE[1] + zoff * (1 - ease(min(1, u / 0.55))); xv = HOLE[0] + xoff * (1 - ease(min(1, u / 0.55))); sc = 0.05
        else: yv, zv, xv, sc = -1.7, HOLE[1], HOLE[0], 0.001
        key(ob, f, (xv, yv, zv), scl=(sc, sc, sc))
# moisture droplets: appear in gap 2, drift to the hole, escape to the cabin (S6)
mo = [spawn("fogp", FOGM, 0.045) for _ in range(16)]
for i, ob in enumerate(mo):
    ts = t_moist - 0.15 + i * 0.16; p0 = (random.uniform(-0.45, 0.45), random.uniform(0.15, 0.75), random.uniform(HOLE[1] + 0.2, HOLE[1] + 1.1))
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS; u = (t - ts) / 1.7
        if u < 0 or u > 1: key(ob, f, p0, scl=(0.001,) * 3); continue
        if u < 0.5: q = lerp(p0, (HOLE[0], 0.12, HOLE[1]), ease(u / 0.5)); sc = 0.045
        else: q = lerp((HOLE[0], 0.12, HOLE[1]), (HOLE[0] + random.Random(i).uniform(-0.3, 0.3), -1.5, HOLE[1] - 0.15), ease((u - 0.5) / 0.5)); sc = 0.045 * (1 - 0.7 * (u - 0.5) / 0.5)
        key(ob, f, (q[0], q[1], q[2]), scl=(sc, sc, sc))
# pressure arrows (cabin -> outward)
am, aem = emat(ORANGE, 0.0, 1.0, "arrow"); arrows = []
for i, zz in enumerate((-0.8, -0.2, 0.4, 1.0, 1.55)):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.11, radius2=0.0, depth=0.30, location=(0, -1.55, zz)); c = bpy.context.object; c.rotation_euler = (D2R(-90), 0, 0); c.data.materials.append(am)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.035, depth=0.5, location=(0, -1.95, zz)); cy = bpy.context.object; cy.rotation_euler = (D2R(90), 0, 0); cy.data.materials.append(am)
    cy.parent = None; arrows.append((c, cy, zz))
def arrow_pulse(t, hold, y_to, peak=5.0, pane_dx=0.0):
    f0, f1, f2 = fr(t), fr(t + 0.2), fr(t + hold)
    for c, cy, zz in arrows:
        for f, k, dy in ((f0 - 1, 0.001, 0), (f0, 0.001, 0), (f1, 1.0, 0), (f2, 1.0, 0.2), (f2 + 4, 0.001, 0.2)):
            c.scale = (k, k, k); c.location = (pane_dx, y_to - 0.25 + dy, zz); cy.scale = (k, k, k); cy.location = (pane_dx, y_to - 0.7 + dy, zz)
            c.keyframe_insert("scale", frame=f); c.keyframe_insert("location", frame=f); cy.keyframe_insert("scale", frame=f); cy.keyframe_insert("location", frame=f)
    key_em(aem.inputs["Strength"], ((f0 - 1, 0.0), (f1, peak), (f2, peak), (f2 + 4, 0.0)))
for c, cy, zz in arrows: c.scale = cy.scale = (0.001,) * 3
# ---------- pane / label events
HZ = 1.85
RZ = D2R(90)
# S1: hole ring glow at "tiny hole"
pulse_ring(t_tiny, 2.2, 6.0)
# S2: panes glow in turn + labels
pulse_pane("outer", t_outer2, 0.9, GOLD, 2.4); pulse_pane("mid", t_mid2, 0.9, CYAN, 2.4); pulse_pane("inner", t_inner2, 0.9, GREEN, 2.4)
num("OUTER", (0.8, YC["outer"] - 0.12, 1.3), t_outer2, 1.0, 0.14, GOLD, RZ); num("MIDDLE", (0.8, YC["mid"], 1.3), t_mid2, 1.0, 0.14, CYAN, RZ); num("INNER", (0.8, YC["inner"] + 0.15, 1.3), t_inner2, 1.2, 0.14, GREEN, RZ)
# S3: cabin label + arrows push
num("CABIN AIR", (0.8, -0.65, 1.3), t_cabin, 1.4, 0.17, (0.4, 0.8, 1.0), RZ)
arrow_pulse(t_out - 0.05, 1.6, -0.95, 5.0)
# S4: hole + middle glow, then streams
pulse_pane("mid", t_mid4, 1.2, CYAN, 2.4); pulse_ring(t_lets - 0.4, 3.2, 7.0)
# S5: outer pane takes the load
pulse_pane("outer", t_outer5, 3.4, ORANGE, 3.2); arrow_pulse(t_full - 0.1, 2.0, 0.7, 5.0)
# S6: moisture escapes
num("NO FOG", (0.8, 0.0, 0.75), t_fog, 1.6, 0.24, (0.8, 0.95, 1.0), RZ)
# ================= cameras
def cam_shot(name, posf, aimf, lens=30, fstop=7.0, shake=0.008):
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
hz = HOLE[1]
def s1pos(u, f):
    t = (f - 1) / FPS; v = seg(t, t_tiny - 0.5, t_hole1 + 0.35)
    return lerp((-0.7, -4.6, 0.7), (-0.25, -2.2, hz + 0.5), v)
def s1aim(u, f):
    t = (f - 1) / FPS; v = seg(t, t_tiny - 0.5, t_hole1 + 0.35)
    return lerp((0, 0, PZ), (0, 0, hz), v)
cam_shot("S1", s1pos, s1aim, lens=32, fstop=8.0)
cam_shot("S2", mv((4.1, -1.2, 0.8), (3.9, -0.8, 0.7)), mv((0, 0, 0.35), (0, 0, 0.35)), lens=30)
cam_shot("S3", mv((4.1, -0.9, 0.7), (3.8, -0.4, 0.7)), mv((0, -0.4, 0.3), (0, -0.2, 0.3)), lens=30)
cam_shot("S4", mv((3.6, -0.7, 0.0), (2.9, 0.1, -0.1)), mv((0, -0.2, -0.2), (0, 0.15, -0.3)), lens=30)
cam_shot("S5", mv((4.1, -0.5, 0.7), (3.8, 0.2, 0.6)), mv((0, 0.2, 0.3), (0, 0.5, 0.4)), lens=30)
cam_shot("S6", mv((3.9, -0.6, 0.3), (3.5, -0.2, 0.1)), mv((0, 0, -0.1), (0, -0.2, -0.3)), lens=30)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
