"""Short: Barry Marshall drank Helicobacter pylori on purpose (stress/diet myth, putrid breath, gastritis on endoscopy, antibiotics, Nobel Prize 2005). usage: short_marshall.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
People lane (group B), look L2-clear-sky. Calm camera, no shake. Demo shot S2: the beaker tilts and the broth drains (swallowed) while spiral bacteria swirl. Hero: Poly Haven chemistry_set beaker (CC0)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo17"); LOOK_ID = "L2-clear-sky"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 1.7; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["stress"]["start"] - 0.10, "S4": T["tested"]["start"] - 0.10,
       "S5": T["putrid"]["start"] - 0.10, "S6": T["scope"]["start"] - 0.10, "S7": T["cure"]["start"] - 0.10, "S8": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_bact = W_("hook", "bacteria", 1.2)
t_swal = W_("answer", "swallowed", 1.4); t_pyl = W_("answer", "pylori", 3.6)
t_stress = W_("stress", "stress", 1.3); t_diet = W_("stress", "diet", 2.4); t_ulc = W_("stress", ("ulcers", "ulcer"), 3.3)
t_nobody = W_("tested", "nobody", 0.1); t_himself = W_("tested", "himself", 3.6)
t_putrid = W_("putrid", "putrid", 2.0); t_vom = W_("putrid", "vomiting", 3.4)
t_scope = W_("scope", "scope", 1.0); t_infl = W_("scope", "inflamed", 2.8); t_gast = W_("scope", "gastritis", 3.6)
t_anti = W_("cure", "antibiotics", 1.8)
t_perm = W_("twist", "permission", 1.4); t_nobel = W_("twist", "nobel", 4.4)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_bact, t_swal, t_stress, t_himself, t_putrid, t_infl, t_anti]; NU = [t_bact, t_swal, t_stress, t_nobody, t_putrid, t_infl, t_anti, t_nobel]
    ZM = [[t_bact, 0.18, 1.20], [t_swal, 0.16, 1.12], [t_stress, 0.16, 1.12], [t_himself, 0.16, 1.12], [t_putrid, 0.16, 1.12], [t_infl, 0.16, 1.12], [t_nobel, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_marshall.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); WARN = (1.0, 0.18, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"] * float(os.environ.get("AMB", 1.0)), rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; SUNO = z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"] * float(os.environ.get("SUNK", 1.0)), color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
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
def box(loc, size, material, rot=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def cyl(loc, r, h, material, rot=(0, 0, 0), verts=40, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def sph(loc, r, material, scale=(1, 1, 1), seg=24, rings=14, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc); o = bpy.context.object; o.scale = scale; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def torus(loc, R, r, material, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=10, location=loc); o = bpy.context.object; o.rotation_euler = rot; o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def lamp(loc, energy, color=(1, 1, 1), size=0.6):
    ld = bpy.data.lights.new("lamp", "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    lo = bpy.data.objects.new("lamp", ld); s.collection.objects.link(lo); lo.location = loc; return lo
def aim_at(ob, target):
    ob.rotation_euler = (Vector(target) - Vector(ob.location)).to_track_quat("-Z", "Y").to_euler()
PEND = []
def num(txt, shot, t_in, hold=1.6, wf=0.6, color=NUMC, screen_y=0.80):
    """3D text parented to the shot camera (cannot drift out of frame). Built after the cameras exist. wf = target width as a fraction of the frame (<= 0.62 so the 1.25x pop stays < 0.78)."""
    hold = min(hold, (SHOT[shot][1] - fr(t_in)) / FPS - 0.10); PEND.append((txt, shot, t_in, hold, wf, color, screen_y))
def key_scale(ob, pairs):
    for f, k in pairs:
        ob.scale = k if isinstance(k, tuple) else (k,) * 3; ob.keyframe_insert("scale", frame=f)
def key_loc(ob, pairs):
    for f, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=f)
def glow(m, frames, color, peak=0.9):
    f0, f1, f2 = frames; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
        b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def pop(ob, t, k=1.0, over=1.18):
    f = fr(t); key_scale(ob, [(f - 1, 0.001), (f + 3, k * over), (f + 6, k)]); ob.scale = (0.001,) * 3
def table(cx, cy, w=1.4, d=0.8, h=0.85, material=None):
    m = material or TBL
    box((cx, cy, h - 0.03), (w, d, 0.06), m, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1): box((cx + sx * (w / 2 - 0.05), cy + sy * (d / 2 - 0.05), (h - 0.06) / 2), (0.07, 0.07, h - 0.06), m)
_lamp = lamp
LK = float(os.environ.get("LAMP_K", 1.0))
def lamp(loc, energy, color=(1, 1, 1), size=0.6): return _lamp(loc, energy * LK, color, size)
ORANGE = (1.0, 0.40, 0.02); DARKM = mat("dark", (0.10, 0.10, 0.12), 0.5, 0.6); GREYM = lambda n: mat(n, (0.45, 0.47, 0.52), 0.5, 0.2, emit=((0.45, 0.47, 0.52), 0.25))
def lamp_key(lo, pairs):
    for f, e in pairs: lo.data.energy = e * LK; lo.data.keyframe_insert("energy", frame=f)
def emis(m, color, pairs):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in pairs: b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
YG = (0.70, 0.85, 0.15); PINK = (0.86, 0.38, 0.42); RED = (0.75, 0.06, 0.08)
BROTH = (0.55, 0.38, 0.12); GLASS = mat("beakerglass", (0.85, 0.92, 0.95), 0.05)
def lamp_key(lo, pairs):
    for f, e in pairs: lo.data.energy = e * LK; lo.data.keyframe_insert("energy", frame=f)
def model(slug, k, loc, name, rz=0.0, keep=None):
    h = z.prop(z.ph_model(slug))
    for o_ in list(z._descendants(h)):
        if keep and o_.type == "MESH" and not any(kp in o_.name for kp in keep): bpy.data.objects.remove(o_, do_unlink=True)
    for m_ in own_mats(h):
        if "glass" in m_.name.lower():
            nt_ = m_.node_tree; b_ = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED")
            for nm in ("Base Color", "Metallic", "Roughness", "Alpha"):
                for l_ in list(b_.inputs[nm].links): nt_.links.remove(l_)
            b_.inputs["Base Color"].default_value = (0.82, 0.92, 0.97, 1); b_.inputs["Metallic"].default_value = 0.0; b_.inputs["Roughness"].default_value = 0.04; b_.inputs["Alpha"].default_value = 1.0; b_.inputs["Transmission Weight"].default_value = 1.0; b_.inputs["IOR"].default_value = 1.3
    h.rotation_euler = (0, 0, math.radians(rz)); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    kk = k / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z); h.scale = (kk,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
    pv = bpy.data.objects.new("pv_" + name, None); s.collection.objects.link(pv); h.parent = pv; h.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)); pv.location = loc
    return pv, (hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
bm = [0]
def bact(loc, sc, f0, f1, spin=1.0, seed=0, col=YG):
    pv = bpy.data.objects.new(f"bact{bm[0]}", None); s.collection.objects.link(pv); pv.location = loc; bm[0] += 1
    m_ = mat(f"bm{bm[0]}", col, 0.4, emit=(col, 0.5))
    for i in range(9): sph((0.012 * math.cos(i * 0.9), 0.012 * math.sin(i * 0.9), (i - 4) * 0.0105), 0.0075, m_, seg=10, rings=8, parent=pv)
    pv.scale = (sc,) * 3
    for f, r in ((f0, 0.0), (f1, math.radians(360 * spin))): pv.rotation_euler = (0.4, 0.2, r + seed); pv.keyframe_insert("rotation_euler", frame=f)
    return pv
def stomach(loc, k=1.0, col=PINK, name="st"):
    m_ = mat("stom" + name, col, 0.35); o = sph(loc, 0.15 * k, m_, scale=(1.0, 0.75, 1.15), seg=40, rings=24); return o, m_
def setcol(m_, pairs):
    b = next(n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for f, c in pairs: b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
def beaker(loc, k, name, rz=0.0, fill=1.0):
    pv, d = model("chemistry_set", k, loc, name, rz, keep=("beaker_med",))
    lm = mat("broth" + name, BROTH, 0.3, emit=(BROTH, 0.25)); r = 0.37 * k; hh = 0.55 * k
    liq = cyl((0, 0, 0.0), r, hh, lm, verts=32, parent=None); liq.parent = pv; liq.location = (0, 0, 0.04 * k + hh / 2)
    return pv, liq, hh
# =============================================================== S1 (x=0): bacteria in a beaker
S1X = 0.0; E1 = SHOT["S1"][1] + 1
b1, liq1, hh1 = beaker((S1X, 0.0, 0.0), 0.30, "b1", rz=0)
for i, (dx, dz) in enumerate(((-0.16, 0.22), (0.15, 0.30), (0.0, 0.40), (-0.10, 0.12), (0.18, 0.14))): bact((S1X + dx, -0.02, dz), 1.4, 1, E1, 1.0 + 0.2 * i, i)
lamp((S1X - 0.8, -1.2, 1.2), 90, (1.0, 0.95, 0.85), 1.2)
num("BACTERIA", "S1", t_bact - 0.05, hold=9.0, wf=0.58, color=(0.75, 0.95, 0.20))
# =============================================================== S2 (x=20): DEMO. the beaker tilts and the broth drains (swallowed)
S2X = 20.0; E2 = SHOT["S2"][1] + 1
b2, liq2, hh2 = beaker((S2X, 0.0, 0.0), 0.34, "b2", rz=0)
fs = fr(t_swal)
for f, rx in ((SHOT["S2"][0], 0.0), (fs - 2, 0.0), (fs + 16, math.radians(-62)), (E2, math.radians(-62))): b2.rotation_euler = (rx, 0, 0); b2.keyframe_insert("rotation_euler", frame=f)
for f, sc in ((SHOT["S2"][0], 1.0), (fs + 2, 1.0), (fs + 26, 0.05), (E2, 0.05)): liq2.scale = (1, 1, sc); liq2.keyframe_insert("scale", frame=f)
for i, (dx, dz) in enumerate(((-0.17, 0.26), (0.17, 0.36), (0.02, 0.46))): bact((S2X + dx, -0.02, dz), 1.5, 1, E2, 1.2, i * 2)
lamp((S2X - 0.8, -1.2, 1.2), 90, (1.0, 0.95, 0.85), 1.2)
num("SWALLOWED", "S2", t_swal - 0.05, hold=max(0.6, t_pyl - t_swal - 0.30), wf=0.60, color=(0.75, 0.95, 0.20)); num("H. PYLORI", "S2", t_pyl - 0.05, hold=9.0, wf=0.56, color=(1.0, 0.62, 0.08))
# =============================================================== S3 (x=40): the myth, stress and bad diet
S3X = 40.0; E3 = SHOT["S3"][1] + 1
st3, sm3 = stomach((S3X, 0.0, 0.13), 1.0, PINK, "3")
ulc = sph((S3X + 0.04, -0.09, 0.15), 0.028, mat("ulcer", RED, 0.3), seg=20, rings=14); pop(ulc, t_ulc, 1.0, 1.25)
chm = mat("chili", (0.85, 0.08, 0.05), 0.4); fl = fr(t_diet)
for i in range(3):
    o = sph((S3X - 0.30 + i * 0.05, -0.05, 0.60), 0.022, chm, scale=(1, 1, 2.2), seg=14, rings=10)
    for f, zz, sc in ((fl - 2, 0.62, 0.001), (fl + 2 + 3 * i, 0.50, 1.0), (fl + 22 + 3 * i, 0.20, 1.0), (fl + 26 + 3 * i, 0.19, 0.001)):
        o.location = (S3X - 0.10 + i * 0.05, -0.05, zz); o.scale = (sc,) * 3; o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
lamp((S3X - 0.8, -1.2, 1.2), 80, (1.0, 0.95, 0.85), 1.2)
num("STRESS", "S3", t_stress - 0.05, hold=max(0.6, t_diet - t_stress - 0.30), wf=0.52, color=(1.0, 0.62, 0.08)); num("BAD DIET", "S3", t_diet - 0.05, hold=9.0, wf=0.56, color=(1.0, 0.62, 0.08))
# =============================================================== S4 (x=60): nobody believed him; he drinks it himself
S4X = 60.0; E4 = SHOT["S4"][1] + 1
b4, liq4, hh4 = beaker((S4X, -0.12, 0.0), 0.30, "b4", rz=0)
skm = mat("skeptic", (0.45, 0.47, 0.52), 0.5)
for i in range(4): box((S4X + (i - 1.5) * 0.17, 0.30, 0.09), (0.11, 0.09, 0.18), skm, bevel=0.02)
fh = fr(t_himself)
for f, yy in ((SHOT["S4"][0], -0.12), (fh - 2, -0.12), (fh + 10, -0.22), (E4, -0.22)): b4.location = (S4X, yy, 0.0); b4.keyframe_insert("location", frame=f)
bact((S4X, -0.14, 0.40), 1.3, 1, E4, 1.0, 1)
lamp((S4X - 0.8, -1.2, 1.2), 90, (1.0, 0.95, 0.85), 1.2)
num("NOBODY", "S4", t_nobody - 0.05, hold=max(0.6, t_himself - t_nobody - 0.30), wf=0.52, color=(1.0, 0.62, 0.08)); num("HIMSELF", "S4", t_himself - 0.05, hold=9.0, wf=0.56, color=(0.75, 0.95, 0.20))
# =============================================================== S5 (x=80): putrid breath and vomiting
S5X = 80.0; E5 = SHOT["S5"][1] + 1
st5, sm5 = stomach((S5X, 0.0, 0.13), 1.0, PINK, "5"); setcol(sm5, [(SHOT["S5"][0], PINK), (fr(t_putrid) + 20, (0.62, 0.55, 0.30)), (E5, (0.62, 0.55, 0.30))])
gm = mat("gas", (0.45, 0.70, 0.10), 0.5, emit=((0.45, 0.70, 0.10), 0.6)); rg = random.Random(5)
for i in range(18):
    f0 = fr(t_putrid) - 4 + int(i * 4.2); x0 = S5X + rg.uniform(-0.10, 0.10); o = sph((x0, -0.05, 0.28), rg.uniform(0.03, 0.05), gm, seg=24, rings=16)
    for f, zz, sc in ((f0, 0.28, 0.001), (f0 + 6, 0.34, 1.0), (f0 + 36, 0.70, 1.8), (f0 + 40, 0.72, 0.001)):
        o.location = (x0 + 0.05 * math.sin(f * 0.2 + i), -0.05, zz); o.scale = (sc,) * 3; o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
lamp((S5X - 0.8, -1.2, 1.2), 80, (1.0, 0.95, 0.85), 1.2)
num("PUTRID", "S5", t_putrid - 0.05, hold=max(0.6, t_vom - t_putrid - 0.30), wf=0.52, color=(0.75, 0.95, 0.20)); num("VOMITING", "S5", t_vom - 0.05, hold=9.0, wf=0.58, color=(0.75, 0.95, 0.20))
# =============================================================== S6 (x=100): the scope shows an inflamed stomach
S6X = 100.0; E6 = SHOT["S6"][1] + 1
st6, sm6 = stomach((S6X, 0.0, 0.13), 1.0, PINK, "6"); setcol(sm6, [(SHOT["S6"][0], PINK), (fr(t_infl) - 2, PINK), (fr(t_infl) + 18, (0.80, 0.12, 0.14)), (E6, (0.80, 0.12, 0.14))])
scp = bpy.data.objects.new("scope", None); s.collection.objects.link(scp); cyl((0, 0, 0.0), 0.008, 0.6, mat("scopem", (0.08, 0.08, 0.1), 0.4, 0.5), rot=(0, math.radians(90), 0), verts=16, parent=scp)
sl = sph((0.30, 0, 0), 0.010, mat("scopeled", (1, 1, 1), 0.3, emit=((1, 1, 1), 5.0)), seg=10, rings=8, parent=scp)
fsc = fr(t_scope)
for f, x in ((SHOT["S6"][0], -0.55), (fsc - 2, -0.55), (fsc + 22, -0.10), (E6, -0.10)): scp.location = (S6X + x, -0.02, 0.15); scp.keyframe_insert("location", frame=f)
lamp((S6X - 0.8, -1.2, 1.2), 80, (1.0, 0.95, 0.85), 1.2)
num("INFLAMED", "S6", t_infl - 0.05, hold=max(0.6, t_gast - t_infl - 0.30), wf=0.58, color=(1.0, 0.2, 0.15)); num("GASTRITIS", "S6", t_gast - 0.05, hold=9.0, wf=0.60, color=(1.0, 0.2, 0.15))
# =============================================================== S7 (x=120): antibiotics clear it up
S7X = 120.0; E7 = SHOT["S7"][1] + 1
st7, sm7 = stomach((S7X, 0.0, 0.13), 1.0, (0.80, 0.12, 0.14), "7"); fa = fr(t_anti); setcol(sm7, [(SHOT["S7"][0], (0.80, 0.12, 0.14)), (fa + 8, (0.80, 0.12, 0.14)), (fa + 40, PINK), (E7, PINK)])
pm1 = mat("pill1", (0.95, 0.95, 0.98), 0.3); pm2 = mat("pill2", (0.1, 0.45, 0.95), 0.3)
for i in range(4):
    pv_ = bpy.data.objects.new(f"pillpv{i}", None); s.collection.objects.link(pv_); cyl((0, 0, 0.012), 0.012, 0.024, pm1, rot=(0, math.radians(90), 0), verts=16, parent=pv_); cyl((0.0, 0, 0.0), 0.0121, 0.024, pm2, rot=(0, math.radians(90), 0), verts=16, parent=pv_).location = (0.012, 0, 0.012)
    f0 = fa - 4 + 5 * i
    for f, zz, sc in ((f0, 0.60, 0.001), (f0 + 2, 0.58, 1.0), (f0 + 18, 0.22, 1.0), (f0 + 20, 0.21, 0.001)):
        pv_.location = (S7X - 0.06 + 0.04 * i, -0.05, zz); pv_.scale = (sc,) * 3; pv_.rotation_euler = (0.4 * i, 0.6, 0.3); pv_.keyframe_insert("location", frame=f); pv_.keyframe_insert("scale", frame=f)
for i, (dx, dz) in enumerate(((-0.14, 0.34), (0.14, 0.40), (0.0, 0.50), (-0.08, 0.22))):
    bp = bact((S7X + dx, -0.02, dz), 1.3, 1, E7, 1.0, i)
    for f, sc in ((SHOT["S7"][0], 1.3), (fa + 14 + 4 * i, 1.3), (fa + 22 + 4 * i, 0.001)): bp.scale = (sc,) * 3; bp.keyframe_insert("scale", frame=f)
lamp((S7X - 0.8, -1.2, 1.2), 80, (1.0, 0.95, 0.85), 1.2)
num("ANTIBIOTICS", "S7", t_anti - 0.05, hold=9.0, wf=0.62, color=(0.55, 0.8, 1.0))
# =============================================================== S8 (x=140): the Nobel medal
S8X = 140.0; E8 = SHOT["S8"][1] + 1
gold = mat("gold", (1.0, 0.72, 0.18), 0.22, 1.0)
med = bpy.data.objects.new("medpv", None); s.collection.objects.link(med); med.location = (S8X, 0.0, 0.26)
cyl((0, 0, 0), 0.12, 0.016, gold, rot=(math.radians(90), 0, 0), verts=64, parent=med); torus((0, 0, 0), 0.12, 0.008, gold, rot=(math.radians(90), 0, 0), parent=med)
box((0, -0.01, 0.0), (0.12, 0.004, 0.02), mat("medmark", (0.75, 0.52, 0.10), 0.3, 1.0), parent=med)
fnb = fr(t_nobel)
for f, r in ((SHOT["S8"][0], math.radians(-35)), (fnb, math.radians(20)), (E8, math.radians(80))): med.rotation_euler = (0, 0, r); med.keyframe_insert("rotation_euler", frame=f)
box((S8X, 0.0, 0.07), (0.05, 0.03, 0.14), mat("stand", (0.12, 0.12, 0.14), 0.4, 0.6)); box((S8X, 0.0, 0.005), (0.22, 0.12, 0.01), mat("base", (0.12, 0.12, 0.14), 0.4, 0.6))
bact((S8X + 0.30, -0.05, 0.10), 1.2, 1, E8, 0.8, 3, col=(0.5, 0.6, 0.1))
lamp((S8X - 0.8, -1.2, 1.2), 100, (1.0, 0.95, 0.85), 1.2); lamp((S8X + 0.7, -0.9, 0.9), 40, (1.0, 0.9, 0.7), 0.8)
num("NOBEL PRIZE", "S8", t_nobel - 0.05, hold=9.0, wf=0.62, color=(1.0, 0.78, 0.2))

# ================= cameras (one per shot, bound by markers). NO shake.
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
CAMS = {}; CAMD = {}
def cam_shot(name, posf, aimf, lens=30, fstop=3.2):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam; CAMS[name] = cam; CAMD[name] = (Vector(posf(0.5, 0)) - Vector(aimf(0.5, 0))).length
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((S1X + 0.22, -0.95, 0.30), (S1X + 0.08, -0.74, 0.28)), mv((S1X, 0.0, 0.16), (S1X, 0.0, 0.20)), lens=30, fstop=8.0)
cam_shot("S2", mv((S2X, -1.00, 0.30), (S2X, -0.80, 0.28)), mv((S2X, 0.0, 0.18), (S2X, 0.0, 0.18)), lens=30, fstop=8.0)
cam_shot("S3", mv((S3X, -1.05, 0.38), (S3X, -0.82, 0.34)), mv((S3X, 0.0, 0.22), (S3X, 0.0, 0.22)), lens=30, fstop=9.0)
cam_shot("S4", mv((S4X, -1.05, 0.34), (S4X, -0.82, 0.30)), mv((S4X, 0.0, 0.18), (S4X, 0.0, 0.18)), lens=30, fstop=9.0)
cam_shot("S5", mv((S5X, -1.10, 0.38), (S5X, -0.86, 0.34)), mv((S5X, 0.0, 0.26), (S5X, 0.0, 0.30)), lens=30, fstop=9.0)
cam_shot("S6", mv((S6X, -1.05, 0.38), (S6X, -0.82, 0.34)), mv((S6X, 0.0, 0.18), (S6X, 0.0, 0.18)), lens=30, fstop=9.0)
cam_shot("S7", mv((S7X, -1.10, 0.40), (S7X, -0.86, 0.36)), mv((S7X, 0.0, 0.26), (S7X, 0.0, 0.26)), lens=30, fstop=9.0)
cam_shot("S8", mv((S8X + 0.10, -0.95, 0.30), (S8X, -0.72, 0.28)), mv((S8X, 0.0, 0.22), (S8X, 0.0, 0.22)), lens=30, fstop=8.0)
# ================= camera-parented 3D text (inside the frustum by construction)
from bpy_extras.object_utils import world_to_camera_view
def build_text(txt, shot, t_in, hold, wf, color, screen_y):
    cam = CAMS[shot]; depth = max(0.45, CAMD[shot] * 0.45); hold = max(hold, 0.5)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.bevel_depth = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]
    ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = wf / max(wid, 1e-6); ob["key_fit"] = fit
    m = bpy.data.materials.new("mt_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in); fh = f0 + int(hold * FPS)
    cu2 = bpy.data.curves.new("o_" + txt, "FONT"); cu2.body = txt; cu2.size = 0.2; cu2.extrude = 0.016; cu2.bevel_depth = 0.014; cu2.align_x = "CENTER"; cu2.align_y = "CENTER"
    ob2 = bpy.data.objects.new("o_" + txt, cu2); s.collection.objects.link(ob2); ob2.parent = cam; ob2.location = (ob.location.x, ob.location.y, ob.location.z - 0.03 * fit)
    m2 = bpy.data.materials.new("mo_" + txt); m2.use_nodes = True; nt2 = m2.node_tree; nt2.nodes.clear(); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (0.02, 0.02, 0.03, 1); e2.inputs["Strength"].default_value = 1.0
    o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); nt2.links.new(e2.outputs[0], o2.inputs[0]); cu2.materials.append(m2)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (fh, fit), (fh + 3, .001)):
        for t_ in (ob, ob2): t_.scale = (max(v, .001),) * 3; t_.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; ob2.scale = (.001,) * 3
for spec in PEND: build_text(*spec)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")



