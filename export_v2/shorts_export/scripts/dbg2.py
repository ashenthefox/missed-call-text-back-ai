import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zshorts as z, bpy
z.reset(270,480,samples=4)
z.sky(z.ph_hdri("kloofendal_48d_partly_cloudy_puresky"))
z.ground(z.ph_tex("asphalt_02"), tile=30)
r = z.character("/home/claude/work/assets/q_animatedmen/FBX/Male_Casual.fbx", action="Run", total_frames=96)
m = [o for o in bpy.data.objects if o.type=="MESH"][0]
print("MATS", [(s.material.name if s.material else None) for s in m.material_slots], "mods", [x.type for x in m.modifiers])
for s in m.material_slots:
    mt = s.material
    if mt and mt.use_nodes:
        b = mt.node_tree.nodes.get("Principled BSDF")
        print("MAT", mt.name, "alpha", b.inputs["Alpha"].default_value, "base", tuple(round(v,2) for v in b.inputs["Base Color"].default_value))
        print("  linked alpha:", b.inputs["Alpha"].is_linked, "blend", getattr(mt,"surface_render_method",None))
print("mesh visible_camera", m.visible_camera, "display", m.display_type, "hide_render", m.hide_render, "polys", len(m.data.polygons))
# fixed close camera
cd = bpy.data.cameras.new("c"); cd.lens=30
cam = bpy.data.objects.new("c", cd); bpy.context.scene.collection.objects.link(cam)
cam.location=(0,-4.5,1.2); cam.rotation_euler=(math.radians(90),0,0); bpy.context.scene.camera=cam
r.location=(0,0,0); r.keyframe_insert("location", frame=1)
z.render_stills("out/dbg", [10])
