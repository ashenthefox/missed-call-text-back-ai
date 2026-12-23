"""blocky_character.py - optional hero: a Minecraft-STYLE blocky humanoid, built from cubes with an ORIGINAL procedural skin
(standard 64x64 skin layout, so any 64x64 skin PNG you own the rights to can be dropped in via make_skin override / skin_path).
No Mojang assets are used. Faces -Y (toward a camera at negative Y).

    import blocky_character as bc
    skin = bc.make_skin("assets/blocky_skin.png", shirt=(0.1,0.45,0.9), pants=(0.15,0.15,0.5), hair=(0.25,0.15,0.08))   # writes a PNG
    ch = bc.build(skin_path=skin, height=1.8, loc=(0,0,0))            # dict: root, head, body, arm_l, arm_r, leg_l, leg_r
    bc.walk(ch, f0=1, f1=120, fps=30, cadence=1.7, amp=0.65, travel=(2.5, 0, 0))   # walk cycle + straight-line travel
    bc.idle(ch, f0=121, f1=240, fps=30)                                # breathing bob + head turn
Everything is keyframed with LINEAR-free smooth (sin) values every frame, so interpolation never pops.
"""
import math, os
import bpy, bmesh
from mathutils import Vector

# (name, uv_origin(px), size(px w,h,d), pivot position relative to character feet in px units: (x, y, z) of part CENTRE)
PARTS = {
    "head":  ((0, 0),   (8, 8, 8),  (0, 0, 28)),
    "body":  ((16, 16), (8, 12, 4), (0, 0, 18)),
    "arm_r": ((40, 16), (4, 12, 4), (-6, 0, 18)),
    "arm_l": ((32, 48), (4, 12, 4), (6, 0, 18)),
    "leg_r": ((0, 16),  (4, 12, 4), (-2, 0, 6)),
    "leg_l": ((16, 48), (4, 12, 4), (2, 0, 6)),
}

def make_skin(path, skin=(0.93, 0.74, 0.60), hair=(0.22, 0.14, 0.08), shirt=(0.10, 0.45, 0.90), pants=(0.14, 0.16, 0.48), shoes=(0.12, 0.12, 0.12), eyes=(0.1, 0.2, 0.55)):
    """Paint an original 64x64 skin in the standard layout."""
    buf = [0.0] * (64 * 64 * 4); c = lambda t: tuple(t) + (1.0,)                         # bpy-only: no PIL needed inside the Blender venv
    class _Px:
        def __setitem__(self, k, col):
            x, y = k; i = ((63 - y) * 64 + x) * 4; buf[i:i + 4] = col
    px = _Px()
    def box(origin, size, fn):
        u, v = origin; w, h, d = size
        regions = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
        for face, (x0, y0, ww, hh) in regions.items():
            for y in range(hh):
                for x in range(ww): px[x0 + x, y0 + y] = fn(face, x, y, ww, hh)
    def head(face, x, y, w, h):
        if face == "top": return c(hair)
        if face in ("left", "right", "back"): return c(hair) if y < 3 else c(skin)
        if y < 2: return c(hair)                                     # front: fringe, eyes, mouth
        if y == 4 and x in (1, 2, 5, 6): return c((1, 1, 1)) if x in (1, 6) else c(eyes)
        if y == 6 and x in (3, 4): return c((0.62, 0.30, 0.28))
        return c(skin)
    def body(face, x, y, w, h): return c(shirt)
    def arm(face, x, y, w, h): return c(skin) if y >= h - 3 else c(shirt)
    def leg(face, x, y, w, h): return c(shoes) if y >= h - 2 else c(pants)
    for n, fn in (("head", head), ("body", body), ("arm_r", arm), ("arm_l", arm), ("leg_r", leg), ("leg_l", leg)): box(PARTS[n][0], PARTS[n][1], fn)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img = bpy.data.images.new("blocky_skin_gen", 64, 64, alpha=True); img.pixels[:] = buf; img.filepath_raw = os.path.abspath(path); img.file_format = "PNG"; img.save(); return path

def _box_mesh(name, origin, size, mat):
    u, v = origin; w, h, d = size; hx, hy, hz = w / 2, d / 2, h / 2; me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    regions = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
    x0, x1, y0, y1, z0, z1 = -hx, hx, -hy, hy, -hz, hz           # y0 = front (-Y)
    corners = {  # BL, BR, TR, TL as seen from outside
        "front": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "back": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
        "right": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "left": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        "top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "bottom": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
    for face, cs in corners.items():
        vs = [bm.verts.new(p) for p in cs]; f = bm.faces.new(vs); rx, ry, rw, rh = regions[face]
        uvs = [(rx, ry + rh), (rx + rw, ry + rh), (rx + rw, ry), (rx, ry)]                # image px (y down) -> BL,BR,TR,TL
        for lp, (ux, uy) in zip(f.loops, uvs): lp[uvl].uv = (ux / 64.0, 1 - uy / 64.0)
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me

def build(skin_path, height=1.8, loc=(0, 0, 0), name="blocky"):
    s = height / 32.0; sc = bpy.context.scene
    mat = bpy.data.materials.new(name + "_skin"); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.9
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.abspath(skin_path)); tx.interpolation = "Closest"
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    root = bpy.data.objects.new(name + "_root", None); sc.collection.objects.link(root); root.location = Vector(loc); root.scale = (s, s, s)
    ch = {"root": root, "scale": s}
    for n, (origin, size, centre) in PARTS.items():
        w, h, d = size; piv = bpy.data.objects.new(f"{name}_{n}_pivot", None); sc.collection.objects.link(piv); piv.parent = root
        top = centre[2] + h / 2 if n.startswith(("arm", "leg")) else centre[2]                 # arms/legs swing about their top; head about its centre
        piv.location = (centre[0], centre[1], top)
        ob = bpy.data.objects.new(f"{name}_{n}", _box_mesh(n, origin, size, mat)); sc.collection.objects.link(ob); ob.parent = piv
        ob.location = (0, 0, centre[2] - top)
        for p in ob.data.polygons: p.use_smooth = False
        ch[n] = piv
    return ch

def _k(ob, f, rot=None, loc=None):
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)

def walk(ch, f0, f1, fps=30, cadence=1.7, amp=0.65, travel=(0.0, 0.0, 0.0), heading=0.0):
    """Walk cycle. cadence = steps (full cycles) per second. travel = total world displacement over the range. Sin-keyed every frame."""
    root = ch["root"]; start = Vector(root.location); n = max(f1 - f0, 1)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps; u = (f - f0) / n; ph = 2 * math.pi * cadence * t; sw = math.sin(ph) * amp
        _k(ch["leg_l"], f, (sw, 0, 0)); _k(ch["leg_r"], f, (-sw, 0, 0)); _k(ch["arm_l"], f, (-sw * 0.9, 0, 0)); _k(ch["arm_r"], f, (sw * 0.9, 0, 0))
        _k(ch["head"], f, (0, 0, math.sin(ph * 0.5) * 0.04))
        bob = abs(math.sin(ph)) * 0.9                                                       # px units (root is scaled)
        _k(root, f, rot=(0, 0, heading), loc=start + Vector(travel) * u + Vector((0, 0, bob * ch["scale"])))

def idle(ch, f0, f1, fps=30, look=0.35):
    root = ch["root"]; base = Vector(root.location)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps
        for k in ("leg_l", "leg_r"): _k(ch[k], f, (0, 0, 0))
        _k(ch["arm_l"], f, (math.sin(t * 1.6) * 0.04, 0, 0.05)); _k(ch["arm_r"], f, (-math.sin(t * 1.6) * 0.04, 0, -0.05))
        _k(ch["head"], f, (math.sin(t * 1.1) * 0.03, 0, math.sin(t * 0.7) * look))
        _k(root, f, loc=base + Vector((0, 0, math.sin(t * 1.6) * 0.2 * ch["scale"])))
