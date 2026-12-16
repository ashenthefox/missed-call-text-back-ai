import sys; sys.path.insert(0,"/home/claude/work/scripts")
import zshorts as z, bpy
s=z.reset(200,200,fps=30,samples=1)
r=z.prop(z.ph_model("fire_hydrant"), loc=(0,0,0))
objs=[r]+list(z._descendants(r)) if hasattr(z,"_descendants") else [r]
for o in objs:
    print(o.name,o.type,[m.name for m in getattr(o.data,"materials",[])] if o.type=="MESH" else "", tuple(round(x,2) for x in o.dimensions))
