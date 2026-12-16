"""ph_import.py - drop real CC0 Poly Haven models into a Minecraft-world scene (model-import route, user order 2026-12-13).
Usage inside a scene script that already has bpy + a scene `sc`:
    exec(open('/home/claude/work/mc/ph_import.py').read())
    root = ph_place('fire_hydrant_1k_or_id', loc=(x, y, z_floor), height=1.4, rot_z=180)         # static prop
    ph_pool('hydr', 'fire_hydrant', height=1.4)                                                    # hidden pool: fx tuple ('hydr', 0, pos, vis, scale)
Model ids: https://polyhaven.com/models (CC0). Files cache in /home/claude/work/assets/ph (150 MB already). Needs network to api.polyhaven.com (works from the shell).
Look: real models next to blocky ones read as 'cutaway object' - use for the HERO only (one model per set), keep the block world around it."""
import sys, math
sys.path.insert(0, '/home/claude/work/scripts')
import zshorts as _zs
from mathutils import Vector
def ph_place(aid, loc=(0, 0, 0), height=1.0, rot_z=0.0, hide=False):
    path = _zs.ph_model(aid.replace('_1k', '')) if aid.endswith('_1k') else _zs.ph_model(aid)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type != 'MESH': continue
        for c in list(o.users_collection): c.objects.unlink(o)
        sc.collection.objects.link(o)
    root = bpy.data.objects.new('ph_' + aid, None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    lo, hi = _zs._world_bounds(new); h = max(hi.z - lo.z, 1e-4); s = height / h
    root.scale = (s,) * 3; bpy.context.view_layer.update(); lo, hi = _zs._world_bounds(new)
    root.location = (loc[0] - (lo.x + hi.x) / 2, loc[1] - (lo.y + hi.y) / 2, loc[2] - lo.z); root.rotation_euler.z = math.radians(rot_z)
    if hide:
        for o in new: o.hide_render = True
    return root, [o for o in new if o.type == 'MESH']
def ph_pool(name, aid, height=1.0):
    """hidden pool entry usable from fx tuples if the scene's PROPS system accepts object lists (one root)"""
    root, meshes = ph_place(aid, height=height, hide=True)
    PROPS[name] = meshes; return root
