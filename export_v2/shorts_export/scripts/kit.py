import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zshorts as z, bpy
from mathutils import Vector
z.reset(64,64,samples=1)
for kid in sys.argv[1:]:
    r = z.prop(z.ph_model(kid)); bpy.context.view_layer.update()
    print("KIT", kid)
    for o in z._descendants(r):
        if o.type == "MESH":
            lo, hi = z._world_bounds([o])
            print("  ", o.name, "pos", [round(x,1) for x in (lo+hi)/2], "dim", [round(x,1) for x in (hi-lo)])
