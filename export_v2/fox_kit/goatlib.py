"""The Gavle Goat: ready-made 'Billy Goat' (CC0) wearing painted straw, loose straw sticks, red ribbon bands. Plus fire, snow, town (objects)."""
import random
from ready import *; from ready import _mesh
RB = (.62, .0, .008)
def _n(nt, t, **k):
    x = nt.nodes.new(t)
    for a, v in k.items(): setattr(x, a, v)
    return x
def strawmat(name, bands=True, H=1.):
    """straw by object coordinates; node 'char' 0..1 = burnt; red bands by height on the legs and along the body"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new; tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (34 / H, 34 / H, 5 / H); L(tc.outputs["Object"], mp.inputs[0]); nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.; nz.inputs["Detail"].default_value = 3.; L(mp.outputs[0], nz.inputs["Vector"]); cr = _n(nt, "ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .32; e[0].color = (.34, .16, .025, 1); e[1].position = .66; e[1].color = (.95, .62, .17, 1); L(nz.outputs[0], cr.inputs[0]); col = cr.outputs[0]
    at = _n(nt, "ShaderNodeAttribute", attribute_name="band"); mx = _n(nt, "ShaderNodeMix", data_type="RGBA"); L(at.outputs["Fac"], mx.inputs[0]); L(col, mx.inputs[6]); mx.inputs[7].default_value = (*RB, 1); col = mx.outputs[2]
    ch = _n(nt, "ShaderNodeValue", name="char"); ch.outputs[0].default_value = 0.; n2 = _n(nt, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5 / H; n2.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], n2.inputs["Vector"]); mr = _n(nt, "ShaderNodeMath", operation="SUBTRACT"); mr2 = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); mr2.inputs[1].default_value = 1.8; L(ch.outputs[0], mr2.inputs[0]); L(mr2.outputs[0], mr.inputs[0]); L(n2.outputs[0], mr.inputs[1]); mr3 = _n(nt, "ShaderNodeMath", operation="MULTIPLY", use_clamp=True); mr3.inputs[1].default_value = 7.; L(mr.outputs[0], mr3.inputs[0]); m3 = _n(nt, "ShaderNodeMix", data_type="RGBA"); L(mr3.outputs[0], m3.inputs[0]); L(col, m3.inputs[6]); m3.inputs[7].default_value = (.012, .009, .008, 1); L(m3.outputs[2], b.inputs["Base Color"])
    ed = _n(nt, "ShaderNodeMath", operation="COMPARE"); ed.inputs[1].default_value = .5; ed.inputs[2].default_value = .34; L(mr3.outputs[0], ed.inputs[0]); em = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); em.inputs[1].default_value = 1.5; L(ed.outputs[0], em.inputs[0]); L(em.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (1., .13, .004, 1)
    bp = _n(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .02 * H; L(nz.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = .75; b.inputs["Sheen Weight"].default_value = .25; return m
class Goat:
    """root faces the camera at yaw 0 after FACE; .char(f, 0..1); .obj; .root; .pts = surface points for fire and birds (goat space)"""
    FACE = 0.
    def __init__(s, H=3., loc=(0, 0, 0), yaw=0., sticks=2600, seed=1, bow=True):
        s.H = H; s.root = empty("goat", loc); s.root.rotation_euler = (0, 0, D2R(yaw)); s.body = empty("gb", (0, 0, 0), s.root); me = Goat.me.copy() if getattr(Goat, "me", None) and Goat.meH == H else _mesh("billy-goat", H); me.transform(Matrix.Rotation(D2R(Goat.FACE), 4, "Z")) if getattr(Goat, "me", None) is None or Goat.meH != H else None
        n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); s.v = v; s.lo, s.hi = v.min(0), v.max(0); zz = v[:, 2] / H; yy = (v[:, 1] - s.lo[1]) / np.ptp(v[:, 1]); band = np.zeros(n)
        leg = zz < .40
        for c in (.10, .24): band = np.maximum(band, leg * (np.abs(zz - c) < .022))
        for c in (.46, .64, .82): band = np.maximum(band, (~leg) * (zz < .80) * (np.abs(yy - c) < .020))
        s.band = band; a = me.attributes.get("band") or me.attributes.new("band", "FLOAT", "POINT"); a.data.foreach_set("value", band.astype(np.float32)); s.mat = strawmat("straw", H=H); me.materials.clear(); me.materials.append(s.mat); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); s.obj = bpy.data.objects.new("goat", me); link(s.obj, s.body)
        rnd = np.random.default_rng(seed); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); A, B, C_ = v[T[:, 0]], v[T[:, 1]], v[T[:, 2]]; cr = np.cross(B - A, C_ - A); ar = np.linalg.norm(cr, axis=1); N = cr / np.maximum(ar, 1e-9)[:, None]; pk = rnd.choice(len(T), max(sticks, 400), p=ar / ar.sum()); u = rnd.random((len(pk), 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]; P = A[pk] + (B - A)[pk] * u[:, :1] + (C_ - A)[pk] * u[:, 1:]; Nn = N[pk]; bd = band[T[pk, 0]]; s.pts, s.nor = P, Nn
        if sticks:
            d = np.array([0, 0, -1.]) * .75 + Nn * .55 + rnd.normal(0, .42, P.shape); d /= np.linalg.norm(d, axis=1)[:, None]; ln = H * rnd.uniform(.028, .075, len(P)); w = H * rnd.uniform(.0016, .0030, len(P)); q = np.cross(d, rnd.normal(size=P.shape)); q /= np.linalg.norm(q, axis=1)[:, None]; r = np.cross(d, q); K = 3; V = []; 
            for t_, wk in ((0., 1.), (1., .5)):
                for k in range(K): an = 2 * math.pi * k / K; V.append(P - d * (ln * .25)[:, None] + d * (ln * t_)[:, None] + (q * math.cos(an) + r * math.sin(an)) * (w * wk)[:, None])
            V = np.stack(V, 1).reshape(-1, 3); b0 = np.arange(len(P)) * 6; F = np.concatenate([np.stack([b0 + k, b0 + (k + 1) % K, b0 + (k + 1) % K + K, b0 + k + K], 1) for k in range(K)]); mm = bpy.data.meshes.new("sticks"); mm.from_pydata(V.tolist(), [], F.tolist()); a = mm.attributes.new("band", "FLOAT", "POINT"); a.data.foreach_set("value", np.repeat(bd, 6).astype(np.float32)); s.stk = bpy.data.objects.new("sticks", mm); mm.materials.append(s.mat); link(s.stk, s.body)
        if bow and H > 1:
            q = P[(np.abs(P[:, 0]) < .05 * H) & (P[:, 2] > .40 * H) & (P[:, 2] < .50 * H)]; s.bow = Prop("red-ribbon-bow", .26 * H).add((0, float(q[:, 1].min()) - .03 * H, .30 * H), parent=s.body)
    def char(s, f, a): q = s.mat.node_tree.nodes["char"].outputs[0]; q.default_value = a; q.keyframe_insert("default_value", frame=f)
    def pose(s, f, loc=None, rot=None, sc=None, sq=1.):
        if loc is not None: s.root.location = loc; s.root.keyframe_insert("location", frame=f)
        if rot is not None: s.body.rotation_euler = [D2R(a) for a in rot]; s.body.keyframe_insert("rotation_euler", frame=f)
        k = 1. if sc is None else sc; s.body.scale = (k / math.sqrt(sq), k / math.sqrt(sq), k * sq); s.body.keyframe_insert("scale", frame=f)
def flame_me():
    prof = [(0, .03), (.08, .36), (.20, .54), (.34, .56), (.50, .43), (.66, .27), (.82, .12), (.93, .045), (1., .0)]; n = 12; V, F = [], []
    for z, r in prof: V += [(r * .5 * math.cos(2 * math.pi * k / n), r * .5 * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for i in range(len(prof) - 1): F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    m = bpy.data.meshes.new("fl"); m.from_pydata(V, [], F); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); return m
def firemat(st=2.6):
    m = bpy.data.materials.new("fire"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; o = _n(nt, "ShaderNodeOutputMaterial"); em = _n(nt, "ShaderNodeEmission"); em.inputs[1].default_value = st; tc = _n(nt, "ShaderNodeTexCoord"); sp = _n(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); lw = _n(nt, "ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; ad = _n(nt, "ShaderNodeMath", operation="ADD"); mu = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); mu.inputs[1].default_value = .75; L(sp.outputs[2], mu.inputs[0]); L(mu.outputs[0], ad.inputs[0]); m2 = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); m2.inputs[1].default_value = .62; L(lw.outputs["Facing"], m2.inputs[0]); L(m2.outputs[0], ad.inputs[1]); cr = _n(nt, "ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .10; e[0].color = (1., .60, .06, 1); e[1].position = .88; e[1].color = (.80, .012, .0, 1); q = e.new(.45); q.color = (1., .17, .003, 1); L(ad.outputs[0], cr.inputs[0]); L(cr.outputs[0], em.inputs[0]); L(em.outputs[0], o.inputs[0]); return m
class Fire:
    """n flames on given points of a parent; .pose(f, t, k) with k = strength 0..1 (they lick upward, never repeat)"""
    def __init__(s, pts, parent, size=.6, seed=0, st=2.6, lit=None):
        rnd = random.Random(seed); me = flame_me(); me.materials.append(firemat(st)); s.o = []
        for p in pts: o = bpy.data.objects.new("flame", me); link(o, parent); o.location = p; o.visible_shadow = False; s.o.append((o, rnd.uniform(0, 9), rnd.uniform(.6, 1.35), rnd.uniform(7, 12), rnd.random()))
        s.size = size
    def pose(s, f, t, k, up=None):
        for o, ph, sc, w, th in s.o:
            q = max(0., min(1., (k * 1.35 - th * .35) / 1.)); b = .5 + .5 * sin(t * w + ph); h = s.size * sc * q * (.72 + .55 * b); r = s.size * sc * q * (.62 + .22 * sin(t * w * 1.3 + ph * 2)); o.scale = (max(r, 1e-4), max(r, 1e-4), max(h * 1.12, 1e-4)); o.rotation_euler = (.16 * sin(t * w * .7 + ph), .20 * sin(t * w * .9 + ph * 3), ph); key(o, f, "scale", "rotation_euler"); vis(o, f, q > .02)
def snowground(): return box((0, 0, -.05), (80, 80, .1), mat("snow", (.62, .72, .92), .8, bump=(1.6, .35, "noise"), sheen=.3))
class Snowfall:
    def __init__(s, n=170, area=(-4, 4, -5, 6), top=6.5, r=.018, seed=5): rnd = random.Random(seed); m = emat("flake", (.85, .92, 1.), .9); a = sph((0, 0, -9), r, m, u=8, v=6); s.top = top; s.o = [(bpy.data.objects.new("fl", a.data), rnd.uniform(*area[:2]), rnd.uniform(*area[2:]), rnd.uniform(0, top), rnd.uniform(.8, 1.7), rnd.uniform(0, 6)) for _ in range(n)]; [link(q[0]) for q in s.o]
    def pose(s, f, t):
        for o, x, y, z, v, ph in s.o: o.location = (x + .16 * sin(t * 1.6 + ph), y, (z - v * t) % s.top); key(o, f, "location")
def town(k=1., near=5.5):
    """red Swedish cottages, white village houses, snowy spruces, lamps"""
    A = Prop("swedish-red-cottage", 2.6); B = Prop("christmas-village-house", 3.3); T = Prop("snow-covered-spruce-tree", 3.6); L = Prop("victorian-street-lamp", 2.5); G = emat("glow", (1., .62, .22), 14.)
    for x, y, r, s_ in ((-5.6, near + 2.0, 28, 1.25), (5.9, near + 1.6, -30, 1.3), (1.6, near + 4.6, -6, 1.2)): A.add((x, y, 0), (0, 0, D2R(r)), s_)
    for x, y, r, s_ in ((-2.2, near + 4.4, 12, 1.05), (4.6, near + 5.4, -14, 1.1), (-9, near + 4, 22, 1.2)): B.add((x, y, 0), (0, 0, D2R(r)), s_)
    for x, y, s_ in ((-3.7, near + 1.0, .95), (3.5, near + .7, 1.0), (-7.6, near + .6, 1.15), (7.9, near + .4, 1.2), (.0, near + 6.6, 1.5), (-4.6, near + 6.5, 1.5), (7.4, near + 6.8, 1.6)): T.add((x, y, 0), (0, 0, x * 7), s_)
    for x, y in ((-2.75, near - .5), (2.75, near - .7)): L.add((x, y, 0)); sph((x, y, 2.08), .10, G, u=12, v=8); light("POINT", (x, y - .15, 2.08), 60 * k, (1., .62, .26), .12)
