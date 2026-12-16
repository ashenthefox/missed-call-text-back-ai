import sys; sys.path.insert(0, "scripts")
import zshorts as z, bpy
s = z.reset(540, 960, fps=30, samples=8)
r = z.prop(z.ph_model("lightbulb_01"))
for o in z._descendants(r):
    if o.type == "MESH":
        print("OBJ", o.name, [m.name if m else None for m in o.data.materials], len(o.data.vertices))
        for m in o.data.materials:
            if m and m.use_nodes:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b: print("  ", m.name, "base", tuple(round(v,2) for v in b.inputs["Base Color"].default_value), "trans", b.inputs["Transmission Weight"].default_value if "Transmission Weight" in b.inputs else None, "alpha", b.inputs["Alpha"].default_value)
