"""Ready-made CC0 1.0 models (https://mint.gg/free-3d-models) as actors and props. NEVER sculpt a character yourself.
Prop(slug, height)          static model; .add(loc, rot, sc, parent) makes cheap linked copies (23 parachuting cats = one mesh)
Toy(slug, height, neck=.45) the same model with a head bone: .pose(f, loc, yaw, hips, lean, head=(pitch,roll,yaw), sq) and .neck to hang things on
find('words')               search the 8,500-model catalogue; get(slug) downloads on first use"""
import json, urllib.request, re
from foxv4 import *; from foxv4 import _ss, _q
CAT = json.load(open(HERE + "/dl/catalog_small.json"))
def find(rx): return [(s, m["desc"]) for s, m in CAT.items() if re.search(rx, s, re.I)]
def get(slug):
    p = HERE + "/dl/" + slug + ".glb"
    if not os.path.exists(p):
        b = urllib.request.urlopen(urllib.request.Request(CAT[slug]["glb"], headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read(); assert b[:4] == b"glTF"; open(p, "wb").write(b)
    return p
def _mesh(slug, height, by="z"):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=get(slug)); new = [o for o in bpy.data.objects if o not in old]; ob = [q for q in new if q.type == "MESH"]; bpy.context.view_layer.update(); assert len(ob) == 1, "model has %d meshes" % len(ob)
    o = ob[0]; me = o.data; me.transform(o.matrix_world); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); k = height / (hi[2] - lo[2] if by == "z" else max(hi - lo)); v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; me.vertices.foreach_set("co", v.ravel())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 * height); bm.to_mesh(me); bm.free()
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=D2R(50)); [bpy.data.objects.remove(q) for q in new]; return me
class Prop:
    def __init__(s, slug, height=1., by="z"): s.me = _mesh(slug, height, by); s.slug = slug
    def add(s, loc=(0, 0, 0), rot=(0, 0, 0), sc=1., parent=None): o = bpy.data.objects.new(s.slug, s.me); link(o, parent); o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3; return o
class Toy:
    def __init__(s, slug, height=1., neck=.45, soft=.06, loc=(0, 0, 0), yaw=0.):
        me = _mesh(slug, height); s.h = height; s.root = empty(slug, loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("h", (0, 0, 0), s.root); N = Vector((0, 0, neck * height)); s.neck = empty("n", N, s.hips); s.obj = o = bpy.data.objects.new(slug, me); link(o)
        ar = bpy.data.armatures.new("ta"); A = bpy.data.objects.new("ta", ar); link(A, s.hips); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
        for k, p in (("body", Vector()), ("head", N)): b = ar.edit_bones.new(k); b.head = p; b.tail = p + Vector((0, 0, .1)); b.roll = 0
        ar.edit_bones["head"].parent = ar.edit_bones["body"]; bpy.ops.object.mode_set(mode="OBJECT"); A.hide_render = True; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); z = v.reshape(-1, 3)[:, 2] / height; w = _ss(z, neck - soft, neck + soft)
        for k, w_ in (("body", 1 - w), ("head", w)):
            g = o.vertex_groups.new(name=k)
            for i in np.where(w_ > .003)[0]: g.add([int(i)], float(w_[i]), "REPLACE")
        o.parent = A; o.modifiers.new("a", "ARMATURE").object = A; s.pb = A.pose.bones["head"]; s.pb.rotation_mode = "QUATERNION"
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, 0), lean=(0, 0, 0), head=(0, 0, 0), sq=1.):
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; s.hips.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); K(s.hips, "location", "rotation_euler", "scale"); s.pb.rotation_quaternion = _q(*head); s.pb.keyframe_insert("rotation_quaternion", frame=f); s.neck.rotation_euler = [D2R(a) for a in head]; K(s.neck, "rotation_euler")
