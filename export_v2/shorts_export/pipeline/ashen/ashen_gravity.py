"""Ashen short 1: 'Too sigma for gravity'. Original characters (Ashen the grey fox, Pip the duck). 10.4 s seamless loop, 312 frames @30.
usage: ashen_gravity.py stills <outdir> <w> <h> <spp> <frame...> | anim <outdir> <w> <h> <spp> [start end]   (run with venv python)"""
import sys, os, math
import bpy
from mathutils import Vector
FPS = 30; N = 312; LOOP = N / FPS
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6])
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SPP
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_input_passes = "RGB"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = FPS; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.use_motion_blur = False
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
# ---- world: soft sky gradient
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB"); bg = nt.nodes.new("ShaderNodeBackground"); o = nt.nodes.new("ShaderNodeOutputWorld")
mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1.0; mp.inputs[2].default_value = 1.0
nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.30, 0.58, 1.0, 1)
ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (0.06, 0.28, 1.0, 1)
e_ = ramp.color_ramp.elements.new(0.5); e_.color = (0.45, 0.72, 1.0, 1); bg.inputs[1].default_value = 1.5
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 2.6; sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))

def mat(col, rough=0.55, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def prim(kind, loc, scale, col, parent=None, rot=(0, 0, 0), rough=0.55, emit=0.0, seg=24):
    if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    elif kind == "cube": bpy.ops.mesh.primitive_cube_add(location=loc)
    elif kind == "cone": bpy.ops.mesh.primitive_cone_add(vertices=seg, location=loc)
    else: bpy.ops.mesh.primitive_cylinder_add(vertices=seg, location=loc)
    ob = bpy.context.object; ob.scale = scale; ob.rotation_euler = rot; ob.data.materials.append(mat(col, rough, emit))
    bpy.ops.object.shade_smooth()
    if parent: ob.parent = parent
    return ob
def empty(loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new("e", None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
# ---- scenery
cliff = empty((0, 0, 0)); prim("cube", (-7, 0, -3.0), (7, 3.5, 3.0), (0.50, 0.40, 0.34), cliff, rough=0.9); prim("cube", (-7, 0, 0.07), (7.05, 3.55, 0.09), (0.34, 0.72, 0.26), cliff, rough=0.9)
prim("cube", (-3.4, -3.6, -2.2), (0.9, 0.4, 0.5), (0.45, 0.36, 0.30), cliff, rough=0.9); prim("sphere", (-9.5, -1.6, 0.5), (0.9, 0.9, 0.7), (0.20, 0.55, 0.22), cliff, rough=0.9)
for i, (x, y, z, s) in enumerate([(-6, 18, 4, 3.0), (7, 24, 9, 4.0), (16, 16, -3, 2.5), (-14, 28, 14, 3.5), (3, 34, -6, 5.0), (20, 30, 12, 3.0)]):
    prim("sphere", (x, y, z), (s * 1.6, s * 0.8, s * 0.7), (1, 1, 1), rough=1.0, emit=0.15)
for (x, y, z, sc_) in [(2, 6, -4.5, 2.0), (-3, 9, -7, 2.6), (6, 12, -9, 3.0), (-8, 8, -3, 1.8), (0, 16, -14, 4.0)]:
    prim("sphere", (x, y, z), (sc_ * 1.7, sc_ * 0.8, sc_ * 0.6), (1, 1, 1), rough=1.0, emit=0.25)
# ---- Ashen the fox (faces +X)
GREY = (0.34, 0.35, 0.40); LIGHT = (0.88, 0.89, 0.92); DARK = (0.04, 0.04, 0.05)
fox = empty((-0.8, 0, 0.15))
prim("sphere", (0, 0, 0.88), (0.78, 0.40, 0.40), GREY, fox); prim("sphere", (0.18, 0, 0.74), (0.55, 0.34, 0.30), LIGHT, fox)
head = empty((0.86, 0, 1.22), fox)
prim("sphere", (0, 0, 0), (0.36, 0.34, 0.32), GREY, head); prim("cone", (0.42, 0, -0.06), (0.15, 0.15, 0.34), LIGHT, head, rot=(0, math.radians(90), 0)); prim("sphere", (0.7, 0, -0.05), (0.07, 0.07, 0.06), DARK, head)
for sy in (-1, 1):
    prim("cone", (-0.03, sy * 0.19, 0.36), (0.12, 0.08, 0.26), GREY, head, rot=(math.radians(-sy * 12), 0, 0)); prim("cone", (-0.02, sy * 0.18, 0.34), (0.06, 0.04, 0.17), (0.9, 0.55, 0.6), head, rot=(math.radians(-sy * 12), 0, 0))
    prim("sphere", (0.27, sy * 0.17, 0.08), (0.12, 0.03, 0.10), DARK, head, rough=0.05); prim("cube", (0.17, sy * 0.30, 0.08), (0.20, 0.012, 0.012), DARK, head); prim("sphere", (0.35, sy * 0.185, 0.14), (0.03, 0.012, 0.03), (1, 1, 1), head, emit=3.0)           # sunglasses lenses
prim("cube", (0.28, 0, 0.12), (0.012, 0.19, 0.012), DARK, head)                                       # bridge
tail = empty((-0.95, 0, 0.98), fox); tail.rotation_euler = (0, math.radians(-25), 0)
prim("sphere", (-0.38, 0, 0), (0.55, 0.20, 0.2), GREY, tail); prim("sphere", (-0.88, 0, 0), (0.22, 0.17, 0.17), LIGHT, tail)
legs = []
for lx, ph in ((0.52, 0.0), (0.52, 0.5), (-0.50, 0.5), (-0.50, 0.0)):
    for_y = 0.2 if len(legs) % 2 == 0 else -0.2
    piv = empty((lx, for_y, 0.62), fox); prim("cylinder", (0, 0, -0.30), (0.075, 0.075, 0.31), GREY, piv); prim("sphere", (0.04, 0, -0.62), (0.12, 0.09, 0.07), DARK, piv); legs.append((piv, ph))
juice = empty((0.62, -0.30, 0.72), fox); prim("cube", (0, 0, 0), (0.09, 0.06, 0.13), (0.95, 0.35, 0.55), juice); prim("cylinder", (0.02, 0, 0.24), (0.012, 0.012, 0.15), (1, 1, 1), juice, rot=(0, math.radians(15), 0))
# ---- Pip the duck (faces +X)
pip = empty((-5.5, 0, 0.45)); pip.scale = (1.4, 1.4, 1.4); YEL = (1.0, 0.82, 0.12); ORA = (1.0, 0.45, 0.08)
prim("sphere", (0, 0, 0), (0.32, 0.27, 0.30), YEL, pip); ph_ = empty((0.22, 0, 0.30), pip); prim("sphere", (0, 0, 0), (0.20, 0.19, 0.19), YEL, ph_); prim("cone", (0.20, 0, -0.02), (0.07, 0.11, 0.12), ORA, ph_, rot=(0, math.radians(90), 0))
for sy in (-1, 1): prim("sphere", (0.12, sy * 0.10, 0.06), (0.035, 0.03, 0.04), DARK, ph_); prim("cube", (0.05, sy * 0.18, -0.30), (0.16, 0.06, 0.02), ORA, pip)
# ---- cameras
def cam(name, loc, target, lens):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(c); c.location = loc; c.data.lens = lens; c.data.sensor_width = 36
    t = empty(target); k = c.constraints.new("TRACK_TO"); k.target = t; k.track_axis = "TRACK_NEGATIVE_Z"; k.up_axis = "UP_Y"; return c, t
camA, _ = cam("A", (0.3, -8.6, 1.7), (0.3, 0, 1.25), 40)
camC, _ = cam("C", (0.9, -3.0, 0.5), (0.9, 0, 0.15), 36)
camD, _ = cam("D", (3.9, -2.4, 1.5), (2.2, 0, 1.38), 50)
camU, _ = cam("U", (1.2, -6.5, -3), (1.2, 0, 5), 32)
camE, _ = cam("E", (2.0, -3.0, 1.45), (1.9, 0, 1.40), 55)
CUTS = [(0.0, camA), (1.2, camC), (2.4, camA), (3.6, camD), (4.8, camA), (6.2, camU), (7.4, camE), (9.3, camA)]
def cam_at(t):
    c = CUTS[0][1]
    for s, cc in CUTS:
        if t >= s - 1e-6: c = cc
    return c
sc.camera = camA
# ---- animation
ease = lambda x: x * x * (3 - 2 * x)
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
def pose(t):
    FX0, FXH = -0.8, 0.95
    # fox x: walks to the edge, then hovers/walks in place; reset (hidden in close-up) before the loop landing
    if t < 1.5: fx = FX0 + (FXH - FX0) * ease(clamp(t / 1.5)) if t > 0.3 else FX0 + 1.8 * t
    elif t < 9.3: fx = FXH
    else: fx = FX0
    if t < 0.3: fx = FX0 + 1.8 * t
    elif t < 1.5: fx = (FX0 + 0.54) + (FXH - (FX0 + 0.54)) * ease((t - 0.3) / 1.2)
    # cliff
    cz = 0.0; cx = 0.0
    if 4.8 <= t < 5.3: cx = 0.05 * math.sin((t - 4.8) * 90)
    if 5.3 <= t < 8.6: cz = 0.5 * 11.0 * (t - 5.3) ** 2
    if t >= 8.6:
        u = clamp((t - 9.3) / 0.6); cz = 7.0 * (1 - u * u)
        if t > 9.9: cz = -0.10 * math.exp(-(t - 9.9) * 14) * math.sin((t - 9.9) * 40)
    fz = 0.15
    if t >= 9.3: fz = 0.15 + cz
    cliff_z = cz
    # duck: runs, falls, comes back up screaming
    if t < 2.4: px, pz, pr = -5.5, 0.45 + 0.15, 0
    elif t < 2.9: px, pz, pr = -5.5 + (t - 2.4) * 10.0, 0.60 + 0.12 * abs(math.sin((t - 2.4) * 30)), 0
    elif t < 3.7: dt = t - 2.9; px, pz, pr = -0.5 + dt * 1.2, 0.60 - 0.5 * 26.0 * dt * dt, 1
    elif t < 5.3: px, pz, pr = 40, -300, 0
    elif t < 7.4: dt = t - 5.3; px, pz, pr = 1.0 + 0.2 * math.sin(dt * 5), -14 + 13.0 * dt ** 1.7 * 1.5, 1
    else: px, pz, pr = 40, -300, 0
    return fx, fz, cx, cliff_z, px, pz, pr
def apply(f):
    t = (f - 1) / FPS; sc.frame_set(f); fx, fz, cx, cz, px, pz, pr = pose(t)
    fox.location = (fx, 0, fz); cliff.location = (cx, 0, cz); pip.location = (px, 0, pz)
    walking = True
    spd = 2.5 * 2 * math.pi
    for piv, ph in legs: piv.rotation_euler = (0, math.sin(spd * t + ph * 2 * math.pi) * 0.7 if walking else 0, 0)
    fox.rotation_euler = (0, 0, 0)
    fox.location.z = fz + 0.04 * abs(math.sin(spd * t))
    # face turn to camera 7.4-8.0 and back by 8.6 (hidden by the cut)
    yaw = 0.0
    if 7.4 <= t < 8.0: yaw = -math.radians(70) * ease((t - 7.4) / 0.6)
    elif 8.0 <= t < 9.3: yaw = -math.radians(70)
    head.rotation_euler = (0, 0, yaw) if t < 9.3 else (0, 0, 0)
    tail.rotation_euler = (0, math.radians(-25) + 0.15 * math.sin(spd * t * 0.5), 0)
    # juice box to mouth 3.6-4.8
    jt = ease(clamp((t - 3.6) / 0.5)) * (1 - ease(clamp((t - 4.5) / 0.3)))
    juice.location = (0.62 + 0.34 * jt, -0.30 + 0.0 * jt, 0.72 + 0.50 * jt); juice.rotation_euler = (0, math.radians(-20) * jt, 0)
    pip.rotation_euler = (0, 0, 0)
    if pr: pip.rotation_euler = (math.radians(15 * math.sin(t * 40)), 0, 0)
    # camera nudges: tiny handheld on D, push-in on E, drift on U
    camD.location = (3.9 - 0.25 * clamp((t - 3.6) / 1.2), -2.4, 1.5)
    camE.location = (2.0, -3.0 + 1.0 * ease(clamp((t - 7.4) / 1.9)), 1.45)
    camU.location = (1.2, -6.5, -3 + 0.8 * clamp((t - 6.2) / 1.2))
    camA.location = (0.3, -10.0 + 0.3 * math.sin(t * 0.5), 1.7)
    sc.camera = cam_at(t)
if mode == "stills":
    for f in (int(x) for x in sys.argv[6:]):
        apply(f); sc.render.filepath = os.path.join(out, f"s_{f:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    a, b = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (1, N)
    for f in range(a, b + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p): continue
        apply(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print("DONE", a, b, flush=True)
