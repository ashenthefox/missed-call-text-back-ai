import sys, bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[1])
arm = next(o for o in bpy.data.objects if o.type=="ARMATURE")
print("BONES", [b.name for b in arm.data.bones])
for b in arm.data.bones:
    if any(k in b.name.lower() for k in ("foot","toe","head","hips","pelvis")):
        h = arm.matrix_world @ b.head_local; t = arm.matrix_world @ b.tail_local
        print("B", b.name, "head", [round(x,3) for x in h], "tail", [round(x,3) for x in t])
