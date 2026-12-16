import sys; sys.path.insert(0,"scripts")
import zshorts as z, bpy
s=z.reset(540,960,fps=30,samples=8)
T=z.prop(z.ph_model("lightbulb_01")); z.hide_tree(T); bpy.context.view_layer.update()
c=z.clone_prop(T); bpy.context.view_layer.update()
for o in z._descendants(c): print("CL",o.name,o.type,o.hide_render,o.parent.name if o.parent else None, [round(v,2) for v in o.matrix_world.translation])
lo,hi=z._world_bounds(z._descendants(c)); print("B",lo,hi)
