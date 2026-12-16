import sys; sys.path.insert(0,'scripts')
import zshorts as z, bpy
h=z.prop(z.ph_model("chemistry_set"))
for o in z._descendants(h):
    if o.type=="MESH" and "beaker_med" in o.name:
        for m in o.data.materials:
            print("MAT", m.name, m.use_nodes, getattr(m,'blend_method',None))
            for n in m.node_tree.nodes:
                print("  ", n.type, n.name)
                if n.type=="BSDF_PRINCIPLED":
                    for i in n.inputs:
                        if i.name in ("Base Color","Transmission Weight","Alpha","Roughness","Metallic","IOR"): print("     ", i.name, tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value, [l.from_node.type for l in i.links])
