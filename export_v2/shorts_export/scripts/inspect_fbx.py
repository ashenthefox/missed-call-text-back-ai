import sys, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[1])
print("ACTIONS:", sorted(a.name for a in bpy.data.actions))
for o in bpy.data.objects:
    print(o.type, o.name, [round(x,2) for x in o.dimensions])
