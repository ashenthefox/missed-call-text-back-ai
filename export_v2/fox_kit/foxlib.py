"""Ashen v2 rig + props (Blender 5.x, Cycles CPU). No bpy.ops: direct meshes."""
import bpy, bmesh, math, random, os, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
GEN = os.environ.get("FOX_GEN", "/home/claude/fox_kit/gen"); D2R = math.radians
def S(): return bpy.context.scene
def ease(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / max(b - a, 1e-6))
def lerp(p, q, t): return Vector(p).lerp(Vector(q), t)
def link(o, parent=None):
    S().collection.objects.link(o)
    if parent is not None: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None): e = bpy.data.objects.new(name, None); link(e, parent); e.location = loc; return e
# ---------- materials
def mat(name, col=(1, 1, 1), rough=.6, metal=0., emit=0., objcol=False, vcol=None, sheen=0., coat=0., bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = .4
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if objcol: n = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    if vcol: n = nt.nodes.new("ShaderNodeAttribute"); n.attribute_name = vcol; nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    if bump:
        sc, st, kind = bump; tc = nt.nodes.new("ShaderNodeTexCoord"); bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = st; bm.inputs["Distance"].default_value = .01
        if kind == "knit": tx = nt.nodes.new("ShaderNodeTexWave"); tx.inputs["Scale"].default_value = sc; tx.inputs["Distortion"].default_value = 1.0
        elif kind == "brick": tx = nt.nodes.new("ShaderNodeTexBrick"); tx.inputs["Scale"].default_value = sc
        else: tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = sc
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"]); nt.links.new(tx.outputs["Color"], bm.inputs["Height"]); nt.links.new(bm.outputs[0], b.inputs["Normal"])
    return m
def emat(name, col, strength): 
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
def furmat(name, tip=1.7, rough=.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .25
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "fcol"; h = nt.nodes.new("ShaderNodeHairInfo"); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .55; r.inputs["To Max"].default_value = tip
    x = nt.nodes.new("ShaderNodeVectorMath"); x.operation = "SCALE"; nt.links.new(h.outputs["Intercept"], r.inputs["Value"]); nt.links.new(a.outputs["Color"], x.inputs[0]); nt.links.new(r.outputs[0], x.inputs["Scale"]); nt.links.new(x.outputs[0], b.inputs["Base Color"]); return m
# ---------- mesh helpers
def me_obj(name, me, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), smooth=True):
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot; o.scale = sc
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        if len(me.materials) < len(mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def bm_me(fn, name="m"):
    bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def sph(c, r, mat_, parent=None, sc=(1, 1, 1), rot=(0, 0, 0), u=28, v=18): return me_obj("sph", bm_me(lambda b: bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=r)), mat_, parent, c, rot, sc)
def cyl(c, r, d, mat_, parent=None, rot=(0, 0, 0), r2=None, v=28, bev=.0):
    def f(b):
        bmesh.ops.create_cone(b, cap_ends=True, segments=v, radius1=r, radius2=r if r2 is None else r2, depth=d)
        if bev: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8], offset=bev, segments=3, affect="EDGES", profile=.5)
    o = me_obj("cyl", bm_me(f), mat_, parent, c, rot); auto(o); return o
def auto(o, ang=40):
    me = o.data; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=D2R(ang))
def box(c, sz, mat_, parent=None, rot=(0, 0, 0), bev=.0):
    def f(b):
        bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=sz, verts=b.verts)
        if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=3, affect="EDGES", profile=.5)
    o = me_obj("box", bm_me(f), mat_, parent, c, rot); auto(o); return o
def tube(pts, r, mat_, parent=None, res=6, cyc=False):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = res; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = not cyc; sp.use_cyclic_u = cyc; sp.order_u = min(4, len(pts)); o = bpy.data.objects.new("tube", cu); link(o, parent); cu.materials.append(mat_); return o
def txt(body, size, m, extrude=.04, bevel=.012, font=None):
    cu = bpy.data.curves.new("tx", "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude * size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = bevel * size; cu.bevel_resolution = 2
    if font: cu.font = font
    o = bpy.data.objects.new("tx", cu); link(o); cu.materials.append(m); return o
def npz_obj(name, m, parent, loc=(0, 0, 0), sc=(1, 1, 1), fur=True, fm=None, dens=1.0):
    d = np.load(f"{GEN}/{name}.npz"); me = bpy.data.meshes.get("npz_" + name)
    if me is None:
        me = bpy.data.meshes.new("npz_" + name); me.from_pydata(d["v"].tolist(), [], d["f"].tolist()); a = me.color_attributes.new("vcol", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[d["col"], np.ones(len(d["col"]))].astype(np.float32).ravel())
    o = me_obj(name, me, m, parent, loc, (0, 0, 0), sc); fo = None
    if fur:
        hc = bpy.data.hair_curves.get("fur_" + name)
        if hc is None:
            q = np.load(f"{GEN}/{name}_fur.npz"); P = q["pts"]; C = q["col"]; k = int(len(P) * dens); P, C = P[:k], C[:k]; n, sg = P.shape[:2]
            hc = bpy.data.hair_curves.new("fur_" + name); hc.add_curves([sg] * n); hc.attributes["position"].data.foreach_set("vector", P.reshape(-1))
            ra = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT"); taper = np.linspace(1, .18, sg); ra.data.foreach_set("value", (float(q["rad"]) * np.tile(taper, n)).astype(np.float32))
            ca = hc.attributes.new("fcol", "FLOAT_COLOR", "CURVE"); ca.data.foreach_set("color", np.c_[C, np.ones(n)].astype(np.float32).ravel()); hc.materials.append(fm)
        fo = bpy.data.objects.new("fur_" + name, hc); link(fo, o)
    return o
# ---------- eye with radial iris shader; gaze = rotation of the ball
def eyemat(name="eyeball", iris=(1.0, .42, .02), pupil=.30, irisr=.62):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .12; b.inputs["Coat Weight"].default_value = .6
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); 
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[2], cb.inputs[1]); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(cb.outputs[0], ln.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = 0; nt.links.new(sp.outputs[1], gt.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.004, .004, .008, 1); e[1].position = 1; e[1].color = (.93, .94, .97, 1)
    for pos, c in ((pupil, (.004, .004, .008)), (pupil + .02, tuple(x * .35 for x in iris)), (pupil + .14, iris), (irisr - .05, tuple(min(1, x * 1.1 + .06) for x in iris)), (irisr - .015, tuple(x * .18 for x in iris)), (irisr + .015, (.93, .94, .97))):
        q = e.new(pos); q.color = (*c, 1)
    nt.links.new(ln.outputs["Value"], r.inputs[0]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.93, .94, .97, 1); nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; return m
def half_sphere(name, r, u=28, v=16):
    def f(b): bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=r); bmesh.ops.delete(b, geom=[x for x in b.verts if x.co.z < -1e-4], context="VERTS")
    return bm_me(f, name)
class Eye:
    def __init__(s, parent, loc, r, em, lidm, him, sx):
        s.sock = empty("sock", loc, parent); s.sock.scale = (1, .92, 1.10); s.ball = sph((0, 0, 0), 1.0, em, s.sock, (r, r, r)); s.r = r
        s.hi = empty("hi", (0, 0, 0), s.sock); sph((-.30 * r, -.90 * r, .40 * r), .17 * r, him, s.hi, u=12, v=8); sph((.26 * r, -.97 * r, -.22 * r), .075 * r, him, s.hi, u=10, v=6)
        s.up = me_obj("lid", half_sphere("lid", 1.0), lidm, s.sock, sc=(r * 1.07,) * 3); s.lo = me_obj("lidl", half_sphere("lidl", 1.0), lidm, s.sock, sc=(r * 1.06,) * 3); s.sx = sx
    def pose(s, f, yaw, pitch, up, lo, big=1.0, tilt=0.0):
        """up: 0 open .. 1 closed; lo: 0 open .. 1 closed; tilt: brow angle deg (+ = angry)"""
        s.ball.rotation_euler = (D2R(pitch), 0, D2R(yaw)); s.ball.keyframe_insert("rotation_euler", frame=f)
        s.up.rotation_euler = (D2R(-38 + 118 * up), D2R(s.sx * tilt), 0); s.lo.rotation_euler = (D2R(180 + 52 - 70 * lo), 0, 0); s.up.keyframe_insert("rotation_euler", frame=f); s.lo.keyframe_insert("rotation_euler", frame=f)
        s.sock.scale = (big, .92 * big, 1.10 * big); s.sock.keyframe_insert("scale", frame=f)
# ---------- two-bone limb
class Limb:
    def __init__(s, r0, r1, L0, L1, mt, endm, end_r, end_sc=(1, 1, 1), parent=None, foot=False, end_off=(0, 0, 0)):
        s.L0, s.L1 = L0, L1; s.parent = parent; s.a = empty("la", (0, 0, 0), parent); s.b = empty("lb", (0, 0, 0), parent); s.e = empty("le", (0, 0, 0), parent)
        for q in (s.a, s.b, s.e): q.rotation_mode = "QUATERNION"
        for pv, L, ra, rb in ((s.a, L0, r0, (r0 + r1) / 2), (s.b, L1, (r0 + r1) / 2, r1)):
            cyl((0, 0, L / 2), ra, L, mt, pv, r2=rb, v=20); sph((0, 0, 0), ra * (.975 if pv is s.b else 1), mt, pv, u=20, v=12); sph((0, 0, L), rb * (1 if pv is s.a else .99), mt, pv, u=20, v=12)
        if endm is not None: sph(end_off, end_r, endm, s.e, end_sc, u=20, v=14)
    def pose(s, f, p0, p1, pole, endq=None, key=True):
        p0, p1, pole = Vector(p0), Vector(p1), Vector(pole); d = p1 - p0; L = d.length; M = s.L0 + s.L1; st = max(1.0, L / (M * .999)); l0, l1 = s.L0 * st, s.L1 * st; L = max(L, 1e-4); u = d / L
        ca = max(-1, min(1, (l0 * l0 + L * L - l1 * l1) / (2 * l0 * L))); h = l0 * math.sqrt(max(0, 1 - ca * ca)); pp = (pole - p0) - u * (pole - p0).dot(u); pp = pp.normalized() if pp.length > 1e-5 else Vector((1, 0, 0)); k = p0 + u * (l0 * ca) + pp * h
        for q, A, B in ((s.a, p0, k), (s.b, k, p1)): q.location = A; q.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((B - A).normalized()); q.scale = (1, 1, st)
        s.e.location = p1; s.e.rotation_quaternion = endq if endq is not None else Quaternion()
        for q in (s.a, s.b, s.e):
            q.keyframe_insert("location", frame=f); q.keyframe_insert("rotation_quaternion", frame=f)
            if q is not s.e: q.keyframe_insert("scale", frame=f)
class Fox:
    HEADZ = .86
    def __init__(s, loc=(0, 0, 0), yaw=0., dens=1.0, hat=None):
        M = s.M = dict(skin=mat("fskin", rough=.85, vcol="vcol"), fur=furmat("fur"), dark=mat("fdark", (.018, .018, .026), .55, sheen=.6), limb=mat("flimb", (.12, .14, .205), .8, sheen=.8), nose=mat("fnose", (.012, .012, .018), .16, coat=.8), mouth=mat("fmouth", (.24, .012, .03), .6),
                       tong=mat("ftong", (.95, .16, .24), .35), tooth=mat("ftooth", (.95, .93, .86), .25), scarf=mat("fscarf", (1.0, .20, .012), .8, sheen=.7, bump=(26, .55, "knit")), scarf2=mat("fscarf2", (.95, .85, .62), .8), eye=eyemat(), lid=mat("flid", (.10, .115, .17), .75, sheen=.6), hi=emat("fhi", (1, 1, 1), 5.))
        s.root = empty("fox", loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("hips", (0, 0, 0), s.root); s.body = npz_obj("body", M["skin"], s.hips, fm=M["fur"], dens=dens)
        s.neck = empty("neck", (0, 0, s.HEADZ), s.hips); s.head = npz_obj("head", M["skin"], s.neck, fm=M["fur"], dens=dens)
        sph((0, -.475, .172), .040, M["nose"], s.neck, (1.25, .9, .85)); sph((0, -.30, .085), .085, M["mouth"], s.neck, (.78, 1.35, .42))
        s.jaw = empty("jawp", (0, -.215, .098), s.neck); npz_obj("jaw", M["skin"], s.jaw, fm=M["fur"], dens=dens); sph((0, -.10, .012), .055, M["tong"], s.jaw, (.8, 1.7, .32))
        for sx in (-1, 1): cyl((sx * .036, -.408, .098), .0105, .040, M["tooth"], s.neck, (math.pi, 0, 0), r2=.001, v=10)
        s.eyes = {sx: Eye(s.neck, (sx * .128, -.212, .285), .093, M["eye"], M["lid"], M["hi"], sx) for sx in (-1, 1)}
        s.ears = {}
        for sx in (-1, 1): e = empty("ear", (sx * .185, .045, .475), s.neck); npz_obj("ear", M["skin"], e, fm=M["fur"], dens=dens); s.ears[sx] = e
        s.scarf = empty("scarf", (0, 0, .835), s.hips); tube([(.175 * math.cos(a), .165 * math.sin(a) - .005, .018 * math.sin(2 * a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .068, M["scarf"], s.scarf, 10, True)
        s.st = empty("sct", (.10, -.185, .80), s.hips); 
        for i in range(2): box((0, -.004 * i, -.085 - .16 * i), (.105 + .012 * i, .032, .18), M["scarf"], s.st, bev=.012)
        box((0, -.006, -.345), (.118, .034, .03), M["scarf2"], s.st, bev=.008)
        s.arm = {sx: Limb(.050, .040, .20, .20, M["limb"], M["dark"], .062, (1, 1, 1), s.hips) for sx in (-1, 1)}
        s.leg = {sx: Limb(.070, .046, .17, .17, M["dark"], M["dark"], .070, (.95, 1.55, .72), s.root, end_off=(0, -.035, .0)) for sx in (-1, 1)}
        s.tail = []; p = empty("t0", (0, .17, .36), s.hips); s.tail.append(p); npz_obj("tail0", M["skin"], p, fm=M["fur"], dens=dens)
        for i in (1, 2): q = empty("t%d" % i, (0, .22, 0), p); npz_obj("tail%d" % i, M["skin"], q, fm=M["fur"], dens=dens); s.tail.append(q); p = q
        s.rest = {sx: ((sx * .175, -.02, .70), (sx * .27, -.10, .37)) for sx in (-1, 1)}
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, 0), lean=(0, 0, 0), head=(0, 0, 0), jaw=0., gaze=(0, 0), up=0., lo=0., big=1., tilt=0., ears=0., tail=(35, 0, 0), hands=None, feet=None, sq=1.0, scarf=0., elbow=None):
        """angles in degrees. head=(pitch,roll,yaw); hands={sx:pos in hips space}; feet={sx:(x,y,z)} root space; ears 0 up .. 1 flat back; tail=(lift, sway, curl)"""
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; s.hips.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); K(s.hips, "location", "rotation_euler", "scale")
        s.neck.rotation_euler = [D2R(a) for a in head]; K(s.neck, "rotation_euler"); s.jaw.rotation_euler = (D2R(jaw), 0, 0); K(s.jaw, "rotation_euler")
        for sx, e in s.eyes.items(): e.pose(f, gaze[0], gaze[1], up, lo, big, tilt)
        for sx, e in s.ears.items(): e.rotation_euler = (D2R(-6 - 58 * ears), D2R(sx * (13 + 26 * ears)), D2R(sx * -16)); K(e, "rotation_euler")
        l, sw, cu = tail
        for i, q in enumerate(s.tail): q.rotation_euler = (D2R(l if i == 0 else cu), 0, D2R(sw * (1 if i == 0 else .8))); K(q, "rotation_euler")
        s.st.rotation_euler = (D2R(-scarf), 0, D2R(4 * math.sin(f * .2))); K(s.st, "rotation_euler")
        for sx in (-1, 1):
            sh, hd = s.rest[sx]; hp = (hands or {}).get(sx, hd); s.arm[sx].pose(f, sh, hp, (elbow or {}).get(sx, (sx * .55, .25, .45)))
            ft = (feet or {}).get(sx, (sx * .115, 0, .05)); hipw = Vector(hips) + Vector((sx * .105, 0, .30)); ang = ft[3] if len(ft) > 3 else 0.; s.leg[sx].pose(f, hipw, ft[:3], (sx * .16, -.7, .2), Euler((D2R(ang), 0, 0)).to_quaternion())
# ---------- shoes: slot0 upper (object colour), slot1 sole, slot2 dark, slot3 accent
def outline(L, wt, wh, n=30):
    """foot outline, toe at -y; list of (x,y)"""
    P = []
    for i in range(n):
        a = 2 * math.pi * i / n; y = -math.cos(a) * L / 2; t = (y + L / 2) / L; w = wt * (1 - ease((t - .15) / .6)) + wh * ease((t - .15) / .6); w *= 1 - .10 * math.exp(-((t - .58) / .13) ** 2); P.append((math.copysign(abs(math.sin(a)) ** .72, math.sin(a)) * w / 2 + .012 * math.sin(t * math.pi) * (1 if L else 0), y))
    return P
def slab(b, P, z0, z1, mi, bev=.006):
    n = len(P); lo = [b.verts.new((x, y, z0)) for x, y in P]; hi = [b.verts.new((x, y, z1)) for x, y in P]; fs = [b.faces.new(lo[::-1]), b.faces.new(hi)] + [b.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i])) for i in range(n)]
    for f in fs: f.material_index = mi
    r = bmesh.ops.bevel(b, geom=[e for f in fs[:2] for e in f.edges], offset=bev, segments=2, affect="EDGES", profile=.5, material=mi)
def loft(b, rings, mi, cap0=True, cap1=False):
    V = [[b.verts.new(p) for p in r] for r in rings]; n = len(V[0])
    for r0, r1 in zip(V, V[1:]):
        for i in range(n): f = b.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i])); f.material_index = mi
    if cap0: b.faces.new(V[0][::-1]).material_index = mi
    if cap1: b.faces.new(V[-1]).material_index = mi
    return V
def tubeb(b, pts, r, mi, n=8):
    pts = [Vector(p) for p in pts]; R = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > .05 else Vector((1, 0, 0)); c = t.cross(a); R.append([p + a * (r * math.cos(2 * math.pi * k / n)) + c * (r * math.sin(2 * math.pi * k / n)) for k in range(n)])
    loft(b, R, mi, True, True)
def ballb(b, c, r, mi, sc=(1, 1, 1), u=10, v=7):
    r_ = bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=r); [setattr(x, "co", Vector((x.co.x * sc[0], x.co.y * sc[1], x.co.z * sc[2])) + Vector(c)) for x in r_["verts"]]; fs = {f for x in r_["verts"] for f in x.link_faces}; [setattr(f, "material_index", mi) for f in fs]
def bez(p, n=9): 
    P = [Vector(x) for x in p]; return [((1 - t) ** 2) * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2] for t in [i / (n - 1) for i in range(n)]]
def upper(b, L, wt, wh, z0, prof, open_at, mi, n=26, m=16):
    """lofted closed upper: y stations with height profile; opening = inward dark well"""
    P = outline(L * .965, wt * .95, wh * .95, 60); rings = []
    def halfw(y): xs = [x for x, yy in P if abs(yy - y) < L * .03]; return (max(xs) if xs else .01, min(xs) if xs else -.01)
    for i in range(n + 1):
        t = i / n; y = -L * .4815 + t * L * .963; a, c = halfw(max(-L * .47, min(L * .47, y))); h = prof(t); k = min(1., math.sqrt(max(0., 1 - (2 * t - 1) ** 16)) + .02)
        ring = []
        for j in range(m): 
            an = math.pi * j / (m - 1); ex = math.cos(an); ez = math.sin(an); ring.append(((a + c) / 2 + (a - c) / 2 * math.copysign(abs(ex) ** .8, ex) * k * (1 - .28 * ez * min(1, h / .1)), y, z0 + h * ez ** .75 * k))
        rings.append(ring)
    V = [[b.verts.new(p) for p in r] for r in rings]
    for r0, r1 in zip(V, V[1:]):
        for j in range(m - 1): b.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1])).material_index = mi
        b.faces.new((r0[0], r0[m - 1], r1[m - 1], r1[0])).material_index = mi
    b.faces.new(V[0]); b.faces.new(V[-1][::-1])
def sneaker_me():
    def f(b):
        L = .32; slab(b, outline(L, .125, .098), 0, .034, 1, .010); prof = lambda t: .052 + .075 * ease((t - .16) / .34) + .012 * ease((t - .8) / .2) - .022 * math.exp(-((t - .68) / .10) ** 2)
        upper(b, L, .118, .092, .026, prof, .5, 0); ballb(b, (.006, .078, .148), .043, 2, (.82, 1.45, .32), 16, 10)                       # collar well
        tubeb(b, [(.006 + .037 * math.cos(a), .078 + .066 * math.sin(a), .150 + .010 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)], .0095, 3)
        for i in range(4): y = -.062 + i * .026; z = .026 + prof((y + L / 2) / L) - .002; tubeb(b, bez([(-.036, y, z - .014), (.006, y - .004, z + .012), (.046, y, z - .014)], 7), .0052, 1, 6)
        for sx in (-1, 1): tubeb(b, bez([(.006, -.070, .112), (.006 + sx * .05, -.092, .128), (.006 + sx * .062, -.070, .078)], 8), .0045, 1, 6)
        for sx in (-1, 1): tubeb(b, [(sx * (.0535 - .10 * max(0, .021 * math.sin(a))) + .009, .012 + .021 * math.cos(a), .070 + .021 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], .0052, 3, 6)
        ballb(b, (.004, -.128, .040), .045, 3, (1.12, .62, .62), 14, 9)
    return bm_me(f, "sneaker")
def flipflop_me():
    def f(b):
        L = .31; slab(b, outline(L, .122, .094), 0, .017, 1, .006); slab(b, outline(L * .985, .119, .091), .015, .034, 0, .007)
        for sx in (-1, 1): tubeb(b, bez([(.002, -.090, .036), (sx * .030 + .003, -.045, .100), (sx * .055 + .010, .040, .034)], 11), .0098, 3, 8)
        ballb(b, (.002, -.090, .044), .013, 3)
    return bm_me(f, "flipflop")
def slipper_me():
    def f(b):
        L = .30; slab(b, outline(L, .128, .102), 0, .022, 1, .008); slab(b, outline(L * .97, .12, .094), .020, .032, 3, .005); P = []
        ballb(b, (.004, -.068, .024), .083, 0, (.80, 1.0, .82), 20, 14); ballb(b, (.004, .012, .036), .050, 2, (1.02, .42, .72), 14, 9); tubeb(b, [(.004 + .064 * math.cos(a), .004 + .010 * math.sin(a), .030 + .056 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .014, 3)
        for k in range(9): a = k * 2.4; ballb(b, (.004 + .013 * math.cos(a), -.098 + .012 * math.sin(a), .094 + .006 * math.sin(k)), .014, 3)
    return bm_me(f, "slipper")
def clog_me():
    def f(b):
        L = .31; slab(b, outline(L, .136, .108), 0, .036, 0, .012); ballb(b, (.004, -.070, .034), .088, 0, (.80, 1.0, .78), 22, 14); ballb(b, (.004, .022, .046), .052, 2, (1.02, .62, .66), 14, 9)
        for i in range(3):
            for j in (-1, 0, 1): x = j * .028; y = -.108 + .030 * i; r2 = 1 - ((x) / .0704) ** 2 - ((y + .070) / .088) ** 2; ballb(b, (.004 + x, y, .034 + .0686 * math.sqrt(max(r2, 0)) - .001), .0085, 2, (1, 1, .6), 8, 6)
        tubeb(b, bez([(-.060, .010, .066), (.004, .245, .098), (.068, .010, .066)], 13), .011, 0, 8)
    return bm_me(f, "clog")
def sandal_me():
    def f(b):
        L = .30; slab(b, outline(L, .122, .096), 0, .028, 1, .008)
        for y, h in ((-.075, .062), (-.012, .076), (.080, .10)):
            for dy in np.linspace(-.013, .013, 4): tubeb(b, bez([(-.056, y + dy, .026), (.004, y + dy, .026 + h * 1.55), (.064, y + dy, .026)], 11), .0068, 0, 6)
        ballb(b, (.048, -.012, .058), .012, 3)
    return bm_me(f, "sandal")
def boot_me():
    def f(b):
        L = .30; slab(b, outline(L, .122, .104), 0, .030, 1, .008); upper(b, L, .116, .096, .024, lambda t: .062 + .05 * ease((t - .3) / .35), .5, 0); loft(b, [[(.004 + r * math.cos(a), .070 + r * 1.12 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 21)[:-1]] for r, z in ((.050, .06), (.052, .15), (.056, .24), (.060, .285), (.061, .30))], 0, True, False)
        ballb(b, (.004, .070, .290), .057, 2, (1, 1.12, .25), 16, 8); tubeb(b, [(.004 + .061 * math.cos(a), .070 + .068 * math.sin(a), .298) for a in np.linspace(0, 2 * math.pi, 19)], .0085, 3)
    return bm_me(f, "boot")
PAL = [(.95, .04, .05), (.02, .30, .95), (1., .62, .02), (.03, .62, .22), (.95, .10, .42), (.42, .08, .85), (.02, .62, .72), (.92, .90, .84), (1., .28, .02), (.10, .11, .16), (.55, .85, .06)]
class Shoes:
    def __init__(s):
        W = mat("sole", (.88, .87, .82), .55); DK = mat("well", (.012, .012, .018), .9); U = mat("upper", objcol=True, rough=.5, bump=(70, .18, "noise")); A1 = mat("acc", (1.0, .80, .10), .5); A2 = mat("acc2", (.95, .94, .9), .5); CL = mat("clogm", objcol=True, rough=.35, coat=.3); FZ = mat("fuzz", objcol=True, rough=.95, sheen=1., bump=(55, .8, "noise")); SO = mat("sole2", (.36, .19, .08), .7)
        s.k = {}
        for n, fn, ms in (("sneaker", sneaker_me, [U, W, DK, A2]), ("flipflop", flipflop_me, [CL, W, DK, A1]), ("slipper", slipper_me, [FZ, SO, DK, A2]), ("clog", clog_me, [CL, W, DK, A2]), ("sandal", sandal_me, [U, SO, DK, A1]), ("boot", boot_me, [CL, W, DK, A1])):
            me = fn(); [me.materials.append(m) for m in ms]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=D2R(50)); s.k[n] = me
    def add(s, kind, col, loc=(0, 0, 0), rot=(0, 0, 0), sc=1., parent=None, mirror=False):
        o = bpy.data.objects.new(kind, s.k[kind]); link(o, parent); o.color = (*col, 1); o.location = loc; o.rotation_euler = rot; o.scale = (-sc if mirror else sc, sc, sc); return o
# ---------- lights / world
def light(kind, loc, energy, color, size=1., aim=None, spread=None, spot=None):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    elif kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    if spread: ld.spread = D2R(spread)
    if spot: ld.spot_size = D2R(spot); ld.spot_blend = .35
    o = bpy.data.objects.new(kind, ld); link(o); o.location = loc
    if aim is not None: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def night_world(top=(.010, .018, .11), mid=(.06, .05, .36), low=(.62, .16, .50), k=1.0, stars=True):
    w = bpy.data.worlds.new("night"); S().world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = (*low, 1); e[1].position = .62; e[1].color = (*top, 1); q = e.new(.22); q.color = (*mid, 1); nt.links.new(sp.outputs[2], r.inputs[0]); src = r.outputs[0]
    if stars:
        v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 42; nt.links.new(tc.outputs["Generated"], v.inputs["Vector"]); m = nt.nodes.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = .075; m.inputs["From Max"].default_value = .03; m.inputs["To Min"].default_value = 0; m.inputs["To Max"].default_value = 1.6; nt.links.new(v.outputs["Distance"], m.inputs["Value"])
        ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; nt.links.new(src, ad.inputs[0]); nt.links.new(m.outputs[0], ad.inputs[1]); src = ad.outputs[0]
    nt.links.new(src, bg.inputs["Color"]); bg.inputs["Strength"].default_value = k; return w
def setup(w, h, spp, fps=30, exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = S(); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.fps = fps; r.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"
    c.use_adaptive_sampling = False; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 12.; c.use_light_tree = True; r.use_persistent_data = os.environ.get("PERSIST", "1") == "1"; r.threads_mode = "FIXED"; r.threads = 2
    s.cycles_curves.shape = os.environ.get("HAIR", "RIBBONS"); s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Punchy"; s.view_settings.exposure = exposure; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 96; bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; return s
def camera(loc, aim, lens=35, dof=None, fstop=2.8, name="cam"):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = .03; o = bpy.data.objects.new(name, cd); link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if dof: cd.dof.use_dof = True; cd.dof.focus_distance = dof; cd.dof.aperture_fstop = fstop
    return o
