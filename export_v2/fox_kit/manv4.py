"""The shoe owner: the complete CC0 1.0 model 'Cartoon Old Man Character' (mint.gg), shape untouched; one shoe painted red, one foot painted as a striped sock, a second face painted for the shock. Here: only a skeleton."""
import numpy as np
from foxv4 import *; from foxv4 import _ss, _q
from mathutils import kdtree
MS = 2.15
class OldMan:
    def __init__(s, loc, yaw, shoes, torch=True):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=HERE + "/dl/cartoon-old-man-character.glb"); new = [o for o in bpy.data.objects if o not in old]; o = [q for q in new if q.type == "MESH"][0]; bpy.context.view_layer.update(); me = o.data; me.transform(o.matrix_world); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); H = np.ptp(v[:, 2]); v = (v - [0, 0, v[:, 2].min()]) / H; me.vertices.foreach_set("co", (v * MS).ravel())
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
        if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / MS; x, y, z = v.T; ax = np.abs(x)
        d = np.load(HERE + "/dl/cartoon-old-man-character.npz"); T = d["tex"]; h, w = T.shape[:2]; uv = d["uv"].reshape(-1, 2); c = T[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)] / 255.; V = d["v"][d["f"].ravel()]; V = (V - [0, 0, d["v"][:, 2].min()]) / np.ptp(d["v"][:, 2]); kd = kdtree.KDTree(len(V)); [kd.insert(p, i) for i, p in enumerate(V)]; kd.balance(); col = np.array([c[kd.find(p)[1]] for p in v]); lum = col @ [.3, .59, .11]; sat = (col.max(1) - col.min(1)) / np.maximum(col.max(1), 1e-3); white = (lum > .72) & (sat < .14)
        for q in new:
            if q is not o: bpy.data.objects.remove(q)
        o.parent = None; o.matrix_world = Matrix(); s.root = empty("man", loc); s.root.rotation_euler = (0, 0, yaw); s.hips = empty("mh", (0, 0, 0), s.root); s.obj = o; ar = bpy.data.armatures.new("mar"); s.A = A = bpy.data.objects.new("mar", ar); link(A, s.hips); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
        PV = dict(body=(0, 0, .26), head=(0, .02, .66), brow=(0, -.1, .82), armL=(-.168, 0, .615), armR=(.168, 0, .615), foreL=(-.228, 0, .455), foreR=(.228, 0, .455), legL=(-.085, 0, .25), legR=(.085, 0, .25)); par = dict(head="body", brow="head", armL="body", armR="body", foreL="armL", foreR="armR"); s.PV = {k: Vector(p) * MS for k, p in PV.items()}
        for k, p in PV.items(): b = ar.edit_bones.new(k); b.head = Vector(p) * MS; b.tail = b.head + Vector((0, 0, .1)); b.roll = 0
        for k, p in par.items(): ar.edit_bones[k].parent = ar.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT"); A.hide_render = True
        line = np.interp(z, [.30, .40, .60, .66], [.187, .182, .160, .150]); arm = _ss(ax - line, -.010, .016) * (z < .70) * (z > .18) * (~(white & (ax < .165))); fo = _ss(.475 - z, 0, .05); skin = (lum > .5) & (sat > .15) & (col[:, 0] > col[:, 2] + .08) & (col[:, 0] > col[:, 1] + .05); green = (col[:, 1] > col[:, 0] + .02) & (sat > .3); brown = (lum < .42) & (sat > .3)
        arm = np.where((z < .43) & (z > .18) & (skin | white) & (ax > .150), 1., arm); arm = np.where((z < .60) & (green | brown), 0., arm); beard = white & (ax < .168) & (z > .35) & (z < .70) & (y < -.03); beard = beard * (arm < .3); hd = np.maximum(_ss(z, .635, .69), beard * _ss(z, .36, .60) * .9) * (1 - arm); br = (white & (z > .797) & (z < .85) & (ax > .015) & (ax < .125) & (y < -.05)) * 1.; leg = _ss(.265 - z, 0, .07) * (1 - arm)
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); dead = [q for q in bm.faces if max(arm[w.index] for w in q.verts) - min(arm[w.index] for w in q.verts) > .45 and max(z[w.index] for w in q.verts) < .565]; vs = {w for q in dead for w in q.verts}; bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY"); ul = bm.loops.layers.uv.active; bm.edges.ensure_lookup_table(); fr = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and (e.verts[0] in vs or e.verts[1] in vs)], sides=0); nf = set(fr["faces"])
        for q in nf:
            q.smooth = True
            cand = [k[ul].uv.copy() for l in q.loops for k in l.vert.link_loops if k.face not in nf]
            if cand:   # one plain shirt colour per patch: mixed corners smear the whole texture over it (looked like cracks)
                best = max(cand, key=lambda u: float(T[min(h - 1, max(0, int(u[1] * h))), min(w - 1, max(0, int(u[0] * w)))].min()))
                for l in q.loops: l[ul].uv = best
        print("filled", len(nf)); bm.to_mesh(me); bm.free(); assert len(me.vertices) == n
        W = dict(armL=arm * (1 - fo) * (x < 0), armR=arm * (1 - fo) * (x >= 0), foreL=arm * fo * (x < 0), foreR=arm * fo * (x >= 0), head=hd * (1 - br), brow=hd * br, legL=leg * (x < 0), legR=leg * (x >= 0)); W["body"] = np.clip(1 - sum(W.values()), 0, 1)
        for k, w_ in W.items():
            g = o.vertex_groups.new(name=k)
            for i in np.where(w_ > .003)[0]: g.add([int(i)], float(w_[i]), "REPLACE")
        o.parent = A; md = o.modifiers.new("arm", "ARMATURE"); md.object = A; s.pb = {k: A.pose.bones[k] for k in PV}
        for b in s.pb.values(): b.rotation_mode = "QUATERNION"
        m = bpy.data.materials.new("oldman"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .68; b.inputs["Sheen Weight"].default_value = .2; t = [nt.nodes.new("ShaderNodeTexImage") for _ in range(2)]; [setattr(q, "image", bpy.data.images.load(TEXD + "man_%s.png" % k, check_existing=True)) for q, k in zip(t, ("norm", "shock"))]; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(t[0].outputs[0], mx.inputs[6]); nt.links.new(t[1].outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"]); gm = nt.nodes.new("ShaderNodeNewGeometry"); ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = .16; nt.links.new(gm.outputs["Backfacing"], ml.inputs[0]); nt.links.new(ml.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (.75, .78, .80, 1); s.fac = mx.inputs[0]; s.fac.default_value = 0; me.materials.clear(); me.materials.append(m)
        s.sneak = shoes.add("sneaker", (.80, .002, .012), (0, 0, 0), (0, 0, 0), 1.52); s.attach(s.sneak, "legL", (-.093 * MS, -.045 * MS, 0.0), Matrix.Identity(3), 1.52)
        lin = mat("lining", (.72, .75, .76), .7)   # a plain sleeve inside each arm, only seen through the slits where arm and vest were one piece
        for k, sx in (("L", -1), ("R", 1)):
            for bn, r_, pts in (("arm" + k, .027, [(.196, .03, .560), (.208, .035, .52), (.226, .035, .465)]), ("fore" + k, .030, [(.226, .035, .465), (.238, .03, .44), (.246, .02, .415)]), ("fore" + k, .057, [(.231, .045, .412), (.234, .045, .395), (.237, .045, .380)])): s.attach(tube([(sx * p[0] * MS, p[1] * MS, p[2] * MS) for p in pts], r_ * MS, lin), bn, (0, 0, 0), Matrix.Identity(3))
        s.torch = empty("torch"); DK = mat("fl", (.03, .03, .04), .3, .6); s.lens = emat("flens", (1., .93, .72), 14.); cyl((0, -.10, 0), .042, .24, DK, s.torch, (D2R(90), 0, 0)); cyl((0, -.245, 0), .064, .08, DK, s.torch, (D2R(90), 0, 0), r2=.046); cyl((0, -.287, 0), .055, .008, s.lens, s.torch, (D2R(90), 0, 0)); s.torch.parent = s.hips; s.torch.rotation_mode = "QUATERNION"
    def attach(s, o, bone, P, R, sc=1.):
        o.parent = s.A; o.parent_type = "BONE"; o.parent_bone = bone; tail = s.PV[bone] + Vector((0, 0, .1)); o.location = BB.transposed() @ (Vector(P) - tail); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (BB.transposed() @ R).to_quaternion(); o.scale = (sc,) * 3
    def pose(s, f, loc=None, yaw=None, hips=(0, 0, 0), lean=(0, 0, 0), bend=(0, 0, 0), head=(0, 0, 0), arm=None, fore=None, leg=None, brow=0., shock=0., sq=1., torch=None):
        """degrees; arm/fore/leg = {-1: (pitch, roll, yaw), 1: ...}; pitch < 0 swings forward; torch = (pitch, yaw) in body space, None = along the forearm"""
        K = lambda o, *pp: [o.keyframe_insert(p, frame=f) for p in pp]
        if loc is not None: s.root.location = loc; K(s.root, "location")
        if yaw is not None: s.root.rotation_euler = (0, 0, D2R(yaw)); K(s.root, "rotation_euler")
        s.hips.location = hips; s.hips.rotation_euler = [D2R(a) for a in lean]; s.hips.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); K(s.hips, "location", "rotation_euler", "scale")
        def bone(k, r, t=None):
            s.pb[k].rotation_quaternion = _q(*r); s.pb[k].keyframe_insert("rotation_quaternion", frame=f)
            if t is not None: s.pb[k].location = BB.transposed() @ Vector(t); s.pb[k].keyframe_insert("location", frame=f)
        bone("body", bend); bone("head", head); bone("brow", (0, 0, 0), (0, -.006 * brow, .040 * brow)); arm = arm or {}; fore = fore or {}; leg = leg or {}
        for k, sx in (("L", -1), ("R", 1)): bone("arm" + k, arm.get(sx, (0, 0, 0))); bone("fore" + k, fore.get(sx, (0, 0, 0))); bone("leg" + k, leg.get(sx, (0, 0, 0)))
        s.fac.default_value = shock; s.fac.keyframe_insert("default_value", frame=f)
        E = lambda r: Euler([D2R(a) for a in r]).to_matrix(); Rb = E(bend); Ra = Rb @ E(arm.get(-1, (0, 0, 0))); Rf = Ra @ E(fore.get(-1, (0, 0, 0))); e = s.PV["body"] + Rb @ (s.PV["armL"] - s.PV["body"]) + Ra @ (s.PV["foreL"] - s.PV["armL"]); p = e + Rf @ (Vector((-.245, -.02, .285)) * MS - s.PV["foreL"]); s.torch.location = p; s.torch.rotation_quaternion = (E((torch[0], 0, torch[1])) if torch else Rf @ E((78, 0, 0))).to_quaternion(); K(s.torch, "location", "rotation_quaternion")
