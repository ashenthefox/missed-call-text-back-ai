"""Short: the 1992 bath-toy spill (Friendly Floatees). usage: short_ducks.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py). RULES v7: calm camera (no shake), demo shot = toys pour out and spread."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo9"; LOOK_ID = "L4-sunset-gold"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["storm"]["start"] - 0.10, "S3": T["count"]["start"] - 0.10, "S4": T["alaska"]["start"] - 0.10,
       "S5": T["model"]["start"] - 0.10, "S6": T["predict"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
# ---- key moments (seconds)
t_ducks = word("ducks", 0, T["hook"]["end"], T["hook"]["start"] + 0.4)
t_storm = word("storm", T["storm"]["start"] - 0.05, T["storm"]["end"], T["storm"]["start"] + 1.2)
t_year = word(("1992", "nineteen", "nineteenninetytwo", "ninetytwo"), T["storm"]["start"] - 0.05, T["storm"]["end"], T["storm"]["start"] + 0.2)
t_cont = word("container", T["storm"]["start"] - 0.05, T["storm"]["end"], T["storm"]["start"] + 2.4)
t_28 = word(("28800", "28", "twentyeight", "twentyeightthousand"), T["count"]["start"] - 0.05, T["count"]["end"], T["count"]["start"] + 0.1)
t_yellow = word("yellow", T["count"]["start"] - 0.05, T["count"]["end"], T["count"]["end"] - 1.0)
t_ten = word("ten", T["alaska"]["start"] - 0.05, T["alaska"]["end"], T["alaska"]["start"] + 0.1)
t_2000 = word(("2000", "2", "two"), T["alaska"]["start"] + 1.5, T["alaska"]["end"], T["alaska"]["end"] - 1.2)
t_sight = word("sightings", T["model"]["start"] - 0.05, T["model"]["end"], T["model"]["start"] + 1.6)
t_model = word("model", T["model"]["start"] + 1.0, T["model"]["end"] + 0.3, T["model"]["end"] - 0.7)
t_pred = word("predicted", T["predict"]["start"] - 0.05, T["predict"]["end"], T["predict"]["start"] + 0.3)
t_next = word("next", T["predict"]["start"] - 0.05, T["predict"]["end"] + 0.3, T["predict"]["end"] - 0.3)
t_hi = word("hawaii", T["twist"]["start"] - 0.05, T["twist"]["end"], T["twist"]["start"] + 1.8)
t_au = word("australia", T["twist"]["start"] - 0.05, T["twist"]["end"] + 0.3, T["twist"]["end"] - 0.6)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print("moments", {k: round(v, 2) for k, v in dict(ducks=t_ducks, storm=t_storm, year=t_year, cont=t_cont, n28=t_28, yellow=t_yellow, ten=t_ten, n2000=t_2000, sight=t_sight, model=t_model, pred=t_pred, nxt=t_next, hi=t_hi, au=t_au).items()})
    GL = [t_ducks, t_yellow, t_pred, t_hi]; NU = [t_year, t_28, t_ten, t_2000, t_model, t_hi, t_au]
    ZM = [[t_ducks, 0.18, 1.22], [t_cont, 0.16, 1.12], [t_28, 0.16, 1.14], [t_2000, 0.16, 1.10], [t_pred, 0.18, 1.12], [t_hi, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); YEL = (1.0, 0.72, 0.04)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
SKY_ROT = float(os.environ.get("SKY_ROT", 300)); SKY_STR = LOOK["hdri_strength"]
z.sky(z.ph_hdri(LOOK["hdri"]), strength=SKY_STR, rot_deg=SKY_ROT)
SUN = LOOK["sun"]; sun = z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN.get("azim", 250))), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
bg = s.world.node_tree.nodes["Background"].inputs["Strength"]
rnd = random.Random(9)
def K(sock, frame, val, prop="default_value"):
    setattr(sock, prop, val) if prop == "default_value" else None; sock.keyframe_insert(prop, frame=frame)
# ---------------- water (opaque dark teal, animated noise bump; calmer for open shots, rougher in the storm shot)
wm = bpy.data.materials.new("water"); wm.use_nodes = True; wn, wl = wm.node_tree.nodes, wm.node_tree.links; wb = wn["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.012, 0.10, 0.16, 1); wb.inputs["Roughness"].default_value = 0.05; wb.inputs["Metallic"].default_value = 0.0; wb.inputs["IOR"].default_value = 1.33
tc = wn.new("ShaderNodeTexCoord"); mp = wn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1); wl.new(tc.outputs["Object"], mp.inputs["Vector"])
n1 = wn.new("ShaderNodeTexNoise"); n1.noise_dimensions = "4D"; n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 3.0; n1.inputs["Roughness"].default_value = 0.5
n2 = wn.new("ShaderNodeTexNoise"); n2.noise_dimensions = "4D"; n2.inputs["Scale"].default_value = 14.0; n2.inputs["Detail"].default_value = 6.0; n2.inputs["Roughness"].default_value = 0.55
for nn in (n1, n2): wl.new(mp.outputs["Vector"], nn.inputs["Vector"])
mx = wn.new("ShaderNodeMath"); mx.operation = "ADD"; wl.new(n1.outputs["Fac"], mx.inputs[0]); wl.new(n2.outputs["Fac"], mx.inputs[1])
bump = wn.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.08; bump.inputs["Strength"].default_value = 0.45; wl.new(mx.outputs[0], bump.inputs["Height"]); wl.new(bump.outputs["Normal"], wb.inputs["Normal"])
K(n1.inputs["W"], 1, 0.0); K(n1.inputs["W"], N, 9.0); K(n2.inputs["W"], 1, 0.0); K(n2.inputs["W"], N, 14.0)
bpy.ops.mesh.primitive_plane_add(size=400); water = bpy.context.object; water.data.materials.append(wm); water.name = "water"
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
def glow_mats(ms, frames, color, peak=0.9):
    f0, f1, f2 = frames
    for m in ms:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None: continue
        b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def G(ms, t, hold=1.0, color=YEL, peak=0.9): glow_mats(ms, (fr(t), fr(t + 0.2), fr(t + hold)), color, peak)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=NUMC, rotz=0.0, rotx=90.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.03; cu.align_x = "CENTER"; cu.bevel_depth = 0.01
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(rotx), 0, rotz)
    m = bpy.data.materials.new("m_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def pop(ob, t_in, t_out, peak=1.0):          # scale pop in/out for any object
    f0, f1 = fr(t_in), fr(t_out)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, peak * 1.2), (f0 + 7, peak), (f1, peak), (f1 + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
# ---------------- duck template (real CC0 Poly Haven model); beak axis found by test frame -> DUCK_YAW0
tmpl = z.prop(z.ph_model("rubber_duck_toy")); bpy.context.view_layer.update(); z.hide_tree(tmpl)
DUCK_YAW0 = float(os.environ.get("DUCK_YAW0", 0.0))
def duck(x, y, zz=0.0, sc=1.0, yaw=0.0):
    r = z.clone_prop(tmpl); r.location = (x, y, zz); r.scale = (sc,) * 3; r.rotation_euler.z = yaw + math.radians(DUCK_YAW0); return r
# blue turtle (procedural, half-sunk), one shared mesh for all instances
def make_turtle_mesh():
    parts = []
    def add(kind, loc, scl):
        if kind == "sph": bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=14, location=loc)
        o = bpy.context.object; o.scale = scl; bpy.ops.object.transform_apply(scale=True); parts.append(o)
    add("sph", (0, 0, 0.04), (0.085, 0.105, 0.05)); add("sph", (0, 0.125, 0.045), (0.032, 0.040, 0.030))
    for sx in (-1, 1):
        add("sph", (sx * 0.088, 0.07, 0.02), (0.040, 0.022, 0.012)); add("sph", (sx * 0.075, -0.075, 0.02), (0.034, 0.020, 0.012))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.data.materials.append(mat("turtle", (0.04, 0.22, 0.95), 0.28))
    try: o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    except Exception: pass
    m = o.data; bpy.data.objects.remove(o, do_unlink=True); return m
TURTLE = make_turtle_mesh()
def turtle(x, y, zz=0.0, sc=1.0, yaw=0.0):
    o = bpy.data.objects.new("turtle", TURTLE); s.collection.objects.link(o); o.location = (x, y, zz); o.scale = (sc,) * 3; o.rotation_euler.z = yaw; return o
# ============ SET A (x=0..): open ocean. hero duck (S1), falling container (S2), spill (S3)
hero = duck(0.0, 0.0, 0.0, 1.0, math.radians(-25)); hm = own_mats(hero)
G(hm, t_ducks, 1.4, YEL, 0.9)
for f in range(1, SHOT["S2"][0] + 1, 3):         # bobbing hero
    ph = f * 0.22; hero.location.z = 0.012 * math.sin(ph); hero.rotation_euler.x = 0.05 * math.sin(ph + 0.8); hero.rotation_euler.y = 0.04 * math.sin(ph * 0.8 + 2.0)
    hero.keyframe_insert("location", frame=f); hero.keyframe_insert("rotation_euler", frame=f)
CT = z.ph_tex("container_side"); CL, CW, CH = 3.0, 0.60, 0.62                      # stylised container (toys are huge relative to a real one)
cont = bpy.data.objects.new("cont", None); s.collection.objects.link(cont)
def slab(c, sz, tile=0.9, parent=cont):
    o = z.block(c, sz, CT, tile); o.parent = parent; return o
slab((0, 0, -CH / 2 + 0.015), (CL, CW, 0.03)); slab((0, 0, CH / 2 - 0.015), (CL, CW, 0.03)); slab((0, CW / 2 - 0.015, 0), (CL, 0.03, CH)); slab((0, -CW / 2 + 0.015, 0), (CL, 0.03, CH)); slab((-CL / 2 + 0.015, 0, 0), (0.03, CW, CH))
DOORS = []
for sy in (1, -1):                                   # two doors hinged on the far corners, swing open to +X
    hinge = bpy.data.objects.new("hinge", None); s.collection.objects.link(hinge); hinge.parent = cont; hinge.location = (CL / 2, sy * CW / 2, 0)
    d = z.block((0, 0, 0), (0.03, CW / 2, CH), CT, 0.9); d.parent = hinge; d.location = (0, -sy * CW / 4, 0); DOORS.append((hinge, sy))
t_open = T["count"]["start"] - 0.05
for hinge, sy in DOORS:
    for f, a in ((fr(t_open) - 1, 0), (fr(t_open), 0), (fr(t_open) + 14, 100)):
        hinge.rotation_euler.z = math.radians(a) * sy; hinge.keyframe_insert("rotation_euler", frame=f)
a2, b2 = SHOT["S2"]; a3, b3 = SHOT["S3"]; f_hit = fr(t_cont + 0.55)
for f, k in ((a2 - 1, 1.0), (a2, 0.001)): hero.scale = (k,) * 3; hero.keyframe_insert("scale", frame=f)      # hero duck leaves frame before the container lands
# cargo ship deck at the left (static silhouette): hull + two stacked containers; the loose container slides off the edge
bpy.ops.mesh.primitive_cube_add(size=1, location=(-5.6, 0.0, 0.6)); hull = bpy.context.object; hull.scale = (8.4, 2.6, 1.8); hull.data.materials.append(mat("hull", (0.42, 0.05, 0.04), 0.55, 0.3))
for (cx_, cz_) in ((-6.4, 1.5 + CH / 2 + 0.01), (-6.4, 1.5 + CH * 1.5 + 0.02), (-4.0, 1.5 + CH / 2 + 0.01), (-9.4, 1.5 + CH / 2 + 0.01), (-9.4, 1.5 + CH * 1.5 + 0.02), (-6.4, 1.5 + CH * 2.5 + 0.03), (-4.0, 1.5 + CH * 1.5 + 0.02)): z.block((cx_, 0.0, cz_), (CL, CW, CH), CT, 0.9)
t_s0, t_edge, t_hit = t_cont - 1.4, t_cont - 0.30, t_cont + 0.55; Z0 = 1.5 + CH / 2 + 0.02; X0, XE = -2.9, -1.35
def cont_pose(t):
    if t < t_s0: return (X0, 0.0, Z0), (0, 0, 0)
    if t < t_edge:
        u = (t - t_s0) / (t_edge - t_s0); return (X0 + (XE - X0) * u * u, 0.0, Z0), (0, math.radians(14 * u * u), 0)
    if t < t_hit:
        u = (t - t_edge) / (t_hit - t_edge); return (XE + (0.0 - XE) * u, 0.0, Z0 + (0.10 - Z0) * u * u), (math.radians(12 * u), math.radians(14 + 10 * u), math.radians(-6 * u))
    return None
for f in range(1, N + 1, 2):                          # container: static on the deck, slides, falls, then floats and rocks
    t = (f - 1) / FPS; pose = cont_pose(t) if f < a3 + 200 else None
    if f < a2 - 2: cont.location = (X0, 0.0, Z0 + 20.0); cont.rotation_euler = (0, 0, 0)       # off-screen until the S2 cut
    elif pose is not None: cont.location, cont.rotation_euler = pose
    else:
        k = (f - f_hit) * 0.20; dec = math.exp(-(f - f_hit) / 70.0)
        cont.location = (0.0, 0.0, 0.10 - 0.04 * dec * math.sin(k * 1.3) - 0.03 * (1 - dec)); cont.rotation_euler = (math.radians(9 + 4 * dec * math.sin(k)), math.radians(3 * math.sin(k * 0.7 + 1)), math.radians(-6))
    cont.keyframe_insert("location", frame=f); cont.keyframe_insert("rotation_euler", frame=f)
# impact: ripple rings + spray
rings_m = mat("ring", (0.9, 0.95, 1.0), 0.3, emit=((0.9, 0.95, 1.0), 0.5))
for j in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, major_segments=64, minor_segments=8, location=(0, 0, 0.01)); rg = bpy.context.object; rg.data.materials.append(rings_m)
    t0 = f_hit + 3 * j
    for f, k in ((t0 - 1, 0.001), (t0, 0.2), (t0 + 36, 3.4 + 0.5 * j), (t0 + 44, 0.001)): rg.scale = (k, k, k); rg.keyframe_insert("scale", frame=f)
spray_m = mat("spray", (0.95, 0.97, 1.0), 0.25)
for j in range(70):
    a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.2, 0.7); v = rnd.uniform(1.4, 3.0); vz = rnd.uniform(2.0, 4.6); rad = rnd.uniform(0.012, 0.03)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, segments=10, ring_count=6, location=(0, 0, 0)); sp = bpy.context.object; sp.data.materials.append(spray_m)
    for k in range(0, 26, 2):
        tt = k / FPS; x = (r0 + v * tt * 0.5) * math.cos(a); y = (r0 + v * tt * 0.5) * math.sin(a); zz = 0.05 + vz * tt - 4.9 * tt * tt
        sp.location = (x, y, max(zz, 0.0)); sc = 1.0 if zz > -0.02 else 0.001; sp.scale = (sc,) * 3
        sp.keyframe_insert("location", frame=f_hit + k); sp.keyframe_insert("scale", frame=f_hit + k)
    sp.scale = (0.001,) * 3; sp.keyframe_insert("scale", frame=f_hit - 1); sp.keyframe_insert("scale", frame=f_hit + 28)
# toys pour out of the open doors (DEMO SHOT): staggered release, fan out, drift on the current, bob
TOYS = []
def toy_track(obj, t_rel, spawn, ang, spd, drift, f_last, yaw0, base_z=0.0):
    f_rel = fr(t_rel)
    ex = CL / 2 + 0.05; sx0, sy0 = spawn
    for f in range(1, f_last + 1, 2):
        if f <= f_rel:
            x, y, zz, sc = sx0, sy0, 0.0, 1.0 if f >= a3 - 3 else 0.001
            if f < a3 - 3: obj.scale = (0.001,) * 3
            else: obj.scale = (1.0,) * 3
        else:
            tau = (f - f_rel) / FPS; k = 1.3
            run = spd * (1 - math.exp(-k * tau)) / k
            x = sx0 + run * math.cos(ang) + drift[0] * tau; y = sy0 + run * math.sin(ang) + drift[1] * tau
            zz = base_z + 0.012 * math.sin(f * 0.21 + yaw0) + (0.09 * math.sin(min(tau, 0.45) / 0.45 * math.pi) if tau < 0.45 else 0.0)
            obj.scale = (1.0,) * 3
        obj.location = (x, y, zz); obj.rotation_euler.x = 0.05 * math.sin(f * 0.19 + yaw0); obj.rotation_euler.z = yaw0 + (f - f_rel) * 0.012 * (1 if yaw0 > 0 else -1) * (1 if f > f_rel else 0)
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f); obj.keyframe_insert("scale", frame=f)
NT = 170
for i in range(NT):
    t_rel = t_open + 0.20 + rnd.uniform(0, 1.9); ang = rnd.uniform(-0.75, 0.75) + (0.15 if i % 2 else -0.15); spd = rnd.uniform(0.9, 3.4)
    spawn = (rnd.uniform(1.15, 1.7), rnd.uniform(-0.22, 0.22)); yaw0 = rnd.uniform(-3.1, 3.1)
    if i % 4 == 3: o = turtle(0, 0, 0, 1.0, yaw0)
    else: o = duck(0, 0, 0, 1.0, yaw0)
    toy_track(o, t_rel, spawn, ang, spd, (0.14, rnd.uniform(-0.03, 0.05)), b3 + 40, yaw0); TOYS.append(o)
# storm lighting for S2 only (dimmer, rougher water), back to golden light at the S3 cut
K(bg, 1, SKY_STR); K(bg, a2 - 1, SKY_STR); K(bg, a2 + 3, SKY_STR * 0.30); K(bg, a3 - 2, SKY_STR * 0.30); K(bg, a3 + 6, SKY_STR)
sd = sun.data; sd.keyframe_insert("energy", frame=1)
for f, v in ((a2 - 1, SUN["strength"]), (a2 + 3, SUN["strength"] * 0.25), (a3 - 2, SUN["strength"] * 0.25), (a3 + 6, SUN["strength"])): sd.energy = v; sd.keyframe_insert("energy", frame=f)
for f, v in ((a2 - 1, 0.45), (a2 + 3, 1.0), (a3 - 2, 1.0), (a3 + 6, 0.45)): bump.inputs["Strength"].default_value = v; bump.inputs["Strength"].keyframe_insert("default_value", frame=f)
num("1992", (0.0, -0.9, 1.15), t_year, hold=2.0, size=0.42, color=NUMC)
num("28,800", (2.2, 0.0, 1.15), t_28, hold=2.4, size=0.80, color=NUMC)
# ============ SET B (x=60): beach for S4 (arrival) and S7 (years later)
BX, BY0, SLOPE = 60.0, 2.0, 0.07
gnd = z.ground(z.ph_tex("damp_beach_sand"), size=70, tile=55); gnd.location = (BX, BY0, 0.0); gnd.rotation_euler.x = math.atan(SLOPE)
_gm = gnd.data.materials[0].node_tree; _gb = next(n for n in _gm.nodes if n.type == "BSDF_PRINCIPLED")
_lk = next(l for l in _gm.links if l.to_socket == _gb.inputs["Base Color"]); _bc = _gm.nodes.new("ShaderNodeBrightContrast"); _bc.inputs["Bright"].default_value = 0.12; _bc.inputs["Contrast"].default_value = 0.25
_tn = _gm.nodes.new("ShaderNodeMixRGB"); _tn.blend_type = "MULTIPLY"; _tn.inputs["Fac"].default_value = 1.0; _tn.inputs["Color2"].default_value = (1.05, 0.80, 0.55, 1)
_gm.links.new(_lk.from_socket, _bc.inputs["Color"]); _gm.links.new(_bc.outputs["Color"], _tn.inputs["Color1"]); _gm.links.new(_tn.outputs["Color"], _gb.inputs["Base Color"])
a4, b4 = SHOT["S4"]; a7, b7 = SHOT["S7"]
def beach_z(y): return max(SLOPE * (y - BY0), 0.0)
arrivers = []
for i in range(34):                                   # S4: toys wash in towards the sand and rest (staggered)
    x = BX + rnd.uniform(-1.8, 1.8); y_start = BY0 - rnd.uniform(0.5, 2.6); y_rest = BY0 + rnd.uniform(0.15, 1.6) + (0.0 if i % 3 else -0.5); yaw = rnd.uniform(-3.1, 3.1)
    o = turtle(x, y_start, 0, 1.0, yaw) if i % 5 == 4 else duck(x, y_start, 0, 1.0, yaw); t_arr = CUT["S4"] + rnd.uniform(-1.2, 2.4)
    for f in range(1, N + 1, 2):
        if f < a4 - 3 or f > b4 + 4: o.location = (x, y_start, -2.0); o.scale = (0.001,) * 3
        else:
            u = min(max((f / FPS - t_arr) / 2.6, 0), 1); e = u * u * (3 - u * 2) if u < 1 else 1.0; y = y_start + (y_rest - y_start) * e
            o.location = (x + 0.05 * math.sin(f * 0.17 + i), y, max(0.012 * math.sin(f * 0.23 + i) * (1 - e), 0) + beach_z(y)); o.scale = (1.0,) * 3
            o.rotation_euler.z = yaw + 0.25 * math.sin(f * 0.07 + i); o.rotation_euler.x = 0.06 * math.sin(f * 0.19 + i) * (1 - e) + (math.atan(SLOPE) * e)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("scale", frame=f)
    arrivers.append(o)
num("10 MONTHS", (BX, BY0 + 2.6, 0.62), t_ten, hold=1.7, size=0.50, color=NUMC)
num("2,000 MILES", (BX, BY0 + 2.6, 0.62), t_2000, hold=1.9, size=0.42, color=NUMC)
hero7 = duck(BX + 0.05, BY0 + 0.55, beach_z(BY0 + 0.55), 1.0, math.radians(25)); h7m = own_mats(hero7); hero7.rotation_euler.x = math.atan(SLOPE)
for m in h7m:                                         # years in the sun: pale, bleached duck (true detail, IFLScience + Amusing Planet)
    nt_ = m.node_tree; b = next((n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None: continue
    lk_ = next((l for l in nt_.links if l.to_socket == b.inputs["Base Color"]), None); mixn = nt_.nodes.new("ShaderNodeMixRGB"); mixn.blend_type = "MIX"; mixn.inputs["Fac"].default_value = 0.62
    mixn.inputs["Color2"].default_value = (0.93, 0.91, 0.78, 1)
    if lk_: nt_.links.new(lk_.from_socket, mixn.inputs["Color1"])
    else: mixn.inputs["Color1"].default_value = b.inputs["Base Color"].default_value
    nt_.links.new(mixn.outputs["Color"], b.inputs["Base Color"])
hero7.scale = (0.001,) * 3
for f, k in ((a7 - 2, 0.001), (a7, 1.0)): hero7.scale = (k,) * 3; hero7.keyframe_insert("scale", frame=f)
num("HAWAII", (BX - 0.67, BY0 + 1.51, 0.60), t_hi, hold=t_au - t_hi - 0.03, size=0.22, color=NUMC, rotz=0.6435)
num("AUSTRALIA", (BX - 0.67, BY0 + 1.51, 0.60), t_au, hold=1.9, size=0.14, color=ACC, rotz=0.6435)
# ============ SET C (x=120): current-model chart for S5 / S6
CX, CZ = 120.0, 0.35
bpy.ops.mesh.primitive_plane_add(size=26, location=(CX, 0, CZ)); board = bpy.context.object
bm = bpy.data.materials.new("board"); bm.use_nodes = True; bnn, bll = bm.node_tree.nodes, bm.node_tree.links; bbs = bnn["Principled BSDF"]; bbs.inputs["Roughness"].default_value = 0.4
ck = bnn.new("ShaderNodeTexChecker"); ck.inputs["Color1"].default_value = (0.010, 0.030, 0.075, 1); ck.inputs["Color2"].default_value = (0.016, 0.042, 0.095, 1); ck.inputs["Scale"].default_value = 26
bll.new(ck.outputs["Color"], bbs.inputs["Base Color"]); board.data.materials.append(bm)
line_m = mat("flow", ACC, 0.4, emit=(ACC, 2.2))
for j, (ax, ay, rot) in enumerate(((1.0, 1.7, 0), (1.5, 2.5, 0), (2.0, 3.2, 0), (1.25, 2.1, 25), (1.8, 2.9, -20))):
    bpy.ops.curve.primitive_bezier_circle_add(radius=1.0, location=(CX, 0.0, CZ + 0.02)); cu = bpy.context.object; cu.scale = (ax, ay, 1); cu.rotation_euler.z = math.radians(rot)
    cu.data.bevel_depth = 0.014; cu.data.use_fill_caps = False; cu.data.materials.append(line_m); cu.data.bevel_factor_start = 0.0
    f0 = fr(CUT["S5"]) + 3 * j
    for f, v in ((f0 - 1, 0.0), (f0 + 30, 1.0)): cu.data.bevel_factor_end = v; cu.data.keyframe_insert("bevel_factor_end", frame=f)
coast_m = mat("coast", (0.85, 0.70, 0.42), 0.8)
bpy.ops.mesh.primitive_cube_add(size=1, location=(CX, 3.55, CZ + 0.02)); coast = bpy.context.object; coast.scale = (6.0, 0.35, 0.04); coast.data.materials.append(coast_m)
pin_m = mat("pin", (1.0, 0.45, 0.05), 0.3, emit=((1.0, 0.45, 0.05), 1.2))
for j in range(12):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, segments=16, ring_count=10, location=(CX - 1.6 + j * 0.30 + rnd.uniform(-0.05, 0.05), 3.2 + rnd.uniform(-0.1, 0.1), CZ + 0.10)); pn = bpy.context.object; pn.data.materials.append(pin_m)
    pop(pn, t_sight + 0.07 * j, T["model"]["end"] + 0.2)
def ellipse_pos(a, b, ph, rot=0.0): x = a * math.cos(ph); y = b * math.sin(ph); return (CX + x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot))
for i in range(12):                                   # toys circling the gyre
    a_, b_ = (1.0, 1.7) if i % 2 else (1.5, 2.5); o = duck(0, 0, CZ, 1.5, 0.0) if i % 3 else turtle(0, 0, CZ, 1.8, 0.0); ph0 = i * 2 * math.pi / 12
    for f in range(1, N + 1, 2):
        vis = a4 <= f <= b7 and f >= SHOT["S5"][0] - 2 and f <= SHOT["S6"][1]
        ph = ph0 + f * 0.035 * (1 if i % 2 else 0.7); x, y = ellipse_pos(a_, b_, ph); o.location = (x, y, CZ if vis else -3.0); o.scale = ((1.5 if i % 3 else 1.8) if vis else 0.001,) * 3
        o.rotation_euler.z = ph + math.pi; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("scale", frame=f)
ring_m = mat("target", (1.0, 0.45, 0.05), 0.3, emit=((1.0, 0.45, 0.05), 2.4))
bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.025, major_segments=64, minor_segments=8, location=(CX + 0.9, 3.0, CZ + 0.06)); tgt = bpy.context.object; tgt.data.materials.append(ring_m)
for f, k in ((fr(t_pred) - 1, 0.001), (fr(t_pred), 0.001), (fr(t_pred) + 5, 1.6), (fr(t_pred) + 10, 1.0), (fr(t_pred) + 16, 1.25), (fr(t_pred) + 22, 1.0), (SHOT["S6"][1] + 1, 1.0), (SHOT["S6"][1] + 4, 0.001)):
    tgt.scale = (k,) * 3; tgt.keyframe_insert("scale", frame=f)
land = duck(CX + 0.9, 3.0, CZ + 0.02, 1.6, math.radians(180)); land.scale = (0.001,) * 3
t_land = t_next - 0.2
for f, k in ((fr(t_land) - 1, 0.001), (fr(t_land), 1.6), (SHOT["S6"][1] + 1, 1.6), (SHOT["S6"][1] + 3, 0.001)): land.scale = (k,) * 3; land.keyframe_insert("scale", frame=f)
for f, y in ((fr(t_land) - 1, 1.9), (fr(t_land) + 8, 3.0)): land.location = (CX + 0.9, y, CZ + 0.02); land.keyframe_insert("location", frame=f)
num("PREDICTED", (CX, 1.3, CZ + 0.6), t_pred, hold=2.0, size=0.30, color=(1.0, 0.45, 0.05), rotx=62.0)
num("OCEAN MODEL", (CX, -1.6, CZ + 0.6), t_model, hold=1.9, size=0.30, color=NUMC, rotx=62.0)
# ================= cameras (one per shot, bound by markers). NO shake (shake=0).
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
def cam_shot(name, posf, aimf, lens=30, fstop=3.2):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((-0.50, -0.95, 0.11), (-0.30, -0.78, 0.20)), mv((0.0, 0.0, 0.13), (0.0, 0.0, 0.18)), lens=40, fstop=2.8)                      # low-hero rise
cam_shot("S2", mv((-2.6, -8.2, 1.6), (-1.4, -7.4, 1.5)), mv((-2.2, 0.0, 1.4), (-0.3, 0.0, 0.5), 0.9), lens=26, fstop=9.0)
cam_shot("S3", mv((0.5, -5.4, 1.0), (1.5, -4.8, 1.3)), mv((2.1, 0.4, 0.12), (2.6, 0.6, 0.10)), lens=26, fstop=9.0)
cam_shot("S4", mv((BX - 0.4, BY0 - 4.8, 0.46), (BX + 0.3, BY0 - 4.0, 0.38)), mv((BX, BY0 + 0.6, 0.10), (BX, BY0 + 1.0, 0.12)), lens=34, fstop=7.0)
cam_shot("S5", mv((CX, -2.2, 10.0), (CX, -1.4, 9.0)), mv((CX, 0.4, CZ), (CX, 0.6, CZ)), lens=34, fstop=11.0)
cam_shot("S6", mv((CX, -1.4, 9.0), (CX, 0.4, 8.0)), mv((CX, 0.6, CZ), (CX + 0.5, 2.2, CZ)), lens=34, fstop=11.0)
cam_shot("S7", mv((BX + 0.85, BY0 - 0.5, 0.10), (BX + 0.45, BY0 - 0.15, 0.22)), mv((BX + 0.05, BY0 + 0.55, 0.16), (BX + 0.05, BY0 + 0.55, 0.20)), lens=40, fstop=6.0)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
