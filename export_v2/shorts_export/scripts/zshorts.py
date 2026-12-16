"""zshorts.py - headless-Blender (bpy) helpers for Zach-D-style 3D shorts.
Import from a script run with:  venv/bin/python -I your_scene.py   (bpy is a pip wheel)
"""
import os, json, math, random, urllib.request, hashlib
import bpy
from mathutils import Vector, Matrix

UA = {"User-Agent": "zach-shorts-creator/1.0"}          # Poly Haven 403s the default python UA
CACHE = os.environ.get("ZS_CACHE", "/home/claude/work/assets")


# ---------- downloads (Poly Haven, CC0) ----------
def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()

def _json(url):
    return json.loads(_get(url))

def _dl(url, dest):
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(_get(url))
    return dest

def ph_list(kind, category=None):
    """kind: models|textures|hdris. Returns {asset_id: info}."""
    q = f"https://api.polyhaven.com/assets?t={kind}" + (f"&c={category}" if category else "")
    return _json(q)

def ph_hdri(aid, res="1k"):
    u = _json(f"https://api.polyhaven.com/files/{aid}")["hdri"][res]["hdr"]["url"]
    return _dl(u, f"{CACHE}/ph/{aid}_{res}.hdr")

def ph_tex(aid, res="1k"):
    f = _json(f"https://api.polyhaven.com/files/{aid}")
    out = {}
    for key, name in (("Diffuse", "diff"), ("Rough", "rough")):
        if key in f and res in f[key]:
            fmt = "jpg" if "jpg" in f[key][res] else "png"
            out[name] = _dl(f[key][res][fmt]["url"], f"{CACHE}/ph/{aid}/{name}_{res}.{fmt}")
    return out

def ph_model(aid, res="1k"):
    g = _json(f"https://api.polyhaven.com/files/{aid}")["gltf"][res]["gltf"]
    d = f"{CACHE}/ph/{aid}_{res}"
    main = _dl(g["url"], f"{d}/{os.path.basename(g['url'])}")
    for rel, v in g.get("include", {}).items():
        _dl(v["url"], f"{d}/{rel}")
    return main


# ---------- scene ----------
def reset(w=540, h=960, fps=24, samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.fps = fps
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    _dev = os.environ.get("ZS_DEVICE", "CPU").upper()   # CPU | OPTIX | CUDA | HIP | METAL | ONEAPI  (set by tools/doctor.py suggestion)
    if _dev != "CPU":
        try:
            _cp = bpy.context.preferences.addons["cycles"].preferences
            _cp.compute_device_type = _dev; _cp.get_devices()
            if not any(_d.type != "CPU" for _d in _cp.devices): raise RuntimeError("no %s GPU device found" % _dev)
            for _d in _cp.devices: _d.use = (_d.type != "CPU")
            s.cycles.device = "GPU"
        except Exception as _e:
            print("ZS_DEVICE", _dev, "failed, using CPU:", _e)
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.threads_mode = "FIXED"
    s.render.threads = os.cpu_count() or 2
    s.render.image_settings.file_format = "PNG"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    return s

def sky(hdr, strength=1.0, rot_deg=0):
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    env = n.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdr)
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    tc = n.new("ShaderNodeTexCoord")
    l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg = n["Background"]
    bg.inputs["Strength"].default_value = strength
    l.new(env.outputs["Color"], bg.inputs["Color"])

def ground(tex, size=80, tile=24):
    bpy.ops.mesh.primitive_plane_add(size=size)
    o = bpy.context.object
    m = bpy.data.materials.new("ground")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tile, tile, tile)
    l.new(tc.outputs["UV"], mp.inputs["Vector"])
    def img(path, cs):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path)
        t.image.colorspace_settings.name = cs
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    if "diff" in tex:
        l.new(img(tex["diff"], "sRGB").outputs["Color"], bsdf.inputs["Base Color"])
    if "rough" in tex:
        l.new(img(tex["rough"], "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    o.data.materials.append(m)
    return o

def prop(path, loc=(0, 0, 0), rot_z=0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("prop_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location, root.rotation_euler.z, root.scale = loc, math.radians(rot_z), (scale,) * 3
    return root

def _world_bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return (Vector((min(p[i] for p in pts) for i in range(3))),
            Vector((max(p[i] for p in pts) for i in range(3))))

def rig_facing(arm):
    """Angle (radians, world XY) a rig faces at yaw 0, from heel->toe of 'foot' bones.
    Quaternius FBX faces -Y (-pi/2). Returns pi/2 (Blender +Y) only if no foot bones found - then verify visually."""
    vs = []
    for b in arm.data.bones:
        n = b.name.lower()
        if "foot" in n and not n.endswith("_end") and "pole" not in n:
            v = arm.matrix_world.to_3x3() @ (b.tail_local - b.head_local)
            vs.append(Vector((v.x, v.y, 0.0)))
    if not vs:
        return math.pi / 2
    f = sum(vs, Vector((0, 0, 0)))
    return math.atan2(f.y, f.x)

def character(path, action="Run", height=1.8, total_frames=96):
    """Import rigged char (.fbx/.glb), normalise to `height` m, feet on z=0,
    loop the named action (substring match) over total_frames via an NLA strip.
    Returns a root empty you can keyframe (location / rotation_euler.z)."""
    before = set(bpy.data.objects)
    (bpy.ops.import_scene.fbx if path.lower().endswith(".fbx") else bpy.ops.import_scene.gltf)(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    # FBX importer quirk: materials arrive with Alpha=0 (character renders invisible). Force opaque.
    for o in new:
        if o.type == "MESH":
            for slot in o.material_slots:
                b = slot.material.node_tree.nodes.get("Principled BSDF") if slot.material and slot.material.use_nodes else None
                if b is not None and not b.inputs["Alpha"].is_linked:
                    b.inputs["Alpha"].default_value = 1.0
    root = bpy.data.objects.new("char_root", None)
    bpy.context.scene.collection.objects.link(root)
    root["facing"] = rig_facing(arm)          # angle (rad) the rig faces at yaw 0, from heel->toe foot bones
    root["arm"] = arm.name
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    lo, hi = _world_bounds(new)
    k = height / max(hi.z - lo.z, 1e-6)
    root.scale = (k, k, k)
    bpy.context.view_layer.update()
    lo, _ = _world_bounds(new)
    root.location.z -= lo.z
    act = next(a for a in bpy.data.actions if action.lower() in a.name.lower())
    arm.animation_data_create()
    arm.animation_data.action = act
    tr = arm.animation_data.nla_tracks.new()
    a0, a1 = act.frame_range
    st = tr.strips.new(act.name, int(a0), act)
    st.repeat = max(1.0, math.ceil(total_frames / max(a1 - a0, 1)))
    arm.animation_data.action = None
    return root

def key_path(obj, pts, face=True, yaw_offset=0.0):
    """pts: [(frame,(x,y,z)),...]. Linear move; optionally yaw to face travel direction."""
    facing = obj.get("facing", math.pi / 2)
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if face:
            obj.rotation_euler.z = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) - facing + math.radians(yaw_offset)
            obj.keyframe_insert("rotation_euler", frame=f0)
    for f, p in pts:
        obj.location = (p[0], p[1], obj.location.z if len(p) < 3 else p[2])
        obj.keyframe_insert("location", frame=f)

def camera(follow, keys, lens=24, shake=0.05, aim_height=1.0, f_end=96):
    """keys: [(frame,(x,y,z)),...] camera positions; Track-To follows `follow`.
    Smoothstep between keys + sin-noise handheld shake, keyed every frame."""
    cd = bpy.data.cameras.new("cam"); cd.lens = lens
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    aim = bpy.data.objects.new("aim", None)
    bpy.context.scene.collection.objects.link(aim)
    c = cam.constraints.new("TRACK_TO"); c.target = aim
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(1, f_end + 1):
        bpy.context.scene.frame_set(f)
        for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / max(f1 - f0, 1); t = t * t * (3 - 2 * t)
                p = [p0[i] + (p1[i] - p0[i]) * t for i in range(3)]
                break
        else:
            p = list(keys[-1][1])
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j)
        cam.keyframe_insert("location", frame=f)
        aim.location = follow.location + Vector((0, 0, aim_height))
        aim.keyframe_insert("location", frame=f)
    bpy.context.scene.camera = cam
    return cam

def _scene_fingerprint():
    """sha256 over the running scene script + every file named in PROVENANCE_FILES (colon separated, e.g. timings.json:words.json) + resolution/fps/samples."""
    import hashlib, sys
    h = hashlib.sha256(); s = bpy.context.scene
    files = [os.path.abspath(sys.argv[0])] + [f for f in os.environ.get("PROVENANCE_FILES", "").split(":") if f]
    for f in files:
        if os.path.isfile(f): h.update(open(f, "rb").read())
    h.update(f"{s.render.resolution_x}x{s.render.resolution_y}@{s.render.fps}:{getattr(s.cycles, 'samples', 0)}".encode())
    return h.hexdigest()

def render(out_dir, start=1, end=96, step=2, prefix="f_"):
    """step=2 renders every 2nd frame (draft/cloud budget); rebuild fps with ffmpeg.
    Resumable renders (use_overwrite False) keep old frames, so the output dir carries a .provenance.json: if the scene script / inputs changed since the
    frames were written, the render stops instead of mixing old and new pictures. Set FRESH_FRAMES=1 to wipe the stale frames and start over."""
    import json, glob
    os.makedirs(out_dir, exist_ok=True)
    s = bpy.context.scene
    fp = _scene_fingerprint(); pp = os.path.join(out_dir, ".provenance.json")
    if os.path.isfile(pp):
        old = json.load(open(pp)).get("fingerprint")
        if old != fp:
            if os.environ.get("FRESH_FRAMES") == "1":
                for f in glob.glob(os.path.join(out_dir, prefix + "*.png")): os.remove(f)
            else:
                raise SystemExit(f"STALE FRAMES in {out_dir}: the scene script or its inputs changed since these frames were rendered. "
                                 f"Delete the folder or re-run with FRESH_FRAMES=1. (Mixing old and new frames makes visible jumps.)")
    json.dump({"fingerprint": fp, "script": os.path.basename(__import__("sys").argv[0])}, open(pp, "w"))
    s.frame_start, s.frame_end, s.frame_step = start, end, step
    s.render.filepath = os.path.join(out_dir, prefix)
    bpy.ops.render.render(animation=True)

def render_stills(out_dir, frames, prefix="s_"):
    """Cheap look-before-you-render: a few single frames to inspect."""
    os.makedirs(out_dir, exist_ok=True)
    s = bpy.context.scene
    for f in frames:
        s.frame_set(f)
        s.render.filepath = os.path.join(out_dir, f"{prefix}{f:04d}.png")
        bpy.ops.render.render(write_still=True)


# ---------- v2: look, fog, multi-camera shots, rolling prop, QA ----------
def look(s, mblur=True):
    vs = s.view_settings
    vs.view_transform = "AgX"
    for cand in ("AgX - Punchy", "Punchy"):      # enum list is dynamic: just try assigning
        try:
            vs.look = cand
            break
        except Exception:
            pass
    c = s.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 4, 2, 2, 2, 1
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 8.0
    if mblur:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.3

def fog(density=0.007, size=(120, 40, 14), center=(0, 4, 6.9), color=(0.85, 0.9, 1.0)):
    """Finite fog box (a WORLD volume extends to infinity and turns the whole sky black - verified)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.scale = size; o.name = "fog_box"
    o.visible_shadow = False
    m = bpy.data.materials.new("fog"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1.0)
    v.inputs["Anisotropy"].default_value = 0.3
    l.new(v.outputs["Volume"], n["Material Output"].inputs["Volume"])
    o.data.materials.append(m)
    return o

def camera_shot(follow, keys, f_start, f_end, name, lens=24, shake=0.04, aim_height=1.0, rel=True, fstop=2.8):
    """One camera per shot, bound to the timeline by a marker (so renders cut between shots).
    keys [(frame,(x,y,z))]: offsets from `follow` if rel else world positions."""
    s = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam)
    aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim)
    cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(f_start, f_end + 1):
        s.frame_set(f)
        p = list(keys[-1][1])
        for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / max(f1 - f0, 1); t = t * t * (3 - 2 * t)
                p = [p0[i] + (p1[i] - p0[i]) * t for i in range(3)]
                break
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        base = follow.location.copy() if rel else Vector((0, 0, 0))
        cam.location = base + Vector(p) + Vector(j)
        cam.keyframe_insert("location", frame=f)
        aim.location = follow.location + Vector((0, 0, aim_height))
        aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=f_start); m.camera = cam
    if s.camera is None:
        s.camera = cam
    return cam

def _descendants(root):
    out, stack = [], [root]
    while stack:
        o = stack.pop(); out.append(o); stack.extend(o.children)
    return out

def rolling_barrel(path, scale, pts):
    """Giant barrel on its side rolling along +X (axis along Y). pts [(frame, x)]. Returns (pivot, radius)."""
    s = bpy.context.scene
    r = prop(path, scale=scale); r.rotation_euler.x = math.pi / 2
    bpy.context.view_layer.update()
    lo, hi = _world_bounds(_descendants(r))
    R = (hi.z - lo.z) / 2
    r.location += Vector((0, 0, R)) - (lo + hi) / 2
    P = bpy.data.objects.new("roll_pivot", None); s.collection.objects.link(P)
    P.location = (0, 0, R); bpy.context.view_layer.update()
    r.parent = P; r.matrix_parent_inverse = P.matrix_world.inverted()
    for f, x in pts:
        P.location = (x, 0, R); P.rotation_euler = (0, x / R, 0)
        P.keyframe_insert("location", frame=f); P.keyframe_insert("rotation_euler", frame=f)
    return P, R

def qa_facing(root, frame):
    """dot(rig forward, velocity) at `frame`: must be > 0.95 for a character running forward."""
    s = bpy.context.scene
    s.frame_set(frame); p0 = root.matrix_world.translation.copy(); yaw = root.matrix_world.to_euler().z
    s.frame_set(frame + 1); v = root.matrix_world.translation - p0; v.z = 0
    if v.length < 1e-6:
        return None
    fa = root["facing"] + yaw
    return round(Vector((math.cos(fa), math.sin(fa), 0)).dot(v.normalized()), 3)

def qa_framing(objs, frame):
    """(camera, xmin, xmax, ymin, ymax) of the subject in 0-1 camera space; ymax-ymin = screen height fraction."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; s.frame_set(frame); cam = s.camera
    dg = bpy.context.evaluated_depsgraph_get(); xs, ys = [], []
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        for c in ev.bound_box:
            v = world_to_camera_view(s, cam, ev.matrix_world @ Vector(c)); xs.append(v.x); ys.append(v.y)
    return cam.name, round(min(xs), 2), round(max(xs), 2), round(min(ys), 2), round(max(ys), 2)


def facade(path, x0, x1, y, floors=3, flip=False, seed=3):
    """Assemble a real building front from the Poly Haven modular_urban_apartments_facade kit
    (the kit file is a CATALOG of 3 m modules laid out side by side, not a building)."""
    rnd = random.Random(seed)
    root = prop(path); bpy.context.view_layer.update()
    by = {o.name: o for o in _descendants(root) if o.type == "MESH"}
    ctr = lambda o: (lambda lo, hi: (lo + hi) / 2)(*_world_bounds([o]))
    made = []
    def put(name, target):
        o = by[name]; c = ctr(o); n = o.copy(); n.data = o.data
        bpy.context.scene.collection.objects.link(n); n.parent = None
        M = Matrix.Translation(Vector(target)) @ (Matrix.Rotation(math.pi, 4, "Z") if flip else Matrix.Identity(4)) \
            @ Matrix.Translation(-c) @ o.matrix_world
        n.matrix_world = M; made.append(n)
    def module(wall, extra, target):
        put(wall, target)
        for e in extra:                       # keep each extra piece's original offset from its wall
            put(e, Vector(target) + (ctr(by[e]) - ctr(by[wall])))
    cols = int((x1 - x0) // 3)
    for i in range(cols):
        x = x0 + 1.5 + 3 * i
        if i % 4 == 2:
            module("wall_door_centered_small_01", ["door_centered_small_01"], (x, y, 1.5))
        else:
            module("wall_standard_standard_01", [], (x, y, 1.5))
        put("cornice_standard_standard_01", Vector((x, y, 1.5)) + (ctr(by["cornice_standard_standard_01"]) - ctr(by["wall_standard_standard_01"])))
        for k in range(1, floors + 1):
            v = rnd.choice(["large", "small", "double"])
            module(f"wall_window_centered_{v}_0{k}", [f"window_centered_{v}_0{k}"], (x, y, 1.5 + 3 * k))
    top = Vector((x0 + 1.5, y, 1.5 + 3 * floors))
    for i in range(cols):
        put("crown_standard_standard_01", Vector((x0 + 1.5 + 3 * i, y, 1.5 + 3 * floors)) + (ctr(by["crown_standard_standard_01"]) - ctr(by["wall_standard_standard_01"])))
    for o in _descendants(root):
        o.hide_render = True; o.hide_viewport = True
    return made


# ---------------------------------------------------------------- v3 additions
def sun(elev=20.0, azim=200.0, strength=4.0, color=(1.0, 0.82, 0.62), angle=3.0):
    """Key light. (elev, azim) = where the sun IS in the sky (azim 0 = +X, 90 = +Y). Low warm sun = long shadows + rim light."""
    e, a = math.radians(elev), math.radians(azim)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.color = color; ld.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", ld); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(-d).to_euler(); return o

def block(center, size, tex, tile=0.4):
    """Textured box (dead-end wall etc.). tex = ph_tex() dict."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)   # object-space texture coords then equal metres
    m = bpy.data.materials.new("block"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (tile, tile, tile)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    for k, cs, sock in (("diff", "sRGB", "Base Color"), ("rough", "Non-Color", "Roughness")):
        if k in tex:
            t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex[k]); t.image.colorspace_settings.name = cs
            t.projection = "BOX"; t.projection_blend = 0.25          # box-project: no stretching on the sides of a wall
            l.new(mp.outputs["Vector"], t.inputs["Vector"]); l.new(t.outputs["Color"], b.inputs[sock])
    o.data.materials.append(m); return o

def clone_prop(root):
    """Copy a prop hierarchy sharing mesh data + materials (cheap instances). Original should be hidden by the caller."""
    sc = bpy.context.scene; new_root = bpy.data.objects.new("clone", None); sc.collection.objects.link(new_root)
    new_root.matrix_basis = root.matrix_basis.copy()
    def rec(o, parent):
        n = o.copy(); n.hide_render = False; n.hide_viewport = False; sc.collection.objects.link(n); n.parent = parent; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for c in o.children: rec(c, n)
    for c in root.children: rec(c, new_root)
    return new_root

def hide_tree(root):
    for o in _descendants(root): o.hide_render = True; o.hide_viewport = True

def barrel_template(path, scale=1.0):
    """Lying-on-its-side barrel with its bounding-box centre at the origin. Returns (template_root, radius). Roll axis = Y."""
    r = prop(path, scale=scale); r.rotation_euler.x = math.pi / 2; bpy.context.view_layer.update()
    lo, hi = _world_bounds(_descendants(r)); R = (hi.z - lo.z) / 2; r.location -= (lo + hi) / 2; r.location.z += 0
    bpy.context.view_layer.update(); return r, R

def sim_roll(x0, xf, f0, v0=0.0, vmax=3.3, acc=5.0, dec=4.0, f_end=None, fps=24):
    """Per-frame x position of a rolling body: accelerates to vmax, brakes smoothly to stop exactly at xf. {frame: x}."""
    dt, x, v, f, out = 1.0 / fps, x0, v0, f0, {}
    while True:
        out[f] = x
        left = xf - x
        if left <= 1e-3 or (f_end and f >= f_end): break
        v = min(v + acc * dt, vmax, math.sqrt(2 * dec * max(left, 0.0)) + 0.05)
        x = min(x + v * dt, xf); f += 1
    out[f] = xf; return out

def roll_instance(template, R, x0, y, keys, frame_first=1, glow=None):
    """Instance a template barrel, roll along +X using keys {frame: x}. Before the first key it sits at x0 (static)."""
    s = bpy.context.scene; P = bpy.data.objects.new("roll", None); s.collection.objects.link(P)
    c = clone_prop(template); c.parent = P
    if glow is not None:   # emissive 'special' barrel
        m = bpy.data.materials.new("glow"); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.01, 0.02, 0.012, 1); b.inputs["Metallic"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.35
        b.inputs["Emission Color"].default_value = (*glow, 1); b.inputs["Emission Strength"].default_value = 0.45
        for o in _descendants(c):
            if o.type == "MESH": o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    fs = sorted(keys); first = fs[0]
    if first > frame_first:
        P.location = (x0, y, R); P.rotation_euler = (0, x0 / R, 0); P.keyframe_insert("location", frame=frame_first); P.keyframe_insert("rotation_euler", frame=frame_first)
    for f in fs:
        x = keys[f]; P.location = (x, y, R); P.rotation_euler = (0, x / R, 0)
        P.keyframe_insert("location", frame=f); P.keyframe_insert("rotation_euler", frame=f)
    return P

def character_seq(path, segs, height=1.8):
    """Character with a SEQUENCE of actions. segs = [(action, start_frame, end_frame)]. Pops between actions: hide on a cut."""
    root = character(path, action=segs[0][0], height=height, total_frames=int(segs[-1][2]))
    arm = next(o for o in _descendants(root) if o.type == "ARMATURE")
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    tr = arm.animation_data.nla_tracks.new()
    for name, a, b in segs:
        act = next(x for x in bpy.data.actions if name.lower() in x.name.lower()); a0, a1 = act.frame_range
        st = tr.strips.new(act.name, int(a), act); st.repeat = max((b - a) / max(a1 - a0, 1), 0.1)
    arm.animation_data.action = None; return root
