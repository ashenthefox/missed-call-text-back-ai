# =============================================================== helpers for this short
import bmesh
STEELD = mat("steeld", (0.16, 0.17, 0.20), 0.45, metal=0.9); STEELL = mat("steell", (0.52, 0.54, 0.58), 0.32, metal=1.0); PLATE = mat("plate", (0.70, 0.72, 0.76), 0.25, metal=1.0)
BOLT = mat("bolt", (0.30, 0.31, 0.34), 0.30, metal=1.0); SPARKM = mat("spark", (1, 0.7, 0.2), 0.3, emit=((1.0, 0.65, 0.15), 14.0)); TIPM = mat("tip", (1, 1, 1), 0.3, emit=((1.0, 0.95, 0.85), 30.0))
WIND_M = mat("windm", (0.2, 0.9, 1.0), 0.3, emit=((0.2, 0.9, 1.0), 4.0)); REDM = mat("redm", (1.0, 0.1, 0.05), 0.3, emit=((1.0, 0.12, 0.05), 6.0)); SAND = mat("land", (0.20, 0.22, 0.18), 0.9, emit=((0.25, 0.3, 0.2), 0.35))
SEA = mat("sea", (0.03, 0.10, 0.22), 0.4, emit=((0.03, 0.14, 0.32), 0.7)); CLOUD = mat("cloud", (0.9, 0.95, 1.0), 0.8, emit=((0.75, 0.85, 1.0), 1.6)); LAMPM = mat("lampwin", (1, 0.85, 0.5), 0.4, emit=((1.0, 0.8, 0.45), 2.0))
def tsec(name): return (SHOT[name][0] - 1) / FPS, SHOT[name][1] / FPS
def vis(ob, spans, k=1.0):
    ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=1)
    for t0, t1 in spans:
        f0, f1 = fr(t0), fr(t1)
        for f, v in ((f0 - 1, 0.001), (f0, k), (f1, k), (f1 + 1, 0.001)): ob.scale = (v,) * 3; ob.keyframe_insert("scale", frame=f)
def kl(ob, pairs):
    for t, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=fr(t))
def ks(ob, pairs):
    for t, p in pairs: ob.scale = p if isinstance(p, tuple) else (p,) * 3; ob.keyframe_insert("scale", frame=fr(t))
def lights(X, key=520, rim=120, kz=1.6):
    lamp((X + 0.9, -1.8, kz), key, (1.0, 0.82, 0.62), 1.2); lamp((X - 1.3, 0.9, 1.9), rim, tuple(ACC), 0.7)
def sparks(P, t0, t1, rate=26, seed=1, spread=0.55, size=0.011, up=0.7):
    rr = random.Random(seed); n = int((t1 - t0) * rate)
    for i in range(n):
        ts = t0 + i / rate; life = rr.uniform(0.35, 0.6); v = (rr.uniform(-spread, spread), rr.uniform(-0.30, 0.05), rr.uniform(0.15, up))
        o = sph(P, size * rr.uniform(0.8, 1.5), SPARKM, seg=6, rings=4); o.scale = (0.001,) * 3
        for dt, sc in ((-0.034, 0.001), (0.0, 1.0), (life * 0.5, 0.9), (life, 0.4), (life + 0.034, 0.001)):
            tt = ts + dt; d = max(dt, 0.0)
            o.location = (P[0] + v[0] * d, P[1] + v[1] * d, P[2] + v[2] * d - 2.6 * d * d); o.scale = (sc,) * 3; o.keyframe_insert("location", frame=fr(tt)); o.keyframe_insert("scale", frame=fr(tt))
def joint(X, y=0.0, bolts=True):
    box((X, y + 0.21, 1.0), (0.34, 0.34, 2.4), STEELD, bevel=0.01); gus = box((X, y, 0.9), (0.62, 0.04, 0.62), STEELL, bevel=0.004); out_ = []
    for sx in (1, -1):
        box((X + 0.386 * sx, y + 0.02, 1.36), (0.12, 0.12, 1.2), STEELD, rot=(0, math.radians(40 * sx), 0), bevel=0.01)
        box((X - 0.386 * sx, y + 0.02, 0.44), (0.12, 0.12, 1.2), STEELD, rot=(0, math.radians(40 * sx), 0), bevel=0.01)
    if bolts:
        for dx in (-0.2, 0.0, 0.2):
            for dz in (-0.2, 0.0, 0.2): out_.append(cyl((X + dx, y - 0.035, 0.9 + dz), 0.034, 0.04, BOLT, rot=(math.radians(90), 0, 0), verts=12))
    return gus, out_
def plate_on(X, y, t, beadm, hold_end=None):
    pl = box((X, y - 0.035, 0.9), (0.72, 0.022, 0.72), PLATE, bevel=0.003); pl.scale = (0.001,) * 3
    for f, v in ((fr(t) - 1, 0.001), (fr(t), 1.12), (fr(t) + 3, 1.0)): pl.scale = (v,) * 3; pl.keyframe_insert("scale", frame=f)
    bs = [box((X, y - 0.052, 0.9 + sz * 0.36), (0.72, 0.014, 0.022), beadm) for sz in (1, -1)] + [box((X + sx * 0.36, y - 0.052, 0.9), (0.022, 0.014, 0.72), beadm) for sx in (1, -1)]
    for b_ in bs:
        b_.scale = (0.001,) * 3
        for f, v in ((fr(t) - 1, 0.001), (fr(t) + 1, 1.0)): b_.scale = (v,) * 3; b_.keyframe_insert("scale", frame=f)
    bsd = next(n for n in beadm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for f, v in ((fr(t) - 1, 0.0), (fr(t) + 1, 9.0), (fr(t) + 26, 0.4)): bsd.inputs["Emission Strength"].default_value = v; bsd.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    return pl
WIN = None
def window_mat():
    m = bpy.data.materials.new("windows"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.02, 0.03, 0.05, 1); b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    def mth(op, a_, b_=None, v=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        if isinstance(a_, tuple): nt.links.new(a_[0].outputs[a_[1]], n.inputs[0])
        if b_ is not None: n.inputs[1].default_value = b_
        if v is not None: nt.links.new(v[0].outputs[v[1]], n.inputs[1])
        return n
    zf = mth("MULTIPLY", (sp, "Z"), 10.2); zf = mth("FRACT", (zf, 0)); band = mth("GREATER_THAN", (zf, 0)); band.inputs[1].default_value = 0.38
    xy = nt.nodes.new("ShaderNodeMath"); xy.operation = "ADD"; nt.links.new(sp.outputs["X"], xy.inputs[0]); nt.links.new(sp.outputs["Y"], xy.inputs[1])
    mf = mth("MULTIPLY", (xy, 0), 13.0); mf = mth("FRACT", (mf, 0)); mu = mth("GREATER_THAN", (mf, 0)); mu.inputs[1].default_value = 0.28
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"; nt.links.new(band.outputs[0], both.inputs[0]); nt.links.new(mu.outputs[0], both.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 38.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; nt.links.new(nz.outputs["Fac"], gt.inputs[0]); gt.inputs[1].default_value = 0.50
    lit = nt.nodes.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; nt.links.new(both.outputs[0], lit.inputs[0]); nt.links.new(gt.outputs[0], lit.inputs[1])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; nt.links.new(lit.outputs[0], em.inputs[0]); em.inputs[1].default_value = 0.85
    b.inputs["Emission Color"].default_value = (1.0, 0.82, 0.55, 1); nt.links.new(em.outputs[0], b.inputs["Emission Strength"]); return m
WIN = window_mat()
TW, TH, ST = 1.0, 5.4, 0.70   # tower width, height of the box above the stilts, stilt height
def tower(X, Y=0.0, name="tw"):
    """returns a pivot at the base. 4 stilts at the middle of each side, box body, 45 degree slanted roof with a damper block."""
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); pv.location = (X, Y, 0)
    def pbox(loc, size, m, bevel=0.0):
        o = box(loc, size, m, bevel=bevel); o.parent = pv; o.location = (loc[0] - X, loc[1] - Y, loc[2]); return o
    pbox((X, Y, 0.03), (2.6, 2.6, 0.06), STEELD)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): pbox((X + sx * 0.36, Y + sy * 0.36, ST / 2), (0.16 if sx else 0.20, 0.16 if sy else 0.20, ST), STEELL, bevel=0.01)
    body = pbox((X, Y, ST + TH / 2), (TW, TW, TH), WIN)
    me = bpy.data.meshes.new("roof"); bm = bmesh.new(); h_ = 1.0
    A_ = bm.verts.new((-.5, -.5, 0)); B_ = bm.verts.new((.5, -.5, 0)); C_ = bm.verts.new((.5, .5, 0)); D_ = bm.verts.new((-.5, .5, 0)); E_ = bm.verts.new((-.5, .5, h_)); F_ = bm.verts.new((.5, .5, h_))
    for q in ((A_, D_, C_, B_), (D_, E_, F_, C_), (A_, B_, F_, E_), (A_, E_, D_), (B_, C_, F_)): bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); roof = bpy.data.objects.new("roof", me); s.collection.objects.link(roof); roof.data.materials.append(WIN); roof.parent = pv; roof.location = (0, 0, ST + TH)
    dmp = pbox((X, Y + 0.05, ST + TH + 0.12), (0.32, 0.32, 0.22), mat("damper", (0.1, 0.6, 0.2), 0.3, emit=((0.2, 1.0, 0.35), 3.0)), bevel=0.01)
    return pv, dmp
def spots(X, Y=0.0):
    for i in range(3): lamp((X + (i - 1) * 1.6, Y - 2.6, 0.4), 60, (1.0, 0.78, 0.5), 0.8)
# =============================================================== S1 (x=0): welding close-up on a bolted joint. frame 0 = sparks already flying. S9 pushes back in to this frame
S1X = 0.0; box((S1X, 0, -0.005), (4, 4, 0.01), STEELD); joint(S1X); tipP = (S1X + 0.02, -0.075, 0.9 + 0.20)
tip = sph(tipP, 0.026, TIPM, seg=12, rings=8); tor = cyl((S1X + 0.16, -0.30, 0.9 + 0.36), 0.022, 0.5, STEELD, rot=(math.radians(-35), math.radians(18), 0), verts=10)
for t, sc in ((0.0, 1.0), (0.2, 0.7), (0.4, 1.1), (0.6, 0.8), (END_T + 1, 1.0)): ks(tip, [(t, sc)])
sparks(tipP, -0.7, END_T + 0.5, rate=22, seed=1, spread=0.50, up=0.55)
lamp((S1X + 0.0, -0.45, 1.10), 90, (1.0, 0.6, 0.25), 0.3); lights(S1X + 0.3, key=240, rim=160)
num("SECRETLY FIXED AT NIGHT", "S1", 0.03, hold=1.5, wf=0.62, color=(1.0, 0.85, 0.10))
# =============================================================== S1b/S2/S2b/S4/S6/S8 (x=20): the tower at night
TX = 20.0; pv_t, damper = tower(TX); spots(TX); lamp((TX + 4, 3, 5.5), 900, (0.5, 0.6, 1.0), 4.0); lamp((TX - 3.5, -4, 6.5), 500, tuple(ACC), 4.0)
b1b, b2 = tsec("S1b"); a2b = tsec("S2b")[0]; a4, b4 = tsec("S4"); a6, b6 = tsec("S6")
for zz in (ST + 0.4, ST + 2.6, ST + 4.8):
    for sx, sy, w_, d_ in ((0, -0.51, 1.04, 0.02), (0, 0.51, 1.04, 0.02), (-0.51, 0, 0.02, 1.04), (0.51, 0, 0.02, 1.04)):
        rb = box((TX + sx, sy, zz), (w_, d_, 0.045), REDM)
        rb.scale = (0.001,) * 3
        for t, v in ((a2b - 0.02, 0.001), (a2b + 0.05, 1.0), (a2b + 0.35, 0.6), (a2b + 0.65, 1.0), (a2b + 1.1, 0.0), (a2b + 1.14, 0.001)): ks(rb, [(t, v)])
# sway (S4): the tower leans about the base, damper light goes out at "power"
bd = next(n for n in damper.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for t, v in ((0.0, 3.0), (t_power - 0.05, 3.0), (t_power + 0.25, 0.0), (END_T + 1, 0.0)): bd.inputs["Emission Strength"].default_value = v; bd.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr(t))
sw = [(0.0, 0.0), (a4, 0.0), (a4 + 0.5, 0.012), (a4 + 1.0, -0.02), (a4 + 1.5, 0.03), (a4 + 2.0, -0.045), (b4 - 0.2, 0.05), (b4, 0.0), (END_T + 1, 0.0)]
for t, a_ in sw: pv_t.rotation_euler = (0, a_, 0); pv_t.keyframe_insert("rotation_euler", frame=fr(t))
# S6 welds flashing up the tower (all night) + dawn light
rr = random.Random(7)
for i in range(16):
    zz = ST + 0.3 + rr.uniform(0, 4.8); side = rr.choice((0, 1, 2, 3)); px = (TX + (0.51 if side == 0 else -0.51 if side == 1 else rr.uniform(-.4, .4)), (0.51 if side == 2 else -0.51 if side == 3 else rr.uniform(-.4, .4)))
    if side in (2, 3): px = (TX + rr.uniform(-.4, .4), px[1])
    fl = sph((px[0], px[1], zz), 0.10, TIPM, seg=8, rings=6); fl.scale = (0.001,) * 3; t0 = a6 + 0.1 + i * 0.16
    for k in range(3): ks(fl, [(t0 + k * 0.9 - 0.06, 0.001), (t0 + k * 0.9, 1.0), (t0 + k * 0.9 + 0.3, 0.001)])
dawn = lamp((TX - 5.0, 2.5, 3.0), 0.0, (1.0, 0.55, 0.25), 6.0); dawn.data.energy = 0.0
for t, e in ((a6, 0.0), (t_stop - 0.2, 0.0), (b6 - 0.1, 700.0 * LK), (END_T + 1, 700.0 * LK)): dawn.data.energy = e; dawn.data.keyframe_insert("energy", frame=fr(t))
num("FLAW", "S2b", t_flaw - 0.05, hold=1.2, wf=0.40, color=(1.0, 0.2, 0.12)); num("1978", "S2", t_year - 0.05, hold=1.4, wf=0.42, color=(1.0, 0.85, 0.10))
num("16-YEAR STORM", "S4", t_sixteen - 0.05, hold=1.6, wf=0.62, color=(1.0, 0.3, 0.12), screen_y=0.86); num("ALL NIGHT", "S6", t_all - 0.05, hold=1.4, wf=0.50, color=(1.0, 0.62, 0.08), screen_y=0.88)
num("20 YEARS", "S8", t_twenty - 0.05, hold=1.6, wf=0.46, color=(0.35, 0.9, 1.0), screen_y=0.88)
# =============================================================== S3 (x=60): quartering wind hits the corner
S3X = 60.0; pv3, _ = tower(S3X); spots(S3X); lamp((S3X + 4, 3, 5.5), 700, (0.5, 0.6, 1.0), 4.0); a3, b3 = tsec("S3")
dirv = Vector((1, 1, 0)).normalized(); rr = random.Random(5)
for i in range(30):
    lat = rr.uniform(-1.1, 1.1); zz = ST + rr.uniform(0.3, 2.6); perp = Vector((-dirv.y, dirv.x, 0)); start = Vector((S3X, 0, 0)) + perp * lat - dirv * 2.6 + Vector((0, 0, zz)); end = start + dirv * 3.2
    pv = bpy.data.objects.new("wa", None); s.collection.objects.link(pv); pv.rotation_euler.z = math.atan2(dirv.y, dirv.x); pv.scale = (1.7,) * 3
    sh = cyl((0, 0, 0), 0.014, 0.34, WIND_M, rot=(0, math.radians(90), 0), verts=8, parent=pv); bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.12, vertices=10, location=(0.2, 0, 0)); hd = bpy.context.object; hd.rotation_euler = (0, math.radians(90), 0); hd.data.materials.append(WIND_M); hd.parent = pv
    for cyc in range(4):
        t0 = a3 + 0.05 + i * 0.045 + cyc * 1.15
        if t0 > b3 + 0.3: break
        for t, p, sc in ((t0 - 0.03, start, 0.001), (t0, start, 1.0), (t0 + 0.75, end, 1.0), (t0 + 0.78, end, 0.001)): pv.location = p; pv.scale = (sc * 1.7,) * 3; pv.keyframe_insert("location", frame=fr(t)); pv.keyframe_insert("scale", frame=fr(t))
num("CORNER WINDS", "S3", t_corner - 0.05, hold=1.5, wf=0.62, color=(0.35, 0.9, 1.0), screen_y=0.88)
# =============================================================== S3b (x=80): bolts strain and glow red under the wind
S3BX = 80.0; a3b, b3b = tsec("S3b"); box((S3BX, 0, -0.005), (4, 4, 0.01), STEELD); gus3, bolts3 = joint(S3BX); lights(S3BX + 0.3, key=300, rim=160)
for i, bt in enumerate(bolts3):
    mm = mat(f"bolthot{i}", (0.3, 0.31, 0.34), 0.3, metal=1.0); bt.data.materials[0] = mm; bsd = next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bsd.inputs["Emission Color"].default_value = (1.0, 0.12, 0.05, 1)
    for t, v in ((a3b, 0.0), (a3b + 0.3 + 0.05 * i, 0.0), (a3b + 0.8 + 0.05 * i, 6.0), (b3b, 6.0)): bsd.inputs["Emission Strength"].default_value = v; bsd.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr(t))
    for k in range(8):
        t_ = a3b + 0.2 + 0.18 * k; bt.location = (S3BX + (-0.2, 0.0, 0.2)[i // 3], -0.035 - (0.012 if k % 2 else 0.0), 0.9 + (-0.2, 0.0, 0.2)[i % 3] + (0.008 if k % 2 else -0.008)); bt.keyframe_insert("location", frame=fr(t_))
num("BOLTED", "S3b", t_bolted - 0.05, hold=1.1, wf=0.42, color=(1.0, 0.2, 0.12))
# =============================================================== S5 (x=100): a wall of joints, plates welded on one after another
S5X = 100.0; a5, b5 = tsec("S5"); box((S5X, 0, -0.005), (6, 4, 0.01), STEELD); lights(S5X, key=360, rim=160); rr = random.Random(3); k5 = 0
for col in range(3):
    x_ = S5X - 0.95 + 0.95 * col; gus, bs = joint(x_, y=0.0, bolts=True)
    bm_ = mat(f"bead5_{k5}", (1.0, 0.6, 0.2), 0.3, emit=((1.0, 0.55, 0.15), 0.0)); tt = t_two - 0.2 + 0.40 * k5; plate_on(x_, 0.0, tt, bm_)
    sparks((x_, -0.08, 1.10), tt, tt + 0.9, rate=30, seed=10 + k5, spread=0.4, up=0.5); k5 += 1
num("200 JOINTS", "S5", t_two - 0.05, hold=1.5, wf=0.58, color=(1.0, 0.62, 0.08))
# =============================================================== S5b (x=120): macro of one plate, weld bead glowing
S5BX = 120.0; a5b, b5b = tsec("S5b"); box((S5BX, 0, -0.005), (4, 4, 0.01), STEELD); gus5, bs5 = joint(S5BX); lights(S5BX + 0.3, key=300, rim=160)
bm5 = mat("bead5b", (1.0, 0.6, 0.2), 0.3, emit=((1.0, 0.55, 0.15), 0.0)); plate_on(S5BX, 0.0, a5b + 0.2, bm5); sparks((S5BX - 0.3, -0.08, 1.12), a5b + 0.2, a5b + 1.4, rate=26, seed=21, spread=0.35, up=0.5)
num("2-INCH STEEL", "S5b", t_steel - 0.05, hold=1.4, wf=0.62, color=(0.8, 0.9, 1.0))
# =============================================================== S7 (x=140): hurricane Ella approaches New York, then turns out to sea
S7X = 140.0; a7, b7 = tsec("S7"); sea = box((S7X, 0.0, -0.02), (9, 12, 0.04), SEA); land = box((S7X - 3.6, 0.0, 0.0), (3.2, 12, 0.08), SAND)
for yy in (-3, -1.6, 0.0, 1.4, 3.0): box((S7X - 2.0 + 0.4 * math.sin(yy), yy, 0.0), (0.7, 0.9, 0.08), SAND)
nyc = cyl((S7X - 2.05, 0.9, 0.2), 0.06, 0.4, REDM, verts=16); ks(nyc, [(a7, 1.0), (a7 + 0.5, 1.4), (a7 + 1.0, 1.0), (a7 + 1.5, 1.4), (b7, 1.0)])
hur = bpy.data.objects.new("hur", None); s.collection.objects.link(hur); hur.location = (S7X + 0.8, -4.2, 0.2)
for arm in range(3):
    for j in range(16):
        ang = arm * 2.094 + j * 0.34; rad = 0.10 + 0.045 * j * 1.0; o = sph((rad * math.cos(ang), rad * math.sin(ang), 0.0), 0.10 + 0.015 * j * 0.35, CLOUD, scale=(1, 1, 0.45), seg=10, rings=6); o.parent = hur
cir = sph((0, 0, 0.0), 0.10, TIPM, scale=(1, 1, 0.3)); cir.parent = hur
for t, p in ((a7, (S7X + 0.8, -4.2, 0.2)), (a7 + 1.0, (S7X - 0.3, -2.3, 0.2)), (t_veer - 0.05, (S7X - 1.2, 0.2, 0.2)), (t_veer + 0.4, (S7X - 0.9, 1.4, 0.2)), (b7, (S7X + 2.2, 3.5, 0.2))): kl(hur, [(t, p)])
for t, a_ in ((a7, 0.0), (b7 + 1, 12.0)): hur.rotation_euler = (0, 0, a_); hur.keyframe_insert("rotation_euler", frame=fr(t))
lights(S7X, key=240, rim=100, kz=3.0); lamp((S7X, 0, 3.0), 180, (0.7, 0.85, 1.0), 4.0); num("HURRICANE ELLA", "S7", t_hurr - 0.05, hold=1.6, wf=0.62, color=(0.35, 0.9, 1.0), screen_y=0.90)
