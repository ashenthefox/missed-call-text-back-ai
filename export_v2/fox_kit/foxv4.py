"""Ashen v4: the complete CC0 1.0 model 'Cartoon Fox' (https://mint.gg/free-3d-models/cartoon-fox), shape untouched. Black coat + eye states are painted into its own texture (coat2.py). Here: only a skeleton."""
import bpy, math, numpy as np, os, bmesh
from foxlib import *
HERE = os.path.dirname(os.path.abspath(__file__)); GLB = HERE + "/dl/cartoon-fox.glb"; TEXD = HERE + "/gen4/"; SIZE = 1.72; CX = .1155; EYES = ("open", "left", "right", "down", "shock", "smug", "blink")
NECK = Vector((0, .02, .43)) * SIZE; MOUTHZ = (.535 - .43) * SIZE; TOPZ = (.845 - .43) * SIZE
def _ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
BB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))          # rest axes of a bone that points up (+Z)
def _q(rx, ry, rz): R = Euler((D2R(rx), D2R(ry), D2R(rz))).to_matrix(); return (BB.transposed() @ R @ BB).to_quaternion()
class Fox:
    def __init__(s, loc=(0, 0, 0), yaw=0., dens=1.0):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); new = [o for o in bpy.data.objects if o not in old]; o = [q for q in new if q.type == "MESH"][0]; bpy.context.view_layer.update(); me = o.data; me.transform(o.matrix_world)
        n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); H = np.ptp(v[:, 2]); v = (v - [0, 0, v[:, 2].min()]) / H; v[:, 0] -= CX; me.vertices.foreach_set("co", (v * SIZE).ravel())
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
        if me.has_custom_normals: me.attributes.remove(me.attributes["custom_normal"]) if "custom_normal" in me.attributes else None
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / SIZE; x, y, z = v.T; s.front = float(v[(np.abs(x) < .02) & (np.abs(z - .535) < .02)][:, 1].min() * SIZE - NECK.y)
        for q in new:
            if q is not o: bpy.data.objects.remove(q)
        o.parent = None; o.matrix_world = Matrix(); s.root = empty("fox", loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("hips", (0, 0, 0), s.root); s.neck = empty("neck", NECK, s.hips); s.obj = o
        ar = bpy.data.armatures.new("ar"); s.arm_ob = A = bpy.data.objects.new("ar", ar); link(A, s.hips); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT"); PV = dict(body=(0, .02, .02), head=(0, .02, .43), earL=(-.17, .02, .76), earR=(.17, .02, .76), tail1=(-.20, .14, .07), tail2=(-.42, .15, .22), pawL=(-.085, -.12, .17), pawR=(.085, -.12, .17)); par = dict(head="body", earL="head", earR="head", tail1="body", tail2="tail1", pawL="body", pawR="body")
        for k, p in PV.items(): b = ar.edit_bones.new(k); b.head = Vector(p) * SIZE; b.tail = b.head + Vector((0, 0, .1)); b.roll = 0
        for k, p in par.items(): ar.edit_bones[k].parent = ar.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT"); A.hide_render = True
        tl = _ss(-.215 - x, 0, .06) * _ss(y, .0, .06) * (z < .64); t2 = _ss(z, .14, .34); hd = _ss(z, .405, .455) * (1 - tl); er = _ss(z + .35 * (np.abs(x) - .17), .745, .805) * _ss(np.abs(x), .075, .125); pw = _ss(.19 - z, 0, .10) * _ss(-y, .07, .12) * (np.abs(x) < .19)
        W = dict(tail1=tl * (1 - t2), tail2=tl * t2, earL=hd * er * (x < 0), earR=hd * er * (x > 0), head=hd * (1 - er), pawL=(1 - tl) * (1 - hd) * pw * (x < 0), pawR=(1 - tl) * (1 - hd) * pw * (x >= 0)); W["body"] = np.clip(1 - sum(W.values()), 0, 1)
        for k, w in W.items():
            g = o.vertex_groups.new(name=k)
            for i in np.where(w > .003)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        o.parent = A; md = o.modifiers.new("arm", "ARMATURE"); md.object = A; s.pb = {k: A.pose.bones[k] for k in PV}
        for b in s.pb.values(): b.rotation_mode = "QUATERNION"
        m = bpy.data.materials.new("ashen"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .72; b.inputs["Sheen Weight"].default_value = .45; b.inputs["Sheen Roughness"].default_value = .45; s.val = {}; acc = None
        for k in EYES:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEXD + "ashen_%s.png" % k, check_existing=True); vl = nt.nodes.new("ShaderNodeValue"); vl.outputs[0].default_value = 1. if k == "open" else 0.; sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; nt.links.new(t.outputs[0], sc.inputs[0]); nt.links.new(vl.outputs[0], sc.inputs["Scale"]); s.val[k] = vl.outputs[0]
            if acc is None: acc = sc.outputs[0]
            else: ad = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(acc, ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1]); acc = ad.outputs[0]
        nt.links.new(acc, b.inputs["Base Color"]); me.materials.clear(); me.materials.append(m); s.last = None; print('FRONT', round(s.front, 3))
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, 0), lean=(0, 0, 0), head=(0, 0, 0), eye=None, gaze=(0, 0), up=0., big=1., ears=0., tail=(35, 0, 0), feet=None, sq=1.0, bend=(0, 0, 0), **_):
        """degrees. head=(pitch,roll,yaw) ; eye one of EYES (or derived from gaze/up/big) ; tail=(lift,sway,curl) ; ears 0..1 back ; sq squash ; bend = body bone (pitch,roll,yaw)"""
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; s.hips.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); K(s.hips, "location", "rotation_euler", "scale")
        def bone(k, r): s.pb[k].rotation_quaternion = _q(*r); s.pb[k].keyframe_insert("rotation_quaternion", frame=f)
        bone("head", head); s.neck.rotation_euler = [D2R(a) for a in head]; K(s.neck, "rotation_euler")
        ears = min(ears, .30)   # more than this pulls the top of his head into two bumps
        for k, sx in (("earL", -1), ("earR", 1)): bone(k, (-14 * ears, sx * 16 * ears, 0))
        l, sw, cu = tail; bone("tail1", (0, (l - 40) * .22, sw * .55)); bone("tail2", (cu * .3, 0, sw * .75))
        for k, sx in (("pawL", -1), ("pawR", 1)): bone(k, ((feet or {}).get(sx, (0, 0, 0, 0))[3] if feet and len(feet.get(sx, ())) > 3 else 0, 0, 0))
        e = eye or ("blink" if up > .8 else "smug" if up > .30 else "shock" if big >= 1.19 else "right" if gaze[0] > 15 else "left" if gaze[0] < -15 else "down" if gaze[1] > 10 else "open")
        for k, v in s.val.items(): v.default_value = 1. if k == e else 0.; v.keyframe_insert("default_value", frame=f)
        s.last = e
    def constant_eyes(s):
        an = s.obj.data.materials[0].node_tree.animation_data
        for fc in (an.action.fcurves if hasattr(an.action, "fcurves") else [c for l in an.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
