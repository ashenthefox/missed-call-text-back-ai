"""Ashen 'In this town' short: sorry = shrink one inch. Characters = CC0 low-poly Fox (PixelMannen; rig/animation CC-BY 4.0 tomkranis) imported from assets/fox/Fox.glb.
usage: ashen_town.py stills <voDir> <outdir> <w> <h> <spp> <frame...> | anim <voDir> <outdir> <w> <h> <spp> [a b]   (venv python)"""
import sys, os, json, math
import bpy
mode, VO, out = sys.argv[1], sys.argv[2], sys.argv[3]; W, H, SPP = (int(x) for x in sys.argv[4:7])
os.makedirs(out, exist_ok=True)
FPS = 30
TM = {t["id"]: t for t in json.load(open(os.path.join(VO, "timings.json")))}
TOTAL = max(t["end"] for t in TM.values()) + 0.5; N = int(math.ceil(TOTAL * FPS))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SPP
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_input_passes = "RGB"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = FPS; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.use_motion_blur = False
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.frame_start, sc.frame_end = 1, N
# ---- world gradient + sun
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mp = nt.nodes.new("ShaderNodeMapRange"); ramp = nt.nodes.new("ShaderNodeValToRGB"); bg = nt.nodes.new("ShaderNodeBackground"); o = nt.nodes.new("ShaderNodeOutputWorld")
mp.inputs[1].default_value = -1.0; mp.inputs[2].default_value = 1.0
nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.55, 0.78, 1.0, 1)
ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (0.10, 0.36, 1.0, 1)
e_ = ramp.color_ramp.elements.new(0.5); e_.color = (0.80, 0.90, 1.0, 1); bg.inputs[1].default_value = 1.4
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.data.color = (1.0, 0.94, 0.85); sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(48), math.radians(8), math.radians(-35))
def mat(col, rough=0.6, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def prim(kind, loc, scale, col, parent=None, rot=(0, 0, 0), rough=0.6, emit=0.0, seg=24):
    if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    elif kind == "cube": bpy.ops.mesh.primitive_cube_add(location=loc)
    elif kind == "cone": bpy.ops.mesh.primitive_cone_add(vertices=seg, location=loc)
    elif kind == "torus": bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=1, minor_radius=0.08)
    else: bpy.ops.mesh.primitive_cylinder_add(vertices=seg, location=loc)
    ob = bpy.context.object; ob.scale = scale; ob.rotation_euler = rot; ob.data.materials.append(mat(col, rough, emit)); bpy.ops.object.shade_smooth()
    if parent: ob.parent = parent
    return ob
def empty(loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new("e", None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
# ---- scenery: grass, road, pastel houses, sign, juice box, hall podium, peanut mayor
prim("cube", (0, 6, -0.05), (40, 30, 0.05), (0.35, 0.72, 0.28), rough=0.95); prim("cube", (0, 0.2, 0.002), (40, 2.6, 0.02), (0.36, 0.37, 0.42), rough=0.9)
for i, (x, y, s, col) in enumerate([(-6, 5, 1.6, (1.0, 0.72, 0.72)), (-2.2, 6, 1.9, (0.72, 0.9, 1.0)), (2.0, 5.5, 1.5, (1.0, 0.95, 0.6)), (6, 6.5, 2.0, (0.8, 0.75, 1.0)), (10, 5, 1.7, (0.75, 1.0, 0.8)), (-10, 6, 1.8, (1.0, 0.85, 0.6))]):
    prim("cube", (x, y, s), (1.5 * s / 1.6, 1.4 * s / 1.6, s), col, rough=0.8); prim("cone", (x, y, 2 * s + 0.5 * s), (1.2 * s, 1.2 * s, 0.6 * s), (0.78, 0.30, 0.28), rough=0.8, seg=4, rot=(0, 0, math.radians(45)))
    prim("cube", (x, y - 1.4 * s / 1.6 - 0.01, 0.55 * s), (0.28 * s, 0.02, 0.5 * s), (0.45, 0.28, 0.2), rough=0.7)
sign = empty((-3.2, -2.6, 0)); prim("cylinder", (0, 0, 0.9), (0.06, 0.06, 0.9), (0.4, 0.28, 0.18), sign); prim("cube", (0, 0, 1.95), (1.25, 0.05, 0.62), (0.96, 0.93, 0.82), sign, rough=0.7)
bpy.ops.object.text_add(location=(0, -0.07, 1.95), rotation=(math.radians(90), 0, 0)); tx = bpy.context.object; tx.parent = sign; tx.data.body = "SAY SORRY\n= -1 INCH"; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = 0.36; tx.data.space_line = 0.9; tx.data.materials.append(mat((0.75, 0.08, 0.1), 0.5))
juice = empty((0.0, -1.0, 0.0)); prim("cube", (0, 0, 0.9), (0.55, 0.38, 0.9), (0.95, 0.35, 0.55), juice); prim("cylinder", (0.1, 0, 2.15), (0.04, 0.04, 0.6), (1, 1, 1), juice, rot=(0, math.radians(12), 0)); prim("cube", (0, -0.39, 0.9), (0.4, 0.01, 0.4), (1, 0.9, 0.2), juice)
pod = empty((4.5, -1.0, 0)); prim("cube", (0, 0, 0.55), (1.1, 0.7, 0.55), (0.62, 0.45, 0.30), pod); prim("cube", (0, 0, 1.15), (1.25, 0.8, 0.06), (0.8, 0.6, 0.4), pod)
shell = empty((4.5, -1.0, 0)); prim("sphere", (-0.38, 0, 0.5), (0.75, 0.55, 0.5), (0.86, 0.72, 0.5), shell, rough=0.9); prim("sphere", (0.38, 0, 0.5), (0.75, 0.55, 0.5), (0.86, 0.72, 0.5), shell, rough=0.9)
pea = empty((0, 0, 0.3), shell)
prim("sphere", (0, 0, 0.55), (0.3, 0.3, 0.3), (0.3, 0.75, 0.2), pea, rough=0.5); prim("cylinder", (0, 0, 0.92), (0.2, 0.2, 0.18), (0.08, 0.08, 0.1), pea); prim("cylinder", (0, 0, 0.78), (0.32, 0.32, 0.02), (0.08, 0.08, 0.1), pea)
for sy in (-1, 1): prim("sphere", (0.27, sy * 0.1, 0.6), (0.05, 0.04, 0.05), (1, 1, 1), pea); prim("sphere", (0.31, sy * 0.1, 0.6), (0.025, 0.025, 0.03), (0.05, 0.05, 0.05), pea)
prim("cube", (0.3, 0, 0.5), (0.03, 0.12, 0.03), (0.2, 0.12, 0.06), pea)    # mustache
pea.hide_render = True; shell.hide_render = True; pod.hide_render = True
for c in list(pea.children_recursive): c.hide_render = True
for c in list(shell.children_recursive) + list(pod.children_recursive): c.hide_render = True
# ---- foxes (CC0 Fox.glb). Import twice: Ashen (grey + sunglasses) and Biscuit (orange).
FOXP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fox", "Fox.glb")
def import_fox(tag, grey):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=FOXP); new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]; arm.name = "arm_" + tag
    for m in [o for o in new if o.type == "MESH" and o.parent == arm]:
        mm = m.data.materials[0].copy(); m.data.materials[0] = mm; mm.name = "fm_" + tag
        if grey:
            nt = mm.node_tree; bs = nt.nodes.get("Principled BSDF")
            tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
            if tex and bs:
                hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.08; hs.inputs["Value"].default_value = 0.95
                nt.links.new(tex[0].outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bs.inputs["Base Color"])
    for o in new:
        if o.type == "EMPTY" and o.parent is None and o is not arm: pass
    acts = {k: bpy.data.actions[k] for k in ("Walk", "Survey")} if tag == "a" else {k: bpy.data.actions[k + ".001"] for k in ("Walk", "Survey")}
    return arm, acts
armA, actsA = import_fox("a", True); armB, actsB = import_fox("b", False)
S0 = 0.014
for arm in (armA, armB): arm.scale = (S0, S0, S0); arm.rotation_mode = "XYZ"
# sunglasses on Ashen's head bone (bone-parented, local space)
bpy.context.view_layer.update()
def shades(arm):
    bone = arm.pose.bones["b_Head_05"]
    for sx in (-1, 1):
        ob = prim("sphere", (0, 0, 0), (1, 1, 1), (0.02, 0.02, 0.03), rough=0.08)
        ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = "b_Head_05"
        ob.name = f"lens{sx}"; ob.location = (sx * 6.0, 6.0, 7.0); ob.scale = (4.6 / S0 * S0 * 1.0, 1.6, 4.2); ob.rotation_euler = (0, 0, 0)
    return
# ---- NLA actions: Walk/Survey strips so two foxes can differ in time
def nla(arm, acts, segs):
    ad = arm.animation_data_create(); ad.action = None
    for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
    tk = ad.nla_tracks.new()
    for (t0, t1, kind) in segs:
        act = acts[kind]; L = act.frame_range[1] - act.frame_range[0] + 0.0
        f0 = 1 + int(round(t0 * FPS)); f1 = 1 + int(round(t1 * FPS))
        s = tk.strips.new(kind + str(f0), f0, act); s.frame_end = f1; s.repeat = max(1.0, (f1 - f0) / L); s.extrapolation = "NOTHING"; s.blend_type = "REPLACE"
        s.frame_end = f1
        tk = ad.nla_tracks.new() if False else tk
# ---- timeline
def T(i, k=0): return TM[i]["start"] if k == 0 else TM[i]["end"]
ids = [t for t in TM]
hook, rule, tail, silent, juice_l, panic, pop1, his, spiral, tiny, mayor, peal = [TM[x] for x in ("hook", "rule", "tail", "silent", "juice", "panic", "pop1", "his", "spiral", "tiny", "mayor", "pea")]
t_end = TOTAL
# shot table: (name, t0, t1, cam)
SHOTS = [
    ("s1", 0.0, hook["start"] + 2.2, "wide_sign"), ("s2", hook["start"] + 2.2, hook["end"] + 0.35, "ash_close"),
    ("s3", rule["start"] - 0.05, rule["end"] + 0.3, "wide_pass"),
    ("s4", tail["start"] - 0.05, tail["end"] + 0.15, "tail_low"),
    ("s5", silent["start"] - 0.05, silent["end"] + 0.15, "two_push"),
    ("s6", juice_l["start"] - 0.05, juice_l["end"] + 0.15, "juice_side"),
    ("s7", panic["start"] - 0.05, panic["end"] + 0.1, "ash_close2"),
    ("s8", pop1["start"] - 0.05, pop1["end"] + 0.25, "wide_two"),
    ("s9", his["start"] - 0.05, his["end"] + 0.15, "bis_close"),
    ("s10", spiral["start"] - 0.05, spiral["end"] + 0.2, "wide_two"),
    ("s11", tiny["start"] - 0.05, tiny["end"] + 0.15, "tiny_low"),
    ("s12", mayor["start"] - 0.05, mayor["end"] + 0.15, "hall"),
    ("s13", peal["start"] - 0.05, t_end, "peanut"),
]
WORDS = json.load(open(os.path.join(VO, "words.json")))
def wtime(word, nth=0, after=0.0):
    c = [x for x in WORDS if x["w"].lower().strip(".,!?\"'") == word and x["s"] >= after - 1e-6]
    return c[nth]["s"]
pop_times = [wtime("pop", 0), ]      # pop1 line
his_sorry = wtime("sorry", 0, his["start"])
sp = [x["s"] for x in WORDS if x["s"] >= spiral["start"] - 1e-6 and x["s"] <= spiral["end"] and x["w"].lower().strip(".,") in ("pop", "sorry")]
ease = lambda x: x * x * (3 - 2 * x)
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
def spring(t, t0, a=1.0, b=0.8):
    """scale factor after a 'pop' at t0: overshoots big then settles to b (a=prev)."""
    if t < t0: return a
    u = t - t0
    if u > 0.45: return b
    return b + (a - b) * 0.0 + 0.18 * (1 - u / 0.45) * math.sin(u * 28)
# shrink schedule (events: (time, fox 'a'/'b'))
EV = [(pop_times[0], "a"), (his_sorry, "b")]
ordr = ["a", "b", "a", "b"]
for k, t0 in enumerate(sp): EV.append((t0, ordr[k % 4]))
EV.sort()
def scale_of(who, t):
    s = 1.0
    for (te, w_) in EV:
        if w_ == who and t >= te:
            f = 0.80 if te < spiral["start"] else 0.88
            tgt = s * f
            u = t - te
            if u < 0.45: return s * f + (s * f) * 0.16 * (1 - u / 0.45) * math.sin(u * 26) + 0.0
            s = tgt
    return s
# --- stage: positions and facing (fox model forward = +Y in model space? set per test)
FACE = {"a": math.radians(-90), "b": math.radians(90)}            # a faces +X, b faces -X (adjust if model forward differs)
AX = -1.6; BX = 1.6
def pos_of(who, t):
    x, y = (AX, -0.2) if who == "a" else (BX, -0.2); z = 0.0
    if rule["start"] - 0.1 <= t < tail["start"]:                  # pass each other silently: both walk toward the middle
        u = clamp((t - (rule["start"] - 0.1)) / max(0.1, tail["start"] - rule["start"] + 0.1))
        x = (AX + 2.2 * ease(u)) if who == "a" else (BX - 2.2 * ease(u))
    elif t >= tail["start"]:
        x = (AX + 2.2) if who == "a" else (BX - 2.2)
        if who == "b" and tail["start"] + 0.55 < t < tail["start"] + 1.1:
            u = (t - tail["start"] - 0.55) / 0.55; z = 0.7 * 4 * u * (1 - u)
    return x, y, z
def walking(who, t):
    return (rule["start"] - 0.1 <= t < tail["start"] + 0.5)
def apply(f):
    t = (f - 1) / FPS; sc.frame_set(f)
    for who, arm in (("a", armA), ("b", armB)):
        x, y, z = pos_of(who, t); s = S0 * scale_of(who, t)
        arm.location = (x, y, z); arm.scale = (s, s, s); arm.rotation_euler = (0, 0, FACE[who])
    # juice splat: pink blob on Biscuit at the "all over him" word
    cam_name = [c for (n, a, b_, c) in SHOTS if a <= t < b_]
    cam_name = cam_name[0] if cam_name else SHOTS[-1][3]
    # visibility toggles
    wide_town = cam_name != "peanut" and cam_name != "hall"
    for o in (armA, armB): o.hide_render = cam_name in ("peanut", "hall")
    for c in list(armA.children_recursive) + list(armB.children_recursive): c.hide_render = cam_name in ("peanut", "hall")
    showpea = cam_name in ("peanut", "hall")
    for o in [shell, pea, pod] + list(shell.children_recursive) + list(pod.children_recursive): o.hide_render = not (showpea if o not in list(pod.children_recursive) + [pod] else cam_name == "hall") if o not in list(pea.children_recursive) + [pea] else not (cam_name == "peanut")
    juice.hide_render = cam_name not in ("tiny_low", "juice_side"); [setattr(c, "hide_render", cam_name not in ("tiny_low", "juice_side")) for c in juice.children_recursive]
    # camera
    cams = {"wide_sign": ((0.2, -9.5, 2.0), (-0.5, 0, 1.0), 38), "ash_close": ((-0.4, -3.8, 1.25), (-1.6, 0, 0.9), 50), "wide_pass": ((0.0, -8.5, 1.6), (0, 0, 0.9), 40),
            "tail_low": ((0.3, -3.6, 0.35), (0.6, 0, 0.35), 40), "two_push": ((0.0, -7.0 + 1.5 * clamp((t - silent["start"]) / 2.0), 1.1), (0, 0, 0.8), 42),
            "juice_side": ((0.6, -4.8, 1.2), (0.6, 0, 0.9), 40), "ash_close2": ((0.2, -3.4, 1.2), (0.6, 0, 0.9), 55), "wide_two": ((0.0, -8.0, 1.5), (0, 0, 0.7), 40),
            "bis_close": ((1.0, -3.8, 1.1), (1.6, 0, 0.8), 52), "tiny_low": ((0.8, -5.2, 0.6), (0.8, 0, 1.0), 36), "hall": ((4.5, -4.2, 1.2), (4.5, 0, 1.0), 40), "peanut": ((4.5, -3.2 + 0.6 * clamp((t - peal["start"]) / 2.0), 0.8), (4.5, 0, 0.9), 45)}
    loc, tg, lens = cams[cam_name]
    camob.location = loc; camt.location = tg; camob.data.lens = lens; sc.camera = camob
camob = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(camob); camob.data.sensor_width = 36
camt = empty((0, 0, 1)); trk = camob.constraints.new("TRACK_TO"); trk.target = camt; trk.track_axis = "TRACK_NEGATIVE_Z"; trk.up_axis = "UP_Y"
# strips: walking in the pass segment, survey otherwise
segsA = [(0.0, rule["start"] - 0.1, "Survey"), (rule["start"] - 0.1, tail["start"] + 0.5, "Walk"), (tail["start"] + 0.5, TOTAL, "Survey")]
nla(armA, actsA, segsA); nla(armB, actsB, segsA)
shades(armA)
if mode == "stills":
    for f in (int(x) for x in sys.argv[7:]):
        apply(f); sc.render.filepath = os.path.join(out, f"s_{f:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    a, b = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (1, N)
    for f in range(a, b + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p): continue
        apply(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print("DONE", a, b, N, flush=True)
