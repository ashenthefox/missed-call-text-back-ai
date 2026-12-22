from foxlib import *
RED = (.80, .002, .012); BLUE = (.01, .22, 1.)
def stripes(name, a, b, scale, axis=2, rough=.8, soft=.02):
    m = mat(name, a, rough, sheen=.5); nt = m.node_tree; p = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = scale; nt.links.new(sp.outputs[axis], mu.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "PINGPONG"; fr.inputs[1].default_value = 1.; nt.links.new(mu.outputs[0], fr.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .5 - soft; e[0].color = (*a, 1); e[1].position = .5 + soft; e[1].color = (*b, 1); nt.links.new(fr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"]); return m
class Man:
    def __init__(s, loc, yaw, shoes, light_on=True):
        P = stripes("pj", (.01, .42, .50), (.90, .90, .84), 11, 0); PL = stripes("pjl", (.01, .42, .50), (.90, .90, .84), 14, 0); SKN = mat("skin", vcol="vcol", rough=.55); SKH = mat("skinh", (.80, .42, .27), .55); SO = stripes("sock", (1., .70, .04), (.92, .90, .84), 22, 2); CAP = stripes("cap", (.92, .03, .07), (.92, .90, .84), 9, 2); W = mat("pom", (.95, .93, .88), .9, sheen=1.); HR = mat("hair", (.10, .035, .012), .8); MO = mat("mm", (.12, .006, .012), .6); TG = mat("mt", (.9, .16, .2), .4); TH = mat("mth", (.95, .94, .9), .3); DKM = mat("fl", (.03, .03, .04), .3, .6); s.lens = emat("flens", (1., .93, .72), 14.)
        s.root = empty("man", loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("mh", (0, 0, .74), s.root); npz_obj("mbody", P, s.hips, fur=False); s.neck = empty("mn", (0, -.01, .87), s.hips); npz_obj("mhead", SKN, s.neck, fur=False)
        s.eyes = {sx: Eye(s.neck, (sx * .098, -.165, .355), .082, eyemat("meye", (.10, .36, .12), .28, .55), SKH, emat("mhi", (1, 1, 1), 5.), sx) for sx in (-1, 1)}
        s.brow = {}
        for sx in (-1, 1): b = empty("br", (sx * .10, -.215, .475), s.neck); tube([(-.065, .012, -.006), (-.02, -.008, .012), (.03, -.006, .012), (.07, .02, -.008)], .021, HR, b); s.brow[sx] = b
        s.mouth = empty("mo", (0, -.185, .135), s.neck); sph((0, 0, 0), .07, MO, s.mouth, (1, .55, 1)); sph((0, -.012, -.030), .046, TG, s.mouth, (1, .7, .6))
        pts = [(0, .02, .40), (0, .03, .56), (.03, .06, .70), (.14, .10, .80), (.29, .12, .74), (.36, .13, .60)]; rr = [.232, .190, .130, .085, .050, .022]
        for (p, r), (q, r2) in zip(zip(pts, rr), zip(pts[1:], rr[1:])):
            p, q = Vector(p), Vector(q); c = cyl((p + q) / 2, r, (q - p).length * 1.12, CAP, s.neck, r2=r2); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((q - p).normalized())
            if r < .2: sph(p, r * 1.0, CAP, s.neck, u=20, v=12)
        tube([(.236 * math.cos(a), .02 + .228 * math.sin(a), .405) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .042, W, s.neck, 8, True); sph((.37, .13, .55), .075, W, s.neck)
        for a in (-1, 1):
            for k in range(4): sph((a * .222, -.06 + .055 * k, .345 - .012 * k), .045, HR, s.neck, (.6, 1, 1.2), u=12, v=8)
        s.arm = {sx: Limb(.078, .062, .32, .30, PL, SKH, .072, (1, 1, 1), s.hips) for sx in (-1, 1)}; PT_ = mat("pjt", (.01, .36, .43), .8, sheen=.5); s.leg = {sx: Limb(.112, .080, .36, .36, PT_, None, 0, parent=s.root) for sx in (-1, 1)}
        s.shoe = shoes.add("sneaker", RED, (0, -.03, -.105), (0, 0, 0), 1.2, s.leg[-1].e); npz_obj("msock", SO, s.leg[1].e, (0, 0, -.11), fur=False)
        for sx in (-1, 1): sph((0, .01, .045), .072, SO if sx > 0 else SKH, s.leg[sx].e, (.95, .95, 1.0), u=16, v=10)
        s.torch = empty("torch", (0, 0, 0), s.arm[-1].e); cyl((0, -.10, 0), .038, .22, DKM, s.torch, (D2R(90), 0, 0)); cyl((0, -.235, 0), .058, .07, DKM, s.torch, (D2R(90), 0, 0), r2=.042); cyl((0, -.272, 0), .050, .008, s.lens, s.torch, (D2R(90), 0, 0))
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, .74), lean=(0, 0, 0), head=(0, 0, 0), gaze=(0, 0), up=0., lo=0., big=1., brow=0., browz=0., mouth=(1., .12), hands=None, feet=None, torchq=None):
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; K(s.hips, "location", "rotation_euler"); s.neck.rotation_euler = [D2R(a) for a in head]; K(s.neck, "rotation_euler")
        for sx, e in s.eyes.items(): e.pose(f, gaze[0], gaze[1], up, lo, big, brow * .6)
        for sx, b in s.brow.items(): b.rotation_euler = (0, D2R(sx * brow), 0); b.location = (sx * .10, -.215, .475 + browz - .0012 * abs(brow)); K(b, "rotation_euler", "location")
        s.mouth.scale = (mouth[0], 1, mouth[1]); s.mouth.location = (0, -.185, .135 - .045 * mouth[1]); K(s.mouth, "scale", "location")
        for sx in (-1, 1):
            hd = (hands or {}).get(sx, (sx * .36, -.06, .16)); s.arm[sx].pose(f, (sx * .20, 0, .70), hd, (sx * .7, .3, .3), torchq if sx < 0 else None); ft = (feet or {}).get(sx, (sx * .15, 0, .12)); hq = Vector(hips) + Vector((sx * .13, 0, .02)); s.leg[sx].pose(f, hq, ft[:3], (sx * .17, -1.2, .4), Euler((D2R(ft[3] if len(ft) > 3 else 0), 0, 0)).to_quaternion())
# ---------- scenery
def ground(col=(.035, .17, .085), sz=60): return box((0, 0, -.05), (sz, sz, .1), mat("ground", col, .95, bump=(9, .5, "noise")))
def grass(area, n=70, col=((.03, .24, .07), (.05, .34, .10), (.02, .17, .10)), h=.13, seed=3, skip=None):
    rnd = random.Random(seed); ms = [mat("gr%d" % i, c, .7) for i, c in enumerate(col)]; mes = []
    for k in range(3):
        def f(b):
            for _ in range(520):
                x, y = rnd.uniform(-.5, .5), rnd.uniform(-.5, .5); a = rnd.uniform(0, 6.28); hh = h * rnd.uniform(.5, 1.25); w = .009; bx, by = math.cos(a) * w, math.sin(a) * w; lx, ly = rnd.uniform(-.05, .05), rnd.uniform(-.05, .05); v = [b.verts.new(q) for q in ((x - bx, y - by, 0), (x + bx, y + by, 0), (x + lx * .4 + bx * .7, y + ly * .4 + by * .7, hh * .6), (x + lx * .4 - bx * .7, y + ly * .4 - by * .7, hh * .6), (x + lx, y + ly, hh))]; b.faces.new(v[:4]); b.faces.new((v[3], v[2], v[4]))
        me = bm_me(f, "grass%d" % k); me.materials.append(ms[k]); mes.append(me)
    x0, x1, y0, y1 = area; nx = int((x1 - x0) / .9) + 1; ny = int((y1 - y0) / .9) + 1
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * .9 + rnd.uniform(-.1, .1), y0 + j * .9 + rnd.uniform(-.1, .1)
            if skip and skip(x, y): continue
            o = bpy.data.objects.new("grass", rnd.choice(mes)); link(o); o.location = (x, y, 0); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); o.scale = (1.15, 1.15, rnd.uniform(.8, 1.2))
def blob_me(seed=0, amp=.22):
    from mathutils import noise
    def f(b):
        bmesh.ops.create_icosphere(b, subdivisions=4, radius=1)
        for v in b.verts: v.co *= 1 + amp * noise.noise(v.co * 2.6 + Vector((seed * 7, 0, 0))) + .09 * noise.noise(v.co * 9 + Vector((0, seed * 3, 0)))
    return bm_me(f, "blob%d" % seed)
def tree(x, y, h=3.2, r=1.1, col=(.02, .20, .16), seed=0):
    tr = mat("bark", (.13, .06, .045), .9); lf = mat("leaf%d" % seed, col, .85, sheen=.4); cyl((x, y, h * .35), .16, h * .8, tr, r2=.10, v=12); rnd = random.Random(seed)
    for i in range(5): o = me_obj("lf", blob_me(seed * 5 + i), lf, None, (x + rnd.uniform(-.6, .6) * r, y + rnd.uniform(-.4, .4) * r, h * .85 + rnd.uniform(-.3, .75) * r), (0, 0, rnd.uniform(0, 6)), (r * rnd.uniform(.55, .85),) * 3)
def hedge(x0, x1, y, h=.9, col=(.02, .22, .12), seed=2):
    lf = mat("hedge", col, .85, sheen=.4); rnd = random.Random(seed); x = x0
    while x < x1: o = me_obj("hg", blob_me(rnd.randint(0, 9), .3), lf, None, (x, y + rnd.uniform(-.1, .1), h * .42), (rnd.uniform(0, 3), 0, rnd.uniform(0, 6)), (h * .62, h * .55, h * .62)); x += h * .62
def moon(loc, r, k=2.6):
    m = bpy.data.materials.new("moon"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = k; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.4; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); q = nt.nodes.new("ShaderNodeValToRGB"); el = q.color_ramp.elements; el[0].position = .42; el[0].color = (.80, .62, .30, 1); el[1].position = .60; el[1].color = (1., .90, .62, 1); nt.links.new(n.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], e.inputs[0]); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return sph(loc, r, m, u=48, v=32)
def house(x, y, col, roof, sc=1., seed=0):
    r = empty("house", (x, y, 0)); r.scale = (sc,) * 3; w = mat("hw%d" % seed, col, .8); rf = mat("hr%d" % seed, roof, .8); g = emat("hwin%d" % seed, (1., .62, .18), 3.2); fr = mat("hf%d" % seed, (.9, .88, .82), .6); box((0, 0, 1.3), (3.2, 2.4, 2.6), w, r)
    def f(b):
        v = [b.verts.new(p) for p in ((-1.85, -1.5, 2.5), (1.85, -1.5, 2.5), (1.85, 1.5, 2.5), (-1.85, 1.5, 2.5), (-1.85, 0, 4.0), (1.85, 0, 4.0))]; [b.faces.new([v[i] for i in q]) for q in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1))]
    me_obj("roof", bm_me(f), rf, r, smooth=False)
    for wx in (-.95, .95): box((wx, -1.22, 1.6), (.72, .06, .86), fr, r); box((wx, -1.25, 1.6), (.60, .06, .74), g, r); box((wx, -1.285, 1.6), (.04, .03, .74), fr, r); box((wx, -1.285, 1.6), (.60, .03, .04), fr, r)
def porch(door, wall, matc, lamp=1.0, open_=False, seed=0):
    W = mat("wall%d" % seed, wall, .75); T = mat("trim", (.92, .90, .84), .6); D = mat("door%d" % seed, door, .4, coat=.3); D2 = mat("doorp%d" % seed, tuple(c * .55 for c in door), .5); K = mat("knob", (.95, .65, .15), .2, .9); F = mat("deck", (.38, .19, .09), .7, bump=(6, .4, "noise")); MT = mat("matm%d" % seed, matc, .95, sheen=.6, bump=(60, .8, "noise")); G = emat("pwin", (1., .60, .16), 2.6)
    for i in range(15): b = box((0, 1.30, .28 + .2 * i), (6.2, .06, .205), W, rot=(D2R(5), 0, 0))
    for i in range(16): box((-2.9 + .39 * i, .50, .15), (.375, 1.7, .06), F, bev=.008)
    box((0, -.36, .07), (6.2, .05, .16), T); box((0, -.62, .04), (1.5, .45, .09), F, bev=.01)
    box((0, 1.24, 1.22), (1.22, .10, 2.12), T, bev=.01); DR = empty("doorpiv", (-.50, 1.20, .19))
    if open_: box((0, 1.20, 1.18), (1.0, .06, 1.98), emat("inside", (1., .55, .16), 2.4))
    box((.50, 0, .98), (1.0, .07, 1.96), D, DR, bev=.008)
    for (px, pz, pw, ph) in ((.27, 1.42, .32, .72), (.73, 1.42, .32, .72), (.27, .48, .32, .68), (.73, .48, .32, .68)): box((px, -.038, pz), (pw, .02, ph), D2, DR, bev=.008)
    sph((.90, -.075, .95), .042, K, DR); box((0, .62, .195), (.95, .56, .035), MT, bev=.012)
    for sx in (-1, 1): box((sx * 1.55, 1.24, 1.45), (.95, .08, 1.10), T, bev=.01); box((sx * 1.55, 1.20, 1.45), (.80, .06, .95), G); box((sx * 1.55, 1.16, 1.45), (.045, .04, .95), T); box((sx * 1.55, 1.16, 1.45), (.80, .04, .045), T)
    LM = mat("lampm", (.05, .05, .06), .4, .7); LG = emat("lampg", (1., .66, .25), 16.); box((.83, 1.13, 1.98), (.15, .15, .03), LM); cyl((.83, 1.13, 1.88), .05, .17, LG); cyl((.83, 1.13, 2.03), .11, .09, LM, r2=.02); light("POINT", (.83, .92, 1.88), 42 * lamp, (1., .62, .26), .10)
    PT = mat("pot%d" % seed, (.75, .22, .08), .7); LV = mat("plant", (.03, .36, .10), .7)
    for sx in (-1, 1):
        cyl((sx * 1.02, .85, .31), .13, .26, PT, r2=.17)
        for k in range(14): a = k * 2.4; q = .10 + .012 * k; tube([(sx * 1.02, .85, .42), (sx * 1.02 + q * .5 * math.cos(a), .85 + q * .5 * math.sin(a), .70), (sx * 1.02 + q * 1.5 * math.cos(a), .85 + q * 1.5 * math.sin(a), .66 + .02 * (k % 4))], .016, LV)
    return DR
# ---------- the shoe mountain
def mound(H, R, n, shoes, seed=4, loc=(0, 0), front=True, avoid=None):
    rnd = random.Random(seed); out = []; ks = ["sneaker", "flipflop", "slipper", "clog", "sandal", "boot", "sneaker", "clog", "flipflop"]
    for i in range(n):
        u = rnd.random(); r = R * math.sqrt(u) * 1.0; a = rnd.uniform(-math.pi, 0) if (front and rnd.random() < .80) else rnd.uniform(0, 2 * math.pi); h = H * max(0., 1 - r / R) ** .85; x, y = loc[0] + r * math.cos(a), loc[1] + r * math.sin(a); k = rnd.choice(ks); sl = math.atan2(H, R) * .8
        q = Quaternion((-math.sin(a), math.cos(a), 0), sl * rnd.uniform(.5, 1.1)) @ Euler((rnd.gauss(0, .55), rnd.gauss(0, .65), rnd.uniform(0, 6.28))).to_quaternion(); c = rnd.choice(PAL)
        if k == "sneaker" and c[0] > .9 and c[1] < .1: c = (.95, .90, .82)          # the red running shoe is unique in the story
        out.append(dict(kind=k, col=c, p=Vector((x, y, h + rnd.uniform(.02, .10))), q=q, r=r, sc=rnd.uniform(1.0, 1.25)))
    return out
def fill(H, R, loc=(0, 0)): m = mat("fill", (.05, .03, .09), .95); return cyl((loc[0], loc[1], H * .46), R * .97, H * .92, m, r2=.05, v=40)
def place(shoes, L): 
    O = []
    for d in L: o = shoes.add(d["kind"], d["col"], d["p"], (0, 0, 0), d["sc"]); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d["q"]; O.append(o)
    return O
def beam(parent, L=5., r=1.1, k=.55):
    m = bpy.data.materials.new("beam"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1., .90, .62, 1); mx = nt.nodes.new("ShaderNodeAddShader"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(lw.outputs["Facing"], iv.inputs[1]); pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; nt.links.new(iv.outputs[0], pw.inputs[0]); q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; nt.links.new(pw.outputs[0], q.inputs[0])
    zf = nt.nodes.new("ShaderNodeMapRange"); zf.inputs["To Min"].default_value = k; zf.inputs["To Max"].default_value = 0; nt.links.new(sp.outputs[2], zf.inputs["Value"]); nt.links.new(zf.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], e.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1]); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0], o.inputs[0])
    def f(b): bmesh.ops.create_cone(b, cap_ends=False, segments=40, radius1=.05, radius2=r, depth=L); bmesh.ops.translate(b, vec=(0, 0, L / 2), verts=b.verts)
    ob = me_obj("beam", bm_me(f), m, parent); ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; return ob
