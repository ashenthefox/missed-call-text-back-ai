import os; os.environ["FOX_GEN"] = "/home/claude/fox_kit/gen3"
import foxlib; foxlib.GEN = "/home/claude/fox_kit/gen3"
from foxlib import *; import json
class FLimb(Limb):
    def __init__(s, L0, L1, n0, n1, endn, M, parent, end_sc=(1, 1, 1), dens=1.):
        s.L0, s.L1 = L0, L1; s.a = empty("la", (0, 0, 0), parent); s.b = empty("lb", (0, 0, 0), parent); s.e = empty("le", (0, 0, 0), parent)
        for q in (s.a, s.b, s.e): q.rotation_mode = "QUATERNION"
        npz_obj(n0, M["skin"], s.a, fm=M["fur"], dens=dens); npz_obj(n1, M["skin"], s.b, fm=M["fur"], dens=dens); npz_obj(endn, M["skin"], s.e, sc=end_sc, fm=M["fur"], dens=dens)
class Fox:
    HEADZ = .84
    def __init__(s, loc=(0, 0, 0), yaw=0., dens=1.0):
        K = json.load(open("/home/claude/fox_kit/gen3/sock.json")); NT = K["nose"]; E0 = K["eye"]
        M = s.M = dict(skin=mat("fskin", rough=.8, vcol="vcol"), fur=furmat("fur", 2.5, .40), nose=mat("fnose", (.008, .008, .012), .14, coat=.9), mouth=mat("fmouth", (.20, .008, .025), .6), tong=mat("ftong", (.95, .16, .24), .35), tooth=mat("ftooth", (.95, .93, .86), .25), scarf=mat("fscarf", (1.0, .19, .008), .8, sheen=.5, bump=(26, .55, "knit")), scarf2=mat("fscarf2", (.95, .85, .62), .8), eye=eyemat(iris=(1., .40, .01)), lid=mat("flid", (.020, .022, .036), .6, sheen=.5), hi=emat("fhi", (1, 1, 1), 5.))
        s.root = empty("fox", loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("hips", (0, 0, 0), s.root); s.body = npz_obj("body", M["skin"], s.hips, fm=M["fur"], dens=dens); s.neck = empty("neck", (0, 0, s.HEADZ), s.hips); s.head = npz_obj("head", M["skin"], s.neck, fm=M["fur"], dens=dens)
        sph((0, NT[1] - .004, NT[2] + .004), .046, M["nose"], s.neck, (1.28, .85, .82))
        s.mo = empty("mo", (0, -.372, .125), s.neck); sph((0, 0, -.5), .5, M["mouth"], s.mo, (1.9, .62, 1.)); sph((0, -.10, -.66), .30, M["tong"], s.mo, (1.7, .62, .62)); s.chin = empty("chin", (0, -.35, .10), s.neck); sph((0, 0, 0), .052, mat("chin", (.92, .90, .87), .8, sheen=.6), s.chin, (1.55, .85, .55))
        s.fang = empty("fang", (0, -.402, .128), s.neck)
        for sx in (-1, 1): cyl((sx * .044, 0, -.018), .0115, .042, M["tooth"], s.fang, (math.pi, 0, 0), r2=.0012, v=10)
        s.eyes = {sx: Eye(s.neck, (sx * E0[0], E0[1], E0[2]), .099, M["eye"], M["lid"], M["hi"], sx) for sx in (-1, 1)}; s.ears = {}
        for sx, n in ((-1, "earL"), (1, "earR")): b = np.load(f"/home/claude/fox_kit/gen3/{n}_base.npy"); e = empty("ear", b, s.neck); npz_obj(n, M["skin"], e, fm=M["fur"], dens=dens); s.ears[sx] = e; sph((b[0] * .80, b[1] + .02, b[2] - .045), .098, M["lid"], s.neck, (1.25, .75, .62), (0, D2R(sx * 38), 0))
        s.scarf = empty("scarf", (0, 0, .825), s.hips); tube([(.180 * math.cos(a), .168 * math.sin(a) - .005, .018 * math.sin(2 * a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .070, M["scarf"], s.scarf, 10, True)
        s.st = empty("sct", (.10, -.195, .79), s.hips)
        for i in range(2): box((0, -.004 * i, -.085 - .16 * i), (.105 + .012 * i, .032, .18), M["scarf"], s.st, bev=.012)
        box((0, -.006, -.345), (.118, .034, .03), M["scarf2"], s.st, bev=.008)
        s.arm = {sx: FLimb(.20, .20, "uarm", "farm", "paw", M, s.hips, (-sx * 1.12, 1.12, 1.12), dens) for sx in (-1, 1)}; s.leg = {sx: FLimb(.17, .17, "thigh", "shin", "foot", M, s.root, (1. if sx < 0 else -1., 1, 1), dens) for sx in (-1, 1)}
        s.tail = []; p = empty("t0", (0, .17, .34), s.hips); s.tail.append(p); npz_obj("tail0", M["skin"], p, fm=M["fur"], dens=dens)
        for i in (1, 2): q = empty("t%d" % i, (0, .22, 0), p); npz_obj("tail%d" % i, M["skin"], q, fm=M["fur"], dens=dens); s.tail.append(q); p = q
        s.rest = {sx: ((sx * .185, -.02, .68), (sx * .29, -.10, .37)) for sx in (-1, 1)}
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, 0), lean=(0, 0, 0), head=(0, 0, 0), jaw=0., gaze=(0, 0), up=0., lo=0., big=1., tilt=0., ears=0., tail=(35, 0, 0), hands=None, feet=None, sq=1.0, scarf=0., elbow=None):
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; s.hips.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); K(s.hips, "location", "rotation_euler", "scale"); s.neck.rotation_euler = [D2R(a) for a in head]; K(s.neck, "rotation_euler")
        o = max(0., min(1.2, (jaw - 3) / 24)); s.mo.scale = (.052 + .030 * min(1, o), .070, max(.001, .105 * o)); K(s.mo, "scale"); s.chin.location = (0, -.352, .108 - .105 * o); K(s.chin, "location"); fs = 1. if o > .12 else .001; s.fang.scale = (fs,) * 3; K(s.fang, "scale")
        for sx, e in s.eyes.items(): e.pose(f, gaze[0], gaze[1], up, lo, big, tilt)
        for sx, e in s.ears.items(): e.rotation_euler = (D2R(1 - 9 * ears), D2R(sx * 9 * ears), 0); e.scale = (1 + .10 * ears, 1, 1 - .30 * ears); K(e, "rotation_euler", "scale")
        l, sw, cu = tail
        for i, q in enumerate(s.tail): q.rotation_euler = (D2R(l if i == 0 else cu), 0, D2R(sw * (1 if i == 0 else .8))); K(q, "rotation_euler")
        s.st.rotation_euler = (D2R(-scarf), 0, D2R(4 * math.sin(f * .2))); K(s.st, "rotation_euler")
        for sx in (-1, 1):
            sh, hd = s.rest[sx]; hp = Vector((hands or {}).get(sx, hd)); el = Vector((elbow or {}).get(sx, (sx * .55, .25, .45))); d = (hp - (Vector(sh) * .5 + el * .25 + hp * .25)).normalized(); s.arm[sx].pose(f, sh, hp, el, Vector((0, 0, -1)).rotation_difference(d))
            ft = (feet or {}).get(sx, (sx * .125, 0, .055)); hipw = Vector(hips) + Vector((sx * .115, 0, .32)); ang = ft[3] if len(ft) > 3 else 0.; s.leg[sx].pose(f, hipw, (ft[0] * 1.08, ft[1], ft[2] + .030), (sx * .16, -.7, .2), Euler((D2R(ang), 0, D2R(sx * 10))).to_quaternion())
