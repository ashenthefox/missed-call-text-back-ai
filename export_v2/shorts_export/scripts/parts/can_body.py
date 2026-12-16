# =============================================================== helpers for this short
import bmesh
ALU = mat("alu", (0.92, 0.93, 0.95), 0.30, metal=0.85); ALU_IN = mat("alu_in", (0.62, 0.65, 0.70), 0.35, metal=1.0)
DIE = mat("die", (0.07, 0.08, 0.11), 0.50, metal=0.10); TABLE = mat("table", (0.035, 0.045, 0.075), 0.50); STEEL = mat("steel", (0.38, 0.40, 0.45), 0.30, metal=1.0)
BELT = mat("belt", (0.05, 0.05, 0.06), 0.8); CAN_RED = mat("canred", (0.80, 0.07, 0.06), 0.25, metal=0.6)
PRESS_M = mat("pressarrow", (0.1, 0.5, 1.0), 0.3, emit=((0.15, 0.55, 1.0), 3.0)); GLOW_M = mat("glowm", (1, 0.8, 0.3), 0.3, emit=((1.0, 0.75, 0.25), 4.0))
SKIN = mat("finger", (0.85, 0.62, 0.50), 0.5); WEIGHT = mat("weight", (0.12, 0.12, 0.14), 0.5, metal=0.4)
CANH = 0.90
def lathe(prof, name, material, angle=2 * math.pi, steps=48, thick=0.006, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = [bm.verts.new((r, 0.0, zz)) for r, zz in prof]
    for a_, b_ in zip(vs, vs[1:]): bm.edges.new((a_, b_))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=angle, steps=steps)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); s.collection.objects.link(o); o.location = loc; o.data.materials.append(material)
    if thick:
        md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = thick; md.offset = -1.0
    return o
P_FINAL = [(0, 0.07), (0.08, 0.068), (0.15, 0.045), (0.18, 0.005), (0.20, 0.0), (0.235, 0.012), (0.244, 0.045), (0.244, 0.70), (0.236, 0.74), (0.218, 0.79), (0.206, 0.83), (0.206, 0.86), (0.222, 0.875), (0.222, 0.89)]
P_FLATB = [(0, 0.0), (0.225, 0.0), (0.244, 0.03), (0.244, 0.70), (0.244, 0.89)]
P_DOMEB = [(0, 0.07), (0.08, 0.068), (0.15, 0.045), (0.18, 0.005), (0.20, 0.0), (0.235, 0.012), (0.244, 0.045), (0.244, 0.89)]
P_CUP = [(0, 0.0), (0.30, 0.0), (0.33, 0.03), (0.33, 0.36)]
def vis(ob, spans, k=1.0):
    """visible only inside the (t0, t1) spans (scale 0.001 otherwise)."""
    ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=1)
    for t0, t1 in spans:
        f0, f1 = fr(t0), fr(t1)
        for f, v in ((f0 - 1, 0.001), (f0, k), (f1, k), (f1 + 1, 0.001)): ob.scale = (v,) * 3; ob.keyframe_insert("scale", frame=f)
def kl(ob, pairs, axis=None):
    for t, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=fr(t))
def ks(ob, pairs):
    for t, p in pairs: ob.scale = p if isinstance(p, tuple) else (p,) * 3; ob.keyframe_insert("scale", frame=fr(t))
def sh_(name):
    return SHOT[name][0], SHOT[name][1]
def tsec(name): return (SHOT[name][0] - 1) / FPS, SHOT[name][1] / FPS
def lights(X, key=520, rim=90, kz=1.6):
    lamp((X + 0.9, -1.7, kz), key, (1.0, 0.97, 0.92), 1.1); lamp((X - 1.3, 0.8, 1.8), rim, tuple(ACC), 0.7)
def caliper(X, y, t0, t1, z=0.012, rx=0.5, gap0=0.20, gap1=0.012):
    for sgn in (1, -1):
        j = box((X + rx, y, z + sgn * gap0 / 2), (0.16, 0.10, 0.03), STEEL, bevel=0.004)
        for t, g in ((t0 - 0.02, gap0), (t0, gap0), (t1, gap1), (t1 + 3, gap1)):
            j.location = (X + rx, y, z + sgn * (g / 2 + 0.015)); j.keyframe_insert("location", frame=fr(t))
def disc(loc, r=0.52, h=0.014, material=ALU): return cyl(loc, r, h, material, verts=64)
def arrows(cx, cy, z0, zs, angs, t0, t1, r_in=0.06, r_out=0.17, scale=1.0):
    """blue pressure arrows inside a cut-away can, pulsing outward"""
    for zi, zz in enumerate(zs):
        for ai, ang in enumerate(angs):
            pv = bpy.data.objects.new("pv", None); s.collection.objects.link(pv); pv.location = (cx, cy, z0 + zz); pv.rotation_euler.z = math.radians(ang)
            shf = cyl((0, 0, 0), 0.007, 0.07, PRESS_M, rot=(0, math.radians(90), 0), verts=8, parent=pv)
            bpy.ops.mesh.primitive_cone_add(radius1=0.022, depth=0.05, vertices=10, location=(0, 0, 0)); hd = bpy.context.object; hd.rotation_euler = (0, math.radians(90), 0); hd.data.materials.append(PRESS_M); hd.parent = pv
            d = 0.04 * (ai + zi)
            for t, rr, sc in ((t0 + d, r_in, 0.001), (t0 + d + 0.12, r_in, scale), (t0 + d + 0.55, r_out, scale), (t0 + d + 1.0, r_in, scale), (t0 + d + 1.45, r_out, scale), (t1, r_out, scale), (t1 + 0.05, r_out, 0.001)):
                pv.scale = (sc,) * 3; pv.keyframe_insert("scale", frame=fr(t)); shf.location = (rr, 0, 0); shf.keyframe_insert("location", frame=fr(t)); hd.location = (rr + 0.06, 0, 0); hd.keyframe_insert("location", frame=fr(t))
def press_set(X, t_hit_, t_end_, camside=False):
    """die + blank + punch. punch descends (moving at frame 0), disc becomes a cup at impact, punch retracts."""
    die = cyl((X, 0, 0.15), 0.78, 0.30, DIE, verts=64); box((X, 0, 0.0), (1.9, 1.9, 0.02), TABLE)
    dsc = disc((X, 0, 0.307)); cup = lathe(P_CUP, "cup", ALU, thick=0.02, loc=(X, 0, 0.30))
    pun = cyl((X, 0, 1.5), 0.30, 0.70, STEEL, verts=48); ram = cyl((X, 0, 2.2), 0.20, 1.4, DIE, verts=24)
    tt0 = tsec("S1")[0] if t_hit_ < 1.5 else t_hit_ - 0.5
    vis(dsc, [(0.0, t_hit_), (t_end_, END_T + 1)]); vis(cup, [(t_hit_, t_end_)])
    kl(pun, [(tt0, (X, 0, 1.30)), (t_hit_, (X, 0, 0.70)), (t_hit_ + 0.18, (X, 0, 0.70)), (t_hit_ + 0.9, (X, 0, 1.45)), (t_end_ - 0.05, (X, 0, 1.45)), (t_end_ + 0.4, (X, 0, 1.30))])
    kl(ram, [(tt0, (X, 0, 2.0)), (t_hit_, (X, 0, 1.40)), (t_hit_ + 0.18, (X, 0, 1.40)), (t_hit_ + 0.9, (X, 0, 2.15)), (t_end_ - 0.05, (X, 0, 2.15)), (t_end_ + 0.4, (X, 0, 2.0))])
    return die, dsc, cup, pun
# =============================================================== S1 (x=0): disc on the die, punch already slamming. loop frame. S9 pans here from the finished can at x+1.0
S1X = 0.0; tH1 = 0.46; tE1 = tsec("S2")[0]
press_set(S1X, tH1, tE1)
fin = lathe(P_FINAL, "fin_can", ALU, thick=0.006, loc=(S1X + 1.25, 0.0, 0.0)); lid = cyl((S1X + 1.25, 0, 0.897), 0.225, 0.014, ALU, verts=48)
tab = box((S1X + 1.25, 0.0, 0.908), (0.10, 0.06, 0.008), ALU_IN, bevel=0.003); lights(S1X + 0.5, key=640)
vis(fin, [(tsec("S9")[0] - 0.05, END_T + 1)]); vis(lid, [(tsec("S9")[0] - 0.05, END_T + 1)]); vis(tab, [(tsec("S9")[0] - 0.05, END_T + 1)])
num("A DISC BECOMES A CAN", "S1", 0.02, hold=1.25, wf=0.62, color=(1.0, 0.85, 0.10))
# =============================================================== S2 (x=20): the flat disc, caliper closes on its edge
S2X = 20.0; box((S2X, 0, 0.0), (2.2, 2.2, 0.02), TABLE)
d2 = disc((S2X, 0, 0.012), r=0.50, h=0.022); lights(S2X, key=560)
caliper(S2X, 0.0, T["answer"]["start"] + 0.3, t_three + 0.2, z=0.012, rx=0.50, gap0=0.22, gap1=0.020)
num("0.3 MM", "S2", t_three - 0.05, hold=1.3, wf=0.46, color=(1.0, 0.62, 0.08))
# =============================================================== S2b (x=40): a pile of blanks drops in
S2BX = 40.0; box((S2BX, 0, 0.0), (2.6, 2.6, 0.02), TABLE); rr = random.Random(11)
for i in range(18):
    tt = tsec("S2b")[0] + 0.05 + 0.10 * i; zz = 0.012 + 0.018 * i; ang = rr.uniform(-0.6, 0.6)
    dd = disc((S2BX + rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03), zz), r=0.50, h=0.016, material=ALU if i % 2 == 0 else ALU_IN); dd.rotation_euler.z = ang
    ks(dd, [(tt - 0.04, 0.001), (tt, 1.0)]); kl(dd, [(tt - 0.04, (S2BX, 0, zz + 0.9)), (tt + 0.07, (S2BX, 0, zz))]); dd.scale = (0.001,) * 3
lights(S2BX, key=620)
# =============================================================== S3 (x=60): the punch drives the blank through the die into a cup
S3X = 60.0; tH3 = T["punch"]["start"] + 0.55; tE3 = tsec("S3b")[0]
press_set(S3X, tH3, tE3); lights(S3X + 0.2, key=600); num("PUNCH", "S3", T["punch"]["start"] + 0.40, hold=1.4, wf=0.50, color=(0.35, 0.9, 1.0))
# =============================================================== S3b (x=80): cups ride a conveyor
S3BX = 80.0; box((S3BX, 0, 0.12), (4.5, 0.62, 0.24), BELT, bevel=0.01)
for i in range(7):
    cp = lathe(P_CUP, f"cp{i}", ALU, thick=0.02, loc=(S3BX - 2.0 + 0.62 * i, 0, 0.24)); cp.scale = (0.8,) * 3
    a_, b_ = tsec("S3b")
    for t, xx in ((a_ - 0.02, S3BX - 2.0 + 0.62 * i), (b_, S3BX - 2.0 + 0.62 * i + 1.7)): cp.location = (xx, 0, 0.24); cp.keyframe_insert("location", frame=fr(t))
lights(S3BX, key=560)
# =============================================================== S4 (x=100): the cup is pushed up through three ironing rings and stretches
S4X = 100.0; a4, b4 = tsec("S4"); ironed = lathe(P_FLATB, "ironed", ALU, thick=0.006, loc=(S4X, 0, 0.0))
for zr in (1.05, 1.42, 1.79): torus((S4X, 0, zr), 0.30, 0.055, STEEL)
cupi = lathe(P_CUP, "cup4", ALU, thick=0.02, loc=(S4X, 0, 0.0)); ramm = cyl((S4X, 0, -0.55), 0.18, 1.0, DIE, verts=24)
tI = t_rings + 0.2; tJ = t_wall + 1.3
vis(cupi, [(a4 - 0.1, tI + 0.2)])
ironed.scale = (1, 1, 0.001); ironed.keyframe_insert("scale", frame=1); ironed.scale = (1, 1, 0.001); ironed.keyframe_insert("scale", frame=fr(tI + 0.16))
for t, k_, zz in ((tI + 0.22, 0.40, 0.55), (tI + 0.95, 0.70, 0.95), (tJ, 1.0, 1.15), (b4, 1.0, 1.25)):
    ironed.scale = (1, 1, k_); ironed.location = (S4X, 0, zz); ironed.keyframe_insert("scale", frame=fr(t)); ironed.keyframe_insert("location", frame=fr(t))
kl(cupi, [(a4 - 0.1, (S4X, 0, 0.30)), (tI + 0.2, (S4X, 0, 0.55))]); kl(ramm, [(a4 - 0.1, (S4X, 0, -0.3)), (tI + 0.22, (S4X, 0, 0.05)), (tI + 0.95, (S4X, 0, 0.45)), (tJ, (S4X, 0, 0.65)), (b4, (S4X, 0, 0.75))])
lights(S4X, key=620, kz=1.9); num("IRON", "S4", t_rings - 0.05, hold=1.2, wf=0.40, color=(0.35, 0.9, 1.0))
# =============================================================== S4b (x=120): the wall is thin: caliper on a cut section
S4BX = 120.0; a4b, b4b = tsec("S4b"); box((S4BX, 0, 0.0), (2.6, 2.6, 0.02), TABLE)
strip = box((S4BX, 0, 0.012), (1.0, 0.72, 0.006), ALU, bevel=0.001); lights(S4BX, key=620); caliper(S4BX, 0.0, a4b + 0.2, t_tenth + 0.2, z=0.012, rx=0.50, gap0=0.20, gap1=0.006)
num("0.1 MM", "S4b", t_tenth - 0.05, hold=1.5, wf=0.46, color=(0.35, 1.0, 0.45))
# =============================================================== S4c (x=280): ironed cans ride the line
S4CX = 280.0; a4c, b4c = tsec("S4c"); box((S4CX, 0, 0.12), (5.0, 0.62, 0.24), BELT, bevel=0.01)
for i in range(6):
    tc = lathe(P_FLATB, f"tc{i}", ALU, thick=0.006, loc=(S4CX - 2.0 + 0.7 * i, 0, 0.24)); tc.scale = (0.8,) * 3
    for t, xx in ((a4c - 0.02, S4CX - 2.0 + 0.7 * i), (b4c, S4CX - 2.0 + 0.7 * i + 2.0)): tc.location = (xx, 0, 0.24); tc.keyframe_insert("location", frame=fr(t))
lights(S4CX, key=620)
# =============================================================== S4d (x=300): tall thin wall, turning
S4DX = 300.0; a4d, b4d = tsec("S4d"); box((S4DX, 0, 0.0), (2.4, 2.4, 0.02), TABLE); turn4 = bpy.data.objects.new("turn4", None); s.collection.objects.link(turn4); turn4.location = (S4DX, 0, 0)
tl = lathe(P_FLATB, "tl", ALU, thick=0.006); tl.parent = turn4
for f, a_ in ((a4d, 0.0), (b4d + 1, math.radians(-240))): turn4.rotation_euler = (0, 0, a_); turn4.keyframe_insert("rotation_euler", frame=f)
lights(S4DX, key=720); num("TALL AND THIN", "S4d", a4d + 0.15, hold=1.5, wf=0.58, color=(0.35, 1.0, 0.45))
# =============================================================== S5 (x=140): the bottom is pressed into a dome (cut-away view)
S5X = 140.0; a5, b5 = tsec("S5"); box((S5X, 0, 0.0), (2.4, 2.4, 0.02), TABLE)
fl = lathe(P_FLATB, "fl5", ALU, angle=1.5 * math.pi, thick=0.006, loc=(S5X, 0, 0.0)); dm = lathe(P_DOMEB, "dm5", ALU, angle=1.5 * math.pi, thick=0.006, loc=(S5X, 0, 0.0))
vis(fl, [(0.0, t_dome - 0.05)]); vis(dm, [(t_dome - 0.05, END_T + 1)])
punch5 = cyl((S5X, 0, -0.35), 0.15, 0.7, STEEL, verts=32); kl(punch5, [(a5, (S5X, 0, -0.45)), (t_dome - 0.35, (S5X, 0, -0.10)), (t_dome, (S5X, 0, 0.0)), (t_dome + 0.5, (S5X, 0, -0.45))])
lights(S5X, key=640); num("DOME", "S5", t_dome - 0.05, hold=1.3, wf=0.42, color=(1.0, 0.62, 0.08)); glow_ob = lathe(P_DOMEB[:6], "domeglow", GLOW_M, angle=1.5 * math.pi, thick=0.0, loc=(S5X, 0, 0.004)); vis(glow_ob, [(t_dome, t_dome + 0.45)])
# =============================================================== S5b (x=160): the dome resists the pressure (arrows push on it from inside)
S5BX = 160.0; a5b, b5b = tsec("S5b"); box((S5BX, 0, 0.0), (2.4, 2.4, 0.02), TABLE)
lathe(P_DOMEB, "dm5b", ALU, angle=1.5 * math.pi, thick=0.006, loc=(S5BX, 0, 0.0)); arrows(S5BX, 0.0, 0.0, [0.12], [100, 130, 160, 190, 220, 250], a5b + 0.1, b5b, scale=2.4)
lights(S5BX, key=640)
# =============================================================== S6 (x=180): top trimmed, neck narrowed
S6X = 180.0; a6, b6 = tsec("S6"); box((S6X, 0, 0.0), (2.4, 2.4, 0.02), TABLE)
straight = lathe(P_DOMEB, "st6", ALU, thick=0.006, loc=(S6X, 0, 0.0)); neck = lathe(P_FINAL, "nk6", ALU, thick=0.006, loc=(S6X, 0, 0.0))
vis(straight, [(0.0, t_narrow - 0.05)]); vis(neck, [(t_narrow - 0.05, END_T + 1)]); neck.scale = (0.001,) * 3
bl = box((S6X + 0.55, 0, 0.88), (0.30, 0.04, 0.05), STEEL, bevel=0.004); kl(bl, [(a6, (S6X + 0.70, 0, 0.88)), (t_trim, (S6X + 0.70, 0, 0.88)), (t_trim + 0.30, (S6X + 0.20, 0, 0.88)), (t_trim + 0.60, (S6X + 0.70, 0, 0.88))])
ringp = cyl((S6X, 0, 0.885), 0.246, 0.026, ALU_IN, verts=48); ringp.scale = (0.001,) * 3
ks(ringp, [(t_trim + 0.24, 0.001), (t_trim + 0.30, 1.0)]); kl(ringp, [(t_trim + 0.30, (S6X, 0, 0.885)), (t_trim + 0.9, (S6X + 0.9, 0.3, 0.05))]); ks(ringp, [(t_trim + 0.9, 1.0), (t_trim + 0.95, 0.001)])
lights(S6X, key=640); num("TRIM + NECK", "S6", t_trim - 0.05, hold=1.8, wf=0.58, color=(0.35, 0.9, 1.0))
# =============================================================== S6b (x=200): the finished empty can turns
S6BX = 200.0; a6b, b6b = tsec("S6b"); box((S6BX, 0, 0.0), (2.4, 2.4, 0.02), TABLE)
turn = bpy.data.objects.new("turn", None); s.collection.objects.link(turn); turn.location = (S6BX, 0, 0)
can6 = lathe(P_FINAL, "can6", ALU, thick=0.006); can6.parent = turn
for f, a_ in ((a6b, 0.0), (b6b + 1, math.radians(300))): turn.rotation_euler = (0, 0, a_); turn.keyframe_insert("rotation_euler", frame=f)
lights(S6BX, key=700); num("EMPTY", "S6b", a6b + 0.1, hold=1.4, wf=0.42, color=(1.0, 0.85, 0.10))
# =============================================================== S7 (x=220): one poke flattens the empty can
S7X = 220.0; a7, b7 = tsec("S7"); box((S7X, 0, 0.0), (2.8, 2.8, 0.02), TABLE)
can7 = lathe(P_FINAL, "can7", ALU, thick=0.006, loc=(S7X, 0, 0.0))
fin7 = sph((S7X + 0.62, 0, 0.45), 0.075, SKIN, scale=(1.6, 1, 1)); tip = cyl((S7X + 0.95, 0, 0.45), 0.05, 0.55, SKIN, rot=(0, math.radians(90), 0), verts=16)
tp = t_poke
kl(fin7, [(a7, (S7X + 0.85, 0, 0.45)), (tp - 0.25, (S7X + 0.62, 0, 0.45)), (tp, (S7X + 0.27, 0, 0.45)), (tp + 0.4, (S7X + 0.27, 0, 0.45)), (tp + 0.7, (S7X + 0.9, 0, 0.45))])
kl(tip, [(a7, (S7X + 1.1, 0, 0.45)), (tp - 0.25, (S7X + 0.87, 0, 0.45)), (tp, (S7X + 0.55, 0, 0.45)), (tp + 0.4, (S7X + 0.55, 0, 0.45)), (tp + 0.7, (S7X + 1.15, 0, 0.45))])
ks(can7, [(a7, (1, 1, 1)), (tp + 0.05, (1, 1, 1)), (t_flat, (1.12, 1.05, 0.55)), (t_flat + 0.18, (1.55, 1.30, 0.22)), (t_flat + 0.5, (1.60, 1.35, 0.20))])
can7.location = (S7X, 0, 0.0); lights(S7X, key=640); num("ONE POKE", "S7", tp - 0.1, hold=1.7, wf=0.50, color=(1.0, 0.25, 0.12))
# =============================================================== S8 (x=240): lid seals it, pressure arrows push the walls out
S8X = 240.0; a8, b8 = tsec("S8"); box((S8X, 0, 0.0), (2.8, 2.8, 0.02), TABLE)
cut8 = lathe(P_FINAL, "cut8", ALU, angle=1.5 * math.pi, thick=0.006, loc=(S8X, 0, 0.0)); lid8 = cyl((S8X, 0, 0.897), 0.225, 0.014, ALU, verts=48)
kl(lid8, [(a8, (S8X, 0, 1.6)), (t_seal - 0.35, (S8X, 0, 1.6)), (t_seal + 0.15, (S8X, 0, 0.897)), (END_T + 1, (S8X, 0, 0.897))])
arrows(S8X, 0.0, 0.0, [0.18, 0.42, 0.66], [100, 135, 170, 205, 240], t_seal + 0.3, b8 + 4.0, r_in=0.05, r_out=0.16, scale=2.0)
lights(S8X, key=640); num("SEALED", "S8", t_seal - 0.05, hold=1.4, wf=0.50, color=(0.35, 0.9, 1.0))
# =============================================================== S8b (x=260): the sealed can carries a heavy block
S8BX = 260.0; a8b, b8b = tsec("S8b"); box((S8BX, 0, 0.0), (2.8, 2.8, 0.02), TABLE)
fin8 = lathe(P_FINAL, "fin8", ALU, thick=0.006, loc=(S8BX, 0, 0.0)); lid8b = cyl((S8BX, 0, 0.897), 0.225, 0.014, ALU, verts=48)
blk = box((S8BX, 0, 1.6), (0.46, 0.46, 0.30), WEIGHT, bevel=0.02); kl(blk, [(a8b, (S8BX, 0, 1.6)), (a8b + 0.9, (S8BX, 0, 1.6)), (a8b + 1.35, (S8BX, 0, 1.065)), (END_T + 1, (S8BX, 0, 1.065))])
lights(S8BX, key=700); num("HELD UP", "S8b", a8b + 1.0, hold=1.6, wf=0.52, color=(0.35, 1.0, 0.45))
# S9 reuses the S1 set (pan from the finished can back to the disc on the die)
