"""Short: why Christmas lights stay lit when one bulb dies (ShoeBilly look: Poly Haven models, HDRI, glow, 3D number text, 60 fps).
usage: short_xlights.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]   (env VO_DIR=xl_vo)"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "xl_vo")
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    for x in WD:
        if norm(x["w"]) == c and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3): return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
END_T = T["end"]["end"] + 1.1; N = fr(END_T)
t_stay = W_("hook", "stay", 2.3); t_burns = W_("hook", "burns", 3.7)
t_wire = W_("b1", "wire", 1.6)
t_point = W_("b2", "point", 1.0); t_so = W_("b2", "so", 3.0); t_fifty = W_("b2", "fifty", 3.4); t_one = W_("b2", "one", 4.6); t_hundred = W_("b2", "hundred", 4.9)
t_snaps = W_("b3", "snaps", 1.0); t_full = W_("b3", "full", 1.6); t_gap = W_("b3", "gap", 2.7)
t_burnsB = W_("b4", "burns", 0.3); t_coat = W_("b4", "coating", 1.0); t_and = W_("b4", "and", 2.7); t_detour = W_("b4", "detour", 3.6)
t_more = W_("b5", "more", 1.8); t_so5 = W_("b5", "so", 2.7); t_hotter = W_("b5", "hotter", 3.4); t_die = W_("b5", "die", 3.9)
t_pull = W_("end", "pull", 0.1); t_out = W_("end", "out", 0.9); t_and2 = W_("end", "and", 1.9); t_dark = W_("end", "dark", 3.0)
CUT = {"S1": 0.0, "S1b": t_stay - 0.10, "S2": T["b1"]["start"] - 0.10, "S3": T["b2"]["start"] - 0.10, "S4": t_so - 0.10, "S4b": t_one - 0.10,
       "S5": T["b3"]["start"] - 0.10, "S5b": t_full - 0.18, "S6": T["b4"]["start"] - 0.10, "S7": t_and - 0.10, "S8": T["b5"]["start"] - 0.10,
       "S9": t_so5 - 0.10, "S10": T["end"]["start"] - 0.10, "S10b": t_and2 - 0.10}
ORDER = list(CUT); SHOT = {}; _prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_burns, t_wire, t_snaps, t_burnsB, t_die]; NU = [t_fifty, t_point, t_hundred, t_wire, t_full, t_detour, t_more, t_hotter, t_dark]
    ZM = [[t_burns, 0.16, 1.12], [t_wire, 0.16, 1.12], [t_hundred, 0.16, 1.12], [t_snaps, 0.16, 1.14], [t_detour, 0.16, 1.12], [t_dark, 0.2, 1.16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": t_dark + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sxl_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_PX, H_PX, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_PX, H_PX, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 4; s.cycles.transmission_bounces = 5; s.cycles.max_bounces = 6
z.sky("assets/ph/dikhololo_night_1k.hdr", float(os.environ.get("SKY_K", 0.55)))
D2R = math.radians; WARM = (1.0, 0.55, 0.15); GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.18, 0.1); CYAN = (0.2, 0.85, 1.0); GREEN = (0.15, 1.0, 0.3); BLUE = (0.25, 0.4, 1.0); WHITE = (1.0, 0.95, 0.85)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def pbr(name, col, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; return m, b
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, rotz)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    if kind == "POINT": ld.shadow_soft_size = 0.12
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
# ------------------------------------------------ bulb model
BULB_T = z.prop(z.ph_model("lightbulb_01")); z.hide_tree(BULB_T); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(BULB_T)); BH = hi.z - lo.z; BULB_T.scale = (1.0 / BH,) * 3; BULB_T.location = (-(lo.x + hi.x) / 2 / BH, -(lo.y + hi.y) / 2 / BH, -lo.z / BH)
BCZ = 0.66; PX = float(os.environ.get("POSTX", 0.10)); ZB = 0.40      # filament lead / post top height
def filament_curve(name, mat, i0=0, i1=40, tag=""):
    cu = bpy.data.curves.new(name + tag, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.011; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); pts = []
    if i0 == 0: pts.append((-PX, 0.0, ZB))
    for i in range(i0, i1 + 1):
        a = math.pi - math.pi * i / 40; pts.append((0.13 * math.cos(a), 0.0, BCZ + 0.13 * math.sin(a) + 0.012 * math.sin(a * 30)))
    if i1 == 40: pts.append((PX, 0.0, ZB))
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new(name + tag, cu); s.collection.objects.link(ob); cu.materials.append(mat); return ob
def make_bulb(name, base, scale=1.0, tint=WARM, hang=True, halo_k=0.16):
    r = bpy.data.objects.new(name + "_r", None); s.collection.objects.link(r); r.location = Vector(base); r.scale = (scale,) * 3; r.rotation_euler = (math.pi if hang else 0, 0, 0)
    c = z.clone_prop(BULB_T); c.parent = r; c.matrix_parent_inverse.identity()
    fm, fem = emat(WARM, 0.0, name + "_fil"); fil = filament_curve(name + "_f", fm); fil.parent = r
    hm = bpy.data.materials.new(name + "_halo"); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*tint, 1); em.inputs["Strength"].default_value = 1.4
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.34, location=(0, 0, BCZ)); halo = bpy.context.object; halo.data.materials.append(hm); halo.parent = r; halo.location = (0, 0, BCZ)
    halo.matrix_parent_inverse.identity(); halo.visible_shadow = False
    return {"root": r, "fem": fem, "mix": mx, "halo": halo, "fil": fil, "fm": fm, "base": Vector(base), "scale": scale, "hang": hang, "k": halo_k, "tint": tint}
def glow(b, fn, f0=1, f1=None):
    f1 = f1 or N
    for f in range(f0, f1 + 1, 2):
        v = fn((f - 1) / FPS); b["fem"].inputs["Strength"].default_value = 5.0 * v; b["fem"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        b["mix"].inputs[0].default_value = b["k"] * min(v, 1.5); b["mix"].inputs[0].keyframe_insert("default_value", frame=f)
def center(b): return Vector((b["base"].x, b["base"].y, b["base"].z + (-1 if b["hang"] else 1) * BCZ * b["scale"]))
cm, _ = pbr("cord", (0.02, 0.02, 0.02), 0.5)
def wall(x, y, w=16, h=9, tex="brick_wall_001", tile=7, dark=0.45):
    g = z.ground(z.ph_tex(tex), size=w, tile=tile); g.rotation_euler = (D2R(90), 0, 0); g.location = (x, y, w / 2 - 0.5)
    for sl in g.material_slots:
        nt = sl.material.node_tree; b = nt.nodes.get("Principled BSDF")
        if b: b.inputs["Base Color"].default_value = (dark, dark, dark, 1) if not b.inputs["Base Color"].is_linked else b.inputs["Base Color"].default_value
    return g
floor0 = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); floor0.location = (0, 0, -0.5)
# ------------------------------------------------ set A: the string (X = 0)
wall(0, 3.0, 18, 10, "brick_wall_001", 16)
CORD_Z = 4.6; BS = 0.9; TOP = 4.0; NB = 7; XS = 0.85; SL = 0.20
cols = [(1.0, 0.12, 0.08), (0.1, 1.0, 0.25), (1.0, 0.65, 0.1), (0.25, 0.45, 1.0), (1.0, 0.12, 0.08), (0.1, 1.0, 0.25), (1.0, 0.65, 0.1)]
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.02, depth=8.0 / math.cos(math.atan(SL)), location=(0, 0.4, CORD_Z - 0.4), rotation=(0, D2R(90) - math.atan(SL), 0)); cd = bpy.context.object; cd.data.materials.append(cm)
A = []
for i in range(NB):
    x = (i - 3) * XS; TZ = TOP + SL * x; CZ = CORD_Z + SL * x; b = make_bulb(f"a{i}", (x, 0.4, TZ), BS, cols[i]); A.append(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.075, depth=0.28, location=(x, 0.4, TZ + 0.10)); k = bpy.context.object; k.data.materials.append(cm)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.012, depth=CZ - 0.4 - TZ - 0.1, location=(x, 0.4, TZ + 0.24 + (CZ - 0.4 - TZ - 0.1) / 2)); k2 = bpy.context.object; k2.data.materials.append(cm)
DEAD, PULL, DIE = 3, 4, 5
def lvl(i):
    def f(t):
        v = 1.0
        if i == DEAD and t >= t_burns - 0.5:
            u = t - (t_burns - 0.5); v = 1.0 if u < 0 else (0.0 if u > 0.5 else (0.5 + 0.5 * (math.sin(u * 70) > 0)) * (1 - u / 0.5))
        if i != DEAD: v = 1.0 + 0.55 * seg(t, t_more - 0.1, t_more + 0.7)
        if i == DIE and t >= t_die - 0.1:
            u = t - (t_die - 0.1); v = 0.0 if u > 0.45 else (0.5 + 0.5 * (math.sin(u * 70) > 0)) * (1.55 - u * 2)
        if t >= t_out + 0.35:      # the whole string goes dark, rippling away from the pulled bulb
            td = t_out + 0.35 + abs(i - PULL) * 0.07
            if t >= td: v = 0.0 if t > td + 0.12 else v * (1 - (t - td) / 0.12)
        return max(v, 0.0)
    return f
LA = []
for i, b in enumerate(A):
    fn = lvl(i); glow(b, fn); c = center(b)
    p, ld = light("POINT", (c.x, c.y - 0.55, c.z), 0, cols[i]); LA.append((ld, fn))
    for f in range(1, N + 1, 2): ld.energy = 260 * fn((f - 1) / FPS); ld.keyframe_insert("energy", frame=f)
# pulled bulb lifts out of its socket
pb = A[PULL]["root"]; z0 = pb.location.z
for f, dz in ((fr(t_pull) - 1, 0.0), (fr(t_pull) + 6, 0.0), (fr(t_pull) + 20, 0.55)):
    pb.location.z = z0 + dz; pb.keyframe_insert("location", frame=f)
light("AREA", (-3.5, -2.5, 3.5), 90, (0.5, 0.6, 1.0), 3.0, (D2R(80), 0, D2R(-35)))
light("AREA", (3.5, -2.5, 2.5), 70, (0.7, 0.55, 1.0), 3.0, (D2R(80), 0, D2R(35)))
# ------------------------------------------------ set B: macro bulb with its shunt (X = 40)
XB = 40.0
wall(XB, 3.0, 18, 10, "concrete_block_wall", 8, 0.18)
fl2 = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); fl2.location = (XB, 0, -0.5)
BB_S = 1.8; BB = make_bulb("mac", (XB, 0.4, 0.0), BB_S, (1.0, 0.8, 0.5), hang=False, halo_k=0.05)
fil_break = t_snaps
def mac_level(t):
    v = 1.0
    if t >= fil_break: v = max(0.30, 1.0 - (t - fil_break) / 0.25)
    return v
glow(BB, mac_level)
sc = lambda p: (XB + p[0] * BB_S, 0.4 + p[1] * BB_S, p[2] * BB_S)         # normalised bulb coords -> world
# fil halves (visible after the snap) + intact filament hidden after the snap
fm_h, fem_h = emat(WARM, 0.0, "fil_half")
HL = filament_curve("macL", fm_h, 0, 19, "L"); HR = filament_curve("macR", fm_h, 21, 40, "R")
for h in (HL, HR): h.location = (XB, 0.4, 0); h.scale = (BB_S,) * 3
BB["fil"].location = (XB, 0.4, 0); BB["fil"].scale = (BB_S,) * 3; BB["fil"].parent = None
bf = fr(fil_break)
for ob, vis_before in ((BB["fil"], True), (HL, False), (HR, False)):
    for f, hid in ((1, not vis_before), (bf - 1, not vis_before), (bf, vis_before)):
        ob.hide_render = hid; ob.keyframe_insert("hide_render", frame=f); ob.hide_viewport = hid; ob.keyframe_insert("hide_viewport", frame=f)
for f in range(1, N + 1, 2):
    v = mac_level((f - 1) / FPS) if (f - 1) / FPS < fil_break else max(0.0, 0.9 - ((f - 1) / FPS - fil_break) / 1.2)
    fem_h.inputs["Strength"].default_value = 5.0 * v; fem_h.inputs["Strength"].keyframe_insert("default_value", frame=f)
# posts, shunt wire (tarnished brass -> glowing), arc, current dots
pm, _ = pbr("post", (0.55, 0.55, 0.6), 0.25, 1.0)
for sx in (-1, 1):
    p0 = sc((sx * PX, 0, 0.26)); p1 = sc((sx * PX, 0, ZB))
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.012 * BB_S, depth=(p1[2] - p0[2]), location=(p0[0], p0[1], (p0[2] + p1[2]) / 2)); k = bpy.context.object; k.data.materials.append(pm)
sm, sbsdf = pbr("shunt", (0.45, 0.32, 0.12), 0.4, 1.0)
shm, shem = emat((1.0, 0.28, 0.04), 0.0, "shunt_glow")
def shunt_curve():
    cu = bpy.data.curves.new("shunt", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0075; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); pts = []
    for i in range(0, 9):                                    # short lead on the left post then a bridge across to the right post
        a = i * 0.55; zc = 0.285 + 0.0022 * i
        pts.append((-PX + 0.024 * math.cos(a), 0.024 * math.sin(a), zc))
    for j in range(1, 21):
        u = j / 20; pts.append((-PX + 2 * PX * u, 0.0, 0.42 + 0.018 * math.sin(u * 9)))
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new("shunt", cu); s.collection.objects.link(ob); return ob, cu
SH, shcu = shunt_curve(); shcu.materials.append(sm); SH.location = (XB, 0.4, 0); SH.scale = (BB_S,) * 3
SG, sgcu = shunt_curve(); sgcu.materials.append(shm); SG.location = (XB, 0.4, 0); SG.scale = (BB_S * 1.0,) * 3; sgcu.bevel_depth = 0.0105
t_shunt_on = t_burnsB + 0.05
for f in range(1, N + 1, 2):                                 # glowing overlay: dark until the coating burns, then orange, then settles
    t = (f - 1) / FPS; v = 0.0
    if t >= T["b1"]["start"] and t < t_wire + 1.2: v = 0.0 + 1.6 * seg(t, t_wire - 0.1, t_wire + 0.25) * (1 - seg(t, t_wire + 0.6, t_wire + 1.2))
    if t >= t_shunt_on: v = 2.6 * seg(t, t_shunt_on, t_shunt_on + 0.5) * (0.65 + 0.35 * seg(t, t_and, t_and + 0.6))
    shem.inputs["Strength"].default_value = v; shem.inputs["Strength"].keyframe_insert("default_value", frame=f)
am, aem = emat((0.7, 0.8, 1.0), 0.0, "arc")
gp0, gp1 = sc((-0.03, 0, BCZ + 0.13)), sc((0.03, 0, BCZ + 0.13))
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012 * BB_S, depth=(gp1[0] - gp0[0]), location=((gp0[0] + gp1[0]) / 2, 0.4, gp0[2]), rotation=(0, D2R(90), 0)); arc = bpy.context.object; arc.data.materials.append(am)
t_arc0, t_arc1 = t_snaps + 0.02, t_burnsB + 0.1
for f in range(1, N + 1):
    t = (f - 1) / FPS; v = 0.0
    if t_arc0 <= t <= t_arc1: v = 30.0 * (0.4 + 0.6 * (math.sin(f * 2.7) > -0.2))
    aem.inputs["Strength"].default_value = v; aem.inputs["Strength"].keyframe_insert("default_value", frame=f)
dm, dem = emat((0.5, 0.9, 1.0), 0.0, "dots"); dots = []
path = [(-PX, 0, ZB), (-PX, 0, 0.30), (-PX + 0.04, 0, 0.34), (0.0, 0, 0.42), (PX - 0.04, 0, 0.34), (PX, 0, 0.30), (PX, 0, ZB)]
def path_pt(u):
    u = max(0.0, min(0.999, u)) * (len(path) - 1); i = int(u); k = u - i; return lerp(path[i], path[i + 1], k)
for j in range(8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.016 * BB_S); d = bpy.context.object; d.data.materials.append(dm); dots.append(d)
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for j, d in enumerate(dots):
        u = ((t - t_and) * 0.9 + j / len(dots)) % 1.0; on = t_and <= t <= t_and + 3.0
        p = sc(path_pt(u)); d.location = p if on else (XB, 5.0, -5.0); d.keyframe_insert("location", frame=f)
    dem.inputs["Strength"].default_value = 20.0 if t_and <= t <= t_and + 3.0 else 0.0; dem.inputs["Strength"].keyframe_insert("default_value", frame=f)
mc_ = sc((0, 0, BCZ))
pt, ptd = light("POINT", (XB, -0.6, mc_[2] + 0.2), 0, (1.0, 0.7, 0.4))
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; ptd.energy = 520 * (mac_level(t) + 0.12 + (0.9 if t_arc0 <= t <= t_arc1 else 0)); ptd.keyframe_insert("energy", frame=f)
fl_pt, fl_ld = light("POINT", (XB, -0.15, 0.55 * BB_S), 0, (1.0, 0.8, 0.55))
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; fl_ld.energy = 55 + (260 if t >= t_shunt_on else 0) * seg(t, t_shunt_on, t_shunt_on + 0.5); fl_ld.keyframe_insert("energy", frame=f)
light("AREA", (XB - 2.4, -2.2, 1.6), 140, (0.55, 0.65, 1.0), 2.5, (D2R(80), 0, D2R(-35)))
light("AREA", (XB + 2.4, -2.0, 1.2), 90, (1.0, 0.85, 0.7), 2.5, (D2R(80), 0, D2R(35)))
light("AREA", (XB, -2.5, 0.2), 60, (0.9, 0.9, 1.0), 2.5, (D2R(85), 0, 0))
light("POINT", (XB - 0.9, 1.7, 1.4), 650, (1.0, 0.75, 0.5))
light("POINT", (XB + 1.0, 1.7, 0.6), 420, (0.6, 0.7, 1.0))
# ------------------------------------------------ texts
AZ = 3.45; ax_ = lambda i: A[i]["base"].x
num("2.5 V", (XB, -0.2, BB_S * 1.55), t_point, 2.0, 0.42, GOLD)
num("SHUNT", (XB, -0.2, BB_S * 1.55), t_wire, 2.2, 0.36, CYAN)
num("120 V", (XB, -0.3, BB_S * 1.62), t_full, 1.9, 0.50, RED)
num("DETOUR", (XB, -0.3, BB_S * 1.55), t_detour, 1.8, 0.34, CYAN)
num("50 BULBS", (0.0, -0.4, AZ + 1.35), t_fifty, 2.0, 0.40, GOLD)
num("120 V", (ax_(6) - 0.15, -0.3, center(A[6]).z + 0.95), t_hundred, 2.0, 0.34, RED)
num("BRIGHTER", (0.0, -0.4, AZ + 1.35), t_more, 1.9, 0.32, WARM)
num("HOTTER", (A[DIE]["base"].x, -0.3, center(A[DIE]).z + 0.85), t_hotter, 1.6, 0.26, RED)
num("ALL OFF", (0.0, -0.4, AZ + 1.35), t_dark, 2.0, 0.40, RED)
# ------------------------------------------------ cameras
def cam_shot(name, posf, aimf, lens=30, fstop=8.0):
    a, b = SHOT[name]; cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.dof.use_dof = True; cd_.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd_); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd_.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
ax = lambda i: A[i]["base"].x; cz = lambda i: center(A[i]).z
cam_shot("S1", mv((0.0, -4.2, 3.35), (0.0, -3.6, 3.35)), mv((0, 0.4, 3.45), (0, 0.4, 3.45)), 30, 8.0)
cam_shot("S1b", mv((0.5, -2.7, cz(DEAD) + 0.05), (0.2, -2.3, cz(DEAD))), mv((ax(DEAD), 0.4, cz(DEAD)), (ax(DEAD), 0.4, cz(DEAD))), 32, 6.0)
cam_shot("S2", mv((XB + 0.9, -3.0, 0.85), (XB + 0.5, -2.5, 0.8)), mv((XB, 0.4, 0.9), (XB, 0.4, 0.8)), 38, 6.0)
cam_shot("S3", mv((XB - 0.8, -3.2, 1.45), (XB - 0.3, -2.8, 1.4)), mv((XB, 0.4, 1.35), (XB, 0.4, 1.3)), 38, 6.0)
cam_shot("S4", mv((-2.4, -3.9, 3.1), (-1.0, -3.6, 3.25)), mv((0.3, 0.4, 3.4), (0.9, 0.4, 3.4)), 30, 8.0)
cam_shot("S4b", mv((ax(6) - 0.3, -3.0, cz(6) + 0.1), (ax(6) - 0.5, -2.6, cz(6) + 0.1)), mv((ax(6), 0.4, cz(6)), (ax(6), 0.4, cz(6))), 32, 7.0)
cam_shot("S5", mv((XB + 0.3, -2.6, 1.45), (XB + 0.1, -2.0, 1.4)), mv((XB, 0.4, 1.35), (XB, 0.4, 1.38)), 42, 5.0)
cam_shot("S5b", mv((XB - 0.2, -1.9, 1.52), (XB, -1.5, 1.5)), mv((XB, 0.4, 1.45), (XB, 0.4, 1.45)), 46, 4.5)
cam_shot("S6", mv((XB - 0.5, -2.1, 0.62), (XB - 0.1, -1.8, 0.66)), mv((XB, 0.4, 0.72), (XB, 0.4, 0.72)), 44, 5.0)
cam_shot("S7", mv((XB + 0.6, -2.4, 0.8), (XB + 0.2, -2.0, 0.75)), mv((XB, 0.4, 0.75), (XB, 0.4, 0.75)), 44, 5.0)
cam_shot("S8", mv((1.2, -3.9, 3.15), (0.4, -3.4, 3.3)), mv((0.2, 0.4, 3.4), (0.1, 0.4, 3.4)), 30, 8.0)
cam_shot("S9", mv((ax(DIE) - 0.4, -2.6, cz(DIE) + 0.05), (ax(DIE) - 0.1, -2.3, cz(DIE))), mv((ax(DIE), 0.4, cz(DIE)), (ax(DIE), 0.4, cz(DIE))), 32, 6.0)
cam_shot("S10", mv((ax(PULL) + 0.3, -2.9, cz(PULL) + 0.1), (ax(PULL), -2.5, cz(PULL) + 0.3)), mv((ax(PULL), 0.4, cz(PULL) + 0.1), (ax(PULL), 0.4, cz(PULL) + 0.3)), 32, 6.0)
cam_shot("S10b", mv((0.0, -4.0, 3.3), (0.0, -4.6, 3.3)), mv((0, 0.4, 3.4), (0, 0.4, 3.4)), 30, 8.0)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
